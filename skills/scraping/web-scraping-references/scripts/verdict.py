"""Shared audit, monitor and in-crawl quality rules."""

DEFAULT_FILL = 0.95


def filled(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def minimums(required):
    rates = {k: DEFAULT_FILL if v is None else float(v) for k, v in required.items()}
    if any(not 0 <= v <= 1 for v in rates.values()):
        raise ValueError("Fill rates must be between zero and one")
    return rates


def verdict(stats, required):
    if not stats.get("item_scraped_count") or stats.get("finish_reason") != "finished":
        return "blocked"
    if stats.get("log_count/ERROR", 0) * 20 > stats.get("downloader/request_count", 0):
        return "suspicious"
    if any(k.startswith("blocked/") and value > 0 for k, value in stats.items()):
        return "suspicious"
    for field, minimum in minimums(required).items():
        if stats.get(f"quality/fill_rate/{field}", 0) < minimum:
            return "suspicious"
    return "trusted"
