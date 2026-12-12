# AI Chatbot

> This AI-powered chatbot app provides automated text-based responses to help users with frequently asked questions and routine tasks. The app, which uses basic natural language processing technology, is currently in the development phase.

## ✨ Features

- 🧠 Intelligent Router (RAG / Chat auto-detection)
- 📄 RAG (Document-based Q&A)
- 🚀 Gemini models support 
- 🐍 FastAPI support
- 🔗 LangChain Integration
- 🗄️ MySQL Database
- 📊 ChromaDB Vector Store
- ⚡ Performance 
- 🔐 API key Security 

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| **Language** | Python 3.10+ |
| **AI Model** | Gemini Models |
| **Framework** | LangChain |
| **Vector Store** | ChromaDB |
| **Embeddings** | Google Generative AI Embeddings |
| **API** | FastAPI |
| **Database** | MySQL |
| **Validation** | Pydantic |
| **Config** | python-dotenv |

> 📋 Full dependencies list in [requirements.txt](requirements.txt)

## 🔐 Getting Your Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/api-keys)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated key
5. Paste it into your `.env` file 


## 🗄️ Getting MySQL Database

### 1. Visit [MySQL](https://www.mysql.com) and install the package

### 2. Get your MySQL database information and paste it into the .env

### 3. Create your database

```sql
CREATE DATABASE your_database_name;
```


## 📦 Installation

### 1. Clone The Repo

```bash
git clone https://github.com/eymenalibilici/ai-chatbot.git
cd ai-chatbot
```

### 2. Create a Venv

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### Mac/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Libraries

```bash
pip install -r requirements.txt
```

### 4. Create a Environment (.env) file

#### Copy The .env.example file

```bash
cp .env.example .env
```

#### Open The .env file and enter your keys

### 5. Run The Code

```bash
you can run the code on main.py file (terminal)
```

## 🎯 Using

 > we have 7 basic transactions

```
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
├── data/
│   └── raw/
│       └── your_pdf.pdf                # Source PDF document for the RAG pipeline
├── src/
│   ├── core/
│   │   ├── agent/
│   │   │   ├── tools/
│   │   │   │   ├── rag_tool.py         # ChromaDB MMR retriever tool setup
│   │   │   │   └── search_tool.py      # Tavily live web search tool wrapper
│   │   │   ├── agent.py                # Async LangGraph agent & tool orchestration
│   │   │   ├── chatbot.py              # Legacy conversational wrapper (WIP migration)
│   │   │   └── prompts.py              # System prompt templates & routing rules
│   │   ├── api/
│   │   │   ├── api.py                  # FastAPI server & route handlers
│   │   │   └── api_client.py           # HTTP API client wrapper
│   │   ├── config/
│   │   │   ├── config.py               # Environment variable loader & settings
│   │   │   └── models.py               # Gemini LLM & embedding model factories
│   │   ├── db/                         # Database persistence layer (WIP)
│   │   ├── rag/
│   │   │   ├── document_summariser.py  # Document summarization chain for routing
│   │   │   └── vector_db.py            # PDF ingestion & ChromaDB chunk indexing
│   │   └── tests/
│   │       ├── test_ai.py              # Integration tests for GenAI models
│   │       └── test_vector_db.py       # Inspection & verification script for vector store
│   └── docs/
│       ├── agents.md                   # Architecture notes for LangGraph agent
│       └── rag.md                      # RAG pipeline implementation guide
├── .env                                # Local environment secrets (gitignored)
├── .env.example                        # Template for required environment variables
├── .gitignore                          # Git ignore rules
├── LICENSE                             # Project license
├── main.py                             # Terminal CLI user interface
├── README.md                           # Project documentation
└── requirements.txt                    # Python dependencies
```

## 📄 How Does RAG works ? 

Look at -> [rag.md](rag.md)


## 🗺️ Roadmap

 - [✅] basic chain
 - [✅] MySQL database
 - [✅] FastAPI service
 - [✅] RAG
 - [❌] GUI
 - [❌] LangGraph
 - [❌] LangSmith
 - [❌] FAISS
 - [❌] Agents
 - [❌] Intermediate RAG

 
## 📄 LICENSE

This project is licensed under the MIT License ,  You can refer to [LICENSE](LICENSE) for details.

## 👤 Developer

**Eymen Ali Bilici**

- 💼 LinkedIn: [linkedin.com/in/eymen-ali-bilici-34298b397/](https://www.linkedin.com/in/eymen-ali-bilici-34298b397/)
- 📧 Email: eymenalibilici@icloud.com

## 🌟 Support

If you like this project please don't forget give the ⭐ , thanks.

## 🙏 Thanks

 - [Google-ai-studio](https://aistudio.google.com/)
 - [Python](https://python.org/)
 - [LangChain](https://www.langchain.com/)
 - [MySQL](https://www.mysql.com/)
 - [FastAPI](https://fastapi.tiangolo.com/)
 - [ChromaDB](https://www.trychroma.com/)