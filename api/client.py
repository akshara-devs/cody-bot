import os
from typing import Any

import aiohttp
from dotenv import load_dotenv

load_dotenv()

_session: aiohttp.ClientSession | None = None


async def create_api_session() -> aiohttp.ClientSession:
    # This function opens the session to the API
    global _session
    if _session is None or _session.closed:
        timeout = aiohttp.ClientTimeout(total=30)
        _session = aiohttp.ClientSession(
            base_url=os.getenv("API_BASE_URL", "").rstrip("/"),
            timeout=timeout,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-INTERNAL-API-KEY": os.getenv("INTERNAL_API_KEY"),
            }
        )
    return _session


async def close_api_session() -> None:
    # When bot is shutting down, this function close the opened session
    global _session
    if _session and not _session.closed:
        await _session.close()
    _session = None


def get_api_session() -> aiohttp.ClientSession:
    # This is a helper function to get the opened session, and validate if the session is opened
    if _session is None or _session.closed:
        raise RuntimeError("API session not initialized. Call create_api_session() first.")
    return _session

# This is helper function to send http request to the API
async def request_json(method: str, path: str, **kwargs: Any) -> Any:
    session = get_api_session()
    async with session.request(method, path, **kwargs) as response:
        if response.status == 404:
            print(f"[API] {method} {path} -> 404 Not Found")
            return None

        if response.status >= 400:
            body = await response.text()
            print(f"[API] {method} {path} -> {response.status} | {body}")

        response.raise_for_status()

        if response.content_type == "application/json":
            return await response.json()

        text = await response.text()
        return text or None
