
from datetime import date

from app.models.policy import PolicyDocument


def test_ncd_record_normalization():
    record = {
        "document_id": 108,
        "document_version": 1,
        "document_display_id": "100.3",
        "document_type": "NCD",
        "title": "24-Hour Ambulatory Esophageal pH Monitoring",
        "last_updated": "08/12/2026",
        "chapter": "100",
        "is_lab": 0,
        "url": "/data/ncd?ncdid=108&ncdver=1",
    }

    policy = PolicyDocument.from_cms_record(record, "NCD")

    assert policy.document_type == "NCD"
    assert policy.display_id == "100.3"
    assert policy.updated_date == date(2026, 8, 12)
    assert policy.effective_date is None
    assert policy.cms_metadata == record


def test_lcd_record_normalization():
    record = {
        "document_id": 34045,
        "document_version": 39,
        "document_display_id": "L34045",
        "document_type": "LCD",
        "title": "Non-Invasive Vascular Studies",
        "updated_on": "10/30/2026",
        "effective_date": "11/05/2026",
        "retirement_date": "N/A",
        "contractor_name_type": "CGS Administrators, LLC",
        "url": "https://www.cms.gov/example",
    }

    policy = PolicyDocument.from_cms_record(record, "LCD")

    assert policy.document_type == "LCD"
    assert policy.effective_date == date(2026, 11, 5)
    assert policy.retirement_date is None
    assert policy.contractor == "CGS Administrators, LLC"


def test_article_record_normalization():
    record = {
        "document_id": 56697,
        "document_version": 45,
        "document_display_id": "A56697",
        "document_type": "Article",
        "title": "Billing and Coding: Non-Invasive Vascular Studies",
        "updated_on": "10/30/2026",
        "effective_date": "11/05/2026",
        "retirement_date": "N/A",
        "contractor_name_type": "CGS Administrators, LLC",
        "url": "https://www.cms.gov/example",
    }

    policy = PolicyDocument.from_cms_record(record, "ARTICLE")

    assert policy.document_type == "ARTICLE"
    assert policy.display_id == "A56697"
    assert policy.effective_date == date(2026, 11, 5)
