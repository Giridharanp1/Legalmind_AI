from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import shutil
import uuid
from datetime import datetime
from bson import ObjectId

# Config & DB
from backend.config.settings import UPLOAD_DIR
from backend.config.database import documents_col, deadlines_col

# Agents
from backend.agents.doc_intelligence import DocumentIntelligenceAgent
from backend.agents.risk_assessment import LegalRiskAssessmentAgent
from backend.agents.rights_remedies import RightsRemediesAgent
from backend.agents.action_roadmap import LegalActionRoadmapAgent
from backend.agents.lawyer_escalation import LawyerEscalationAgent
from backend.agents.case_retrieval import SimilarCaseRetrievalAgent
from backend.agents.draft_generator import DraftGeneratorAgent
from backend.agents.deadline_tracker import DeadlineTrackingAgent
from backend.agents.multilingual import MultilingualAgent
from backend.agents.rag_agent import RAGAgent

app = FastAPI(
    title="NyayaSetu API",
    description="AI-Powered Citizen Legal Access & Action Guidance Platform",
    version="1.0.0"
)

# CORS Configuration for Next.js Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend port/domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_doc_intel_agent = None
_risk_agent = None
_rights_agent = None
_roadmap_agent = None
_escalation_agent = None
_case_search_agent = None
_draft_agent = None
_deadline_agent = None
_multilingual_agent = None
_rag_agent = None


def get_document_pipeline_agents():
    global _doc_intel_agent, _risk_agent, _rights_agent, _roadmap_agent, _escalation_agent, _deadline_agent, _rag_agent
    if _doc_intel_agent is None:
        print("--- LOADING DOCUMENT ANALYSIS AGENTS ---")
        _doc_intel_agent = DocumentIntelligenceAgent()
        _risk_agent = LegalRiskAssessmentAgent()
        _rights_agent = RightsRemediesAgent()
        _roadmap_agent = LegalActionRoadmapAgent()
        _escalation_agent = LawyerEscalationAgent()
        _deadline_agent = DeadlineTrackingAgent()
        _rag_agent = RAGAgent()
        print("--- DOCUMENT ANALYSIS AGENTS READY ---")
    return (
        _doc_intel_agent,
        _risk_agent,
        _rights_agent,
        _roadmap_agent,
        _escalation_agent,
        _deadline_agent,
        _rag_agent,
    )


def get_deadline_agent():
    global _deadline_agent
    if _deadline_agent is None:
        _deadline_agent = DeadlineTrackingAgent()
    return _deadline_agent


def get_draft_agent():
    global _draft_agent
    if _draft_agent is None:
        _draft_agent = DraftGeneratorAgent()
    return _draft_agent


def get_case_search_agent():
    global _case_search_agent
    if _case_search_agent is None:
        _case_search_agent = SimilarCaseRetrievalAgent()
    return _case_search_agent


def get_multilingual_agent():
    global _multilingual_agent
    if _multilingual_agent is None:
        _multilingual_agent = MultilingualAgent()
    return _multilingual_agent


def get_rag_agent():
    global _rag_agent
    if _rag_agent is None:
        _rag_agent = RAGAgent()
    return _rag_agent

# API Models
class ChatRequest(BaseModel):
    document_id: str
    query: str
    language: str = "english"

class DraftRequest(BaseModel):
    draft_type: str  # rti / consumer / reply / grievance / affidavit
    user_name: str
    user_address: str
    recipient_name: str
    recipient_address: str
    subject: str = ""
    details: str
    date: str

class DeadlineScheduleRequest(BaseModel):
    document_id: str
    task_description: str
    due_date: str  # YYYY-MM-DD
    email: str = "user@example.com"

# --- Endpoints ---

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...), email: str = Form("user@example.com")):
    """
    1. Saves uploaded file
    2. Runs OCR/Text parser (Document Intelligence)
    3. Runs Document Classifier
    4. Runs Risk Assessment
    5. Determines Rights and Remedies
    6. Generates Action Roadmap
    7. Evaluates Lawyer Escalation
    8. Registers Deadlines & schedules alerts in MongoDB
    9. Populates FAISS vector index for conversational RAG
    10. Stores all structured findings in MongoDB
    """
    # 1. Save file locally
    doc_id = str(uuid.uuid4())
    _, ext = os.path.splitext(file.filename)
    saved_file_name = f"{doc_id}{ext}"
    saved_file_path = os.path.join(UPLOAD_DIR, saved_file_name)
    (
        doc_intel_agent,
        risk_agent,
        rights_agent,
        roadmap_agent,
        escalation_agent,
        deadline_agent,
        rag_agent,
    ) = get_document_pipeline_agents()
    
    with open(saved_file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        # 2. Run Document Intelligence Agent (OCR + Categorize + Summarize)
        intel_results = doc_intel_agent.analyze_document(saved_file_path)
        doc_type = intel_results["document_type"]
        summary = intel_results["summary"]
        text = intel_results["text"]
        
        # 3. Run Risk Assessment Agent
        risk_results = risk_agent.analyze_risks(text, doc_type)
        
        # 4. Run Rights & Remedies Agent
        rights_results = rights_agent.determine_rights_remedies(doc_type, text)
        
        # 5. Run Legal Action Roadmap Agent
        roadmap_results = roadmap_agent.generate_roadmap(doc_type)
        
        # 6. Run Lawyer Escalation Agent
        escalation_results = escalation_agent.evaluate_escalation(doc_type, risk_results)
        
        # 7. Register Deadlines in MongoDB
        dates_extracted = intel_results["dates"]
        deadlines_extracted = intel_results["deadlines"]
        deadline_reminders = deadline_agent.register_deadlines(
            document_id=doc_id,
            file_name=file.filename,
            extracted_dates=dates_extracted,
            extracted_deadlines=deadlines_extracted,
            contact_email=email
        )
        
        # 8. Build FAISS index for local RAG Agent
        rag_agent.build_index(text)

        # 9. Store complete structured data object in MongoDB
        record = {
            "document_id": doc_id,
            "file_name": file.filename,
            "upload_date": datetime.now(),
            "document_type": doc_type,
            "summary": summary,
            "text": text,
            "parties": intel_results["parties"],
            "dates": intel_results["dates"],
            "deadlines": intel_results["deadlines"],
            "case_numbers": intel_results["case_numbers"],
            "authorities": intel_results["authorities"],
            "sections": intel_results["sections"],
            "risk_assessment": risk_results,
            "rights_remedies": rights_results,
            "action_roadmap": roadmap_results,
            "lawyer_escalation": escalation_results,
            "deadlines_registered": deadline_reminders
        }
        
        documents_col.insert_one(record)
        # Remove mongo ID from response payload
        record.pop("_id", None)
        
        return {
            "success": True,
            "message": "Document uploaded and analyzed successfully.",
            "document_id": doc_id,
            "analysis": record
        }
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(saved_file_path):
            os.remove(saved_file_path)
        raise HTTPException(status_code=500, detail=f"Analysis pipeline failed: {str(e)}")


@app.get("/api/documents/{doc_id}")
async def get_document(doc_id: str):
    """
    Retrieves full details of a previously audited document.
    Also re-indexes RAG agent so the user can immediately resume chat.
    """
    record = documents_col.find_one({"document_id": doc_id})
    if not record:
        raise HTTPException(status_code=404, detail="Document not found.")
        
    record.pop("_id", None)
    
    # Re-index RAG agent for conversational safety
    rag_agent = get_rag_agent()
    rag_agent.build_index(record["text"])
    
    return record


@app.post("/api/chat/ask")
async def chat_ask(req: ChatRequest):
    """
    Performs RAG QA. Translates input from regional language,
    queries local Llama LLM, and translates response back to user language.
    """
    # Callback wrapping RAG Agent's answer function
    rag_agent = get_rag_agent()
    multilingual_agent = get_multilingual_agent()
    def answer_callback(q):
        return rag_agent.answer_question(q)

    try:
        response = multilingual_agent.process_multilingual_qa(
            user_query=req.query,
            user_lang=req.language,
            rag_engine_callback=answer_callback
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"QA processing failed: {str(e)}")


@app.post("/api/chat/voice")
async def chat_voice(file: UploadFile = File(...), language: str = Form("english")):
    """
    Transcribes audio upload via simulated Whisper, answers question via RAG,
    and returns translation and synthesized audio path.
    """
    audio_bytes = await file.read()
    rag_agent = get_rag_agent()
    multilingual_agent = get_multilingual_agent()
    transcribed_text = multilingual_agent.transcribe_voice(audio_bytes, lang=language)
    
    def answer_callback(q):
        return rag_agent.answer_question(q)
        
    try:
        response = multilingual_agent.process_multilingual_qa(
            user_query=transcribed_text,
            user_lang=language,
            rag_engine_callback=answer_callback
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice processing failed: {str(e)}")


@app.post("/api/drafts/generate")
async def generate_draft(req: DraftRequest):
    """
    Compiles draft parameters, generates DOCX and PDF, and returns file paths.
    """
    base_name = f"draft_{uuid.uuid4().hex[:8]}"
    draft_agent = get_draft_agent()
    try:
        paths = draft_agent.generate_drafts(
            draft_type=req.draft_type,
            data=req.dict(),
            base_filename=base_name
        )
        return {
            "success": True,
            "docx_path": paths["docx"],
            "pdf_path": paths["pdf"],
            "docx_filename": f"{base_name}.docx",
            "pdf_filename": f"{base_name}.pdf"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Draft generation failed: {str(e)}")


@app.get("/api/drafts/download")
async def download_draft_file(path: str):
    """
    Serves generated DOCX/PDF files for client download.
    """
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Requested file not found.")
    filename = os.path.basename(path)
    return FileResponse(path=path, filename=filename, media_type="application/octet-stream")


@app.get("/api/deadlines")
async def get_deadlines():
    """
    Fetches all registered reminders for the Calendar interface.
    """
    try:
        records = list(deadlines_col.find({}))
    except Exception as e:
        print(f"Deadline database unavailable: {e}")
        return []
    output = []
    for r in records:
        output.append({
            "id": str(r["_id"]),
            "documentId": r.get("documentId"),
            "taskDescription": r.get("taskDescription"),
            "dueDate": r.get("dueDate").strftime("%Y-%m-%d") if isinstance(r.get("dueDate"), datetime) else r.get("dueDate"),
            "contactEmail": r["contactInfo"].get("email")
        })
    return output


@app.post("/api/deadlines/schedule")
async def schedule_manual_deadline(req: DeadlineScheduleRequest):
    """
    Creates a new custom deadline or milestone manually.
    """
    try:
        deadline_agent = get_deadline_agent()
        due_date = datetime.strptime(req.due_date, "%Y-%m-%d")
        reminders_schedule = deadline_agent.calculate_reminder_dates(due_date)
        
        record = {
            "documentId": req.document_id,
            "taskDescription": req.task_description,
            "dueDate": due_date,
            "remindersScheduled": reminders_schedule,
            "contactInfo": {
                "email": req.email,
                "phone": "+91 99999 99999"
            }
        }
        
        result = deadlines_col.insert_one(record)
        return {
            "success": True,
            "id": str(result.inserted_id),
            "message": "Custom deadline registered successfully."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid schedule parameters: {str(e)}")


@app.get("/api/precedents/search")
async def search_precedents(query: str):
    """
    Performs vector similarity search on legal precedents database.
    """
    try:
        case_search_agent = get_case_search_agent()
        results = case_search_agent.search_precedents(query)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Precedents query failed: {str(e)}")


@app.post("/api/notifications/process")
async def process_notifications(background_tasks: BackgroundTasks):
    """
    Triggers checking of pending dates and dispatches email/SMS warnings in background.
    """
    deadline_agent = get_deadline_agent()
    background_tasks.add_task(deadline_agent.process_pending_notifications)
    return {"success": True, "message": "Notification scanner dispatched in background."}


if __name__ == "__main__":
    import uvicorn
    # Start app on port 8000
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
