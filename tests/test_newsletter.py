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


from newsletter import replace_contact_block

SAMPLE_CONTACT_HTML = """
<html><body>
<table>
  <tr>
    <td bgcolor="#C0392B">
      <strong>Teaneck</strong><br>
      Call: 201-862-1600<br>
      Text: 999-000-0000<br>
      Email: old@mathnasium.com
    </td>
    <td bgcolor="#C0392B">
      <strong>Generic Location</strong><br>
      Call: 555-555-5555
    </td>
  </tr>
</table>
</body></html>
"""


def test_replace_contact_block_replaces_when_anchor_found():
    result = replace_contact_block(SAMPLE_CONTACT_HTML)
    assert "201-862-1600" in result
    assert "201-431-5510" in result
    assert "551-360-4340" in result
    assert "551-367-0045" in result
    assert "teaneck@mathnasium.com" in result
    assert "englewood@mathnasium.com" in result
    assert "mailto:teaneck@mathnasium.com" in result
    assert "mailto:englewood@mathnasium.com" in result
    assert "999-000-0000" not in result
    assert "Generic Location" not in result


def test_replace_contact_block_warns_when_anchor_not_found(capsys):
    html = "<html><body><p>No contact info here</p></body></html>"
    result = replace_contact_block(html)
    captured = capsys.readouterr()
    assert "contact block" in captured.out.lower()
    assert result == html


from newsletter import replace_social_buttons

SAMPLE_SOCIAL_HTML = """
<html><body>
<table>
  <tr>
    <td>
      <a href="https://www.facebook.com/mathnasium" target="_blank">
        <img src="https://mlsend.com/images/fb_icon.png" width="30" height="30" alt="Facebook">
      </a>
      <a href="https://www.instagram.com/mathnasium" target="_blank">
        <img src="https://mlsend.com/images/ig_icon.png" width="30" height="30" alt="Instagram">
      </a>
    </td>
  </tr>
</table>
</body></html>
"""


def test_replace_social_buttons_adds_teaneck_and_englewood():
    result = replace_social_buttons(SAMPLE_SOCIAL_HTML)
    assert "MathnasiumofTeaneck" in result
    assert "mathnasiumofteaneck" in result
    assert "mathnasiumofenglewood" in result
    assert "Teaneck" in result
    assert "Englewood" in result
    # Original icon src URLs preserved
    assert "mlsend.com/images/fb_icon.png" in result
    assert "mlsend.com/images/ig_icon.png" in result
    # Generic corporate links removed
    assert 'href="https://www.facebook.com/mathnasium"' not in result


def test_replace_social_buttons_warns_when_not_found(capsys):
    html = "<html><body><p>No social icons here</p></body></html>"
    result = replace_social_buttons(html)
    captured = capsys.readouterr()
    assert "social" in captured.out.lower()
    assert result == html


from newsletter import replace_signature

SAMPLE_SIGNATURE_HTML = """
<html><body>
<p style="font-family:Arial; text-align:center;">[Center Director Name]</p>
<p style="font-family:Arial; text-align:center;">Center Director</p>
</body></html>
"""

SAMPLE_SIGNATURE_HTML_2 = """
<html><body>
<p style="font-family:Arial; text-align:center;">Franchise Owner</p>
</body></html>
"""


def test_replace_signature_replaces_placeholder():
    result = replace_signature(SAMPLE_SIGNATURE_HTML)
    assert "Elizabeth Anacleto" in result
    assert "Samba Taha" in result
    assert "Matt Diamond" in result
    assert "[Center Director Name]" not in result


def test_replace_signature_replaces_franchise_owner_placeholder():
    result = replace_signature(SAMPLE_SIGNATURE_HTML_2)
    assert "Matt Diamond" in result
    assert "Elizabeth Anacleto" in result


def test_replace_signature_warns_when_not_found(capsys):
    html = "<html><body><p>No signature placeholder here</p></body></html>"
    result = replace_signature(html)
    captured = capsys.readouterr()
    assert "signature" in captured.out.lower()
    assert result == html
