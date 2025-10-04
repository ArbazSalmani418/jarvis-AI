from flask import Flask, request, jsonify
import sqlite3
import datetime
import os
import jwt
from passlib.hash import bcrypt
import re

JWT_SECRET = os.environ.get("JWT_SECRET", "dev-secret-change-me")
DB_PATH = os.path.join(os.path.dirname(__file__), "auth.db")

app = Flask(__name__)


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
        )


def create_token(user_id: int, email: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


@app.post("/register")
def register():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400
    # Simple email format validation
    if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
        return jsonify({"error": "enter a valid email"}), 400

    password_hash = bcrypt.hash(password)
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                (email, password_hash, datetime.datetime.utcnow().isoformat()),
            )
    except sqlite3.IntegrityError:
        return jsonify({"error": "email already registered"}), 409

    return jsonify({"message": "registered"}), 201


@app.post("/login")
def login():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
        return jsonify({"error": "enter a valid email"}), 400
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
    if not row or not bcrypt.verify(password, row[1]):
        return jsonify({"error": "invalid credentials"}), 401

    token = create_token(row[0], email)
    return jsonify({"token": token})


@app.get("/me")
def me():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return jsonify({"error": "missing token"}), 401
    token = auth.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return jsonify({"error": "invalid token"}), 401
    return jsonify({"user": {"id": payload["sub"], "email": payload["email"]}})


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5001, debug=True)


