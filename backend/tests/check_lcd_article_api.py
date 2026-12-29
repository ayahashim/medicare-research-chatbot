import asyncio

from app.integrations.cms_client import CMSClient


async def main():
    cms = CMSClient()

    try:
        print("1. Testing license agreement...")

        token = await cms.get_license_agreement()

        print("License token retrieved successfully.")
        print(f"Token length: {len(token)}")

        print("\n2. Retrieving LCD catalog...")

        lcd_catalog = await cms.get_lcd_catalog(state_id=32)

        print(f"LCD catalog contains {len(lcd_catalog)} documents.")

        if lcd_catalog:
            lcd = lcd_catalog[0]

            print("\nTesting LCD:")
            print("ID:", lcd)

            
            # inspecting the catalog record.
            lcd_details = await cms.get_lcd_details(document_id =34425 , document_version= 46)

            print("\n LCD Details \n ", lcd_details)


        print("\n3. Retrieving Article catalog...")

        article_catalog = await cms.get_article_catalog()

        print(
            f"Article catalog contains {len(article_catalog)} documents."
        )

        if article_catalog:
            print("\nFirst Article:")
            print(article_catalog[0])

            article_details = await cms.get_article_details(document_id = 52451,document_version= 95  )

            print("\n Article Details: \n ", article_details)



    finally:
        await cms.close()


if __name__ == "__main__":
    asyncio.run(main())