from fastapi import APIRouter, Request, Depends

from db.database import get_connection
from core.authz import get_current_user, require_roles
from core.audit import log_event

router = APIRouter(prefix="/employees", tags=["employees"])

@router.get("/{emp_id}")
def get_employee(
    emp_id: int,
    request: Request,
    user=Depends(get_current_user)
):
    ip = request.client.host if request.client else None
    ua = request.headers.get("User-Agent")

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, name, department FROM employees WHERE id=%s", (emp_id,))
    emp = cur.fetchone()
    conn.close()

    log_event(
        user_id=user.get("user_id"),
        username=user.get("username"),
        role=user.get("role"),
        action="READ",
        module="employees",
        resource_type="profile",
        resource_id=str(emp_id),
        outcome="success" if emp else "error",
        risk="low",
        ip=ip,
        user_agent=ua,
    )

    return emp or {"detail": "Not found"}


@router.get("/{emp_id}/salary")
def get_salary(
    emp_id: int,
    request: Request,
    user=Depends(get_current_user)
):
    ip = request.client.host if request.client else None
    ua = request.headers.get("User-Agent")

    try:
        require_roles(user, ["admin", "hr"])
    except Exception:
        log_event(
            user_id=user.get("user_id"),
            username=user.get("username"),
            role=user.get("role"),
            action="READ",
            module="employees",
            resource_type="salary",
            resource_id=str(emp_id),
            outcome="denied",
            risk="high",
            ip=ip,
            user_agent=ua,
        )
        raise

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, salary FROM employees WHERE id=%s", (emp_id,))
    row = cur.fetchone()
    conn.close()

    log_event(
        user_id=user.get("user_id"),
        username=user.get("username"),
        role=user.get("role"),
        action="READ",
        module="employees",
        resource_type="salary",
        resource_id=str(emp_id),
        outcome="success" if row else "error",
        risk="low",
        ip=ip,
        user_agent=ua,
    )

    return row or {"detail": "Not found"}