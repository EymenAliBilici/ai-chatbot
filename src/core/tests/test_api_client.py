import asyncio
import httpx
from src.core.api.api_client import APIClient


async def main() -> None:
    api = APIClient()
    user_id = "Anthony"

    async with httpx.AsyncClient(timeout=None) as client:
        s1, s2, s3 = await asyncio.gather(
            api.create_session(client, user_id, "Sweden AB Capital"),
            api.create_session(client, user_id, "General Geography"),
            api.create_session(client, user_id, "Sweden Board Rules"),
        )
        print(f"Created 3 sessions: {s1}, {s2}, {s3}\n")
        r1, r2, r3 = await asyncio.gather(
            api.chat(client, s1, "What is the minimum share capital for a private AB in Sweden?"),
            api.chat(client, s2, "G'day mate"),
            api.chat(client, s3, "What are the EEA residency rules for a Swedish AB board?"),
        )
        print(f"[Chat 1]: {r1}...\n")
        print(f"[Chat 2]: {r2}...\n")
        print(f"[Chat 3]: {r3}...\n")

        print("Rename S1 :", await api.update_chat_title(client, s1, user_id, "Renamed Sweden Chat"))
        print("History S2:", await api.get_messages(client, s2))

        await asyncio.gather(
            api.delete_chat(client, s1, user_id),
            api.delete_chat(client, s2, user_id),
            api.delete_chat(client, s3, user_id),
        )
        print("\nCleaned up all 3 test sessions!")


if __name__ == "__main__":
    asyncio.run(main())