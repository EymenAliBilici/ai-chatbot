import asyncio
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel

from src.core.agent.agent import Agent
from src.core.config.models import Models
from src.core.db.session_db import SessionDB


class CreateSessionRequest(BaseModel):
    user_id : str
    chat_title : str = "new chat"

class UpdateChatTitleRequest(BaseModel):
    session_id : str
    user_id : str
    new_chat_title : str

class DeleteChatRequest(BaseModel):
    session_id : str
    user_id : str

class ChatRequest(BaseModel):
    session_id : str
    context : str


@asynccontextmanager
async def lifespan(app : FastAPI):
    pool = AsyncConnectionPool(
        conninfo=Models.get_postgres_connection_url(),
        min_size=2,
        max_size=12,
        open=False,
        kwargs={"autocommit" : True , "row_factory" : dict_row},
    )
    await pool.open()

    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()

    session_db = SessionDB()
    await session_db._init_session_db()

    agent = Agent(checkpointer=checkpointer)
    summary = await agent.summaryclass.get_summary()
    agent.prompt = agent.prompt_template.format(context=summary)

    app.state.pool = pool
    app.state.checkpointer = checkpointer
    app.state.session_db = session_db
    app.state.agent = agent

    yield 

    await pool.close()


app = FastAPI(title="ChatBot API" , lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_headers=["*"],
    allow_methods=["*"],
    allow_credentials=True,
)

@app.post("/create/session")
async def create_session(request : CreateSessionRequest , req : Request):
    try:
        session_id = await req.app.state.session_db.create_session(
            user_id = request.user_id,
            chat_title = request.chat_title,
        )
        if session_id.startswith("PostgreSQL Database Error"):
            raise HTTPException(status_code=500, detail=session_id)
        return {"session_id" : session_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))


@app.get("/list/sessions")
async def list_sessions(user_id : str , req : Request):
    try:
        sessions =  await req.app.state.session_db.list_sessions(
            user_id = user_id
        )
        if sessions and "error" in sessions[0]:
            raise HTTPException(status_code=500, detail=sessions[0]["error"])
        return sessions
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))


@app.patch("/update/chat_title")
async def update_chat_title(request : UpdateChatTitleRequest , req : Request):
    try:
        message = await req.app.state.session_db.update_chat_title(
            session_id = request.session_id,
            user_id = request.user_id,
            new_chat_title = request.new_chat_title,
        )
        if message == "Invalid session ID":
            raise HTTPException(status_code=400, detail=message)
        if message == "Session couldn't be found":
            raise HTTPException(status_code=404, detail=message)
        return {"message" : message}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))


@app.delete("/delete/chat")
async def delete_chat(request : DeleteChatRequest , req : Request):
    try:
        message = await req.app.state.session_db.delete_chat(
            session_id = request.session_id,
            user_id = request.user_id,
            checkpointer = req.app.state.checkpointer,
        )
        if message == "Invalid session ID":
            raise HTTPException(status_code=400, detail=message)
        if message == "Session couldn't be found":
            raise HTTPException(status_code=404, detail=message)
        return {"message" : message}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))    


@app.get("/messages")
async def messages(session_id : str , req : Request):
    try:
        return await req.app.state.agent.get_session_history(
            session_id = session_id
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))     


@app.post("/chat")   
async def chat(request : ChatRequest , req : Request):
    try:
        response = req.app.state.agent.ainvoke_query(
            session_id = request.session_id,
            context = request.context,
        )
        return StreamingResponse(response , media_type="text/plain")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))     


if __name__ == "__main__":
    import uvicorn 
    config = uvicorn.Config("src.core.api.api:app" , host="127.0.0.1" , port=8000)
    server = uvicorn.Server(config)
    asyncio.run(server.serve() , loop_factory=asyncio.SelectorEventLoop)