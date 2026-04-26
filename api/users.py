from typing import Any

from api.client import request_json

async def create_user(discord_user_id: str) -> dict[str, Any] | None:
    payload = {"discord_user_id": discord_user_id}
    return await request_json("POST", "/api/user/register", json=payload)
