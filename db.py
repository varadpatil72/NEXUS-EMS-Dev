"""Database layer for Nexus EMS (SQLite).

Kept free of any Streamlit imports so it can be unit-tested in CI and
reused outside the UI. The database location is configurable through the
NEXUS_DB_PATH environment variable so containers can mount a persistent
volume (default: ./nexus_india.db, same as before).
"""
import hashlib
import os
import sqlite3

import pandas as pd


def db_path():
    return os.environ.get("NEXUS_DB_PATH", "nexus_india.db")


def get_connection():
    return sqlite3.connect(db_path(), check_same_thread=False)


def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            emp_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL,
            salary REAL NOT NULL,
            join_date TEXT NOT NULL
        )
    ''')

    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                  ('admin', hash_password('admin123')))

    conn.commit()
    conn.close()


# --- USER AUTH & REGISTRATION ---
def register_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                  (username, hash_password(password)))
        conn.commit()
        return True, "Account created successfully! Switch to the Login tab to sign in."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose a different username."
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ? AND password = ?",
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user


# --- EMPLOYEE CRUD OPERATIONS ---
def add_employee(emp_id, name, email, department, role, salary, join_date):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (emp_id, name, email, department, role, salary, str(join_date)))
        conn.commit()
        return True, "Employee record saved successfully!"
    except sqlite3.IntegrityError:
        return False, "Error: Employee ID already exists."
    finally:
        conn.close()


def get_all_employees():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM employees", conn)
    conn.close()
    return df


def update_employee(emp_id, department, role, salary):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE employees SET department = ?, role = ?, salary = ? WHERE emp_id = ?",
              (department, role, salary, emp_id))
    conn.commit()
    conn.close()


def delete_employee(emp_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
    conn.commit()
    conn.close()
