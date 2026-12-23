import os
import sys
import uuid
import logging
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from processing.document_loader import extract_text
from processing.text_cleaner import clean_text
from processing.clause_splitter import split_into_clauses

from nlp.entities import extract_entities_with_offsets
from nlp.keywords import find_important_terms
from nlp.classifier import classify_document
from nlp.summary import generate_summary
from nlp.rag_engine import global_rag_engine

from analysis.dates import find_dates, detect_expiry_terms, extract_deadlines_and_reminders
from analysis.risk import evaluate_clause_and_sentences_risk
from analysis.inconsistency import detect_cross_clause_inconsistencies
from analysis.explainer import explain_clause
from analysis.compliance import check_jurisdiction_compliance, LEGAL_SOURCE_REGISTRY
from analysis.feedback import save_reviewer_feedback, get_feedback_for_document, get_feedback_statistics

from dsa.clause_graph import build_document_relationship_graph
from dsa.priority_queue import global_priority_queue

# -------------------------------------------------------------
# DIRECTORY PATHS & LOGGING CONFIGURATION
# -------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = BASE_DIR / "app.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(str(LOG_FILE), encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("clause_sense")
logger.info("Initializing Clause Sense Backend Service...")

# -------------------------------------------------------------
# OPTIONAL .ENV LOADER (Zero-dependency parser)
# -------------------------------------------------------------
def load_dotenv_safely(env_path: Path):
    if not env_path.exists():
        logger.info("No .env file found; operating in standalone local mode.")
        return {}
    loaded = {}
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip("'\"")
                    os.environ.setdefault(k, v)
                    loaded[k] = v
        logger.info(f"Loaded {len(loaded)} environment variable(s) from .env")
    except Exception as e:
        logger.warning(f"Could not parse .env file: {e}")
    return loaded

load_dotenv_safely(BASE_DIR / ".env")

# -------------------------------------------------------------
# APPLICATION INSTANCE & CORS SETUP
# -------------------------------------------------------------
app = FastAPI(
    title="Clause Sense",
    description="AI-Powered Intelligent Document Analysis System",
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Multi-Document Storage Hash Map (document_id -> Document Object)
document_store = {}

# Mount Static Files for UI
STATIC_DIR = BASE_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# -------------------------------------------------------------
# HEALTH CHECK & HOME ROUTE
# -------------------------------------------------------------
@app.get("/health")
def health_check():
    """
    Health check endpoint used by start_app.bat health loop
    and the web frontend before initiating document uploads.
    """
    return {
        "status": "ok",
        "app": "Clause Sense",
        "version": "2.1.0",
        "documents_loaded": len(document_store),
        "reminders_count": len(global_priority_queue.get_all())
    }


@app.get("/", response_class=HTMLResponse)
def home():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        response = FileResponse(index_file)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return HTMLResponse("<h1>Clause Sense — AI Document Analysis System</h1><p>Running. Version 2.1.0</p>")


# -------------------------------------------------------------
# ASK DOCUMENT (RAG + LLM SECTION)
# -------------------------------------------------------------
class QuestionRequest(BaseModel):
    question: str
    scope: Optional[str] = "all"


@app.post("/ask")
def ask_document(req: QuestionRequest):
    """
    RAG Section: Accepts questions, searches vector chunks,
    synthesizes answers, and returns exact source citations.
    """
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="Question prompt cannot be empty.")

    try:
        return global_rag_engine.answer_question(req.question.strip(), scope=req.scope)
    except Exception as e:
        logger.error(f"Error in RAG search: {e}", exc_info=True)
        return {
            "question": req.question,
            "answer": "RAG search encountered an issue processing this query. Please check your document scope.",
            "confidence": 0.5,
            "sources": []
        }


# -------------------------------------------------------------
# DOCUMENT MANAGEMENT ROUTES
# -------------------------------------------------------------
@app.get("/documents")
def list_documents():
    """Returns summary overview table of all uploaded documents."""
    docs_summary = []
    for doc_id, doc in document_store.items():
        doc_type_info = doc.get("document_type", {})
        doc_type_label = doc_type_info.get("document_type", "General Document") if isinstance(doc_type_info, dict) else str(doc_type_info)
        category_label = doc_type_info.get("category", "General Document") if isinstance(doc_type_info, dict) else "General"
        
        dates = doc.get("dates", [])
        primary_expiry = dates[0]["date"] if dates else "N/A"

        docs_summary.append({
            "document_id": doc_id,
            "filename": doc.get("filename"),
            "document_type": doc_type_label,
            "category": category_label,
            "is_legal": doc.get("is_legal", False),
            "overall_risk": doc.get("overall_risk", "low"),
            "counts": doc.get("counts", {}),
            "expiry_date": primary_expiry,
            "status": "Active"
        })
    return {
        "total_documents": len(docs_summary),
        "documents": docs_summary
    }


@app.get("/documents/{document_id}")
def get_document_details(document_id: str):
    if document_id not in document_store:
        raise HTTPException(status_code=404, detail=f"Document ID '{document_id}' not found.")
    doc = document_store[document_id]
    return {k: v for k, v in doc.items() if k != "graph_object"}


@app.delete("/documents/{document_id}")
def delete_document(document_id: str):
    if document_id in document_store:
        del document_store[document_id]
    global_priority_queue.remove_document(document_id)
    global_rag_engine.remove_document_chunks(document_id)
    logger.info(f"Document {document_id} deleted successfully.")
    return {"status": "success", "message": f"Document {document_id} removed."}


# -------------------------------------------------------------
# REMINDERS & PRIORITY QUEUE (DSA)
# -------------------------------------------------------------
@app.get("/reminders")
def get_reminders():
    reminders = global_priority_queue.get_all()
    return {
        "count": len(reminders),
        "reminders": reminders
    }


@app.post("/reminders/add")
def add_reminder(
    filename: str,
    expiry_date: str,
    priority: int = 2,
    risk_level: str = "Medium",
    notes: str = ""
):
    doc_id = f"REM_{uuid.uuid4().hex[:8]}"
    global_priority_queue.add_document(
        document_id=doc_id,
        filename=filename,
        expiry_date=expiry_date,
        priority=priority,
        risk_level=risk_level,
        notes=notes
    )
    return {"status": "success", "message": "Reminder added to Priority Queue heap."}


# -------------------------------------------------------------
# RELATIONSHIPS (DSA GRAPH)
# -------------------------------------------------------------
@app.get("/relationships/{document_id}")
def get_relationships(document_id: str):
    if document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found.")

    doc = document_store[document_id]
    graph_obj = doc.get("graph_object")

    if not graph_obj:
        return doc.get("clause_graph", {"nodes": [], "edges": []})

    graph_data = graph_obj.export_graph()
    root_id = "DOC_ROOT"
    bfs_order = graph_obj.bfs(root_id)
    dfs_order = graph_obj.dfs(root_id)

    return {
        "document_id": document_id,
        "filename": doc.get("filename"),
        "graph": graph_data,
        "inconsistencies": doc.get("inconsistencies", []),
        "dsa_traversal": {
            "bfs_order": bfs_order,
            "dfs_order": dfs_order,
            "explanation": "Breadth-First Search (BFS) traverses graph nodes level-by-level starting from the document root. Depth-First Search (DFS) explores deep paths down clause/entity chains first."
        }
    }


# -------------------------------------------------------------
# REVIEWER FEEDBACK PERSISTENCE ROUTES
# -------------------------------------------------------------
class FeedbackRequest(BaseModel):
    document_id: str
    finding_id: str
    finding_type: Optional[str] = "clause_risk"
    feedback_type: str = "correct"
    comment: Optional[str] = ""
    reviewer: Optional[str] = "Legal Reviewer"


@app.post("/feedback")
def submit_feedback(req: FeedbackRequest):
    """
    Saves reviewer feedback (Correct, Incorrect, Needs Review)
    to persistent JSON storage for explainable AI verification.
    """
    if not req.document_id or not req.finding_id:
        raise HTTPException(status_code=400, detail="Document ID and Finding ID are required.")

    record = save_reviewer_feedback(
        document_id=req.document_id,
        finding_id=req.finding_id,
        finding_type=req.finding_type,
        feedback_type=req.feedback_type,
        comment=req.comment or "",
        reviewer=req.reviewer or "Legal Reviewer"
    )

    if req.document_id in document_store:
        if "feedback" not in document_store[req.document_id]:
            document_store[req.document_id]["feedback"] = {}
        document_store[req.document_id]["feedback"][req.finding_id] = record

    return {"status": "success", "feedback": record}


@app.get("/feedback/{document_id}")
def get_document_feedback(document_id: str):
    """Retrieves all reviewer feedback records for a specific document."""
    records = get_feedback_for_document(document_id)
    return {
        "document_id": document_id,
        "count": len(records),
        "feedback": records
    }


@app.get("/feedback")
def get_all_feedback_summary():
    """Returns overall reviewer feedback statistics across all documents."""
    return get_feedback_statistics()


# -------------------------------------------------------------
# JURISDICTION-AWARE COMPLIANCE AUDIT ROUTES
# -------------------------------------------------------------
class ComplianceCheckRequest(BaseModel):
    document_id: str
    jurisdiction: Optional[str] = "India"


@app.post("/compliance/check")
def run_compliance_check(req: ComplianceCheckRequest):
    """
    Audits a document against verified statutory provisions of the selected jurisdiction
    (e.g., India, US-CA, UK-EU, International).
    """
    if req.document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found.")

    doc = document_store[req.document_id]
    clauses = doc.get("clauses", [])
    text = " ".join(c.get("text", "") for c in clauses)

    compliance_results = check_jurisdiction_compliance(
        clauses=clauses,
        full_text=text,
        jurisdiction=req.jurisdiction or "India"
    )
    doc["compliance"] = compliance_results
    return compliance_results


@app.get("/compliance/registry")
def get_compliance_registry():
    """Returns available jurisdictions and verified statutory sources."""
    summary = {}
    for code, data in LEGAL_SOURCE_REGISTRY.items():
        summary[code] = {
            "name": data["framework_name"],
            "governing_body": data["governing_body"],
            "provisions_count": len(data["rules"])
        }
    return summary


# -------------------------------------------------------------
# SAMPLE CONTRACT TEST DRIVE
# -------------------------------------------------------------
@app.get("/sample")
def analyze_sample_contract():
    sample_path = BASE_DIR.parent / "data" / "nda_sample_contract.docx"
    if not sample_path.exists():
        sample_path = BASE_DIR / "data" / "nda_sample_contract.docx"
    if not sample_path.exists():
        sample_path = BASE_DIR.parent / "data" / "sample_contract.docx"
    if not sample_path.exists():
        sample_path = BASE_DIR / "data" / "sample_contract.docx"
    
    if not sample_path.exists():
        logger.error("Sample contract file not found in any standard fixture locations.")
        raise HTTPException(status_code=404, detail="Sample contract file not found.")

    result = process_single_file(str(sample_path), sample_path.name)
    return {k: v for k, v in result.items() if k != "graph_object"}


# -------------------------------------------------------------
# MULTI-DOCUMENT UPLOAD & ANALYSIS ROUTE (DEFENSIVE ERROR HANDLING)
# -------------------------------------------------------------
MAX_FILE_SIZE = 30 * 1024 * 1024  # 30 Megabytes
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".rtf", ".odt", ".html", ".htm",
                      ".png", ".jpg", ".jpeg", ".tif", ".tiff"}


@app.post("/analyze")
async def analyze_documents(
    files: List[UploadFile] = File(...)
):
    if not files or len(files) == 0:
        raise HTTPException(status_code=400, detail="No files were uploaded. Please select at least one document.")

    processed_results = []
    errors = []

    for file in files:
        filename = file.filename or "unknown_file"
        file_ext = Path(filename).suffix.lower()

        # 1. Extension Validation
        if file_ext not in ALLOWED_EXTENSIONS:
            errors.append(f"File '{filename}' has unsupported extension '{file_ext}'. Allowed types: PDF, DOCX, TXT, MD, RTF, ODT, HTML, PNG, JPG, TIFF.")
            continue

        document_id = str(uuid.uuid4())
        saved_file = UPLOAD_DIR / f"{document_id}{file_ext}"

        # 2. File size & saving validation
        try:
            total_bytes = 0
            with open(saved_file, "wb") as buffer:
                while True:
                    chunk = await file.read(1024 * 1024)  # 1MB chunks
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > MAX_FILE_SIZE:
                        raise ValueError(f"File '{filename}' exceeds maximum allowable size limit of 30 MB.")
                    buffer.write(chunk)

            if total_bytes == 0:
                raise ValueError(f"Uploaded file '{filename}' is empty (0 bytes).")

            # 3. Process the file through the NLP pipeline
            result = process_single_file(str(saved_file), filename, document_id)
            processed_results.append({k: v for k, v in result.items() if k != "graph_object"})
            logger.info(f"Successfully processed document: {filename} (ID: {document_id})")

        except HTTPException as he:
            logger.warning(f"Processing error for '{filename}': {he.detail}")
            errors.append(f"'{filename}': {he.detail}")
            if saved_file.exists():
                try: saved_file.unlink()
                except OSError: pass
        except ValueError as ve:
            logger.warning(f"Validation error for '{filename}': {ve}")
            errors.append(f"'{filename}': {str(ve)}")
            if saved_file.exists():
                try: saved_file.unlink()
                except: pass
        except Exception as ex:
            logger.error(f"Unexpected processing error for '{filename}': {ex}", exc_info=True)
            errors.append(f"'{filename}': {str(ex)}")
            if saved_file.exists():
                try: saved_file.unlink()
                except: pass

    # If all uploads failed, return a 400 with actionable messages
    if not processed_results and errors:
        raise HTTPException(
            status_code=400,
            detail="; ".join(errors)
        )

    return {
        "status": "success",
        "total_processed": len(processed_results),
        "documents": processed_results,
        "warnings": errors if errors else []
    }


# -------------------------------------------------------------
# CORE NLP & DSA PROCESSING PIPELINE
# -------------------------------------------------------------
def process_single_file(file_path: str, filename: str, document_id: str = None) -> dict:
    if not document_id:
        document_id = str(uuid.uuid4())

    try:
        # 1. TEXT EXTRACTION (Page markers preserved)
        raw_text = extract_text(file_path)
        if not raw_text or len(raw_text.strip()) < 10:
            raise ValueError(f"No extractable text found in '{filename}'. It may be a scanned image-only PDF or empty.")

        # 2. TEXT CLEANING
        text = clean_text(raw_text)

        # 3. DOCUMENT CLASSIFICATION & CATEGORY TAXONOMY
        classification = classify_document(text)
        is_legal = classification.get("is_legal", True)

        # 4. SUMMARY & KEY HIGHLIGHTS
        summary_info = generate_summary(text, classification.get("document_type", "General Document"))

        # 5. CLAUSE SEGMENTATION & SENTENCE RISK ANALYSIS
        raw_clauses = split_into_clauses(text)
        enhanced_clauses = []
        high_count = 0
        medium_count = 0
        low_count = 0

        for c in raw_clauses:
            evaluated_clause = evaluate_clause_and_sentences_risk(c)
            risk_lvl = (evaluated_clause.get("risk_level") or "low").lower()

            if risk_lvl == "high":
                high_count += 1
            elif risk_lvl == "medium":
                medium_count += 1
            else:
                low_count += 1

            evaluated_clause["explanation"] = explain_clause(evaluated_clause)
            enhanced_clauses.append(evaluated_clause)

        # Overall Document Risk Rating
        if not is_legal:
            doc_risk = "low"
        elif high_count >= 1:
            doc_risk = "high"
        elif medium_count >= 1:
            doc_risk = "medium"
        else:
            doc_risk = "low"

        # 6. ENTITY EXTRACTION WITH OFFSETS AND CONFIDENTIAL TAGS
        entities = extract_entities_with_offsets(text)
        confidential_items_count = sum(1 for e in entities if e.get("confidential"))

        # 7. DATES, EXPIRY & DERIVED REMINDERS
        dates = find_dates(text)
        expiry_terms = detect_expiry_terms(text)
        important_terms = find_important_terms(text)
        reminders = extract_deadlines_and_reminders(document_id, filename, text, dates)

        # 8. CROSS-CLAUSE INCONSISTENCY DETECTION (DSA & NLP Rule Engine)
        inconsistencies = detect_cross_clause_inconsistencies(enhanced_clauses, text)

        # 9. JURISDICTION-AWARE REGULATORY COMPLIANCE AUDIT
        compliance_audit = check_jurisdiction_compliance(enhanced_clauses, text, "India")

        # 10. REVIEWER FEEDBACK LOOKUP (Persistent Grounding Store)
        feedback_map = get_feedback_for_document(document_id)

        # 11. BUILD RAG CHUNKS (RAG Engine)
        global_rag_engine.add_document_chunks(document_id, filename, text, enhanced_clauses)

        # 12. DSA: BUILD RELATIONSHIP GRAPH (WITH CROSS-CLAUSE CONFLICT EDGES)
        graph_obj = build_document_relationship_graph(filename, enhanced_clauses, entities, dates, inconsistencies)
        graph_data = graph_obj.export_graph()

        # 13. DSA: PRIORITY QUEUE HEAP INTEGRATION
        for r in reminders:
            p_val = 1 if r.get("urgency") == "Critical" else (2 if r.get("urgency") == "Warning" else 3)
            global_priority_queue.add_document(
                document_id=r["id"],
                filename=filename,
                expiry_date=r.get("date", "2026-12-31"),
                priority=p_val,
                risk_level=doc_risk.upper(),
                notes=r.get("notes", "")
            )

        counts = {
            "high": high_count,
            "medium": medium_count,
            "low": low_count,
            "total_clauses": len(enhanced_clauses),
            "confidential_items": confidential_items_count,
            "upcoming_deadlines": len(reminders),
            "inconsistencies_count": len(inconsistencies),
            "compliance_concerns": compliance_audit.get("concerns_flagged", 0)
        }

        result = {
            "document_id": document_id,
            "filename": filename,
            "is_legal": is_legal,
            "document_type": classification,
            "summary": summary_info.get("summary", "Summary not available."),
            "key_points": summary_info.get("key_points", []),
            "overall_risk": doc_risk,
            "counts": counts,
            "statistics": {
                "characters": len(text),
                "words": len(text.split()),
                "clauses": len(enhanced_clauses),
                "high_risk_clauses": high_count,
                "medium_risk_clauses": medium_count,
                "inconsistencies": len(inconsistencies),
                "compliance_score": compliance_audit.get("compliance_score", 100),
                "entities": len(entities),
                "dates": len(dates)
            },
            "dates": dates,
            "expiry_indicators": expiry_terms,
            "important_terms": important_terms,
            "entities": entities,
            "clauses": enhanced_clauses,
            "inconsistencies": inconsistencies,
            "compliance": compliance_audit,
            "feedback": feedback_map,
            "reminders": reminders,
            "clause_graph": graph_data,
            "graph_object": graph_obj
        }

        document_store[document_id] = result
        return result

    except ValueError as ve:
        logger.warning(f"Validation error in process_single_file: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as ex:
        logger.error(f"Fatal error in process_single_file: {ex}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Document analysis error: {str(ex)}")
