
from typing import Literal

from pydantic import BaseModel, ConfigDict


class PolicyChunk(BaseModel):
    """
    A searchable text chunk with its original CMS source metadata.
    """

    model_config = ConfigDict(extra="forbid")

    chunk_id: str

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
    section_heading: str

    chunk_index: int
    content: str

    effective_date: str | None = None
    effective_end_date: str | None = None
