"""Аналитика."""
from db import get_connection


def get_balance(user_id: int, date_from: str = None, date_to: str = None,
                db_path: str = "afsws.db") -> float:
    query = """
        SELECT
            COALESCE(SUM(CASE WHEN op_type='income'  THEN amount END), 0) AS income,
            COALESCE(SUM(CASE WHEN op_type='expense' THEN amount END), 0) AS expense
        FROM operations WHERE user_id = ?
    """
    params = [user_id]
    if date_from:
        query += " AND op_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND op_date <= ?"
        params.append(date_to)
    conn = get_connection(db_path)
    try:
        row = conn.execute(query, params).fetchone()
    finally:
        conn.close()
    return round(row["income"] - row["expense"], 2)


def get_totals(user_id: int, date_from: str = None, date_to: str = None,
               db_path: str = "afsws.db") -> dict:
    query = """
        SELECT
            COALESCE(SUM(CASE WHEN op_type='income'  THEN amount END), 0) AS income,
            COALESCE(SUM(CASE WHEN op_type='expense' THEN amount END), 0) AS expense
        FROM operations WHERE user_id = ?
    """
    params = [user_id]
    if date_from:
        query += " AND op_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND op_date <= ?"
        params.append(date_to)
    conn = get_connection(db_path)
    try:
        row = conn.execute(query, params).fetchone()
    finally:
        conn.close()
    income = round(row["income"], 2)
    expense = round(row["expense"], 2)
    return {"income": income, "expense": expense, "balance": round(income - expense, 2)}


def categories_breakdown(user_id: int, op_type: str = "expense",
                         date_from: str = None, date_to: str = None,
                         db_path: str = "afsws.db") -> list:
    if op_type not in ("income", "expense"):
        raise ValueError("op_type: 'income' или 'expense'")
    query = """
        SELECT category, SUM(amount) AS total
        FROM operations
        WHERE user_id = ? AND op_type = ?
    """
    params = [user_id, op_type]
    if date_from:
        query += " AND op_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND op_date <= ?"
        params.append(date_to)
    query += " GROUP BY category ORDER BY total DESC"
    conn = get_connection(db_path)
    try:
        rows = conn.execute(query, params).fetchall()
    finally:
        conn.close()
    grand = sum(r["total"] for r in rows) or 1.0
    return [
        {"category": r["category"],
         "total": round(r["total"], 2),
         "share_pct": round(r["total"] / grand * 100, 1)}
        for r in rows
    ]