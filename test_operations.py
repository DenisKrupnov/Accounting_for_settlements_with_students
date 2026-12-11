"""Тесты."""
import os
import tempfile
import unittest

from db import init_db
from auth import register_user, login_user
from operations import add_operation, update_operation, delete_operation, list_operations
from analytics import get_balance, get_totals, categories_breakdown


class TestAfSwS"(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db(self.db_path)
        self.user_id = register_user("u1", "pass", self.db_path)
        add_operation(self.user_id, "2025-01-10", 100000, "income", "Зарплата", "", self.db_path)
        add_operation(self.user_id, "2025-01-11", 25000, "expense", "Продукты", "", self.db_path)
        add_operation(self.user_id, "2025-01-12", 15000, "expense", "Транспорт", "", self.db_path)

    def tearDown(self):
        os.remove(self.db_path)

    def test_login(self):
        self.assertIsNotNone(login_user("u1", "pass", self.db_path))
        self.assertIsNone(login_user("u1", "wrong", self.db_path))

    def test_balance(self):
        self.assertEqual(get_balance(self.user_id, db_path=self.db_path), 60000.0)

    def test_totals(self):
        t = get_totals(self.user_id, db_path=self.db_path)
        self.assertEqual(t["income"], 100000.0)
        self.assertEqual(t["expense"], 40000.0)
        self.assertEqual(t["balance"], 60000.0)

    def test_categories_breakdown(self):
        cats = categories_breakdown(self.user_id, "expense", db_path=self.db_path)
        self.assertEqual(cats[0]["category"], "Продукты")
        self.assertEqual(cats[0]["total"], 25000.0)
        self.assertAlmostEqual(cats[0]["share_pct"], 62.5, places=1)

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            add_operation(self.user_id, "2025-01-13", -10, "expense", "Прочее", "", self.db_path)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            add_operation(self.user_id, "13-01-2025", 100, "expense", "Прочее", "", self.db_path)

    def test_update_and_delete(self):
        op_id = add_operation(self.user_id, "2025-01-13", 500, "expense", "Кофе", "", self.db_path)
        update_operation(op_id, self.user_id, "2025-01-13", 600, "expense", "Кофе", "", self.db_path)
        rows = [r for r in list_operations(self.user_id, db_path=self.db_path) if r["id"] == op_id]
        self.assertEqual(rows[0]["amount"], 600.0)
        delete_operation(op_id, self.user_id, self.db_path)
        rows = [r for r in list_operations(self.user_id, db_path=self.db_path) if r["id"] == op_id]
        self.assertEqual(len(rows), 0)


if __name__ == "__main__":
    unittest.main()