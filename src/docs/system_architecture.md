## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Client ["Client Layer"]
        CLI["Terminal CLI (main.py)"]
        GUI["Streamlit GUI (Planned)"]
        HTTP["APIClient (httpx.AsyncClient)"]
        CLI --> HTTP
        GUI -.-> HTTP
    end

    subgraph API ["FastAPI Service (src/core/api/api.py)"]
        Server["Async REST Endpoints + Lifespan"]
        Pool[("psycopg AsyncConnectionPool")]
        SDB["SessionDB (chat_sessions CRUD)"]
        Server --> Pool
        Server --> SDB
    end

    subgraph AgentLayer ["LangGraph Agent (src/core/agent/agent.py)"]
        LLM["Node: llm (Google Gemini)"]
        Router{"tool_calls?"}
        Action["Node: action (asyncio.gather)"]
        LLM --> Router
        Router -- "Yes" --> Action
        Action --> LLM
    end

    subgraph Tools ["Retrieval & Search Tools"]
        RAG["rag_tool.py (ChromaDB MMR)"]
        Search["search_tool.py (Tavily Search)"]
    end

    subgraph Data ["Persistence & Knowledge Base"]
        PG[("PostgreSQL\n• chat_sessions\n• checkpoints\n• summaries")]
        Chroma[("ChromaDB\nVector Store")]
    end

    subgraph Ingestion ["Offline Ingestion Pipeline"]
        PDF["Source PDF"] --> VDB["vector_db.py"] --> Chroma
        Chroma --> Sum["document_summariser.py"] --> PG
    end

    HTTP <-->|JSON / REST| Server
    Pool <-->|AsyncPostgresSaver| PG
    SDB <--> PG
    Server <-->|ainvoke_query / aget_state| LLM
    PG -.->|Routing Summary at Startup| LLM
    Action <--> RAG
    Action <--> Search
    RAG <--> Chroma
```