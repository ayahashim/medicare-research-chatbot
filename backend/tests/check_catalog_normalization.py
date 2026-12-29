import asyncio
from collections import Counter

from app.integrations.cms_client import CMSClient
from app.services.policy_catalog import PolicyCatalogService


async def main():
    cms = CMSClient()

    try:
        catalog_service = PolicyCatalogService(cms)

        policies = await catalog_service.get_policy_catalog(
            state_id=42
        )

        counts = Counter(
            policy.document_type for policy in policies
        )

        print(f"Total normalized policies: {len(policies)}")
        print(f"Policy counts: {dict(counts)}")

        print("\nSample normalized policies:")

        for policy in policies[:3]:
            print("\n", policy.model_dump())

        print("\nSample Ohio LCD:")

        lcd = next(
            policy for policy in policies
            if policy.document_type == "LCD"
        )
        print(lcd.model_dump())

        print("\nSample Ohio Article:")

        article = next(
            policy for policy in policies
            if policy.document_type == "ARTICLE"
        )
        print(article.model_dump())

    finally:
        await cms.close()


if __name__ == "__main__":
    asyncio.run(main())