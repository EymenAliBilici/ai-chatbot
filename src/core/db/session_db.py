import psycopg
from src.core.config.models import Models
from uuid import UUID


class SessionDB:

    def __init__(self) -> None:
        self.db = Models.connect_postgres



    @staticmethod
    def _is_valid_uuid(value: str) -> bool:
        try:
            UUID(str(value))
            return True
        except ValueError:
            return False



    async def _init_session_db(self) -> None:
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS chat_sessions(
                            session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                            user_id VARCHAR(255) NOT NULL,
                            chat_title VARCHAR(255) NOT NULL DEFAULT 'new chat',
                            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                        );
                        """
                    )
        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"


    async def create_session(self , user_id : str , chat_title : str = "new chat") -> str:
        query = """
            INSERT INTO chat_sessions (user_id, chat_title)
            VALUES (%s, %s)
            RETURNING session_id::text;
        """
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(query , (user_id , chat_title))
                    row = await cursor.fetchone()
                    return row["session_id"]
        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"


    async def list_sessions(self , user_id : str) -> list[dict]:
        query = """
            SELECT chat_title, session_id::text AS session_id
            FROM chat_sessions
            WHERE user_id = %s
            ORDER BY created_at DESC
        """
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(query , (user_id,))
                    return await cursor.fetchall()
        except psycopg.Error as e:
            return [{"error" : f"PostgreSQL Database Error --->> {e}"}]


    async def update_chat_title(self, session_id: str , user_id: str , new_chat_title: str) -> str:
        if not self._is_valid_uuid(session_id):
            return "Invalid session ID"

        query = """
            UPDATE chat_sessions
            SET chat_title = %s
            WHERE session_id = %s AND user_id = %s;
        """
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(query, (new_chat_title, session_id, user_id))
                    if cursor.rowcount == 0:
                        return "Session couldn't be found"
                    return "Title updated successfully"
        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"



    async def delete_chat(self , session_id : str , user_id : str , checkpointer = None) -> str:
        if not self._is_valid_uuid(session_id):
            return "Invalid session ID"
        query = """       
            DELETE FROM chat_sessions
            WHERE session_id = %s AND user_id = %s;
        """
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(query , (session_id , user_id))
                    if cursor.rowcount == 0:
                        return "Session couldn't be found"

            if checkpointer is not None and hasattr(checkpointer, "adelete_thread"):
                await checkpointer.adelete_thread(session_id)
            
            return "Chat deleted successfully"
        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"