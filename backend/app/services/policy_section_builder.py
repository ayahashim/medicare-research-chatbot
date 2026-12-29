
import json

from app.models.policy_content import PolicyContent
from app.models.policy_section import PolicySection
from app.services.text_cleaner import clean_policy_text


SECTION_HEADINGS = {
    # NCD sections
    "benefit_category": "Benefit Category",
    "item_service_description": "Item or Service Description",
    "indications_limitations": "Indications and Limitations",
    "reasons_for_denial": "Reasons for Denial",
    "cross_reference": "Cross References",
    "revision_history": "Revision History",

    # LCD sections
    "indication": "Indications",
    "diagnoses_support": "Diagnoses That Support Medical Necessity",
    "coding_guidelines": "Coding Guidelines",
    "doc_reqs": "Documentation Requirements",
    "summary_of_evidence": "Summary of Evidence",
    "analysis_of_evidence": "Analysis of Evidence",
    "associated_info": "Associated Information",

    # Article main content
    "description": "Description",
}


# Only these additional Article fields become searchable.
# Add more fields after inspecting their actual CMS content.
SEARCHABLE_ARTICLE_FIELDS = {
    "cms_cov_policy": "CMS Coverage Policy",
}


# Values that should not become standalone searchable sections.
EMPTY_VALUES = {
    "",
    "n/a",
    "na",
    "none",
    "null",
    "not available",
    "not applicable",
}


def _to_clean_text(value) -> str:
    """
    Convert a CMS field into clean, readable text.
    """

    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, indent=2)
    else:
        value = str(value)

    content = clean_policy_text(value)

    # Skip empty or placeholder-only values.
    if content.strip().lower() in EMPTY_VALUES:
        return ""

    return content


def build_policy_sections(
    policy: PolicyContent,
) -> list[PolicySection]:
    """
    Convert a normalized CMS policy into searchable sections.

    NCD and LCD fields are selected through SECTION_HEADINGS.
    Article fields are selected through SEARCHABLE_ARTICLE_FIELDS.
    """

    sections = []

    def add_section(section_key: str, heading: str, value):
        content = _to_clean_text(value)

        if not content:
            return

        sections.append(
            PolicySection(
                document_id=policy.document_id,
                document_version=policy.document_version,
                display_id=policy.display_id,
                document_title=policy.title,

                document_type=policy.document_type,
                jurisdiction=policy.jurisdiction,
                state_id=policy.state_id,
                contractor=policy.contractor,
                source_url=policy.source_url,

                section_key=section_key,
                heading=heading,
                content=content,

                effective_date=policy.effective_date,
                effective_end_date=policy.effective_end_date,
            )
        )

    # Add the explicitly defined NCD, LCD, and main Article fields.
    for field_name, heading in SECTION_HEADINGS.items():

        value = getattr(policy, field_name, None)

        # Avoid adding fields that do not belong to this document type.
        if policy.document_type == "NCD":
            if field_name not in {
                "benefit_category",
                "item_service_description",
                "indications_limitations",
                "reasons_for_denial",
                "cross_reference",
                "revision_history",
            }:
                continue

        elif policy.document_type == "LCD":
            if field_name not in {
                "indication",
                "diagnoses_support",
                "coding_guidelines",
                "doc_reqs",
                "summary_of_evidence",
                "analysis_of_evidence",
                "associated_info",
            }:
                continue

        elif policy.document_type == "ARTICLE":
            if field_name != "description":
                continue

        add_section(
            section_key=field_name,
            heading=heading,
            value=value,
        )

    # Add only approved additional Article fields.
    if policy.document_type == "ARTICLE":

        for field_name, heading in SEARCHABLE_ARTICLE_FIELDS.items():

            value = policy.other_sections.get(field_name)

            add_section(
                section_key=field_name,
                heading=heading,
                value=value,
            )

    return sections
