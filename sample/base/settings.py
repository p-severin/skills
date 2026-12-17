SPIDER_MODULES = ["base.spiders"]
ADDONS = {"scrapy_poet.Addon": 300}
SCRAPY_POET_DISCOVER = ["base.pages"]
SCRAPY_POET_TESTS_DIR = "tests/fixtures"
ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS = 2
DOWNLOAD_DELAY = 0.5
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
HTTP_CLIENT_DEFAULT = "curl_cffi"
HTTP_CLIENT_DOMAINS = {}
USER_AGENT = None
ROBOTSTXT_USER_AGENT = "Scrapy"  # robots policy matching needs a non-null agent
DEFAULT_REQUEST_HEADERS = {}
DOWNLOAD_HANDLERS = dict.fromkeys(("http", "https"), "base.handlers.ClientDownloadHandler")
DOWNLOADER_MIDDLEWARES = {
    "base.pages.algolia.DemoQuery": 80,
    "base.blocks.BlockMiddleware": 560,
}
ITEM_PIPELINES = {"base.quality.QualityPipeline": 900}
