from db.database import get_connection
from core.security import hash_password

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
      id INT AUTO_INCREMENT PRIMARY KEY,
      username VARCHAR(50) NOT NULL UNIQUE,
      password_hash VARCHAR(100) NOT NULL,
      role VARCHAR(20) NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
      id INT AUTO_INCREMENT PRIMARY KEY,
      name VARCHAR(80) NOT NULL,
      department VARCHAR(50) NOT NULL,
      salary DECIMAL(12,2) NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
      id INT AUTO_INCREMENT PRIMARY KEY,
      ts_utc DATETIME NOT NULL,
      user_id INT NULL,
      username VARCHAR(50) NULL,
      role VARCHAR(20) NULL,
      action VARCHAR(20) NOT NULL,
      module VARCHAR(50) NOT NULL,
      resource_type VARCHAR(50) NOT NULL,
      resource_id VARCHAR(50) NULL,
      outcome VARCHAR(20) NOT NULL,
      risk VARCHAR(10) NOT NULL,
      ip VARCHAR(45) NULL,
      user_agent VARCHAR(255) NULL,
      INDEX idx_ts (ts_utc),
      INDEX idx_user (user_id),
      INDEX idx_risk (risk)
    );
    """)

    # Seed users (solo si no existen)
    cur.execute("SELECT COUNT(*) FROM users;")
    (count_users,) = cur.fetchone()
    if count_users == 0:
        users = [
            ("admin1", hash_password("Password123!"), "admin"),
            ("hr1", hash_password("Password123!"), "hr"),
            ("employee1", hash_password("Password123!"), "employee"),
        ]
        cur.executemany(
            "INSERT INTO users (username, password_hash, role) VALUES (%s,%s,%s);",
            users
        )

    # Seed employees
    cur.execute("SELECT COUNT(*) FROM employees;")
    (count_emp,) = cur.fetchone()
    if count_emp == 0:
        emps = [
            ("Juan Perez", "IT", 2500.00),
            ("Maria Gomez", "HR", 3200.00),
            ("Carlos Diaz", "Finance", 4100.00),
        ]
        cur.executemany(
            "INSERT INTO employees (name, department, salary) VALUES (%s,%s,%s);",
            emps
        )

    conn.commit()
    conn.close()