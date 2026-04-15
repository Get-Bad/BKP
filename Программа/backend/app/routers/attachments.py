import os
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.attachment import Attachment
from app.models.user import User
from app.schemas.attachment import AttachmentOut

UPLOAD_DIR = "/app/uploads"
MAX_FILE_SIZE = 15 * 1024 * 1024   # 15 МБ
MAX_FILES_PER_ASSIGNMENT = 5
ALLOWED_EXTENSIONS = {".txt", ".doc", ".docx", ".pdf"}

router = APIRouter(tags=["attachments"])


@router.get("/assignments/{assignment_id}/attachments", response_model=List[AttachmentOut])
def list_attachments(
    assignment_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Attachment).filter(Attachment.assignment_id == assignment_id).all()


@router.post(
    "/assignments/{assignment_id}/attachments",
    response_model=AttachmentOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_attachment(
    assignment_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Недопустимый формат. Разрешены: .txt, .doc, .docx, .pdf",
        )

    count = db.query(Attachment).filter(Attachment.assignment_id == assignment_id).count()
    if count >= MAX_FILES_PER_ASSIGNMENT:
        raise HTTPException(status_code=400, detail="Максимум 5 файлов на задание")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Файл превышает допустимый размер 15 МБ")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    stored_name = f"{uuid.uuid4()}{ext}"
    with open(os.path.join(UPLOAD_DIR, stored_name), "wb") as f:
        f.write(content)

    attachment = Attachment(
        assignment_id=assignment_id,
        filename=stored_name,
        original_name=file.filename or stored_name,
        file_size=len(content),
        content_type=file.content_type or "application/octet-stream",
        uploaded_by=current_user.id,
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


@router.get("/attachments/{attachment_id}/file")
def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    att = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not att:
        raise HTTPException(status_code=404, detail="Файл не найден")
    file_path = os.path.join(UPLOAD_DIR, att.filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Файл не найден на диске")
    return FileResponse(path=file_path, filename=att.original_name, media_type=att.content_type)


@router.delete("/attachments/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    att = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not att:
        raise HTTPException(status_code=404, detail="Файл не найден")
    file_path = os.path.join(UPLOAD_DIR, att.filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    db.delete(att)
    db.commit()
