# AI Chatbot


![Python](https://shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Google Gemini](https://shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![FastAPI](https://shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Tavily](https://shields.io/badge/Tavily%20Search-0052FF?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![MIT](https://img.shields.io/badge/MIT-yellow?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6446?style=for-the-badge)



>  An asynchronous, full-stack AI research and conversational assistant built with **LangGraph**, **LangChain**, **Google Gemini**, **ChromaDB**, **Tavily Search**, **FastAPI**, and **PostgreSQL**. It dynamically routes queries between an internal RAG knowledge base and live web search while persisting multi-turn conversation checkpoints and user sessions in PostgreSQL.

## ✨ Features

- 🤖 **Agentic Workflow (LangGraph):** Stateful, async agent graph with parallel tool execution (`asyncio.gather`)
- 🧠 **Intelligent Tool Routing:** Dynamically decides between internal document retrieval and live web search using a document routing summary
- 📄 **RAG (Document-Based Q&A):** MMR (Maximal Marginal Relevance) retrieval over local PDFs stored in ChromaDB
- 🌐 **Live Web Search (Tavily):** Real-time web search fallback for external or up-to-date topics
- 🚀 **Gemini Models Support:** Powered by Google Gemini LLMs and Google Generative AI Embeddings
- ⚡ **High-Concurrency FastAPI Service:** Async REST endpoints backed by a shared `AsyncConnectionPool` and `lifespan` startup management
- 🐘 **PostgreSQL Persistence:** Native async PostgreSQL storage for chat sessions (`psycopg`) and LangGraph conversation checkpoints (`AsyncPostgresSaver`)
- 💻 **Async CLI Client:** Interactive terminal client powered by `httpx.AsyncClient`
- 🔐 **API Key Security:** Environment-driven configuration via `.env`


## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| **Language** | Python 3.10+ |
| **AI Model** | Google Gemini Models |
| **Agent Framework** | LangGraph & LangChain |
| **Web Search** | Tavily Search (`langchain-tavily`) |
| **Vector Store** | ChromaDB |
| **Embeddings** | Google Generative AI Embeddings |
| **API & HTTP Client** | FastAPI, Uvicorn & HTTPX |
| **Database & Checkpointer** | PostgreSQL (`psycopg`, `psycopg-pool`, `langgraph-checkpoint-postgres`) |
| **Validation** | Pydantic |
| **Config** | python-dotenv |

## 🔐 Getting Your API Keys

### 1. Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/api-keys)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated key and paste it into your `.env` file

### 2. Tavily API Key
1. Visit [Tavily](https://tavily.com) and create an account
2. Generate an API key from your dashboard
3. Paste it as `TAVILY_API_KEY` into your `.env` file

## 🐘 Getting PostgreSQL Database

### 1. Visit [PostgreSQL](https://postgresql.org) and install the database server

### 2. Create your database

```sql
CREATE DATABASE your_database_name;
```

### 3. Add your PostgreSQL credentials (`HOST`, `PORT`, `DATABASE`, `USER`, `PASSWORD`) to `.env`



## 📦 Installation

### 1. Clone the Repo

```bash
git clone https://github.com/EymenAliBilici/ai-chatbot.git
cd ai-chatbot
```

### 2. Create a Virtual Environment

#### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

#### Mac/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Libraries

```bash
pip install -r requirements.txt
```

### 4. Create an Environment (`.env`) File

```bash
cp .env.example .env
```

Open `.env` and enter your API keys, PDF file path, and PostgreSQL credentials.

### 5. Index Your Document & Generate Routing Summary

```bash
python -m src.core.rag.vector_db
python -m src.core.rag.document_summariser
```

### 6. Run the FastAPI Server & CLI Client

Start the FastAPI backend in your first terminal:

```bash
python -m src.core.api.api
```

Run the interactive CLI client in a second terminal:

```bash
python main.py
```

## 🎯 Using

The CLI supports 7 basic transactions:

```text
1 - Create new chat
2 - list chats
3 - update chat title
4 - delete chat
5 - get chat messages
6 - chat with AI
7 - Exit
```


## 📁 Project Structure

```text
ai-chatbot/
├── chroma/
│   └── db/                             # Auto-generated local ChromaDB vector store (gitignored)
├── src/
│   ├── core/
│   │   ├── agent/
│   │   │   ├── tools/
│   │   │   │   ├── rag_tool.py         # ChromaDB MMR retriever tool setup
│   │   │   │   └── search_tool.py      # Tavily live web search tool wrapper
│   │   │   ├── agent.py                # Async LangGraph agent & parallel tool orchestration
│   │   │   └── prompts.py              # System prompt templates & routing rules
│   │   ├── api/
│   │   │   ├── api.py                  # Async FastAPI server, lifespan pool & route handlers
│   │   │   └── api_client.py           # Async HTTPX API client wrapper
│   │   ├── config/
│   │   │   ├── config.py               # Environment variable loader & settings
│   │   │   └── models.py               # Gemini LLM, embedding & Postgres connection factories
│   │   ├── db/
│   │   │   └── session_db.py           # Async PostgreSQL session CRUD repository
│   │   ├── rag/
│   │   │   ├── document_summariser.py  # Async document summarization & Postgres storage
│   │   │   └── vector_db.py            # PDF ingestion & ChromaDB chunk indexing
│   │   └── tests/
│   │       ├── test_ai.py              # Integration tests for GenAI models
│   │       ├── test_api_client.py      # Concurrent FastAPI & HTTPX client tests
│   │       ├── test_session_db.py      # PostgreSQL session CRUD tests
│   │       └── test_vector_db.py       # Inspection & verification script for vector store
│   └── docs/
│       ├── agents.md                   # Architecture notes for LangGraph agent
│       ├── api.md                      # FastAPI service & endpoint documentation
│       ├── rag.md                      # RAG pipeline implementation guide
│       └── system_architecture.md      # End-to-end system architecture & flowcharts
├── .env                                # Local environment secrets (gitignored)
├── .env.example                        # Template for required environment variables
├── .gitignore                          # Git ignore rules
├── LICENSE                             # Project license
├── main.py                             # Async terminal CLI user interface
├── README.md                           # Project documentation
└── requirements.txt                    # Python dependencies
```

## 📄 Documentation

- **RAG Architecture:** [RAG](src/docs/rag.md)
- **Agent Architecture:** [AGENTS](src/docs/agents.md)
- **API Documentation:** [API](src/docs/api.md)
- **System Architecture:** [SYSTEM](src/docs/system_architecture.md)



## 🗺️ Roadmap

- [✅] Basic chain
- [✅] FastAPI async service & HTTPX client
- [✅] RAG pipeline (ChromaDB + MMR)
- [✅] LangGraph stateful agent & parallel tool calling
- [✅] PostgreSQL persistence & LangGraph checkpointing
- [❌] Streamlit GUI
- [❌] LangSmith observability
- [❌] Performance
- [❌] Docker
- [❌] OpenAI , Claude , Groq , DeepSeek models

 
## 📄 LICENSE

This project is licensed under the MIT License ,  You can refer to [LICENSE](LICENSE) for details.

## 👤 Developer

**Eymen Ali Bilici**

- 💼 LinkedIn: [linkedin.com/in/eymen-ali-bilici-34298b397/](https://www.linkedin.com/in/eymen-ali-bilici-34298b397/)
- 📧 Email: eymenalibilici@icloud.com


## 🌟 Support

If you like this project, please consider giving it a ⭐!

## 🙏 Thanks

- [Google AI Studio](https://aistudio.google.com/)
- [Python](https://python.org/)
- [LangChain & LangGraph](https://www.langchain.com/)
- [Tavily](https://tavily.com)
- [PostgreSQL](https://postgresql.org)
- [FastAPI](https://fastapi.tiangolo.com/)
- [ChromaDB](https://www.trychroma.com/)