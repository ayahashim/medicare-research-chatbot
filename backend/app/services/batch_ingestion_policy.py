
from typing import Any, Callable, Awaitable

from app.integrations.cms_client import CMSClient
from app.models.policy_content import PolicyContent
from app.services.policy_ingestion import PolicyIngestionService
from app.services.policy_section_builder import build_policy_sections


async def retrieve_ncd_details(
    cms_client: CMSClient,
    record: dict,
):
    """
    Retrieve the full NCD details using its catalog record.
    """

    return await cms_client.get_ncd_details(
        document_id=record["document_id"],
        document_version=record["document_version"],
    )

async def retrieve_lcd_details(
    cms_client: CMSClient,
    record: dict,
):
    """Retrieve full LCD details using its catalog record."""

    return await cms_client.get_lcd_details(
        document_id=record["document_id"],
        document_version=record["document_version"],
    )

async def retrieve_article_details(
    cms_client: CMSClient,
    record: dict,
):
    """Retrieve full Article details using its catalog record."""

    return await cms_client.get_article_details(
        document_id=record["document_id"],
        document_version=record["document_version"],
    )

NORMALIZERS = {
    "NCD": PolicyContent.from_cms_record,
    "LCD": PolicyContent.from_cms_record,
    "ARTICLE": PolicyContent.from_cms_record,
}

DETAIL_RETRIEVERS = {
    "NCD": retrieve_ncd_details,
    "LCD": retrieve_lcd_details,
    "ARTICLE": retrieve_article_details,
}

SECTION_BUILDERS = {
    "NCD": build_policy_sections,
    "LCD": build_policy_sections,
    "ARTICLE": build_policy_sections,
}


class BatchPolicyIngestionService:

    def __init__(
        self,
        cms_client: CMSClient,
        policy_ingestion: PolicyIngestionService,
        normalizers: dict[str, Callable] | None = None,
        detail_retrievers: dict[str, Callable[..., Awaitable]] | None = None,
        section_builders: dict[str, Callable] | None = None,
    ):
        self.cms_client = cms_client
        self.policy_ingestion = policy_ingestion

        self.normalizers = normalizers or NORMALIZERS
        self.detail_retrievers = detail_retrievers or DETAIL_RETRIEVERS
        self.section_builders = section_builders or SECTION_BUILDERS

    async def ingest(
        self,
        document_type: str,
        limit: int | None = None,
        state_id: int | None = None,
    ) -> dict[str, Any]:

        document_type = document_type.upper()

        if document_type not in {"NCD", "LCD", "ARTICLE"}:
            raise ValueError(
                f"Unsupported document type: {document_type}"
            )

        if limit is not None and limit < 1:
            raise ValueError("limit must be a positive integer.")

        if document_type not in self.normalizers:
            raise ValueError(
                f"No normalizer configured for {document_type}"
            )

        if document_type not in self.detail_retrievers:
            raise ValueError(
                f"No detail retriever configured for {document_type}"
            )

        if document_type not in self.section_builders:
            raise ValueError(
                f"No section builder configured for {document_type}"
            )

        # Step 1: Retrieve the catalog.
        if document_type == "NCD":
            records = await self.cms_client.get_ncd_catalog()

        elif document_type == "LCD":
            if state_id is None:
                raise ValueError("LCD ingestion requires a state_id.")

            records = await self.cms_client.get_lcd_catalog(
                state_id=state_id
            )

        else:
            if state_id is None:
                raise ValueError("Article ingestion requires a state_id.")

            records = await self.cms_client.get_article_catalog(
                state_id=state_id
            )

        selected = records if limit is None else records[:limit]

        successful = 0
        failed = []
        total_chunks = 0

        # Step 2: Process each catalog record.
        for record in selected:
            # id_fields = {
            #     "NCD": "document_id",
            #     "LCD": "lcd_id",
            #     "ARTICLE": "article_id",
            # }

            # document_id = record[id_fields[document_type]]

            document_id = record["document_id"]

            try:
                # Retrieve full policy details.
                details = await self.detail_retrievers[
                    document_type
                ](self.cms_client, record)

                if not details:
                    raise ValueError("CMS returned no policy details.")

                # Normalize raw CMS data.
                content = self.normalizers[document_type](
                    details[0],
                    document_type=document_type,
                    jurisdiction=(
                        "NATIONAL" if document_type == "NCD" else "LOCAL"
                    ),
                    state_id=state_id if document_type != "NCD" else None,
                    catalog_record=record,
                    )

                # Convert the policy into searchable sections.
                sections = self.section_builders[
                    document_type
                ](content)

                # Chunk, embed, and store in ChromaDB.
                chunks = self.policy_ingestion.ingest_sections(
                    sections
                )

                successful += 1
                total_chunks += len(chunks)

                print(
                    f"Ingested {document_type} "
                    f"{document_id}: {len(chunks)} chunks"
                )

            except Exception as exc:
                failed.append({
                    "document_id": document_id,
                    "error": str(exc),
                })

                print(
                    f"Failed {document_type} "
                    f"{document_id}: {exc}"
                )

        return {
            "document_type": document_type,
            "selected": len(selected),
            "successful": successful,
            "failed_count": len(failed),
            "failed": failed,
            "total_chunks": total_chunks,
            "chunks": chunks 
        }
