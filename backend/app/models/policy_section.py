
from typing import Literal

from pydantic import BaseModel, ConfigDict


class PolicySection(BaseModel):
    """
    A clean, searchable section extracted from a CMS policy document.
    """

    model_config = ConfigDict(extra="forbid")

    document_id: str
    document_version: int
    display_id: str | None = None
    document_title: str | None = None

    document_type: Literal["NCD", "LCD", "ARTICLE"]
    jurisdiction: Literal["NATIONAL", "LOCAL"]
    state_id: int | None = None
    contractor: str | None = None
    source_url: str | None = None

    section_key: str
    heading: str
    content: str

    effective_date: str | None = None
    effective_end_date: str | None = None
