# CC Newsletter Automation

Monthly script that updates Constant Contact newsletter drafts for Mathnasium Teaneck & Englewood.

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/mdmathnasiums/cc-newsletter-automation.git
cd cc-newsletter-automation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create your `.env` file

```bash
cp .env.example .env
```

Open `.env` and fill in your API Key and Client Secret from the [CC Developer Portal](https://app.constantcontact.com/pages/dma/portal/):

```
CC_API_KEY=your_client_id_here
CC_CLIENT_SECRET=your_client_secret_here
CC_REDIRECT_URI=http://localhost:8080/callback
```

### 3. First run — one-time browser authorization

```bash
python main.py
```

The script will:
1. Open your browser to the Constant Contact authorization page
2. Click **Allow**
3. Terminal confirms: `Tokens saved to ~/.cc_tokens.json`

Tokens are stored and auto-refreshed — you won't need to authorize again.

### 4. Every month

When the franchisor has placed the 3 newsletter drafts in your CC account:

```bash
source .venv/bin/activate
python main.py
```

Expected output:
```
Authenticating with Constant Contact...
Fetching draft campaigns...
Processing: 2026 May Newsletter Current
Processing: 2026 May Newsletter Leads
Processing: 2026 May Newsletter Inactives

✅ Updated 3 drafts for May 2026: ['2026 May Newsletter Current', '2026 May Newsletter Leads', '2026 May Newsletter Inactives']
```

Then review the drafts in Constant Contact and send manually.

## What the script does

For each of the 3 monthly newsletter drafts, it:
1. Replaces the contact info block with current Teaneck + Englewood phone/text/email
2. Replaces generic corporate social media buttons with Teaneck + Englewood Facebook/Instagram links
3. Replaces the franchisor's signature placeholder with the owner/director names

## Troubleshooting

**"Could not find all 3 drafts"** — The franchisor hasn't created the drafts yet, or the names don't match the expected pattern `YYYY Month Newsletter (Current|Leads|Inactives)`.

**"Token refresh failed: 401"** — Delete `~/.cc_tokens.json` and run `python main.py` again to re-authorize.

**"Warning: contact block not found"** — The newsletter HTML structure changed. Check the draft in Constant Contact and report to whoever maintains this script.
