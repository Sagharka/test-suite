from fastapi import FastAPI

from app.database import Base, engine
from app.routers import tasks

# The router imports app.models, so the Task table is already registered on Base
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task CRUD API")
app.include_router(tasks.router)
