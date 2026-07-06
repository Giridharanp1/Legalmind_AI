# NyayaSetu Technical & Architectural Specification

This document provides a deep dive into the technical details, algorithm flows, data structures, and integration patterns of the NyayaSetu (LegalMind AI) platform.

---

## 1. System Integration Flow

The diagram below outlines the full lifecycle of an uploaded legal document—from raw PDF parsing through multi-agent analysis to storage and database indexing:

```mermaid
sequenceDiagram
    autonumber
    actor Client as Next.js Frontend
    participant API as FastAPI Gateway (main.py)
    participant DB as MongoDB Client
    participant Chroma as ChromaDB Vector Store
    participant AgentList as AI Agents Pool
    participant FAISS as FAISS Indexer

    Client->>API: POST /api/documents/upload (PDF File + Email)
    Note over API: Generate Document ID (UUIDv4)<br/>Save PDF locally in data/uploads/
    
    API->>AgentList: Invoke DocumentIntelligenceAgent (OCR & Extraction)
    Note over AgentList: Run OCR (pytesseract)<br/>Classify document (zero-shot BART)<br/>Consolidate summary (FLAN-T5)<br/>Extract Dates, Deadlines & Parties
    AgentList-->>API: Return doc_type, summary, raw_text, dates, deadlines, parties
    
    API->>AgentList: Invoke LegalRiskAssessmentAgent
    Note over AgentList: Assess Urgency Score<br/>Scan liabilities (Financial, Compliance, Legal)
    AgentList-->>API: Return urgency_score, risk_levels, explanations
    
    API->>AgentList: Invoke RightsRemediesAgent & LegalActionRoadmapAgent
    Note over AgentList: Match templates for rights, remedies, appeal steps, and roadmap lists
    AgentList-->>API: Return rights_remedies, action_roadmap
    
    API->>AgentList: Invoke LawyerEscalationAgent
    Note over AgentList: Evaluate risk levels to recommend action (Urgently Required / Recommended / Independent)
    AgentList-->>API: Return escalation_status, confidence, reasoning
    
    API->>AgentList: Invoke DeadlineTrackingAgent
    Note over AgentList: Calculate 7-day, 3-day, 1-day alert reminders for all extracted dates
    AgentList->>DB: Save Alert Schedules in "deadlines" Collection
    Deadline-->>API: Return scheduled_deadlines_list
    
    API->>FAISS: Index document chunks using SentenceTransformer (all-MiniLM-L6-v2)
    Note over FAISS: Build FAISS flat L2 vector search index for RAG
    
    API->>DB: Save complete document metadata & analysis payload in "documents" Collection
    DB-->>API: Acknowledge storage
    
    API-->>Client: HTTP 200 (document_id + full Analysis payload)
```

---

## 2. Multi-Agent System Core Specifications

NyayaSetu employs a collaborative multi-agent architecture where agents carry out specialized modular tasks. Here are the algorithm details:

### A. Document Intelligence Agent
- **File**: [doc_intelligence.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/doc_intelligence.py)
- **Text Parser / OCR**: Leverages PyMuPDF/pypdf. If the PDF contains non-selectable image files, it falls back to OCR via pytesseract (configured dynamically through `TESSERACT_CMD`).
- **Document Classification**:
  - Uses a **hybrid keyword-matching + zero-shot model** strategy.
  - Checks rule-based keywords for 6 distinct target categories:
    1. *First Information Report (FIR)* (Keywords: `fir`, `police station`, `ipc`, etc.)
    2. *Court Notice* (Keywords: `summons`, `court of`, `judge`, etc.)
    3. *Legal Notice* (Keywords: `under instructions`, `legal notice`, etc.)
    4. *Consumer Complaint* (Keywords: `consumer forum`, `deficiency of service`, etc.)
    5. *RTI Application* (Keywords: `right to information`, `rti act`, etc.)
    6. *Agreement or Contract* (Keywords: `contract`, `agreement`, etc.)
  - If keyword checks return no matches, falls back to zero-shot classification via `facebook/bart-large-mnli` pipeline with a threshold confidence score of `0.20`.
- **Text Summarization**:
  - Employs `google/flan-t5-base` sequence-to-sequence model.
  - Splits document text into sliding chunks of ~1200 characters with 200 characters overlap to remain within context boundaries.
  - Dynamically extracts the **first chunk**, **last chunk**, and **top 4 middle chunks** based on legal keyword density scoring.
  - Summarizes each chunk separately (max 80 new tokens), then runs a final consolidation step (max 180 tokens) summarizing the compiled bullets for citizen-friendly readability.

### B. Legal Risk Assessment Agent
- **File**: [risk_assessment.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/risk_assessment.py)
- **Urgency Calculation**: Scans text via regular expressions mapping specific notice periods (e.g., 7 days, 15 days, 30 days) and assigns weights (e.g., 7 days = 95/100 urgency; 30 days = 60/100).
- **Risk Profiles**: Assigns risk levels (`LOW`, `MEDIUM`, `HIGH`) across three channels:
  1. *Financial Risk*: Searches for liability phrases (e.g., claims, compensation, arrears, refunds).
  2. *Compliance Risk*: Scans statutory penal terms (e.g., offenses, IPC sections, violations, audit defaults).
  3. *Legal Risk*: Scans litigation markers (e.g., summons, court orders, warrants, arbitration clauses).

### C. Lawyer Escalation Agent
- **File**: [lawyer_escalation.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/lawyer_escalation.py)
- **Status Options**:
  - `Lawyer Urgently Required` (Confidence: 0.95): Selected for active litigation summons, criminal FIRs, or High compliance risks.
  - `Lawyer Recommended` (Confidence: 0.75-0.85): Selected for pre-litigation legal notices, high-financial liability contracts, or consumer complaints.
  - `Can Handle Independently` (Confidence: 0.80-0.98): Selected for RTI applications or standard low-risk agreements.

### D. RAG Agent
- **File**: [rag_agent.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/rag_agent.py)
- **Indexing**: Splits the raw text into chunks of 500 characters with 100 overlap and converts them to vector embeddings using `all-MiniLM-L6-v2` (`sentence-transformers`). Adds vectors to a dynamic FAISS `IndexFlatL2` instance.
- **Generation**: Retrieves the top 3 matching chunks for user queries. Feeds retrieved context into `TinyLlama/TinyLlama-1.1B-Chat-v1.0` model. Generates responses using a temperature setting of `0.2` and maximum `250` new tokens. If context matches poorly (L2 distance threshold > 1.5), returns: *"The answer is not available in the uploaded document."*

### E. Multilingual Agent
- **File**: [multilingual.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/multilingual.py)
- **Translation Engine**: Translates queries and LLM replies dynamically through Google Translate REST endpoint hooks, mapping language codes for **hindi, tamil, telugu, kannada, marathi, and english**.
- **Voice Pipeline**: Receives speech input (simulating Whisper transcriptions of common legal queries) and maps language inputs to synthesized speech audio output hooks (`/api/static/audio/response_audio.mp3`).

### F. Deadline Tracking Agent
- **File**: [deadline_tracker.py](file:///c:/Users/Giridharan/LegalMind_AI/backend/agents/deadline_tracker.py)
- **Date Parsers**: Scans multiple date formats (`dd-mm-yyyy`, `yyyy-mm-dd`, `Month dd, yyyy`, etc.) using datetime libraries.
- **Reminders**: Calculates warning timestamps (7-day, 3-day, and 1-day alerts) relative to the target deadline. If no dates are found, schedules a default review alert 7 days from document upload.
- **Alert Dispatcher**: Periodically scans MongoDB deadlines. Dispatches email logs (for 7-day and 1-day warnings) or mock SMS print logs (for 3-day warnings) and updates document states to prevent duplicate notifications.

---

## 3. Database Schema Models

### MongoDB Models (nyayasetu database)

#### 1. `documents` Collection
Stores full analysis records of processed legal files:
```json
{
  "document_id": "uuid-v4-string",
  "file_name": "lease_agreement.pdf",
  "upload_date": "ISODate('2026-06-22T18:30:00Z')",
  "document_type": "Agreement or Contract",
  "summary": "Plain language summary of terms...",
  "text": "Full raw extracted text of the document...",
  "parties": ["John Doe", "Jane Smith"],
  "dates": ["15-07-2026"],
  "deadlines": ["30 days"],
  "case_numbers": [],
  "authorities": [],
  "sections": ["Section 4"],
  "risk_assessment": {
    "urgency_score": 60,
    "financial_risk": "MEDIUM",
    "compliance_risk": "LOW",
    "legal_risk": "MEDIUM",
    "explanation": "Moderate exposure relating to defaults..."
  },
  "rights_remedies": {
    "rights": ["Right to performance...", "Right to terminate..."],
    "remedies": ["Sue for damages...", "Seek Specific Performance..."],
    "appeal_options": ["Initiate Dispute Resolution / Arbitration..."],
    "authorities": ["Arbitrator", "Civil Courts"]
  },
  "action_roadmap": [
    {
      "stepNumber": 1,
      "title": "Examine Dispute Clause",
      "description": "Locate clauses relating to...",
      "timeline": "1-2 days",
      "estimatedCost": "Free",
      "requiredDocuments": ["Signed contract"]
    }
  ],
  "lawyer_escalation": {
    "status": "Lawyer Recommended",
    "confidence_score": 0.85,
    "reasoning": "High financial or moderate legal risks identified..."
  },
  "deadlines_registered": [
    {
      "id": "deadline-doc-id",
      "task": "Action deadline: 30 days from upload...",
      "dueDate": "2026-07-22"
    }
  ]
}
```

#### 2. `deadlines` Collection
Stores warning alert reminders for the calendar and background notification system:
```json
{
  "_id": "ObjectId('...')",
  "documentId": "uuid-v4-string",
  "taskDescription": "Action deadline: 30 days from upload...",
  "dueDate": "ISODate('2026-07-22T18:30:00Z')",
  "remindersScheduled": {
    "sevenDays": {
      "sent": false,
      "sendDate": "ISODate('2026-07-15T18:30:00Z')"
    },
    "threeDays": {
      "sent": false,
      "sendDate": "ISODate('2026-07-19T18:30:00Z')"
    },
    "oneDay": {
      "sent": false,
      "sendDate": "ISODate('2026-07-21T18:30:00Z')"
    }
  },
  "contactInfo": {
    "email": "user@example.com",
    "phone": "+91 99999 99999"
  }
}
```

### ChromaDB Collections

#### `precedents` Collection
Contains vector-indexed landmark legal precedent summaries for research lookup:
- **Embedding Dimensions**: 384 (`all-MiniLM-L6-v2` or `BAAI/bge-small-en-v1.5`)
- **Metadata**:
  - `case_name`: Case title (e.g., *State of Haryana vs. Bhajan Lal*)
  - `court_decision`: Legal ruling details
  - `outcome`: Petition result
  - `compensation_amount`: Remedial figures awarded

---

## 4. Frontend Component & State Architecture

The frontend is built using a React single-page layout located inside [page.tsx](file:///c:/Users/Giridharan/LegalMind_AI/frontend/src/app/page.tsx). It models its visual panels through state variables:

### Key State Hooks
- `activeTab`: Switches between `upload`, `analysis`, `chat`, `drafts`, `calendar`, and `precedents` views.
- `currentDocument`: Stores the currently loaded document analysis object returned by `/api/documents/upload` or `/api/documents/{id}`.
- `chatMessages`: Maintains history array of conversational items (roles: `user`, `assistant`) for the current QA window.
- `selectedLanguage`: Sets translation flags (`english`, `hindi`, `tamil`, `telugu`, `kannada`, `marathi`) for query translation.
- `deadlines`: Populates events arrays for the Calendar grid view.

### Layout Styling Utilities
- Employs Tailwind CSS v4 featuring CSS-variable color palettes:
  - **Slate/Zinc**: Primary backgrounds and text cards.
  - **Indigo**: Interactive buttons and focus rings.
  - **Red / Amber / Emerald**: Dynamic markers representing High, Medium, or Low risks.
- Employs Lucide React SVG assets for micro-interaction indicators (gauges, alerts, downloads, calendars).
