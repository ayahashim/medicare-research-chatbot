import asyncio
from app.integrations.cms_client import CMSClient


async def main():
    cms = CMSClient()

    try:
        ncds = await cms.get_ncd_catalog()
        ohio_lcds = await cms.get_lcd_catalog(state_id=42)
        ohio_articles = await cms.get_article_catalog(state_id=42)

        print(f"National NCDs: {len(ncds)}")
        print(f"Ohio LCDs: {len(ohio_lcds)}")
        print(f"Ohio Articles: {len(ohio_articles)}")

        for name, records in [
            ("NCD", ncds),
            ("Ohio LCD", ohio_lcds),
            ("Ohio Article", ohio_articles),
        ]:
            print(f"\n{'=' * 60}")
            print(f"{name} SAMPLE")
            print("=" * 60)

            for record in records[:3]:
                print(record)

    finally:
        await cms.close()


if __name__ == "__main__":
    asyncio.run(main())