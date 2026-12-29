
from app.integrations.cms_client import CMSClient
from app.models.policy import PolicyDocument


class PolicyCatalogService:
    """
    Retrieves CMS policy catalogs and normalizes their records.
    """

    def __init__(self, cms_client: CMSClient):
        self.cms_client = cms_client

    async def get_policy_catalog(
        self,
        state_id: int | None = None,
    ) -> list[PolicyDocument]:
        """
        Retrieve national policies and, optionally,
        local policies for a specific state.
        """

        policies = []

        # National Coverage Determinations
        ncd_records = await self.cms_client.get_ncd_catalog()

        policies.extend(
            PolicyDocument.from_cms_record(record, "NCD",  jurisdiction="NATIONAL")
            for record in ncd_records
        )

        # Local policies require a state identifier
        if state_id is not None:

            lcd_records = await self.cms_client.get_lcd_catalog(
                state_id=state_id
            )

            policies.extend(
                PolicyDocument.from_cms_record(record, "LCD", jurisdiction="LOCAL",
                state_id=state_id)
                for record in lcd_records
            )

            article_records = await self.cms_client.get_article_catalog(
                state_id=state_id
            )

            policies.extend(
                PolicyDocument.from_cms_record(record, "ARTICLE", jurisdiction="LOCAL",
                state_id=state_id)
                for record in article_records
            )

        return policies
