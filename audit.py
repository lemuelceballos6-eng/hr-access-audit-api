from fastapi import APIRouter, Request, Depends

from db.database import get_connection
from core.authz import get_current_user, require_roles

router = APIRouter(prefix="/audit-logs", tags=["audit"])

@router.get("")
def list_logs(
    request: Request,
    limit: int = 50,
    user=Depends(get_current_user)
):
    require_roles(user, ["admin", "hr"])

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    conn.close()

    return {"items": rows}