import requests
from datetime import datetime
from dateutil.relativedelta import relativedelta
from bs4 import BeautifulSoup

from config import CC_API_BASE, CENTER_INFO, TEANECK_PHONE_ANCHOR, GENERIC_FB_DOMAIN, SIGNATURE_PLACEHOLDERS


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
    next_month = datetime.now() + relativedelta(months=1)
    year = next_month.strftime("%Y")
    month = next_month.strftime("%B")
    prefix = f"{year} {month} Newsletter"
    matches = [c for c in campaigns if c["name"].startswith(prefix)]
    if len(matches) < 3:
        found_names = [c["name"] for c in matches]
        print(
            f"Could not find all 3 drafts for {month} {year}. Found: {found_names}"
        )
    return matches


def get_campaign_activity_id(campaign_id: str, access_token: str) -> str:
    url = f"{CC_API_BASE}/emails/{campaign_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch campaign {campaign_id}: {response.status_code} {response.text}"
        )
    activities = response.json().get("campaign_activities", [])
    if not activities:
        raise RuntimeError(f"No campaign activities found for campaign {campaign_id}")
    return activities[0]["campaign_activity_id"]


def get_campaign_activity(campaign_activity_id: str, access_token: str) -> dict:
    url = f"{CC_API_BASE}/emails/activities/{campaign_activity_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(url, headers=headers, params={"include": "html_content"})
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch activity {campaign_activity_id}: "
            f"{response.status_code} {response.text}"
        )
    return response.json()


def get_campaign_html(campaign_activity_id: str, access_token: str) -> str:
    return get_campaign_activity(campaign_activity_id, access_token).get("html_content", "")


def create_custom_html_campaign(
    name: str, html_content: str, activity_data: dict, access_token: str
) -> tuple[str, str]:
    """Create a new format_type 5 (custom HTML) campaign.
    Returns (campaign_id, final_name). Falls back to '<name> (Updated)' on name conflict."""
    url = f"{CC_API_BASE}/emails"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    activity = {
        "format_type": 5,
        "from_name": activity_data.get("from_name", ""),
        "from_email": activity_data.get("from_email", ""),
        "reply_to_email": activity_data.get("reply_to_email", ""),
        "subject": activity_data.get("subject", ""),
        "preheader": activity_data.get("preheader", ""),
        "html_content": html_content,
    }
    for candidate in [name, f"{name} (Updated)"]:
        payload = {"name": candidate, "email_campaign_activities": [activity]}
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code in (200, 201):
            return response.json()["campaign_id"], candidate
        if response.status_code != 409:
            raise RuntimeError(
                f"Failed to create campaign '{candidate}': "
                f"{response.status_code} {response.text}"
            )
    raise RuntimeError(f"Could not create campaign — both '{name}' and '{name} (Updated)' are taken.")


def delete_campaign(campaign_id: str, access_token: str) -> None:
    url = f"{CC_API_BASE}/emails/{campaign_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.delete(url, headers=headers)
    if response.status_code not in (200, 204):
        raise RuntimeError(
            f"Failed to delete campaign {campaign_id}: "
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

    # Anchor: the "Contact Us" button linking to mathnasium.com
    anchor = soup.find("a", string=lambda t: t and "Contact Us" in t)
    if anchor is None:
        # Fallback: legacy templates with phone number
        anchor = soup.find(string=lambda text: text and TEANECK_PHONE_ANCHOR in text)

    if anchor is None:
        print(
            "Warning: contact block not found (no 'Contact Us' button or phone number). "
            "Skipping replacement."
        )
        return html

    # Walk up to find the enclosing table (the button's outer table)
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


def _build_social_block(fb_src: str, ig_src: str) -> str:
    t = CENTER_INFO["teaneck"]
    e = CENTER_INFO["englewood"]
    return (
        f'<table width="100%" cellpadding="10" cellspacing="0" border="0">'
        f"<tr>"
        f'<td width="50%" align="center" style="font-family:Arial,sans-serif;">'
        f"<strong>Teaneck</strong><br><br>"
        f'<a href="{t["facebook"]}" target="_blank">'
        f'<img src="{fb_src}" width="30" height="30" alt="Facebook" style="margin-right:8px;">'
        f"</a>"
        f'<a href="{t["instagram"]}" target="_blank">'
        f'<img src="{ig_src}" width="30" height="30" alt="Instagram">'
        f"</a>"
        f"</td>"
        f'<td width="50%" align="center" style="font-family:Arial,sans-serif;">'
        f"<strong>Englewood</strong><br><br>"
        f'<a href="{e["facebook"]}" target="_blank">'
        f'<img src="{fb_src}" width="30" height="30" alt="Facebook" style="margin-right:8px;">'
        f"</a>"
        f'<a href="{e["instagram"]}" target="_blank">'
        f'<img src="{ig_src}" width="30" height="30" alt="Instagram">'
        f"</a>"
        f"</td>"
        f"</tr></table>"
    )


def replace_social_buttons(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    anchor = soup.find("a", href=lambda h: h and GENERIC_FB_DOMAIN in h)
    if anchor is None:
        print(
            "Warning: social media buttons not found (generic FB link missing). "
            "Skipping replacement."
        )
        return html

    # Collect fb and ig icon srcs from sibling <a> tags in the same parent
    fb_src = ""
    ig_src = ""
    parent = anchor.parent
    for a_tag in parent.find_all("a", href=True):
        img = a_tag.find("img")
        if img and img.get("src"):
            alt = img.get("alt", "").lower()
            href = a_tag["href"].lower()
            if "facebook" in href or "facebook" in alt or "fb" in alt:
                fb_src = img["src"]
            elif "instagram" in href or "instagram" in alt or "ig" in alt:
                ig_src = img["src"]

    # Walk up to the enclosing table
    target = anchor
    for _ in range(6):
        if target.parent is None:
            break
        if target.name == "table":
            break
        target = target.parent

    new_block = BeautifulSoup(_build_social_block(fb_src, ig_src), "lxml").find("table")
    target.replace_with(new_block)
    return str(soup)


_SIGNATURE_HTML = (
    '<p style="font-family:Arial,sans-serif; font-size:14px; '
    'text-align:center; line-height:1.6;">'
    "Elizabeth Anacleto, Center Director Teaneck<br>"
    "Samba Taha, Center Director Englewood<br>"
    "Matt Diamond, Franchise Owner"
    "</p>"
)


def replace_signature(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    target = None
    for placeholder in SIGNATURE_PLACEHOLDERS:
        node = soup.find(string=lambda text, p=placeholder: text and p in text)
        if node is not None:
            target = node.parent
            break

    if target is None:
        print("Warning: signature placeholder not found. Skipping replacement.")
        return html

    # Remove any sibling <p> tags in the same parent that contain leftover
    # placeholder lines (e.g. "Center Director" after "[Center Director Name]")
    parent_td = target.parent
    new_sig = BeautifulSoup(_SIGNATURE_HTML, "lxml").find("p")
    target.replace_with(new_sig)

    if parent_td:
        for sibling_p in parent_td.find_all("p"):
            text = sibling_p.get_text(strip=True)
            if text in ("Center Director", "Franchise Owner", "Mathnasium Instructor"):
                sibling_p.decompose()

    return str(soup)
