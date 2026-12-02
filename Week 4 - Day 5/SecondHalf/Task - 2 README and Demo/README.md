# GenAI Application – README and Demo

## 1. Project Purpose

This project combines document-based question answering (RAG), CRM tool calling, PostgreSQL order retrieval, and AI-powered email drafting.

Users can ask questions about uploaded documents, retrieve customer and order information, receive safe responses to unsupported questions, and generate email drafts.

## 2. Architecture

The application includes:
- Frontend UI
- FastAPI backend services
- ChromaDB vector store
- CRM tools and Mock CRM API
- PostgreSQL database
- Groq LLM
- Email drafting service

See [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture diagram.

## 3. Technologies

- Python 3.13
- FastAPI and Uvicorn
- Groq API
- ChromaDB
- LangChain text splitters
- PostgreSQL
- HTML, CSS and JavaScript

## 4. Environment Variables

Configure a `.env` file in the relevant application service folders.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model

DB_HOST=localhost
DB_PORT=5432
DB_NAME=order_management
DB_USER=assistant_reader
DB_PASSWORD=your_database_password