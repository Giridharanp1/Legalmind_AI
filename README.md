# NyayaSetu (LegalMind AI)

NyayaSetu is an AI-powered Citizen Legal Access and Action Guidance platform. Designed for everyday citizens, it acts as a multi-agent legal advisor, translating dense legal documents (such as FIRs, court notices, legal disputes, contracts, consumer complaints, and RTI documents) into plain language. It evaluates compliance risks, maps actionable roadmaps, drafts official responses, and provides a multilingual conversation interface.

---

## Key Features

1. **Document Intelligence & OCR**: Automatically extracts text from uploaded PDFs, classifies the document type (e.g., FIR, court notice, RTI), and generates citizen-friendly summaries using `google/flan-t5-base`.
2. **Legal Risk Assessment**: Calculates an urgency score (0-100) and extracts detailed risk descriptions categorizing financial, compliance, and legal exposures using custom keyword-weight logic.
3. **Rights & Remedies Mapping**: Outlines constitutional and statutory rights, legal remedies (such as specific CrPC/CPC sections), and authorities to approach based on the document type.
4. **Action Roadmaps**: Generates step-by-step guidance timelines, estimated costs, and required documents.
5. **Lawyer Escalation Agent**: Dynamically evaluates the risk profile and determines if you can handle the situation independently, if a lawyer is recommended, or if a lawyer is urgently required.
6. **Multilingual RAG Chatbot**: Indexes document content into a local vector cache (FAISS) and handles question-answering with a small LLM (`TinyLlama-1.1B`). Supports voice-to-text input (transcription) and automated Google Translation for regional languages (**Hindi, Tamil, Telugu, Kannada, Marathi**).
7. **Legal Draft Generator**: Generates professional legal drafts (such as RTI applications, consumer complaints, replies to legal notices, affidavits, or grievances) in both **DOCX** and **PDF** formats.
8. **Deadline Tracking & Alerts**: Automatically extracts dates and relative timelines (e.g., "15 days"), schedules standard 7-day, 3-day, and 1-day reminders, and logs them in MongoDB.
9. **Similar Precedents Search**: Uses `BAAI/bge-small-en-v1.5` embeddings in ChromaDB to search for similar landmark Indian cases/precedents.

---

## Directory Structure

```
LegalMind_AI/
├── backend/                    # FastAPI Server & Multi-Agent Logic
│   ├── agents/                 # Specialized AI Agents
│   │   ├── action_roadmap.py      # Action steps, costs, and timeline mapping
│   │   ├── case_retrieval.py      # Landmark case/precedents search via ChromaDB
│   │   ├── deadline_tracker.py    # Deadline parsing, reminder calculation, and logging
│   │   ├── doc_intelligence.py    # Text extraction, doc classification, and FLAN-T5 summarization
│   │   ├── draft_generator.py     # DOCX and PDF document drafting templates
│   │   ├── lawyer_escalation.py   # Decision agent for consulting legal counsel
│   │   ├── multilingual.py        # Translation and voice-transcription simulator
│   │   ├── rag_agent.py           # FAISS index setup and TinyLlama QA engine
│   │   ├── rights_remedies.py     # Rights and remedies knowledge base mapping
│   │   └── risk_assessment.py     # Urgency and liability scanner
│   │
│   ├── config/                 # Configurations & DB Settings
│   │   ├── database.py            # MongoDB & ChromaDB persistent client setup
│   │   └── settings.py            # Directory setup, LLM configuration, and thresholds
│   │
│   ├── data/                   # File Storage Directory
│   │   ├── drafts/                # Generated DOCX and PDF legal drafts
│   │   ├── processed/             # Directory for document chunks / OCR operations
│   │   └── uploads/               # User-uploaded legal files
│   │
│   ├── database/               # Local Databases
│   │   └── chroma_db/             # Seeded SQLite vector database store
│   │
│   ├── utils/                  # Helper Scripts
│   │   ├── ocr_utils.py           # Text reading utilities
│   │   └── text_utils.py          # Window-sliding text chunking
│   │
│   ├── main.py                 # FastAPI Endpoint router and entrypoint
│   └── test_summary.py         # Diagnostic utility to test document summarization
│
├── frontend/                   # Next.js SPA Web Client
│   ├── public/                 # Static asset definitions
│   ├── src/                    # Source Code
│   │   └── app/
│   │       ├── layout.tsx         # Root Layout
│   │       ├── globals.css        # Tailwind utility overrides
│   │       └── page.tsx           # Full Interactive Dashboard SPA
│   ├── package.json            # Frontend dependency listing
│   └── tsconfig.json           # TypeScript compilation configuration
│
└── requirements.txt            # Python dependencies for the backend
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js 18+ (with npm/yarn)
- MongoDB server running locally (on default port `27017` or configured in settings)
- Tesseract OCR engine (installed on the system, default path: `C:\Program Files\Tesseract-OCR\tesseract.exe`)

---

### 1. Backend Setup

1. Navigate to the root directory and create a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install all backend python packages:
   ```powershell
   pip install -r requirements.txt
   ```

3. Configure your Environment Variables (Optional):
   Create a `.env` file in the root or set it directly in your environment if MongoDB runs on a non-default host:
   ```env
   MONGODB_URI=mongodb://localhost:27017
   TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
   ```

4. Run the FastAPI development server:
   ```powershell
   python -m backend.main
   ```
   The backend server will spin up on **`http://localhost:8000`**. You can access the API documentation at `http://localhost:8000/docs`.

---

### 2. Frontend Setup

1. Open a new terminal and navigate to the `frontend/` directory:
   ```powershell
   cd frontend
   ```

2. Install node dependencies:
   ```powershell
   npm install
   ```

3. Spin up the Next.js development server:
   ```powershell
   npm run dev
   ```
   The frontend application will be served at **`http://localhost:3000`**. Open this address in your browser to interact with the application.

---

## Architecture Overview

NyayaSetu features a decoupled Architecture coordinating client commands with custom model pipelines:

```mermaid
graph TD
    Client[Next.js Frontend] -->|REST APIs| API[FastAPI Gateway]
    API -->|1. Document Upload| DocIntel[Document Intelligence Agent]
    DocIntel -->|Extracts Text & Metadata| RAG[RAG Agent]
    DocIntel -->|Classifies Type| Risk[Risk Assessment Agent]
    
    Risk -->|Urgency/Exposure Score| Escalation[Lawyer Escalation Agent]
    DocIntel -->|Document Details| Rights[Rights & Remedies Agent]
    DocIntel -->|Identifies Deadlines| Deadline[Deadline Tracking Agent]
    
    API -->|2. Search Landmark Cases| Search[Case Retrieval Agent]
    API -->|3. Generate Legal Forms| Draft[Draft Generator Agent]
    API -->|4. Voice & Translated Chat| Multilingual[Multilingual Agent]
    
    RAG -->|Local Vector Cache| FAISS[FAISS Vector Store]
    Search -->|Sentence Embedding Query| Chroma[ChromaDB Precedents]
    Deadline -->|Store Reminders & Alert Schedules| Mongo[(MongoDB)]
    DocIntel -->|Store Complete Audit History| Mongo
```

- **Next.js Frontend**: A single-page, tabbed dashboard with modern cards, interactive charts for safety risk, file download dialogs, and a responsive Chatbot module.
- **FastAPI backend.main**: Routes HTTP calls, manages state hooks, coordinates file reads/writes, and runs the asynchronous agent pipelines.
- **MongoDB**: Used to store documents and calculated alert schedules.
- **ChromaDB**: Used as a vector database for similar legal case/precedent retrieval.
- **FAISS**: Built dynamically on the fly per uploaded document to enable lightning-fast local context retrieval for QA.

---

## API Documentation

### Documents
- **`POST /api/documents/upload`**
  - **Type**: Form Data
  - **Parameters**: `file` (PDF File), `email` (string, defaults to `user@example.com`)
  - **Response**: Audited document structure including classification, summary, risk assessment, roadmap, and scheduled reminders.
- **`GET /api/documents/{doc_id}`**
  - **Response**: Full structured document analysis details and re-indexes the RAG vector store for the query.

### Chat & Q&A
- **`POST /api/chat/ask`**
  - **Payload**: `{ "document_id": "string", "query": "string", "language": "string" }`
  - **Response**: English and translated response strings, query details, and synthesized audio stream path.
- **`POST /api/chat/voice`**
  - **Type**: Form Data
  - **Parameters**: `file` (Audio bytes file), `language` (string)
  - **Response**: Voice transcription text and translated answer response.

### Draft Generator
- **`POST /api/drafts/generate`**
  - **Payload**: `{ "draft_type": "rti|consumer|reply|grievance|affidavit", "user_name": "string", "user_address": "string", "recipient_name": "string", "recipient_address": "string", "subject": "string", "details": "string", "date": "string" }`
  - **Response**: Generated path hooks for `DOCX` and `PDF` file endpoints.
- **`GET /api/drafts/download`**
  - **Parameters**: `path` (file system path)
  - **Response**: Serves file stream for download.

### Deadlines & Precedents
- **`GET /api/deadlines`**
  - **Response**: List of all registered calendar reminders.
- **`POST /api/deadlines/schedule`**
  - **Payload**: `{ "document_id": "string", "task_description": "string", "due_date": "YYYY-MM-DD", "email": "string" }`
  - **Response**: Custom scheduled deadline confirmation.
- **`GET /api/precedents/search`**
  - **Parameters**: `query` (search text string)
  - **Response**: Similar case names, facts, outcomes, and compensation amounts.
