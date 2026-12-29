import asyncio
import httpx


BASE_URL = "https://api.coverage.cms.gov/"

response = httpx.get(BASE_URL)

print(response.status_code)
# print(response.text)

client = httpx.AsyncClient(
    base_url=BASE_URL,
    timeout=30.0
)

async def get_local_coverage_articles(state_id: int |None=None, 
                                      status: str = "A"):

    params = {"status": status}
    
    if state_id is not None:
        params["state_id"] = state_id

    response = await client.get(
        "v1/reports/local-coverage-articles/"
    )

    print(response.json())

    return response.json()






asyncio.run(get_local_coverage_articles())