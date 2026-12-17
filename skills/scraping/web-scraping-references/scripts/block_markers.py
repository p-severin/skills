"""Identify vendor hints separately from challenge evidence."""

COOKIE_VENDORS = {
    "__cf_bm": "cloudflare",
    "cf_clearance": "cloudflare",
    "datadome": "datadome",
    "_abck": "akamai",
    "bm_sz": "akamai",
    "reese84": "imperva",
    "_px3": "human",
    "_pxhd": "human",
    "aws-waf-token": "aws",
}
BLOCK_MARKERS = {
    "cf-chl-": "cloudflare",
    "/cdn-cgi/challenge-platform/": "cloudflare",
    "captcha-delivery.com/captcha/": "datadome",
    "px-captcha": "human",
    "_incapsula_resource": "imperva",
    "<title>access denied": "unknown",
    "<title>captcha": "unknown",
    "<title>are you a robot": "unknown",
}


def classify(status: int, headers, body: bytes) -> tuple[str | None, bool]:
    """Accept decoded header pairs, preserving repeated Set-Cookie fields."""
    vendor = None
    for name, value in headers:
        key = name.lower()
        if key == "cf-mitigated" and value.lower() == "challenge":
            return "cloudflare", True
        if key == "x-amzn-waf-action" and value.lower() in ("challenge", "captcha"):
            return "aws", status in (202, 405)
        if key.startswith("x-kpsdk-"):
            vendor = "kasada"
        if key == "set-cookie":
            cookie = value.partition("=")[0].strip().lower()
            vendor = (
                "imperva"
                if cookie.startswith("incap_ses_")
                else COOKIE_VENDORS.get(cookie, vendor)
            )
    text = body[:131072].lower()
    for marker, provider in BLOCK_MARKERS.items():
        if marker.encode() in text:
            return (vendor or provider) if provider == "unknown" else provider, True
    return vendor, False
