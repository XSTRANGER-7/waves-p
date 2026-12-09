"""Password hashing and opaque, revocable account sessions."""
import hashlib
import hmac
import os
import re
import secrets
import time

ACCOUNT_COOKIE = "clarivest_account"
NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{2,47}")
SESSION_SECONDS = 7 * 86400


def initialize(connection):
    connection.execute("""CREATE TABLE IF NOT EXISTS users (
                       id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL,
                       salt BLOB NOT NULL, password_hash BLOB NOT NULL)""")
    connection.execute("""CREATE TABLE IF NOT EXISTS sessions (
                       token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, expires INTEGER NOT NULL)""")
    connection.execute("""CREATE TABLE IF NOT EXISTS limits (
                       bucket TEXT NOT NULL, window INTEGER NOT NULL, uses INTEGER NOT NULL,
                       PRIMARY KEY(bucket, window))""")


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def password_hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)


def reserve(connection, bucket, maximum, interval):
    window = int(time.time()) // interval
    connection.execute("DELETE FROM limits WHERE bucket LIKE ? AND window < ?",
                       (bucket.split(":", 1)[0] + ":%", window - 1))
    row = connection.execute("""INSERT INTO limits VALUES (?, ?, 1)
                             ON CONFLICT(bucket, window) DO UPDATE SET uses=uses+1 RETURNING uses""",
                             (bucket, window)).fetchone()
    return row[0] <= maximum


def active(connection, request):
    token = request.cookies.get(ACCOUNT_COOKIE, "")
    if len(token) != 64:
        return None
    return connection.execute("""SELECT users.id, users.username FROM sessions
                              JOIN users ON sessions.user_id=users.id
                              WHERE token_hash=? AND expires>?""",
                              (digest(token), int(time.time()))).fetchone()


def new_session(connection, request, response, user_id):
    token = secrets.token_hex(32)
    timestamp = int(time.time())
    connection.execute("DELETE FROM sessions WHERE expires <= ? OR token_hash = ?",
                       (timestamp, digest(request.cookies.get(ACCOUNT_COOKIE, ""))))
    connection.execute("INSERT INTO sessions VALUES (?,?,?)",
                       (digest(token), user_id, timestamp + SESSION_SECONDS))
    response.set_cookie(ACCOUNT_COOKIE, token, httponly=True, samesite="strict",
                        secure=os.getenv("COOKIE_SECURE", "").lower() == "true",
                        max_age=SESSION_SECONDS)


def credentials_match(row, password):
    actual = password_hash(password, row["salt"] if row else bytes(16))
    return row is not None and hmac.compare_digest(actual, row["password_hash"])

