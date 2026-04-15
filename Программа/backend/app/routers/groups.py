from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.database import get_db
from app.models.discipline import Discipline
from app.models.study_group import StudyGroup, group_members
from app.models.user import User, UserRole
from app.schemas.study_group import StudyGroupCreate, StudyGroupOut, StudyGroupUpdate, TeacherUpdate
from app.schemas.user import UserShort

router = APIRouter(prefix="/groups", tags=["groups"])


def _sync_disciplines(db: Session, group: StudyGroup, discipline_ids: List[int]):
    """Заменяет список дисциплин группы."""
    discs = db.query(Discipline).filter(Discipline.id.in_(discipline_ids)).all()
    group.disciplines = discs


@router.get("", response_model=List[StudyGroupOut])
def list_groups(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(StudyGroup).all()


@router.post("", response_model=StudyGroupOut, status_code=status.HTTP_201_CREATED)
def create_group(body: StudyGroupCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    group = StudyGroup(name=body.name, course=body.course, teacher_id=body.teacher_id)
    db.add(group)
    db.flush()
    _sync_disciplines(db, group, body.discipline_ids)
    db.commit()
    db.refresh(group)
    return group


@router.get("/my", response_model=List[StudyGroupOut])
def my_groups(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == UserRole.teacher:
        # Группы, у которых есть хотя бы одна дисциплина, которую ведёт этот преподаватель
        return db.query(StudyGroup).filter(
            StudyGroup.disciplines.any(
                Discipline.teachers.any(User.id == current_user.id)
            )
        ).all()
    # Студент — группы, в которых он состоит
    return db.query(StudyGroup).join(group_members).filter(group_members.c.user_id == current_user.id).all()


@router.get("/{group_id}", response_model=StudyGroupOut)
def get_group(group_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    return group


@router.patch("/{group_id}", response_model=StudyGroupOut)
def update_group(group_id: int, body: StudyGroupUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    if body.name is not None:
        group.name = body.name
    if body.course is not None:
        group.course = body.course
    if body.teacher_id is not None:
        group.teacher_id = body.teacher_id
    if body.discipline_ids is not None:
        _sync_disciplines(db, group, body.discipline_ids)
    db.commit()
    db.refresh(group)
    return group


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    db.delete(group)
    db.commit()


@router.patch("/{group_id}/teacher", response_model=StudyGroupOut)
def set_teacher(group_id: int, body: TeacherUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    group.teacher_id = body.teacher_id
    db.commit()
    db.refresh(group)
    return group


@router.get("/{group_id}/students", response_model=List[UserShort])
def get_students(group_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    return db.query(User).join(group_members).filter(
        group_members.c.group_id == group_id,
        User.role == UserRole.student,
    ).all()


@router.post("/{group_id}/students/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def add_student(group_id: int, user_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    db.execute(group_members.insert().values(group_id=group_id, user_id=user_id))
    db.commit()


@router.delete("/{group_id}/students/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_student(group_id: int, user_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    db.execute(group_members.delete().where(
        (group_members.c.group_id == group_id) & (group_members.c.user_id == user_id)
    ))
    db.commit()
