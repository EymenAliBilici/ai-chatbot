# FastAPI Service Documentation

The API layer (`src/core/api/api.py`) exposes a fully asynchronous REST service built with **FastAPI**, **Uvicorn**, **HTTPX**, and **PostgreSQL (`psycopg_pool`)**. It handles multiple concurrent chat sessions simultaneously without blocking the event loop.

---

## 🏗️ Concurrency & Lifespan Architecture

At server startup, FastAPI's `@asynccontextmanager` **`lifespan`** initializes shared resources once and stores them on `app.state`:

1. **`AsyncConnectionPool`:** Opens a pool of 2–12 warm PostgreSQL connections (`autocommit=True`, `row_factory=dict_row`) so concurrent requests never wait on TCP handshakes or collide on single connections.
2. **`AsyncPostgresSaver`:** Connects LangGraph's checkpointer to the shared pool and runs `await checkpointer.setup()` once at boot.
3. **`SessionDB`:** Initializes the `chat_sessions` table once at startup.
4. **`Agent` Pre-Warming:** Fetches the document routing summary from PostgreSQL during startup and formats `SYSTEM_PROMPT`, ensuring the very first `/chat` request runs at full speed.

When the server shuts down, `lifespan` gracefully closes the connection pool (`await pool.close()`).

---

## 🚀 Running the Server

```bash
python -m src.core.api.api
```

- **Base URL:** `http://127.0.0.1:8000`
- **Interactive Swagger Docs:** `http://127.0.0`
- **ReDoc:** `http://127.0.0`

---

## 🔌 API Endpoints

### 1. Create a New Session
- **Endpoint:** `POST /create/session`
- **Request Body:**
  ```json
  {
    "user_id": "Anthony",
    "chat_title": "Sweden AB Setup"
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "session_id": "27adcb96-0c3c-481c-879a-f59b4201cbe8"
  }
  ```

---

### 2. List User Sessions
- **Endpoint:** `GET /list/sessions?user_id=Anthony`
- **Query Parameters:** `user_id` (`string`, required)
- **Response (`200 OK`):**
  ```json
  [
    {
      "chat_title": "Sweden AB Setup",
      "session_id": "27adcb96-0c3c-481c-879a-f59b4201cbe8"
    }
  ]
  ```

---

### 3. Update Chat Title
- **Endpoint:** `PATCH /update/chat_title`
- **Request Body:**
  ```json
  {
    "session_id": "27adcb96-0c3c-481c-879a-f59b4201cbe8",
    "user_id": "Anthony",
    "new_chat_title": "Updated Title"
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "message": "Title updated successfully"
  }
  ```
- **Error Responses:** `400 Bad Request` (Invalid UUID) | `404 Not Found` (Session not found or unauthorized user)

---

### 4. Delete Chat Session & Checkpoints
Deletes both the session metadata row in `chat_sessions` and LangGraph's saved checkpoint history for that `session_id`.
- **Endpoint:** `DELETE /delete/chat`
- **Request Body:**
  ```json
  {
    "session_id": "27adcb96-0c3c-481c-879a-f59b4201cbe8",
    "user_id": "Anthony"
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "message": "Chat deleted successfully"
  }
  ```
- **Error Responses:** `400 Bad Request` (Invalid UUID) | `404 Not Found` (Session not found or unauthorized user)

---

### 5. Get Chat Message History
Fetches clean `user` and `assistant` messages from LangGraph's checkpoint state (filtering out internal tool calls).
- **Endpoint:** `GET /messages?session_id=27adcb96-0c3c-481c-879a-f59b4201cbe8`
- **Query Parameters:** `session_id` (`string`, required)
- **Response (`200 OK`):**
  ```json
  [
    { "role": "user", "content": "What is the minimum share capital for a private AB?" },
    { "role": "assistant", "content": "The minimum share capital is SEK 25,000." }
  ]
  ```

---

### 6. Chat with AI Agent
Routes the user query through the async LangGraph `Agent` (using ChromaDB RAG, Tavily Web Search, or direct LLM reasoning) and saves the turn to PostgreSQL.
- **Endpoint:** `POST /chat`
- **Request Body:**
  ```json
  {
    "session_id": "27adcb96-0c3c-481c-879a-f59b4201cbe8",
    "context": "What is the minimum share capital for a private AB in Sweden?"
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "response": "The minimum share capital for a private limited liability company (privat aktiebolag) in Sweden is SEK 25,000."
  }
  ```

---
