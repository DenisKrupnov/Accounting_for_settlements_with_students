"""Отчёты и выгрузка в CSV."""
import csv
from db import get_connection
from analytics import get_totals, categories_breakdown


def export_operations_csv(user_id: int, filename: str,
                          date_from: str = None, date_to: str = None,
                          db_path: str = "afsws.db") -> str:
    query = "SELECT op_date, op_type, category, amount, comment FROM operations WHERE user_id = ?"
    params = [user_id]
    if date_from:
        query += " AND op_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND op_date <= ?"
        params.append(date_to)
    query += " ORDER BY op_date, id"
    conn = get_connection(db_path)
    try:
        rows = conn.execute(query, params).fetchall()
    finally:
        conn.close()

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Дата", "Тип", "Категория", "Сумма", "Комментарий"])
        for r in rows:
            writer.writerow([r["op_date"], r["op_type"], r["category"],
                             f"{r['amount']:.2f}", r["comment"] or ""])
    return filename


def export_summary_csv(user_id: int, filename: str,
                       date_from: str = None, date_to: str = None,
                       db_path: str = "afsws.db") -> str:
    totals = get_totals(user_id, date_from, date_to, db_path)
    cats = categories_breakdown(user_id, "expense", date_from, date_to, db_path)
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Показатель", "Значение"])
        writer.writerow(["Доходы", f"{totals['income']:.2f}"])
        writer.writerow(["Расходы", f"{totals['expense']:.2f}"])
        writer.writerow(["Баланс", f"{totals['balance']:.2f}"])
        writer.writerow([])
        writer.writerow(["Категория расходов", "Сумма", "Доля, %"])
        for c in cats:
            writer.writerow([c["category"], f"{c['total']:.2f}", c["share_pct"]])
    return filename