from email import policy
from email.parser import BytesParser
from io import BytesIO

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy.orm import selectinload

from app.db.session import Base, SessionLocal, engine
from app.models.complaint import AIResult, Complaint
from app.schemas.complaint import AIResultRead, ChatRequest, ChatResponse, ComplaintRead, ComplaintSaveRequest, ComplaintState, ComplaintWithAIResult
from app.services.graph import build_graph

router = APIRouter()
workflow = build_graph()
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _read_upload_content(filename: str, data: bytes) -> str:
    lowered_name = filename.lower()
    if lowered_name.endswith('.eml'):
        message = BytesParser(policy=policy.default).parsebytes(data)
        parts = [message.get('subject', ''), message.get_body(preferencelist=('plain',)).get_content() if message.get_body(preferencelist=('plain',)) else '', message.as_string()]
        return '\n'.join(part for part in parts if part).strip()
    if lowered_name.endswith('.pdf'):
        try:
            from pypdf import PdfReader

            reader = PdfReader(BytesIO(data))
            return '\n'.join(page.extract_text() or '' for page in reader.pages).strip()
        except Exception:
            return data.decode('utf-8', errors='ignore').strip()
    return data.decode('utf-8', errors='ignore').strip()


def _persist_complaint_state(db: Session, state: ComplaintState, complaint: Complaint | None = None) -> Complaint:
    if complaint is None:
        complaint = Complaint(
            customer_name=state.customer_name,
            product_name=state.product_name,
            strength=state.product_strength,
            batch_number=state.batch_number,
            manufacturing_date=state.manufacturing_date,
            expiry_date=state.expiry_date,
            quantity=state.affected_quantity,
            description=state.complaint_description,
            status=state.status,
        )
        db.add(complaint)
        db.flush()
    else:
        complaint.customer_name = state.customer_name
        complaint.product_name = state.product_name
        complaint.strength = state.product_strength
        complaint.batch_number = state.batch_number
        complaint.manufacturing_date = state.manufacturing_date
        complaint.expiry_date = state.expiry_date
        complaint.quantity = state.affected_quantity
        complaint.description = state.complaint_description
        complaint.status = state.status

    if complaint.ai_result is None:
        complaint.ai_result = AIResult(
            complaint_id=complaint.id,
            summary=state.summary,
            severity=state.severity,
            risk_level=state.risk_level,
            next_action=state.next_action,
            recommendation=state.recommendation,
            root_cause=state.root_cause,
        )
        db.add(complaint.ai_result)
    else:
        complaint.ai_result.summary = state.summary
        complaint.ai_result.severity = state.severity
        complaint.ai_result.risk_level = state.risk_level
        complaint.ai_result.next_action = state.next_action
        complaint.ai_result.recommendation = state.recommendation
        complaint.ai_result.root_cause = state.root_cause

    db.commit()
    db.refresh(complaint)
    db.refresh(complaint.ai_result)
    return complaint


@router.post('/chat', response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    result = workflow.invoke({'input_text': payload.message, 'mode': 'extract'})
    updated = ComplaintState(**result)
    return ChatResponse(state=updated, assistant_message='Complaint state processed successfully.')


@router.post('/upload', response_model=ChatResponse)
async def upload(file: UploadFile = File(...)) -> ChatResponse:
    content = await file.read()
    raw_text = _read_upload_content(file.filename or 'uploaded file', content) or (file.filename or 'uploaded file')
    state = workflow.invoke({'input_text': raw_text, 'mode': 'upload'})
    updated = ComplaintState(**state)
    return ChatResponse(state=updated, assistant_message='Document extracted and complaint state updated.')


@router.post('/complaints', response_model=ComplaintWithAIResult)
def create_complaint(payload: ComplaintSaveRequest, db: Session = Depends(get_db)) -> Complaint:
    complaint = _persist_complaint_state(db, payload.state)
    return db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint.id).one()


@router.put('/complaints/{complaint_id}', response_model=ComplaintWithAIResult)
def update_complaint(complaint_id: int, payload: ComplaintSaveRequest, db: Session = Depends(get_db)) -> Complaint:
    complaint = db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint_id).one_or_none()
    if not complaint:
        raise HTTPException(status_code=404, detail='Complaint not found')
    complaint = _persist_complaint_state(db, payload.state, complaint)
    return db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint.id).one()


@router.get('/complaints', response_model=list[ComplaintWithAIResult])
def list_complaints(db: Session = Depends(get_db)) -> list[Complaint]:
    return db.query(Complaint).options(selectinload(Complaint.ai_result)).order_by(Complaint.id.desc()).all()


@router.get('/complaints/{complaint_id}', response_model=ComplaintWithAIResult)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)) -> Complaint:
    complaint = db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint_id).one_or_none()
    if not complaint:
        raise HTTPException(status_code=404, detail='Complaint not found')
    return complaint


@router.delete('/complaints/{complaint_id}')
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)) -> dict[str, str]:
    complaint = db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint_id).one_or_none()
    if not complaint:
        raise HTTPException(status_code=404, detail='Complaint not found')
    if complaint.ai_result is not None:
        db.delete(complaint.ai_result)
    db.delete(complaint)
    db.commit()
    return {'status': 'deleted'}


def _form_state(
    customer_name: str = Form(''),
    product_name: str = Form(''),
    product_strength: str = Form(''),
    batch_number: str = Form(''),
    manufacturing_date: str = Form(''),
    expiry_date: str = Form(''),
    affected_quantity: str = Form(''),
    complaint_category: str = Form(''),
    complaint_description: str = Form(''),
    status: str = Form('Draft'),
    severity: str = Form('Minor'),
    risk_level: str = Form('Low'),
    next_action: str = Form(''),
    recommendation: str = Form(''),
    root_cause: str = Form(''),
    summary: str = Form(''),
    completeness_score: int = Form(0),
    duplicate_match: str = Form(''),
) -> ComplaintState:
    return ComplaintState(
        customer_name=customer_name,
        product_name=product_name,
        product_strength=product_strength,
        batch_number=batch_number,
        manufacturing_date=manufacturing_date,
        expiry_date=expiry_date,
        affected_quantity=affected_quantity,
        complaint_category=complaint_category,
        complaint_description=complaint_description,
        status=status,
        severity=severity,
        risk_level=risk_level,
        next_action=next_action,
        recommendation=recommendation,
        root_cause=root_cause,
        summary=summary,
        completeness_score=completeness_score,
        duplicate_match=duplicate_match,
    )


@router.post('/admin/complaints')
def admin_create_complaint(
    state: ComplaintState = Depends(_form_state),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    _persist_complaint_state(db, state)
    return RedirectResponse(url='/admin', status_code=303)


@router.post('/admin/complaints/{complaint_id}/update')
def admin_update_complaint(
    complaint_id: int,
    state: ComplaintState = Depends(_form_state),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    complaint = db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint_id).one_or_none()
    if not complaint:
        raise HTTPException(status_code=404, detail='Complaint not found')
    _persist_complaint_state(db, state, complaint)
    return RedirectResponse(url='/admin', status_code=303)


@router.post('/admin/complaints/{complaint_id}/delete')
def admin_delete_complaint(complaint_id: int, db: Session = Depends(get_db)) -> RedirectResponse:
    complaint = db.query(Complaint).options(selectinload(Complaint.ai_result)).filter(Complaint.id == complaint_id).one_or_none()
    if not complaint:
        raise HTTPException(status_code=404, detail='Complaint not found')
    if complaint.ai_result is not None:
        db.delete(complaint.ai_result)
    db.delete(complaint)
    db.commit()
    return RedirectResponse(url='/admin', status_code=303)
