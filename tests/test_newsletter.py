import pytest
from unittest.mock import patch, MagicMock

from newsletter import find_current_month_drafts


def make_mock_campaign(name, activity_id="act_001"):
    return {
        "name": name,
        "campaign_activities": [{"campaign_activity_id": activity_id}],
    }


def test_find_current_month_drafts_returns_matching_campaigns():
    campaigns = [
        make_mock_campaign("2026 May Newsletter Current", "act_001"),
        make_mock_campaign("2026 May Newsletter Leads", "act_002"),
        make_mock_campaign("2026 May Newsletter Inactives", "act_003"),
        make_mock_campaign("2026 April Newsletter Current", "act_004"),
        make_mock_campaign("Some Other Campaign", "act_005"),
    ]
    with patch("newsletter.datetime") as mock_dt:
        mock_dt.now.return_value.strftime.side_effect = lambda fmt: {
            "%Y": "2026",
            "%B": "May",
        }[fmt]
        result = find_current_month_drafts(campaigns)

    assert len(result) == 3
    names = [c["name"] for c in result]
    assert "2026 May Newsletter Current" in names
    assert "2026 May Newsletter Leads" in names
    assert "2026 May Newsletter Inactives" in names


def test_find_current_month_drafts_warns_when_fewer_than_3(capsys):
    campaigns = [make_mock_campaign("2026 May Newsletter Current", "act_001")]
    with patch("newsletter.datetime") as mock_dt:
        mock_dt.now.return_value.strftime.side_effect = lambda fmt: {
            "%Y": "2026",
            "%B": "May",
        }[fmt]
        result = find_current_month_drafts(campaigns)

    captured = capsys.readouterr()
    assert "Could not find all 3 drafts" in captured.out
    assert len(result) == 1


def test_find_current_month_drafts_returns_empty_when_no_match(capsys):
    campaigns = [make_mock_campaign("Some Other Campaign")]
    with patch("newsletter.datetime") as mock_dt:
        mock_dt.now.return_value.strftime.side_effect = lambda fmt: {
            "%Y": "2026",
            "%B": "May",
        }[fmt]
        result = find_current_month_drafts(campaigns)

    assert result == []
