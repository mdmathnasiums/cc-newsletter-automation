import os
from datetime import datetime

from dotenv import load_dotenv

from auth import get_access_token
from config import CC_TOKEN_FILE
from newsletter import (
    find_current_month_drafts,
    get_campaign_html,
    get_draft_campaigns,
    replace_contact_block,
    replace_signature,
    replace_social_buttons,
    update_campaign_html,
)


def main():
    load_dotenv()
    client_id = os.environ["CC_API_KEY"]
    client_secret = os.environ["CC_CLIENT_SECRET"]

    print("Authenticating with Constant Contact...")
    access_token = get_access_token(client_id, client_secret, CC_TOKEN_FILE)

    print("Fetching draft campaigns...")
    campaigns = get_draft_campaigns(access_token)
    drafts = find_current_month_drafts(campaigns)

    if not drafts:
        print("No matching drafts found. Exiting.")
        return

    month = datetime.now().strftime("%B")
    year = datetime.now().strftime("%Y")
    updated = []

    for draft in drafts:
        name = draft["name"]
        activity_id = draft["campaign_activities"][0]["campaign_activity_id"]
        print(f"Processing: {name}")

        html = get_campaign_html(activity_id, access_token)
        html = replace_contact_block(html)
        html = replace_social_buttons(html)
        html = replace_signature(html)
        update_campaign_html(activity_id, html, access_token)
        updated.append(name)

    print(f"\n✅ Updated {len(updated)} drafts for {month} {year}: {updated}")


if __name__ == "__main__":
    main()
