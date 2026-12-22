import json
import subprocess
import sys
from pathlib import Path

import pytest

from base.verdict import verdict


def audit(tmp_path, stats, records, required):
    records_path = tmp_path / "records.json"
    records_path.write_text(json.dumps(records))
    stats_path = tmp_path / "stats.json"
    stats_path.write_text(json.dumps(stats))
    script = Path("../skills/scraping/web-scraping-ops/scripts/run_metrics.py")
    output = subprocess.check_output(
        [sys.executable, script, records_path, "--stats", stats_path, "--required", json.dumps(required)]
    )
    return json.loads(output)


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        ({}, "trusted"),
        ({"finish_reason": "cancelled"}, "blocked"),
        ({"log_count/ERROR": 2}, "suspicious"),
        ({"blocked/unknown": 1}, "suspicious"),
    ],
)
def test_monitor_matches_audit(tmp_path, extra, expected):
    required = {"price": None}
    stats = {
        "item_scraped_count": 20,
        "finish_reason": "finished",
        "downloader/request_count": 20,
        "log_count/ERROR": 1,
        "quality/fill_rate/price": 0.95,
        **extra,
    }
    assert verdict(stats, required) == expected
    assert audit(tmp_path, stats, [{"price": 0}] * 19 + [{}], required)["verdict"] == expected


@pytest.mark.parametrize("scraped", [0, 2, None])
def test_audit_withholds_verdict_when_counts_differ(tmp_path, scraped):
    stats = {"finish_reason": "finished"}
    if scraped is not None:
        stats["item_scraped_count"] = scraped
    result = audit(tmp_path, stats, [{"price": 0}], {"price": None})
    assert result["verdict"] is None
    assert result["count_mismatch"] == {"stats": scraped or 0, "records": 1}


def test_audit_blocks_an_empty_run(tmp_path):
    result = audit(tmp_path, {"finish_reason": "finished"}, [], {"price": None})
    assert result["verdict"] == "blocked"


def test_empty_and_low_fill():
    stats = {"item_scraped_count": 0, "finish_reason": "finished"}
    assert verdict(stats, {}) == "blocked"
    stats["item_scraped_count"] = 1
    assert verdict(stats, {"price": None}) == "suspicious"
