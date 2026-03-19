from fastapi import FastAPI
from core.init_db import init_db
from routers.auth import router as auth_router
from routers.employees import router as employees_router
from routers.audit import router as audit_router

app = FastAPI(title="HR Audit API v2")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth_router)
app.include_router(employees_router)
app.include_router(audit_router)