import os
import time
from datetime import datetime
from dateutil.relativedelta import relativedelta

from dotenv import load_dotenv

from auth import get_access_token
from config import CC_TOKEN_FILE
from newsletter import (
    create_custom_html_campaign,
    delete_campaign,
    find_current_month_drafts,
    get_campaign_activity,
    get_campaign_activity_id,
    get_draft_campaigns,
    replace_contact_block,
    replace_signature,
    replace_social_buttons,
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

    next_month = datetime.now() + relativedelta(months=1)
    month = next_month.strftime("%B")
    year = next_month.strftime("%Y")
    updated = []

    for draft in drafts:
        name = draft["name"]
        activity_id = get_campaign_activity_id(draft["campaign_id"], access_token)
        print(f"Processing: {name}")

        activity_data = get_campaign_activity(activity_id, access_token)
        html = activity_data.get("html_content", "")
        html = replace_contact_block(html)
        html = replace_social_buttons(html)
        html = replace_signature(html)
        old_campaign_id = draft["campaign_id"]
        _, final_name = create_custom_html_campaign(name, html, activity_data, access_token)
        delete_campaign(old_campaign_id, access_token)
        if final_name != name:
            print(f"  ⚠️  Name taken — created as '{final_name}'")
        updated.append(name)

    print(f"\n✅ Updated {len(updated)} drafts for {month} {year}: {updated}")


if __name__ == "__main__":
    main()
