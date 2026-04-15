import re
from config import DRAFT_NAME_PATTERN, DRAFT_TYPES, CENTER_INFO, SIGNATURE_BLOCK


def test_draft_pattern_matches_expected_names():
    pattern = re.compile(DRAFT_NAME_PATTERN)
    assert pattern.match("2026 May Newsletter Current")
    assert pattern.match("2026 May Newsletter Leads")
    assert pattern.match("2026 May Newsletter Inactives")
    assert pattern.match("2025 January Newsletter Current")


def test_draft_pattern_rejects_non_matches():
    pattern = re.compile(DRAFT_NAME_PATTERN)
    assert not pattern.match("May 2026 Newsletter Current")
    assert not pattern.match("2026 May Newsletter")
    assert not pattern.match("2026 May Email Current")


def test_draft_types_has_three_entries():
    assert set(DRAFT_TYPES) == {"Current", "Leads", "Inactives"}


def test_center_info_has_teaneck_and_englewood():
    assert "teaneck" in CENTER_INFO
    assert "englewood" in CENTER_INFO
    assert CENTER_INFO["teaneck"]["call"] == "201-862-1600"
    assert CENTER_INFO["teaneck"]["text"] == "551-360-4340"
    assert CENTER_INFO["teaneck"]["email"] == "teaneck@mathnasium.com"
    assert CENTER_INFO["englewood"]["call"] == "201-431-5510"
    assert CENTER_INFO["englewood"]["text"] == "551-367-0045"
    assert CENTER_INFO["englewood"]["email"] == "englewood@mathnasium.com"


def test_center_info_has_social_urls():
    assert CENTER_INFO["teaneck"]["facebook"] == "https://www.facebook.com/MathnasiumofTeaneck/"
    assert CENTER_INFO["teaneck"]["instagram"] == "https://www.instagram.com/mathnasiumofteaneck/"
    assert CENTER_INFO["englewood"]["facebook"] == "https://www.facebook.com/mathnasiumofenglewood/"
    assert CENTER_INFO["englewood"]["instagram"] == "https://www.instagram.com/mathnasiumofenglewood/"


def test_signature_block_contains_names():
    assert "Elizabeth Anacleto" in SIGNATURE_BLOCK
    assert "Samba Taha" in SIGNATURE_BLOCK
    assert "Matt Diamond" in SIGNATURE_BLOCK
