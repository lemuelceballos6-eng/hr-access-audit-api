from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Dict, Any

from core.security import decode_token
from db.database import get_connection

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    token = credentials.credentials

    try:
        claims = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = claims.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token claims")

    return claims

def require_roles(user: Dict[str, Any], allowed: List[str]) -> None:
    if user.get("role") not in allowed:
        raise HTTPException(status_code=403, detail="Forbidden")