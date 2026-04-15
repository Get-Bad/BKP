from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import attachments, auth, assignments, chat, disciplines, grades, groups, users, work_groups

# Создаём все таблицы при старте (для разработки; в продакшне используйте Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EduManager API",
    description="Система управления образовательными процессами",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(groups.router)
app.include_router(disciplines.router)
app.include_router(assignments.router)
app.include_router(work_groups.router)
app.include_router(grades.router)
app.include_router(attachments.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}
