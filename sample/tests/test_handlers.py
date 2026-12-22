import asyncio
from types import SimpleNamespace

import pytest
from scrapy.settings import Settings

from base import handlers


def test_close_reaches_every_client_and_reports_failures(monkeypatch):
    closed = []

    async def close(client):
        closed.append(client)
        if client.startswith("bad"):
            raise OSError(client)

    monkeypatch.setitem(handlers.CLIENTS, "fake", (None, None, close))
    handler = handlers.ClientDownloadHandler(SimpleNamespace(stats=None, settings=Settings()))
    names = ["bad-1", "good", "bad-2"]
    handler.clients = {("fake", name, None): name for name in names}

    with pytest.raises(ExceptionGroup) as failure:
        asyncio.run(handler.close())

    assert closed == names
    assert [str(error) for error in failure.value.exceptions] == ["bad-1", "bad-2"]
    assert handler.clients == {}
