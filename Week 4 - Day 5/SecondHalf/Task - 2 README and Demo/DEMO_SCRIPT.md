\# Five-Minute GenAI Application Demo



\## 0:00–1:00 — Introduction



Introduce the application.



"This GenAI application combines Retrieval-Augmented Generation (RAG), CRM tool calling, PostgreSQL order retrieval, and AI-powered email drafting."



Briefly show the architecture diagram in `ARCHITECTURE.md`.



\## 1:00–2:00 — Document Q\&A



1\. Open the frontend.

2\. Show the document upload feature.

3\. Upload or select the HR policy document.

4\. Ask: "What types of leave are available to employees?"

5\. Show the answer and its document sources.



Use screenshot: `01\_document\_upload.png` and `02\_chat\_with\_sources.png`.



\## 2:00–3:00 — Tool Calling



Demonstrate a CRM or order lookup.



Example:

"What is the status of order 1042?"



Show how the assistant retrieves information using the connected tool and database.



\## 3:00–4:00 — Unsupported Question Refusal



Ask a question whose answer is not available in the uploaded HR policy.



Explain that the assistant should respond that it does not know instead of inventing information.



\## 4:00–5:00 — Email Drafting



1\. Open the email draft feature.

2\. Request a formal customer email about an order update.

3\. Show the generated email draft.



Use screenshot: `03\_email\_draft.png`.



Explain that the application creates a draft and does not automatically send it.



\## Closing



"This demonstration covered document Q\&A, source-grounded responses, tool calling, safe refusal, and email drafting."

