import asyncio
from src.core.db.session_db import SessionDB


class TestSessionDB:

    def __init__(self) -> None:
        self.db = SessionDB() 


    async def main(self):
        await self.db._init_session_db()

        user_id = "Anthony"
        session_id = await self.db.create_session(user_id=user_id , chat_title="Chat 1")
        print("Created Session ID :" , session_id)
        print("User Sessions      :" , await self.db.list_sessions(user_id=user_id))
        print("Rename Result      :" , await self.db.update_chat_title(session_id=session_id , user_id=user_id , new_chat_title="Chat 2"))
        print("Delete Result      :" , await self.db.delete_chat(session_id=session_id, user_id=user_id))
        

if __name__ == "__main__":
    test = TestSessionDB()
    asyncio.run(test.main() , loop_factory=asyncio.SelectorEventLoop)