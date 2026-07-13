\# 🚀 SaaS Support AI Agent



An enterprise-grade AI-powered customer support platform built using \*\*React, FastAPI, LangGraph, OpenAI, ChromaDB, and MongoDB\*\*.



This project simulates a modern SaaS customer support system capable of answering customer queries, retrieving knowledge from a vector database, maintaining conversation history, creating support tickets, and escalating issues when necessary.



\---



\# ✨ Features



\- 🤖 AI-powered customer support

\- 🧠 LangGraph agent workflow

\- 📚 Retrieval-Augmented Generation (RAG)

\- 💬 Multi-turn conversation memory

\- 🗄️ MongoDB persistent chat history

\- 🎫 Automatic support ticket creation

\- 👨‍💼 Human agent escalation

\- ⚡ FastAPI backend

\- ⚛️ React frontend

\- 🔍 ChromaDB semantic search

\- 🏗️ Modular project architecture



\---



\# 🛠️ Tech Stack



\## Frontend



\- React

\- Vite

\- JavaScript

\- CSS



\## Backend



\- Python

\- FastAPI

\- LangGraph

\- OpenAI API

\- ChromaDB

\- MongoDB Atlas

\- PyMongo



\---



\# 🏗️ System Architecture



```

&#x20;               React Frontend

&#x20;                      │

&#x20;                      ▼

&#x20;               FastAPI Backend

&#x20;                      │

&#x20;                      ▼

&#x20;               LangGraph AI Agent

&#x20;         ┌──────────┼──────────┐

&#x20;         ▼          ▼          ▼

&#x20;     RAG Search  Ticketing  Escalation

&#x20;         │

&#x20;         ▼

&#x20;     ChromaDB

&#x20;         │

&#x20;         ▼

&#x20;    OpenAI GPT-4.1



MongoDB stores conversations and tickets.

```



\---



\# 📂 Project Structure



```

saas-support-ai-agent

│

├── backend

│   ├── app

│   │   ├── agents

│   │   ├── models

│   │   ├── routes

│   │   ├── services

│   │   └── main.py

│   │

│   ├── knowledge\_base

│   ├── ingest.py

│   ├── requirements.txt

│   └── .env.example

│

├── frontend

│   ├── src

│   ├── public

│   ├── package.json

│   └── vite.config.js

│

└── README.md

```



\---



\# 🚀 Running the Project



\## Backend



```bash

cd backend

python -m venv venv

```



Activate virtual environment



Windows



```powershell

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies



```bash

pip install -r requirements.txt

```



Run



```bash

python -m uvicorn app.main:app --reload --port 8000

```



\---



\## Frontend



```bash

cd frontend

npm install

npm run dev

```



Open



```

http://localhost:5173

```



\---



\# 📌 API Endpoints



| Method | Endpoint | Description |

|---------|----------|-------------|

| GET | / | Home |

| GET | /health | Health Check |

| POST | /chat | Chat with AI Agent |



\---



\# 🔮 Upcoming Features



\- ✅ MongoDB Persistence

\- 🔄 LLM Tool Calling

\- 👤 User Authentication

\- 📄 Invoice Lookup

\- 💳 Subscription Management

\- 📊 Admin Dashboard

\- 🐳 Docker

\- ☁️ Deployment

\- 🧪 Unit Tests



\---



\# 👨‍💻 Author



\*\*Taha Sayeed\*\*



Software Engineer | AI \& LLM Enthusiast



