import json
import subprocess
import sys
from pathlib import Path

import pytest

from base.verdict import verdict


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
    records = tmp_path / "records.json"
    records.write_text(json.dumps([{"price": 0}] * 19 + [{}]))
    path = tmp_path / "stats.json"
    path.write_text(json.dumps(stats))
    script = Path("../skills/scraping/web-scraping-ops/scripts/run_metrics.py")
    output = subprocess.check_output(
        [
            sys.executable,
            script,
            records,
            "--stats",
            path,
            "--required",
            json.dumps(required),
        ]
    )
    assert json.loads(output)["verdict"] == expected


def test_empty_and_low_fill():
    stats = {"item_scraped_count": 0, "finish_reason": "finished"}
    assert verdict(stats, {}) == "blocked"
    stats["item_scraped_count"] = 1
    assert verdict(stats, {"price": None}) == "suspicious"
