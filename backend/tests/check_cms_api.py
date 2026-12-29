
import asyncio
from app.integrations.cms_client import CMSClient, CMSAPIError
from app.services.text_cleaner import clean_policy_text

async def main():
    cms = CMSClient()

    try:
        print("\nConnecting to CMS...\n")

        states = await cms.get_states()
        print(f"States retrieved: {len(states)}")

        ncds = await cms.get_ncd_catalog()
        print(f"NCD documents retrieved: {len(ncds)}")

        lcds = await cms.get_lcd_catalog()
        print(f"LCD documents retrieved: {len(lcds)}")

        articles = await cms.get_article_catalog()
        print(f"Article documents retrieved: {len(articles)}")

        print("\nCMS connection successful!")

        if states:
            print("\nSample state record:")
            print(states[0])

        if ncds:
            print("\nSample NCD record:")
            print(ncds[0])
        if lcds:
            print("\nSample LCD record:")
            print(lcds[0])

        if articles:
            print("\nSample Article record:")
            print(articles[0])

        ohio = [
            state for state in states
            if state.get("description", "").lower() == "ohio"
        ]

        print("\nOhio state record:")
        print(ohio)

        ohio_state_id = ohio[0]["state_id"]
    
        ohio_lcds = await cms.get_lcd_catalog(
            state_id=ohio_state_id
        )

        ohio_articles = await cms.get_article_catalog(
            state_id=ohio_state_id
        )

        print("\n--- Ohio Policy Results ---")
        print(f"Ohio LCD records: {len(ohio_lcds)}")
        print(f"Ohio Article records: {len(ohio_articles)}")

        if ohio_lcds:
            print("\nSample Ohio LCD:")
            print(ohio_lcds[0])

        if ohio_articles:
            print("\nSample Ohio Article:")
            print(ohio_articles[0])


        print("\nRetrieving full NCD details...")

        ncd_details = await cms.get_ncd_details(
            document_id=108,
            document_version=1,
        )

        print(f"Detailed NCD records: {len(ncd_details)}")

        if ncd_details:
            print("\nFull NCD details:")
            print(ncd_details[0])
            ncd = ncd_details[0]
            print("\n--- Cleaned NCD Content ---")

            for field in [
                "item_service_description",
                "indications_limitations",
                "reasons_for_denial",
            ]:
                print(f"\n{field}:")

                cleaned = clean_policy_text(ncd.get(field))
                print(cleaned or "[No content provided by CMS]")

    except CMSAPIError as error:
        print(f"\nCMS API error: {error}")

    finally:
        await cms.close()




if __name__ == "__main__":
    asyncio.run(main())
            
      
