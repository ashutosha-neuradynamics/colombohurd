from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
import hashlib
import uuid

from app.database import get_db
from app.repositories import CaseRepository, DocumentRepository
from app.models import Case
from app.config import settings

router = APIRouter(prefix="/api/cases", tags=["documents"])


@router.post("/{case_id}/documents")
async def upload_document(
    case_id: int,
    file: UploadFile = File(...),
    category: str = None,
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    os.makedirs(settings.document_storage_path, exist_ok=True)
    
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.document_storage_path, unique_filename)
    
    content = await file.read()
    file_size = len(content)
    
    checksum = hashlib.md5(content).hexdigest()
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    doc_repo = DocumentRepository(db)
    document = doc_repo.create_document(
        case_id=case_id,
        filename=file.filename,
        content_type=file.content_type,
        file_size=file_size,
        file_path=file_path,
        category=category,
        checksum=checksum
    )
    
    return {
        "id": document.id,
        "filename": document.filename,
        "category": document.category,
        "file_size": document.file_size,
        "uploaded_at": document.uploaded_at.isoformat()
    }


@router.get("/{case_id}/documents")
async def list_documents(
    case_id: int,
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    doc_repo = DocumentRepository(db)
    documents = doc_repo.get_documents(case_id)
    
    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "category": doc.category,
            "file_size": doc.file_size,
            "uploaded_at": doc.uploaded_at.isoformat()
        }
        for doc in documents
    ]

