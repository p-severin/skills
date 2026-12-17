from contextlib import AsyncExitStack
from importlib import import_module

from scrapy_playwright.handler import PERSISTENT_CONTEXT_PATH_KEY, Config


class PatchrightBrowserProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.stack = AsyncExitStack()

    async def start(self) -> None:
        from patchright.async_api import async_playwright

        pw = await self.stack.enter_async_context(async_playwright())
        self.browser_type = pw.chromium

    async def launch_browser(self):
        return await self.browser_type.launch(**self.config.launch_options)

    async def launch_persistent_context(self, context_kwargs: dict):
        return await self.browser_type.launch_persistent_context(**context_kwargs)

    async def close(self) -> None:
        await self.stack.aclose()


class CamoufoxBrowserProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.stack = AsyncExitStack()

    async def start(self) -> None:
        # Camoufox 0.5.11 exposes its API through a runtime alias.
        self.launch = import_module("camoufox.async_api").AsyncCamoufox

    async def launch_browser(self):
        return await self.stack.enter_async_context(
            self.launch(**self.config.launch_options)
        )

    async def launch_persistent_context(self, context_kwargs: dict):
        return await self.stack.enter_async_context(
            self.launch(
                persistent_context=True,
                user_data_dir=context_kwargs[PERSISTENT_CONTEXT_PATH_KEY],
                **self.config.launch_options,
            )
        )

    async def close(self) -> None:
        await self.stack.aclose()
