import asyncio
import httpx
from src.core.api.api_client import APIClient


class Main:
    def __init__(self) -> None:
        self.api = APIClient()

    async def create_session(self, client: httpx.AsyncClient) -> str:
        try:
            user_id = input("Please Enter The User name : ")
            chat_title = input("Please Enter The Chat title : ")
            return await self.api.create_session(
                client=client, user_id=user_id, chat_title=chat_title
            )
        except Exception as e:
            return f"An Error Occurred  --->>  {e}"

    async def list_sessions(self, client: httpx.AsyncClient) -> list:
        try:
            user_id = input("Please Enter The User name : ")
            return await self.api.list_sessions(client=client, user_id=user_id)
        except Exception as e:
            return [f"An Error Occurred  --->>  {e}"]

    async def update_chat_title(self, client: httpx.AsyncClient) -> str:
        try:
            session_id = input("Please Enter The session_id : ")
            user_id = input("Please Enter The User name : ")
            new_chat_title = input("Please Enter The new chat title : ")
            return await self.api.update_chat_title(
                client=client,
                session_id=session_id,
                user_id=user_id,
                new_chat_title=new_chat_title,
            )
        except Exception as e:
            return f"An Error Occurred  --->>  {e}"

    async def delete_chat(self, client: httpx.AsyncClient) -> str:
        try:
            session_id = input("Please Enter The session_id : ")
            user_id = input("Please Enter The User name : ")
            return await self.api.delete_chat(
                client=client, session_id=session_id, user_id=user_id
            )
        except Exception as e:
            return f"An Error Occurred  --->>  {e}"

    async def get_messages(self, client: httpx.AsyncClient) -> list:
        try:
            session_id = input("Please Enter The session_id : ")
            return await self.api.get_messages(client=client, session_id=session_id)
        except Exception as e:
            return [f"An Error Occurred  --->>  {e}"]

    async def chat(self , client: httpx.AsyncClient) -> None:
        try:
            session_id = input("Please Enter The session_id : ")
            context = input("Please Enter The Message  : ")

            async for chunk in self.api.chat(
                client=client, session_id=session_id, context=context
            ):
                print(chunk, end="", flush=True)

            print("\n")
        except Exception as e:
            print(f"\nAn Error Occurred  --->>  {e}")

    async def main(self) -> None:
        async with httpx.AsyncClient(timeout=None) as client:
            while True:
                print("=" * 25)
                print("        AI CHATBOT")
                print("=" * 25)
                print("1 - Create new chat")
                print("2 - list chats")
                print("3 - update chat title")
                print("4 - delete chat")
                print("5 - get chat messages")
                print("6 - chat with AI")
                print("7 - Exit")

                choice = input("Please Enter a transaction (1-7) : ").strip()

                if choice == "1":
                    print(await self.create_session(client))

                elif choice == "2":
                    print(await self.list_sessions(client))

                elif choice == "3":
                    print(await self.update_chat_title(client))

                elif choice == "4":
                    print(await self.delete_chat(client))

                elif choice == "5":
                    print(await self.get_messages(client))

                elif choice == "6":
                    await self.chat(client)

                elif choice == "7":
                    print("The program is closing; please wait a wee bit.")
                    await asyncio.sleep(2)
                    break

                else:
                    print("Invalid choice ! please enter a number between 1-7")


if __name__ == "__main__":
    app = Main()
    asyncio.run(app.main())