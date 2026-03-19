from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from db.database import get_connection
from core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginIn(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(data: LoginIn):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username=%s",
        (data.username,)
    )
    user = cur.fetchone()
    conn.close()

    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
    })
    return {"access_token": token, "token_type": "bearer"}