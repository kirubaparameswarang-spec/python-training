\# System Architecture



```mermaid

flowchart TB

&#x20;   U\[User] --> UI\[Frontend UI :5500]



&#x20;   UI --> RAG\[RAG FastAPI :8000]

&#x20;   UI --> UP\[Document Upload API :8001]

&#x20;   UI --> EMAIL\[Email Draft API :8002]

&#x20;   UI --> CRM\[CRM Assistant :8003]

&#x20;   UI --> ORDERS\[Order Assistant :8004]



&#x20;   UP --> CHROMA\[(ChromaDB)]

&#x20;   RAG --> CHROMA

&#x20;   RAG --> LLM\[Groq LLM]

&#x20;   EMAIL --> LLM



&#x20;   CRM --> TOOLS\[CRM Tools]

&#x20;   TOOLS --> MOCK\[Mock CRM API]



&#x20;   ORDERS --> PG\[(PostgreSQL :5432)]



&#x20;   CRM --> LLM

&#x20;   ORDERS --> LLM

