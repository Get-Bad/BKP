from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import decode_token
from app.database import SessionLocal, get_db
from app.models.message import Message
from app.models.user import User
from app.models.work_group import WGMember, WorkGroup
from app.schemas.message import MessageOut
from app.websocket.manager import manager

router = APIRouter(tags=["chat"])


# ─── REST: история сообщений ────────────────────────────────────────────────

@router.get("/chat/{user_id}/messages", response_model=List[MessageOut])
def get_personal_messages(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    messages = db.query(Message).filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at).all()
    return messages


@router.get("/groups/{gid}/messages", response_model=List[MessageOut])
def get_group_messages(gid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    wg = db.query(WorkGroup).filter(WorkGroup.id == gid).first()
    if not wg:
        raise HTTPException(status_code=404, detail="Рабочая группа не найдена")
    return db.query(Message).filter(Message.work_group_id == gid).order_by(Message.created_at).all()


# ─── WebSocket: личный чат ───────────────────────────────────────────────────

@router.websocket("/ws/chat/{other_user_id}")
async def ws_personal_chat(ws: WebSocket, other_user_id: int, token: str):
    user_id = decode_token(token)
    if not user_id:
        await ws.close(code=4001)
        return

    await manager.connect_personal(ws, user_id, other_user_id)
    db = SessionLocal()
    try:
        while True:
            text = await ws.receive_text()
            if not text.strip():
                continue
            msg = Message(
                sender_id=user_id,
                receiver_id=other_user_id,
                content=text,
                created_at=datetime.utcnow(),
            )
            db.add(msg)
            db.commit()
            db.refresh(msg)
            sender = db.query(User).filter(User.id == user_id).first()
            payload = {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "receiver_id": msg.receiver_id,
                "content": msg.content,
                "created_at": msg.created_at.isoformat(),
                "sender": {"id": sender.id, "full_name": sender.full_name, "email": sender.email, "role": sender.role} if sender else None,
            }
            await manager.broadcast_personal(user_id, other_user_id, payload)
    except WebSocketDisconnect:
        manager.disconnect_personal(ws, user_id, other_user_id)
    finally:
        db.close()


# ─── WebSocket: групповой чат ────────────────────────────────────────────────

@router.websocket("/ws/groups/{gid}/chat")
async def ws_group_chat(ws: WebSocket, gid: int, token: str):
    user_id = decode_token(token)
    if not user_id:
        await ws.close(code=4001)
        return

    db = SessionLocal()
    try:
        member = db.query(WGMember).filter(WGMember.work_group_id == gid, WGMember.user_id == user_id).first()
        if not member:
            await ws.close(code=4003)
            return

        await manager.connect_group(ws, gid)
        while True:
            text = await ws.receive_text()
            if not text.strip():
                continue
            msg = Message(
                sender_id=user_id,
                work_group_id=gid,
                content=text,
                created_at=datetime.utcnow(),
            )
            db.add(msg)
            db.commit()
            db.refresh(msg)
            sender = db.query(User).filter(User.id == user_id).first()
            payload = {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "work_group_id": msg.work_group_id,
                "content": msg.content,
                "created_at": msg.created_at.isoformat(),
                "sender": {"id": sender.id, "full_name": sender.full_name, "email": sender.email, "role": sender.role} if sender else None,
            }
            await manager.broadcast_group(gid, payload)
    except WebSocketDisconnect:
        manager.disconnect_group(ws, gid)
    finally:
        db.close()
