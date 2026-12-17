import os

from spidermon import Monitor, MonitorSuite
from base.verdict import verdict


class CrawlHealthMonitor(Monitor):
    def test_run_quality(self):
        crawler = self.data.crawler
        result = verdict(
            crawler.stats.get_stats(),
            crawler.settings.getdict("QUALITY_REQUIRED_FIELDS"),
        )
        crawler.stats.set_value("quality/verdict", result)
        self.assertEqual(result, "trusted", result)


actions = []
if os.getenv("SPIDERMON_TELEGRAM_SENDER_TOKEN") and os.getenv(
    "SPIDERMON_TELEGRAM_RECIPIENTS"
):
    from spidermon.contrib.actions.telegram.notifiers import (
        SendTelegramMessageSpiderFinished,
    )

    actions.append(SendTelegramMessageSpiderFinished)


class SpiderCloseMonitorSuite(MonitorSuite):
    monitors = [CrawlHealthMonitor]
    monitors_failed_actions = actions
    monitors_passed_actions = actions
