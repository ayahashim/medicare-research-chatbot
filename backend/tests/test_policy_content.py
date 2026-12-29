
from app.models.policy_content import PolicyContent


def test_ncd_content_normalization():

    details_record = {
        "document_id": "108",
        "document_version": 1,
        "document_display_id": "100.3",
        "title": "24-Hour Ambulatory Esophageal pH Monitoring",

        "effective_date": "06/11/1985",
        "effective_end_date": "N/A",
        "benefit_category": "Diagnostic Tests (other)",
        "item_service_description": "&lt;p&gt;Example description&lt;/p&gt;",
        "indications_limitations": "&lt;p&gt;Example limitations&lt;/p&gt;",
        "reasons_for_denial": "",
        "ama_statement": "Example additional information",
    }

    catalog_record = {
        "document_id": 108,
        "document_version": 1,
        "url": "https://www.cms.gov/medicare-coverage-database/view/ncd.aspx?ncdid=108",
    }

    policy = PolicyContent.from_cms_record(
        details_record,
        document_type="NCD",
        jurisdiction="NATIONAL",
        state_id=None,
        catalog_record=catalog_record,
    )

    assert policy.document_id == "108"
    assert policy.display_id == "100.3"
    assert policy.document_type == "NCD"
    assert policy.jurisdiction == "NATIONAL"
    assert policy.state_id is None
    assert policy.contractor is None
    assert policy.source_url == catalog_record["url"]

    assert policy.effective_date == "06/11/1985"
    assert policy.effective_end_date == "N/A"
    assert policy.benefit_category == "Diagnostic Tests (other)"
    assert policy.reasons_for_denial is None

    assert policy.other_sections["ama_statement"] == "Example additional information"
