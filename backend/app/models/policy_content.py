from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


DocumentType = Literal["NCD", "LCD", "ARTICLE"]
Jurisdiction = Literal["NATIONAL", "LOCAL"]


class PolicyContent(BaseModel):
    """
    Normalized content extracted from an NCD, LCD, or Article.
    """

    model_config = ConfigDict(extra="allow")

    document_id: str
    document_version: int
    display_id: str | None = None
    title: str

    document_type: DocumentType
    jurisdiction: Jurisdiction

    state_id: int | None = None
    contractor: str | None = None
    source_url: str | None = None

    effective_date: str | None = None
    effective_end_date: str | None = None

    benefit_category: str | None = None
    item_service_description: str | None = None
    indications_limitations: str | None = None
    reasons_for_denial: str | None = None
    cross_reference: str | None = None
    revision_history: str | None = None

    # LCD-specific sections
    indication: str | None = None
    diagnoses_support: str | None = None
    coding_guidelines: str | None = None
    doc_reqs: str | None = None
    summary_of_evidence: str | None = None
    analysis_of_evidence: str | None = None
    associated_info: str | None = None

    # Article-specific section
    description: str | None = None

    other_sections: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_cms_record(
        cls,
        record: dict[str, Any],
        document_type: DocumentType,
        jurisdiction: Jurisdiction,
        state_id: int | None = None,
        catalog_record: dict[str, Any] | None = None,
    ) -> "PolicyContent":

        catalog = catalog_record or {}

        # Identify document-specific CMS fields.
        id_fields = {
            "NCD": ("document_id", "document_version"),
            "LCD": ("lcd_id", "lcd_version"),
            "ARTICLE": ("article_id", "article_version"),
        }

        id_field, version_field = id_fields[document_type]


        document_id = record.get(id_field)
        document_version = record.get(version_field)

        if document_id is None or document_version is None:
            raise ValueError(
                f"Missing document ID or version for {document_type}."
            )

        # Normalize document display ID.
        display_id = (
            record.get("document_display_id")
            or record.get("display_id")
        )

        # Normalize effective dates.
        date_fields = {
            "NCD": ("effective_date", "effective_end_date"),
            "LCD": ("rev_eff_date", "rev_end_date"),
            "ARTICLE": ("article_eff_date", "article_end_date"),
        }

        effective_field, end_field = date_fields[document_type]

        # Fields already mapped to normalized model attributes.
        common_fields = {
            "title",
            "status",
            "last_updated",
            "display_id",
            "document_display_id",
            id_field,
            version_field,
            effective_field,
            end_field,
        }

        # Additional document-specific fields that have their own
        # normalized attributes.
        normalized_fields = {
            "NCD": {
                "benefit_category",
                "item_service_description",
                "indications_limitations",
                "reasons_for_denial",
                "cross_reference",
                "revision_history",
            },
            "LCD": {
                "indication",
                "diagnoses_support",
                "coding_guidelines",
                "doc_reqs",
                "summary_of_evidence",
                "analysis_of_evidence",
                "associated_info",
            },
            "ARTICLE": {
                "description",
            },
        }

        known_fields = common_fields | normalized_fields[document_type]

        # Preserve CMS fields that do not have normalized attributes.
        other_sections = {
            key: value
            for key, value in record.items()
            if key not in known_fields
        }

        return cls(
            document_id=str(document_id),
            document_version=int(document_version),
            display_id=display_id,
            title=record["title"],
            document_type=document_type,
            jurisdiction=jurisdiction,
            state_id=state_id,
            contractor=catalog.get("contractor"),
            source_url=catalog.get("url"),
            effective_date=record.get(effective_field) or None,
            effective_end_date=record.get(end_field) or None,
            benefit_category=record.get("benefit_category") or None,
            item_service_description=(
                record.get("item_service_description") or None
            ),
            indications_limitations=(
                record.get("indications_limitations") or None
            ),
            reasons_for_denial=record.get("reasons_for_denial") or None,
            cross_reference=record.get("cross_reference") or None,
            revision_history=record.get("revision_history") or None,
            indication = record.get("indication") or None,
            diagnoses_support = record.get("diagnoses_support") or None ,
            coding_guidelines = record.get("coding_guidelines") or None,
            doc_reqs = record.get("doc_reqs") or None,
            summary_of_evidence = record.get("summary_of_evidence") or None,
            analysis_of_evidence = record.get("analysis_of_evidence") or None,
            associated_info = record.get("associated_info") or None,
            description = record.get("description") or None, 
            other_sections=other_sections,
        )



# from typing import Any, Literal

# from pydantic import BaseModel, ConfigDict

# class PolicyContent(BaseModel):
#     """
#     Detailed content extracted from a CMS policy document.
#     """

#     model_config = ConfigDict(extra="allow")

#     document_id: str
#     document_version: int
#     display_id: str
#     title: str

#     document_type: Literal["NCD", "LCD", "ARTICLE"]
#     jurisdiction: Literal["NATIONAL", "LOCAL"]
#     state_id: int | None = None
#     contractor: str | None = None
#     source_url: str | None = None

#     effective_date: str | None = None
#     effective_end_date: str | None = None

#     benefit_category: str | None = None
#     item_service_description: str | None = None
#     indications_limitations: str | None = None
#     reasons_for_denial: str | None = None
#     cross_reference: str | None = None
#     revision_history: str | None = None

#     other_sections: dict[str, Any] = {}

#     @classmethod
#     def from_cms_record(cls, record: dict[str, Any], document_type: Literal["NCD", "LCD", "ARTICLE"],
#         jurisdiction: Literal["NATIONAL", "LOCAL"],
#         state_id: int | None = None,
#         catalog_record: dict | None = None,):

#         catalog = catalog_record or {}

#         known_fields = {
#             "document_id",
#             "document_version",
#             "document_display_id",
#             "title",
#             "effective_date",
#             "effective_end_date",
#             "benefit_category",
#             "item_service_description",
#             "indications_limitations",
#             "reasons_for_denial",
#             "cross_reference",
#             "revision_history",
#         }

#         return cls(
#             document_id=str(record["document_id"]),
#             document_version=record["document_version"],
#             display_id=record["document_display_id"],
#             title=record["title"],
#             document_type=document_type,
#             jurisdiction=jurisdiction,
#             state_id=state_id,
#             contractor=catalog.get("contractor"),
#             source_url=catalog.get("url"),
#             effective_date=record.get("effective_date") or None,
#             effective_end_date=record.get("effective_end_date") or None,
#             benefit_category=record.get("benefit_category") or None,
#             item_service_description=record.get("item_service_description") or None,
#             indications_limitations=record.get("indications_limitations") or None,
#             reasons_for_denial=record.get("reasons_for_denial") or None,
#             cross_reference=record.get("cross_reference") or None,
#             revision_history=record.get("revision_history") or None,
#             other_sections={
#                 key: value
#                 for key, value in record.items()
#                 if key not in known_fields
#             },
#         )
