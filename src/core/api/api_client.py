import asyncio
import httpx
from typing import AsyncGenerator

class APIClient:

    def __init__(self, base_url: str = "http://127.0.0.1:8000") -> None:
        self.base_url = base_url.rstrip("/")

    async def create_session(self, client: httpx.AsyncClient, user_id: str, chat_title: str = "new chat") -> str:
        res = await client.post(
            f"{self.base_url}/create/session",
            json={"user_id": user_id, "chat_title": chat_title},
        )
        res.raise_for_status()
        return res.json()["session_id"]

    async def list_sessions(self, client: httpx.AsyncClient, user_id: str) -> list[dict]:
        res = await client.get(
            f"{self.base_url}/list/sessions",
            params={"user_id": user_id},
        )
        res.raise_for_status()
        return res.json()

    async def update_chat_title(self, client: httpx.AsyncClient, session_id: str, user_id: str, new_chat_title: str) -> str:
        res = await client.patch(
            f"{self.base_url}/update/chat_title",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "new_chat_title": new_chat_title,
            },
        )
        res.raise_for_status()
        return res.json()["message"]

    async def delete_chat(self, client: httpx.AsyncClient, session_id: str, user_id: str) -> str:
        res = await client.request(
            "DELETE",
            f"{self.base_url}/delete/chat",
            json={"session_id": session_id, "user_id": user_id},
        )
        res.raise_for_status()
        return res.json()["message"]

    async def get_messages(self, client: httpx.AsyncClient, session_id: str) -> list[dict]:
        res = await client.get(
            f"{self.base_url}/messages",
            params={"session_id": session_id},
        )
        res.raise_for_status()
        return res.json()

    async def chat(self , client: httpx.AsyncClient , session_id: str , context: str) -> AsyncGenerator[str , None]:
        async with client.stream(
            "POST",
            f"{self.base_url}/chat",
            json={"session_id" : session_id , "context" : context},
            timeout=None,
        ) as response:
            response.raise_for_status()
            async for chunk in response.aiter_text():
                if chunk:
                    yield chunk

