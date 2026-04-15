from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_teacher
from app.database import get_db
from app.models.assignment import Assignment
from app.models.user import User
from app.models.work_group import WGMember, WorkGroup
from app.schemas.work_group import MemberAdd, WGMemberOut, WorkGroupCreate, WorkGroupOut, WorkGroupUpdate

router = APIRouter(tags=["work_groups"])


def _get_assignment_or_404(assignment_id: int, db: Session) -> Assignment:
    a = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    return a


def _get_work_group_or_404(assignment_id: int, gid: int, db: Session) -> WorkGroup:
    wg = db.query(WorkGroup).filter(WorkGroup.id == gid, WorkGroup.assignment_id == assignment_id).first()
    if not wg:
        raise HTTPException(status_code=404, detail="Рабочая группа не найдена")
    return wg


@router.get("/assignments/{assignment_id}/groups", response_model=List[WorkGroupOut])
def list_work_groups(assignment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    _get_assignment_or_404(assignment_id, db)
    return db.query(WorkGroup).filter(WorkGroup.assignment_id == assignment_id).all()


@router.post("/assignments/{assignment_id}/groups", response_model=WorkGroupOut, status_code=status.HTTP_201_CREATED)
def create_work_group(assignment_id: int, body: WorkGroupCreate, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    _get_assignment_or_404(assignment_id, db)
    wg = WorkGroup(assignment_id=assignment_id, name=body.name)
    db.add(wg)
    db.commit()
    db.refresh(wg)
    return wg


@router.patch("/assignments/{assignment_id}/groups/{gid}", response_model=WorkGroupOut)
def update_work_group(assignment_id: int, gid: int, body: WorkGroupUpdate, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    wg = _get_work_group_or_404(assignment_id, gid, db)
    if body.name is not None:
        wg.name = body.name
    db.commit()
    db.refresh(wg)
    return wg


@router.delete("/assignments/{assignment_id}/groups/{gid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_group(assignment_id: int, gid: int, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    wg = _get_work_group_or_404(assignment_id, gid, db)
    db.delete(wg)
    db.commit()


@router.get("/assignments/{assignment_id}/groups/{gid}/members", response_model=List[WGMemberOut])
def list_members(assignment_id: int, gid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    wg = _get_work_group_or_404(assignment_id, gid, db)
    return wg.members


@router.post("/assignments/{assignment_id}/groups/{gid}/members", response_model=WGMemberOut, status_code=status.HTTP_201_CREATED)
def add_member(assignment_id: int, gid: int, body: MemberAdd, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    wg = _get_work_group_or_404(assignment_id, gid, db)
    existing = db.query(WGMember).filter(WGMember.work_group_id == gid, WGMember.user_id == body.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Пользователь уже в группе")
    member = WGMember(work_group_id=gid, user_id=body.user_id)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.delete("/assignments/{assignment_id}/groups/{gid}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(assignment_id: int, gid: int, user_id: int, db: Session = Depends(get_db), _: User = Depends(require_teacher)):
    member = db.query(WGMember).filter(WGMember.work_group_id == gid, WGMember.user_id == user_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Участник не найден")
    db.delete(member)
    db.commit()
