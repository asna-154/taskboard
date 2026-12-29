"""TaskBoard: a small Flask app that stores tasks in PostgreSQL."""
import os
import socket
import time

import psycopg
from flask import Flask, redirect, render_template, request

app = Flask(__name__)
table_ready = False


def read_delay():
    """Read the number of seconds stored in the RESPONSE_DELAY file."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESPONSE_DELAY")
    try:
        with open(path) as f:
            return max(0.0, float(f.read().strip()))
    except (OSError, ValueError):
        return 0.0


DELAY = read_delay()


def connect():
    """Open a database connection and create the table the first time."""
    global table_ready
    conn = psycopg.connect(
        host=os.environ.get("DB_HOST", "database"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "taskboard"),
        user=os.environ.get("DB_USER", "taskboard"),
        password=os.environ.get("DB_PASSWORD", ""),
        connect_timeout=3,
    )
    if not table_ready:
        # The lock stops two pods from creating the table at the same moment
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id SERIAL PRIMARY KEY, title VARCHAR(200) NOT NULL, "
            "created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        conn.commit()
        table_ready = True
    return conn


@app.get("/")
def home():
    time.sleep(DELAY)
    tasks, error, status = [], None, 200
    try:
        with connect() as conn:
            tasks = conn.execute(
                "SELECT id, title, created_at FROM tasks ORDER BY id DESC LIMIT 50"
            ).fetchall()
    except psycopg.Error:
        app.logger.exception("Database error")
        error, status = "The database is not reachable right now.", 503
    page = render_template(
        "index.html", tasks=tasks, error=error, pod=socket.gethostname(), delay=DELAY
    )
    return page, status


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()[:200]
    if title:
        with connect() as conn:
            conn.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return redirect("/")


@app.post("/delete/<int:task_id>")
def delete(task_id):
    with connect() as conn:
        conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return redirect("/")


@app.get("/healthz")
def healthz():
    """Used by Kubernetes. It has no delay, so a slow home page never restarts pods."""
    return "ok"
