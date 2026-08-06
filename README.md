# Expense Tracker

A desktop personal-finance manager built with Python, CustomTkinter, MySQL, bcrypt, and Matplotlib.

## Features

- Secure registration and login with bcrypt password hashes
- User-scoped income and expense ledgers with add, edit, and delete actions
- Monthly category budgets with current-month spending progress
- Dashboard balance cards and a spending-category chart
- Filterable transaction reports and CSV export
- Parameterized MySQL queries, validation, and safe connection cleanup

## Setup

1. Create the database by running `database/expense_tracker.sql` in MySQL.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set `EXPENSE_DB_PASSWORD` (and optionally the other `EXPENSE_DB_*` variables) or update the local defaults in `config.py`.
4. Start the application: `python main.py`.

The default configuration expects MySQL on `localhost:3306`, database `expense_tracker`.
