
import pytest
import httpx

from app.integrations.cms_client import CMSClient, CMSAPIError

# Successful response: the client extracts the CMS data correctly.
@pytest.mark.asyncio
async def test_get_states_success():

    def mock_handler(request):
        return httpx.Response(
            200,
            json={
                "data": [
                    {"state_id": 39, "state_name": "Ohio"}
                ]
            }
        )

    cms = CMSClient()
    await cms.client.aclose()

    cms.client = httpx.AsyncClient(
        base_url=cms.BASE_URL,
        transport=httpx.MockTransport(mock_handler)
    )

    try:
        result = await cms.get_states()

        assert len(result) == 1
        assert result[0]["state_name"] == "Ohio"

    finally:
        await cms.close()

# HTTP error: it handles a server error without crashing unexpectedly.
@pytest.mark.asyncio
async def test_get_states_http_error():

    def mock_handler(request):
        return httpx.Response(500)

    cms = CMSClient()
    await cms.client.aclose()

    cms.client = httpx.AsyncClient(
        base_url=cms.BASE_URL,
        transport=httpx.MockTransport(mock_handler)
    )

    try:
        with pytest.raises(CMSAPIError):
            await cms.get_states()

    finally:
        await cms.close()

# Invalid response: it detects a response that doesn't match the expected structure.
@pytest.mark.asyncio
async def test_get_states_invalid_response():

    def mock_handler(request):
        return httpx.Response(
            200,
            json={"unexpected": "format"}
        )

    cms = CMSClient()
    await cms.client.aclose()

    cms.client = httpx.AsyncClient(
        base_url=cms.BASE_URL,
        transport=httpx.MockTransport(mock_handler)
    )

    try:
        with pytest.raises(CMSAPIError):
            await cms.get_states()

    finally:
        await cms.close()


@pytest.mark.asyncio
async def test_get_ncd_details_success():
    def mock_handler(request):
        assert request.url.path == "/v1/data/ncd/"
        assert request.url.params["ncdid"] == "108"
        assert request.url.params["ncdver"] == "1"

        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "document_id": 108,
                        "document_version": 1,
                        "title": "Example NCD",
                    }
                ]
            },
        )

    cms = CMSClient()

    await cms.client.aclose()

    cms.client = httpx.AsyncClient(
        base_url=cms.BASE_URL,
        transport=httpx.MockTransport(mock_handler),
    )

    try:
        result = await cms.get_ncd_details(108, 1)

        assert len(result) == 1
        assert result[0]["document_id"] == 108
        assert result[0]["title"] == "Example NCD"

    finally:
        await cms.close()

