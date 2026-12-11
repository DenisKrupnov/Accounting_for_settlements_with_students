"""Финансовые операции."""
from datetime import datetime
from db import get_connection

VALID_TYPES = ("income", "expense")


def _validate(op_date: str, amount: float, op_type: str, category: str) -> None:
    try:
        datetime.strptime(op_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Дата должна быть в формате YYYY-MM-DD")
    if amount <= 0:
        raise ValueError("Сумма должна быть положительной")
    if op_type not in VALID_TYPES:
        raise ValueError("Тип операции: 'income' или 'expense'")
    if not category.strip():
        raise ValueError("Категория не может быть пустой")


def add_operation(user_id: int, op_date: str, amount: float, op_type: str,
                  category: str, comment: str = "", db_path: str = "afsws.db") -> int:
    _validate(op_date, amount, op_type, category)
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO operations (user_id, op_date, amount, op_type, category, comment) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, op_date, float(amount), op_type, category.strip(), comment.strip()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_operation(op_id: int, user_id: int, op_date: str, amount: float,
                     op_type: str, category: str, comment: str = "",
                     db_path: str = "afsws.db") -> None:
    _validate(op_date, amount, op_type, category)
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE operations SET op_date=?, amount=?, op_type=?, category=?, comment=? "
            "WHERE id=? AND user_id=?",
            (op_date, float(amount), op_type, category.strip(),
             comment.strip(), op_id, user_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_operation(op_id: int, user_id: int, db_path: str = "afsws.db") -> None:
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM operations WHERE id=? AND user_id=?", (op_id, user_id))
        conn.commit()
    finally:
        conn.close()


def list_operations(user_id: int, date_from: str = None, date_to: str = None,
                    category: str = None, db_path: str = "afsws.db") -> list:
    query = "SELECT * FROM operations WHERE user_id = ?"
    params = [user_id]
    if date_from:
        query += " AND op_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND op_date <= ?"
        params.append(date_to)
    if category:
        query += " AND category = ?"
        params.append(category)
    query += " ORDER BY op_date DESC, id DESC"
    conn = get_connection(db_path)
    try:
        return conn.execute(query, params).fetchall()
    finally:
        conn.close()