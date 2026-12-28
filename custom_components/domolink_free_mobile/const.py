"""Constants for the DomoLink Free Mobile integration."""

from datetime import timedelta

DOMAIN = "domolink_free_mobile"
MANUFACTURER = "Free Mobile"
SERVICE_GET_PUK = "get_puk"


def format_line_device_name(msisdn: str | None, login: str) -> str:
    """Format a privacy-safe device name using only the last 2 digits of the phone number."""
    digits = "".join(ch for ch in str(msisdn or "") if ch.isdigit())
    if len(digits) >= 2:
        return f"Free Mobile ••{digits[-2:]}"
    fallback = str(login or "")[-2:]
    return f"Free Mobile {fallback}".strip()

BASE_URL = "https://mobile.free.fr/"
DEFAULT_SCAN_INTERVAL = timedelta(minutes=15)

CONF_ACCESS_TOKEN = "access_token"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_TRUST_UUID = "trust_uuid"
CONF_OTP_CODE = "otp_code"
CONF_SWITCH_EMAIL_OTP = "switch_email_otp"

HEADER_PLATFORM = "x-platform"
HEADER_PLATFORM_VALUE = "android"
HEADER_FREE_VERSION = "X-Free-Version"
HEADER_FREE_VERSION_VALUE = "2"
HEADER_FREE_APP_PLATFORM = "X-Free-AppPlatform"
HEADER_FREE_APP_PLATFORM_VALUE = "Android 24+"

CONTROLLABLE_OPTION_IDS: tuple[str, ...] = (
    "_5g",
    "_5gsa",
    "international",
    "voyage",
    "blockPaidNumber",
    "data",
    "forfaitBlocked",
    "smsNotifications",
    "nvpn",
)

OPTION_LABELS: dict[str, str] = {
    "_5g": "Option 5G",
    "_5gsa": "Option 5G SA",
    "international": "Appels / Data International",
    "voyage": "Option Voyage",
    "blockPaidNumber": "Blocage numéros surtaxés",
    "data": "Données mobiles (Data)",
    "forfaitBlocked": "Forfait bloqué",
    "smsNotifications": "Notifications SMS",
    "nvpn": "mVPN",
}
