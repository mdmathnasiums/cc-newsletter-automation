DRAFT_NAME_PATTERN = r"^\d{4} \w+ Newsletter (Current|Leads|Inactives)$"

DRAFT_TYPES = ["Current", "Leads", "Inactives"]

CENTER_INFO = {
    "teaneck": {
        "name": "Teaneck",
        "call": "201-862-1600",
        "text": "551-360-4340",
        "email": "teaneck@mathnasium.com",
        "facebook": "https://www.facebook.com/MathnasiumofTeaneck/",
        "instagram": "https://www.instagram.com/mathnasiumofteaneck/",
    },
    "englewood": {
        "name": "Englewood",
        "call": "201-431-5510",
        "text": "551-367-0045",
        "email": "englewood@mathnasium.com",
        "facebook": "https://www.facebook.com/mathnasiumofenglewood/",
        "instagram": "https://www.instagram.com/mathnasiumofenglewood/",
    },
}

SIGNATURE_BLOCK = (
    "Elizabeth Anacleto, Center Director Teaneck\n"
    "Samba Taha, Center Director Englewood\n"
    "Matt Diamond, Franchise Owner"
)

TEANECK_PHONE_ANCHOR = "201-862-1600"
GENERIC_FB_DOMAIN = "facebook.com/mathnasium"
SIGNATURE_PLACEHOLDERS = ["Center Director Name", "Center Director", "Franchise Owner"]

CC_API_BASE = "https://api.cc.email/v3"
CC_TOKEN_URL = "https://authz.constantcontact.com/oauth2/default/v1/token"
CC_AUTH_URL = "https://authz.constantcontact.com/oauth2/default/v1/authorize"
CC_REDIRECT_URI = "http://localhost:8080/callback"
CC_TOKEN_FILE = "~/.cc_tokens.json"
