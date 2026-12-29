
import pytest

from app.models.policy import PolicyDocument
from app.services.policy_catalog import PolicyCatalogService


class FakeCMSClient:

    async def get_ncd_catalog(self):
        return [
            {
                "document_id": 108,
                "document_version": 1,
                "document_display_id": "100.3",
                "title": "Example National Policy",
                "last_updated": "08/12/2026",
                "url": "/data/ncd?ncdid=108&ncdver=1",
            }
        ]

    async def get_lcd_catalog(self, state_id=None):
        assert state_id == 42

        return [
            {
                "document_id": 34045,
                "document_version": 39,
                "document_display_id": "L34045",
                "title": "Example Local Policy",
                "updated_on": "10/30/2026",
                "effective_date": "11/05/2026",
                "retirement_date": "N/A",
                "contractor_name_type": "CGS Administrators, LLC",
                "url": "https://www.cms.gov/example-lcd",
            }
        ]

    async def get_article_catalog(self, state_id=None):
        assert state_id == 42

        return [
            {
                "document_id": 56697,
                "document_version": 45,
                "document_display_id": "A56697",
                "title": "Example Billing Article",
                "updated_on": "10/30/2026",
                "effective_date": "11/05/2026",
                "retirement_date": "N/A",
                "contractor_name_type": "CGS Administrators, LLC",
                "url": "https://www.cms.gov/example-article",
            }
        ]


@pytest.mark.asyncio
async def test_get_ohio_policy_catalog():

    service = PolicyCatalogService(FakeCMSClient())

    policies = await service.get_policy_catalog(state_id=42)

    assert len(policies) == 3

    assert all(
        isinstance(policy, PolicyDocument)
        for policy in policies
    )

    document_types = {
        policy.document_type for policy in policies
    }

    assert document_types == {"NCD", "LCD", "ARTICLE"}


@pytest.mark.asyncio
async def test_get_national_catalog_only():

    service = PolicyCatalogService(FakeCMSClient())

    policies = await service.get_policy_catalog()

    assert len(policies) == 1
    assert policies[0].document_type == "NCD"
