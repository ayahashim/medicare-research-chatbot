
import httpx
from typing import Any
import time

class CMSAPIError(Exception):
    """Raised when the CMS API request fails."""


class CMSClient:
    """
    Asynchronous client for the CMS Medicare Coverage API.
    """

    BASE_URL = "https://api.coverage.cms.gov"

    def __init__(self, timeout: float = 30.0):
        self._license_token: str | None = None
        self._license_token_expires_at: float = 0
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=timeout,
            headers={
                "Accept": "application/json"
            }
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        await self.client.aclose()

    async def _get_data(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Send a GET request and extract the CMS data array.
        """

        try:
            response = await self.client.get(
                endpoint,
                params=params,
                headers = headers
            )
        

            response.raise_for_status()

            payload = response.json()

        except httpx.HTTPStatusError as exc:
            raise CMSAPIError(
                f"CMS returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise CMSAPIError(
                f"Could not connect to CMS: {exc}"
            ) from exc

        except ValueError as exc:
            raise CMSAPIError(
                "CMS returned an invalid JSON response."
            ) from exc

        if not isinstance(payload, dict):
            raise CMSAPIError(
                "Unexpected CMS response format."
            )

        data = payload.get("data")

        if not isinstance(data, list):
            raise CMSAPIError(
                "CMS response does not contain a valid data list."
            )

        return data

    async def get_states(self) -> list[dict[str, Any]]:
        """Retrieve official state identifiers."""

        return await self._get_data(
            "/v1/metadata/states/"
        )

    async def get_ncd_catalog(self) -> list[dict[str, Any]]:
        """Retrieve the national NCD document catalog."""

        return await self._get_data(
            "/v1/reports/national-coverage-ncd/"
        )

    async def get_lcd_catalog(
        self,
        state_id: int | None = None,
        status: str = "A"
    ) -> list[dict[str, Any]]:
        """
        Retrieve final LCD listings.

        A = Active
        R = Retired
        F = Future Effective
        """

        params = {"status": status}

        if state_id is not None:
            params["state_id"] = state_id

        return await self._get_data(
            "/v1/reports/local-coverage-final-lcds/",
            params=params
        )

    async def get_article_catalog(
        self,
        state_id: int | None = None,
        status: str = "A"
    ) -> list[dict[str, Any]]:
        """Retrieve local Billing and Coding Article listings."""

        params = {"status": status}

        if state_id is not None:
            params["state_id"] = state_id

        return await self._get_data(
            "/v1/reports/local-coverage-articles/",
            params=params
        )

    
    async def get_ncd_details(
        self,
        document_id: int,
        document_version: int | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve the detailed information for an NCD.
        """

        params = {"ncdid": document_id}

        if document_version is not None:
            params["ncdver"] = document_version

        return await self._get_data(
            "/v1/data/ncd/",
            params=params,
        )


    async def get_license_agreement(self) -> str:
        """
        Retrieve and cache the CMS license-agreement token.

        The CMS token expires after one hour.
        We refresh it after 55 minutes.
        """

        if (
            self._license_token is not None
            and time.monotonic() < self._license_token_expires_at
        ):
            return self._license_token

        data = await self._get_data(
            "/v1/metadata/license-agreement/"
        )

        if not data or not data[0].get("Token"):
            raise CMSAPIError(
                "CMS did not return a valid license-agreement token."
            )

        self._license_token = data[0]["Token"]
        self._license_token_expires_at = time.monotonic() + (55 * 60)

        return self._license_token

    async def get_lcd_details(
        self,
        document_id: int,
        document_version: int | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve detailed information for an LCD.
        """

        token = await self.get_license_agreement()

        params = {"lcdid": document_id}

        if document_version is not None:
            params["lcdver"] = document_version

        headers = {
            "Authorization": f"Bearer {token}"
        }

        return await self._get_data(
            "/v1/data/lcd/",
            params=params,
            headers=headers,
        )  

    async def get_article_details(
        self,
        document_id: int,
        document_version: int | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve detailed information for a Billing and Coding Article.
        """

        token = await self.get_license_agreement()

        params = {"articleid": document_id}

        if document_version is not None:
            params["articlever"] = document_version

        headers = {
            "Authorization": f"Bearer {token}"
        }

        return await self._get_data(
            "/v1/data/article/",
            params=params,
            headers=headers,
        )