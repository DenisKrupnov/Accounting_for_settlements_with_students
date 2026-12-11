"""Консольный интерфейс."""
import sys
from db import init_db
from auth import register_user, login_user
from operations import add_operation, update_operation, delete_operation, list_operations
from analytics import get_balance, get_totals, categories_breakdown
from report import export_operations_csv, export_summary_csv


def seed_demo_user():
    try:
        register_user("user", "123321")
    except Exception:
        pass


def menu():
    print("\n=== Accounting for settlements with students ===")
    print("1. Добавить операцию")
    print("2. Список операций")
    print("3. Изменить операцию")
    print("4. Удалить операцию")
    print("5. Баланс за период")
    print("6. Разбивка расходов по категориям")
    print("7. Экспорт операций в CSV")
    print("8. Экспорт сводного отчёта в CSV")
    print("0. Выход")


def main():
    init_db()
    seed_demo_user()

    print("Вход пользователя")
    username = input("Логин: ").strip()
    password = input("Пароль: ").strip()
    user_id = login_user(username, password)
    if user_id is None:
        print("Неверный логин или пароль.")
        sys.exit(1)
    print(f"Добро пожаловать, {username}!")

    while True:
        menu()
        choice = input("Выбор: ").strip()
        try:
            if choice == "1":
                date = input("Дата (YYYY-MM-DD): ").strip()
                amount = float(input("Сумма: ").replace(",", "."))
                op_type = input("Тип (income/expense): ").strip()
                category = input("Категория: ").strip()
                comment = input("Комментарий (необязательно): ").strip()
                op_id = add_operation(user_id, date, amount, op_type, category, comment)
                print(f"Операция добавлена, id={op_id}")
            elif choice == "2":
                df = input("С даты (YYYY-MM-DD, Enter — пропустить): ").strip() or None
                dt = input("По дату (YYYY-MM-DD, Enter — пропустить): ").strip() or None
                rows = list_operations(user_id, df, dt)
                print(f"{'ID':>4} {'Дата':<12} {'Тип':<8} {'Категория':<15} {'Сумма':>10}")
                for r in rows:
                    print(f"{r['id']:>4} {r['op_date']:<12} {r['op_type']:<8} "
                          f"{r['category']:<15} {r['amount']:>10.2f}")
                print(f"Всего операций: {len(rows)}")
            elif choice == "3":
                op_id = int(input("ID операции: "))
                date = input("Новая дата (YYYY-MM-DD): ").strip()
                amount = float(input("Новая сумма: ").replace(",", "."))
                op_type = input("Тип (income/expense): ").strip()
                category = input("Категория: ").strip()
                comment = input("Комментарий: ").strip()
                update_operation(op_id, user_id, date, amount, op_type, category, comment)
                print("Операция обновлена.")
            elif choice == "4":
                op_id = int(input("ID операции: "))
                delete_operation(op_id, user_id)
                print("Операция удалена.")
            elif choice == "5":
                df = input("С даты (Enter — пропустить): ").strip() or None
                dt = input("По дату (Enter — пропустить): ").strip() or None
                print(f"Баланс: {get_balance(user_id, df, dt):.2f}")
                t = get_totals(user_id, df, dt)
                print(f"Доходы: {t['income']:.2f}, расходы: {t['expense']:.2f}")
            elif choice == "6":
                df = input("С даты (Enter — пропустить): ").strip() or None
                dt = input("По дату (Enter — пропустить): ").strip() or None
                for c in categories_breakdown(user_id, "expense", df, dt):
                    print(f"{c['category']:<20} {c['total']:>10.2f}  ({c['share_pct']}%)")
            elif choice == "7":
                fname = input("Имя файла (operations.csv): ").strip() or "operations.csv"
                print(f"Сохранено: {export_operations_csv(user_id, fname)}")
            elif choice == "8":
                fname = input("Имя файла (summary.csv): ").strip() or "summary.csv"
                print(f"Сохранено: {export_summary_csv(user_id, fname)}")
            elif choice == "0":
                print("Выход.")
                break
            else:
                print("Неверный пункт меню.")
        except ValueError as e:
            print(f"Ошибка ввода: {e}")
        except Exception as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()