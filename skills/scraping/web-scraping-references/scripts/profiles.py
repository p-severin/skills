"""Resolve installed desktop profiles. Keep explicit client names intact."""

from typing import get_args


def profile_for(client: str, profile: str = "chrome") -> str:
    family = profile.lower()
    if client == "wreq" and family in {"chrome", "firefox", "edge", "safari"}:
        import wreq

        family = family.capitalize()
        names = dir(wreq.Profile)
    elif family not in {"chrome", "firefox"}:
        return profile
    elif client == "curl_cffi":
        from curl_cffi.requests.impersonate import BrowserType

        names = [entry.value for entry in BrowserType]
    elif client == "impit":
        import impit

        names = list(get_args(impit.Browser))
    elif client == "primp":
        # primp 2.0.2 exposes no profile enumeration.
        return {"chrome": "chrome_158", "firefox": "firefox_153"}[family]
    else:
        raise ValueError(f"Unknown client {client}")
    versions = [n for n in names if n.startswith(family) and n[len(family):].isdigit()]
    return max(versions, key=lambda n: int(n[len(family):]))
