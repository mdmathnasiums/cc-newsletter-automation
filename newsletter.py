import re
import requests
from datetime import datetime
from bs4 import BeautifulSoup

from config import DRAFT_NAME_PATTERN, CC_API_BASE, CENTER_INFO, TEANECK_PHONE_ANCHOR


def get_draft_campaigns(access_token: str) -> list[dict]:
    url = f"{CC_API_BASE}/emails"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"status": "DRAFT", "limit": 50}
    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch campaigns: {response.status_code} {response.text}"
        )
    return response.json().get("campaigns", [])


def find_current_month_drafts(campaigns: list[dict]) -> list[dict]:
    year = datetime.now().strftime("%Y")
    month = datetime.now().strftime("%B")
    prefix = f"{year} {month} Newsletter"
    pattern = re.compile(DRAFT_NAME_PATTERN)
    matches = [
        c for c in campaigns
        if c["name"].startswith(prefix) and pattern.match(c["name"])
    ]
    if len(matches) < 3:
        found_names = [c["name"] for c in matches]
        print(
            f"Could not find all 3 drafts for {month} {year}. Found: {found_names}"
        )
    return matches


def get_campaign_html(campaign_activity_id: str, access_token: str) -> str:
    url = f"{CC_API_BASE}/emails/activities/{campaign_activity_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch activity {campaign_activity_id}: "
            f"{response.status_code} {response.text}"
        )
    return response.json().get("html_content", "")


def update_campaign_html(
    campaign_activity_id: str, html_content: str, access_token: str
) -> None:
    url = f"{CC_API_BASE}/emails/activities/{campaign_activity_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    payload = {"format_type": 5, "html_content": html_content}
    response = requests.put(url, headers=headers, json=payload)
    if response.status_code not in (200, 204):
        raise RuntimeError(
            f"Failed to update activity {campaign_activity_id}: "
            f"{response.status_code} {response.text}"
        )


_CONTACT_BLOCK_HTML = """<table width="100%" cellpadding="10" cellspacing="0" border="0">
  <tr>
    <td width="50%" bgcolor="#C0392B" align="center" style="color:white; font-family:Arial,sans-serif; font-weight:bold; padding:12px;">
      <strong>Teaneck</strong><br>
      Call: 201-862-1600<br>
      Text: 551-360-4340<br>
      Email: <a href="mailto:teaneck@mathnasium.com" style="color:white;">teaneck@mathnasium.com</a>
    </td>
    <td width="50%" bgcolor="#C0392B" align="center" style="color:white; font-family:Arial,sans-serif; font-weight:bold; padding:12px;">
      <strong>Englewood</strong><br>
      Call: 201-431-5510<br>
      Text: 551-367-0045<br>
      Email: <a href="mailto:englewood@mathnasium.com" style="color:white;">englewood@mathnasium.com</a>
    </td>
  </tr>
</table>"""


def replace_contact_block(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    anchor = soup.find(string=lambda text: text and TEANECK_PHONE_ANCHOR in text)
    if anchor is None:
        print(
            "Warning: contact block not found (anchor phone number missing). "
            "Skipping replacement."
        )
        return html

    # Walk up to find the enclosing table
    node = anchor
    for _ in range(8):
        if node.parent is None:
            break
        node = node.parent
        if node.name == "table":
            break

    new_block = BeautifulSoup(_CONTACT_BLOCK_HTML, "lxml").find("table")
    node.replace_with(new_block)
    return str(soup)
