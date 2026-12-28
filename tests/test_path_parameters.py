import asyncio

import httpx
import pytest

from swipeflow import SwipeFlowClient
from swipeflow.api.items import delete_item


def make_client(handler):
    return SwipeFlowClient(api_key="secret", httpx_args={"transport": httpx.MockTransport(handler)})


@pytest.mark.parametrize("item_id", [".", ".."])
def test_dot_segments_are_refused_as_ids(item_id):
    sent = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(204)

    with make_client(handler) as client:
        with pytest.raises(ValueError, match="Invalid path parameter"):
            delete_item.sync_detailed("p1", item_id, client=client)

    async def call():
        async with make_client(handler) as client:
            await delete_item.asyncio_detailed("p1", item_id, client=client)

    with pytest.raises(ValueError, match="Invalid path parameter"):
        asyncio.run(call())
    assert sent == []


def test_slashes_in_an_id_stay_in_its_segment():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["path"] = request.url.raw_path
        return httpx.Response(204)

    with make_client(handler) as client:
        delete_item.sync_detailed("p1", "../i1", client=client)
    assert seen["path"] == b"/v1/projects/p1/items/..%2Fi1"
