from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.database import get_db
from app.models.discipline import Discipline, discipline_teachers
from app.models.user import User, UserRole
from app.schemas.discipline import DisciplineCreate, DisciplineOut, DisciplineUpdate

router = APIRouter(prefix="/disciplines", tags=["disciplines"])


def _sync_teachers(db: Session, discipline: Discipline, teacher_ids: List[int]):
    """Заменяет список преподавателей дисциплины."""
    teachers = db.query(User).filter(User.id.in_(teacher_ids), User.role == UserRole.teacher).all()
    discipline.teachers = teachers


@router.get("", response_model=List[DisciplineOut])
def list_disciplines(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Discipline).all()


@router.post("", response_model=DisciplineOut, status_code=status.HTTP_201_CREATED)
def create_discipline(body: DisciplineCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    discipline = Discipline(name=body.name)
    db.add(discipline)
    db.flush()
    _sync_teachers(db, discipline, body.teacher_ids)
    db.commit()
    db.refresh(discipline)
    return discipline


@router.get("/my", response_model=List[DisciplineOut])
def my_disciplines(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == UserRole.teacher:
        return db.query(Discipline).filter(
            Discipline.teachers.any(User.id == current_user.id)
        ).all()
    return db.query(Discipline).all()


@router.get("/{discipline_id}", response_model=DisciplineOut)
def get_discipline(discipline_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    d = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Дисциплина не найдена")
    return d


@router.patch("/{discipline_id}", response_model=DisciplineOut)
def update_discipline(discipline_id: int, body: DisciplineUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    d = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Дисциплина не найдена")
    if body.name is not None:
        d.name = body.name
    if body.teacher_ids is not None:
        _sync_teachers(db, d, body.teacher_ids)
    db.commit()
    db.refresh(d)
    return d


@router.delete("/{discipline_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_discipline(discipline_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    d = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Дисциплина не найдена")
    db.delete(d)
    db.commit()
