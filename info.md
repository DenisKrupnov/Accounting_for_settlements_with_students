// Accounting for settlements with students
Консольное приложение для учёта доходов и расходов с возможностью выгрузки в CSV.

// Возможности
- Регистрация и аутентификация пользователя;
- Добавление, редактирование и удаление операций;
- Расчёт доходов и расходов за период;
- Аналитика;
- Выгрузка отчёта в CSV;
- Валидация ввода и параметризованные SQL-запросы).

// Стек
- Python 3.9+
- SQLite3 (встроенная)
- Стандартная библиотека: `sqlite3`, `hashlib`, `secrets`, `csv`, `datetime`

// Установка и запуск
git clone https://github.com/DenisKrupnov/Accounting_for_settlements_with_students.git
cd Accounting_for_settlements_with_students
python main.py