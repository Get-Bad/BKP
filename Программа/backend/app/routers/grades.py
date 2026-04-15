from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_teacher
from app.database import get_db
from app.models.assignment import Assignment
from app.models.grade import Grade
from app.models.user import User
from app.schemas.grade import GradeCreate, GradeOut, GradeUpdate

router = APIRouter(tags=["grades"])


@router.get("/assignments/{assignment_id}/grades", response_model=List[GradeOut])
def list_grades(assignment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Grade).filter(Grade.assignment_id == assignment_id).all()


@router.post("/assignments/{assignment_id}/grades", response_model=GradeOut, status_code=status.HTTP_201_CREATED)
def create_grade(assignment_id: int, body: GradeCreate, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    existing = db.query(Grade).filter(Grade.assignment_id == assignment_id, Grade.student_id == body.student_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Оценка для этого студента уже существует")
    grade = Grade(assignment_id=assignment_id, student_id=body.student_id, grade=body.grade, comment=body.comment)
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade


@router.patch("/assignments/{assignment_id}/grades/{gid}", response_model=GradeOut)
def update_grade(assignment_id: int, gid: int, body: GradeUpdate, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    grade = db.query(Grade).filter(Grade.id == gid, Grade.assignment_id == assignment_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Оценка не найдена")
    if body.grade is not None:
        grade.grade = body.grade
    if body.comment is not None:
        grade.comment = body.comment
    db.commit()
    db.refresh(grade)
    return grade


@router.delete("/assignments/{assignment_id}/grades/{gid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grade(assignment_id: int, gid: int, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    grade = db.query(Grade).filter(Grade.id == gid, Grade.assignment_id == assignment_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Оценка не найдена")
    db.delete(grade)
    db.commit()
