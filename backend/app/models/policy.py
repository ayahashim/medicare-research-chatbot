
from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, field_validator


PolicyType = Literal["NCD", "LCD", "ARTICLE"]


class PolicyDocument(BaseModel):
    """
    Normalized metadata for a CMS Medicare policy document.
    """
    #forbid any unexpected data
    model_config = ConfigDict(extra="forbid")

    document_id: int
    document_version: int
    display_id: str
    document_type: PolicyType
    title: str

    updated_date: date | None = None
    effective_date: date | None = None
    retirement_date: date | None = None

    contractor: str | None = None
    chapter: str | None = None
    is_lab: bool | None = None

    source_url: str
    cms_metadata: dict[str, Any]

    jurisdiction: Literal["NATIONAL", "LOCAL"] = "NATIONAL"
    state_id: int | None = None

    # The validator converts incoming date values into that format.

    @field_validator(
        "updated_date",
        "effective_date",
        "retirement_date",
        mode="before",
    )
    @classmethod
    def parse_cms_date(cls, value):
        if value is None:
            return None

        if isinstance(value, date):
            return value

        value = str(value).strip()

        if value.upper() in ("", "N/A", "NA", "NONE"):
            return None

        try:
            return datetime.strptime(value, "%m/%d/%Y").date()
        except ValueError:
            try:
                return date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError(
                    f"Unsupported CMS date format: {value}"
                ) from exc

    @classmethod
    def from_cms_record(
        cls,
        record: dict[str, Any],
        document_type: PolicyType,
        jurisdiction="NATIONAL",
        state_id=None,
    )-> "PolicyDocument":
        return cls(
            document_id=record["document_id"],
            document_version=record["document_version"],
            display_id=record["document_display_id"],
            document_type=document_type,
            title=record["title"],
            updated_date=record.get("updated_on") or record.get("last_updated"),
            effective_date=record.get("effective_date"),
            retirement_date=record.get("retirement_date"),
            contractor=record.get("contractor_name_type"),
            chapter=record.get("chapter"),
            is_lab=record.get("is_lab"),
            source_url=record["url"],
            cms_metadata=record,
            jurisdiction=jurisdiction,
            state_id=state_id,
        )