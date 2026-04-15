from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_teacher
from app.database import get_db
from app.models.assignment import Assignment
from app.models.user import User, UserRole
from app.schemas.assignment import AssignmentCreate, AssignmentOut, AssignmentStatusUpdate, AssignmentUpdate

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("", response_model=List[AssignmentOut])
def list_assignments(
    group_id: Optional[int] = Query(None),
    discipline_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Assignment)
    if group_id:
        q = q.filter(Assignment.group_id == group_id)
    if discipline_id:
        q = q.filter(Assignment.discipline_id == discipline_id)
    if current_user.role == UserRole.teacher:
        q = q.filter(Assignment.created_by == current_user.id)
    return q.all()


@router.post("", response_model=AssignmentOut, status_code=status.HTTP_201_CREATED)
def create_assignment(body: AssignmentCreate, db: Session = Depends(get_db), current_user: User = Depends(require_teacher)):
    assignment = Assignment(
        title=body.title,
        description=body.description,
        deadline=body.deadline,
        is_group=body.is_group,
        group_id=body.group_id,
        discipline_id=body.discipline_id,
        created_by=current_user.id,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.get("/{assignment_id}", response_model=AssignmentOut)
def get_assignment(assignment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    return a


@router.patch("/{assignment_id}", response_model=AssignmentOut)
def update_assignment(assignment_id: int, body: AssignmentUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_teacher)):
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    if current_user.role == UserRole.teacher and a.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Нет прав на редактирование этого задания")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(a, field, value)
    db.commit()
    db.refresh(a)
    return a


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(assignment_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_teacher)):
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    if current_user.role == UserRole.teacher and a.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Нет прав на удаление этого задания")
    db.delete(a)
    db.commit()


@router.patch("/{assignment_id}/status", response_model=AssignmentOut)
def update_status(assignment_id: int, body: AssignmentStatusUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    a.status = body.status
    db.commit()
    db.refresh(a)
    return a
