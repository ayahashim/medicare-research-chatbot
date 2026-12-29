
from app.models.policy_content import PolicyContent
from app.services.policy_section_builder import build_policy_sections


def make_policy(**overrides):
    data = {
        "document_id": "108",
        "document_version": 1,
        "display_id": "100.3",
        "title": "24-Hour Ambulatory Esophageal pH Monitoring",
        "document_type":"NCD",
        "jurisdiction":"NATIONAL",
        "state_id":None,
        "contractor":None,
        "source_url":"https://www.cms.gov/medicare-coverage-database/view/ncd.aspx?ncdid=108",

        "effective_date": "1985-06-11",
        "effective_end_date": None,
        "benefit_category": "Diagnostic Tests (other)",
        "item_service_description": (
            "&lt;p&gt;A diagnostic procedure.&lt;/p&gt;"
        ),
        "indications_limitations": (
            "&lt;p&gt;Covered for specified patients.&lt;/p&gt;"
        ),
        "reasons_for_denial": "",
        "cross_reference": "",
        "revision_history": "",
        "other_sections": {
            "publication_number": "100-3",
            "implementation_date": "1985-07-01",
        },
    }

    data.update(overrides)
    return PolicyContent(**data)


def test_builds_standard_sections():
    policy = make_policy()

    sections = build_policy_sections(policy)

    keys = [section.section_key for section in sections]

    assert "benefit_category" in keys
    assert "item_service_description" in keys
    assert "indications_limitations" in keys


def test_skips_empty_fields():
    policy = make_policy()

    sections = build_policy_sections(policy)

    keys = [section.section_key for section in sections]

    assert "reasons_for_denial" not in keys
    assert "cross_reference" not in keys


def test_cleans_html_content():
    policy = make_policy()

    sections = build_policy_sections(policy)

    description = next(
        section
        for section in sections
        if section.section_key == "item_service_description"
    )

    assert description.content == "A diagnostic procedure."


def test_preserves_additional_cms_fields():
    policy = make_policy()

    sections = build_policy_sections(policy)

    publication = next(
        section
        for section in sections
        if section.section_key == "publication_number"
    )

    assert publication.heading == "Publication Number"
    assert publication.content == "100-3"


def test_preserves_document_metadata():
    policy = make_policy()

    sections = build_policy_sections(policy)

    section = sections[0]

    assert section.document_id == "108"
    assert section.document_version == 1
    assert section.display_id == "100.3"
    assert section.effective_date == "1985-06-11"


def test_empty_policy_produces_no_sections():
    policy = make_policy(
        benefit_category=None,
        item_service_description=None,
        indications_limitations=None,
        other_sections={},
    )

    sections = build_policy_sections(policy)

    assert sections == []
