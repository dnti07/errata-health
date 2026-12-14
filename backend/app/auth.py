"""Local research identities. No remote users, API keys or email delivery."""

import hashlib
import secrets
import time
from collections import defaultdict, deque
from sqlite3 import Connection
from threading import Lock

from fastapi import HTTPException, Request, Response

from .database import record
from .schemas import Login

COOKIE = "errata_sid"
TTL = 1800


class Throttle:
    """Single-process attempt window scoped to a local fixture role."""

    def __init__(self):
        self.queue = defaultdict(deque)
        self.lock = Lock()

    def allow(self, role: str):
        with self.lock:
            now = time.monotonic()
            queue = self.queue[role]
            while queue and queue[0] + 60 <= now:
                queue.popleft()
            if len(queue) >= 6:
                raise HTTPException(429, "Wait a minute before trying again.")
            queue.append(now)


def password_hash(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    derived = hashlib.scrypt(
        password.encode(),
        salt=bytes.fromhex(salt),
        n=2**17,
        r=8,
        p=1,
        maxmem=192 * 1024 * 1024,
    )
    return salt + "." + derived.hex()


def set_password(db: Connection, role: str, password: str):
    if not 14 <= len(password) <= 256 or password != password.strip():
        raise ValueError("Use 14 to 256 characters, without outer whitespace.")
    db.execute(
        "UPDATE identities SET secret_hash=? WHERE role=?",
        (password_hash(password), role),
    )
    db.execute("DELETE FROM sessions WHERE role=?", (role,))
    record(db, "operator", "identity.rotated", role)


def fingerprint(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def revoke(db: Connection, request: Request):
    db.execute(
        "DELETE FROM sessions WHERE token_hash=?",
        (fingerprint(request.cookies.get(COOKIE, "")),),
    )


def login(
    db: Connection,
    request: Request,
    response: Response,
    data: Login,
    mode: str,
    limits: Throttle,
) -> dict:
    if mode != "demo":
        limits.allow(data.role)
        stored = db.execute(
            "SELECT secret_hash FROM identities WHERE role=?", (data.role,)
        ).fetchone()[0]
        pw = data.password.get_secret_value() if data.password else ""
        check = password_hash(pw, stored.split(".")[0] if stored else None)
        if not stored or not secrets.compare_digest(stored, check):
            raise HTTPException(401, "Unable to sign in with this role and passphrase.")
    revoke(db, request)
    now = int(time.time())
    db.execute("DELETE FROM sessions WHERE expires_at<=?", (now,))
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(32)
    db.execute(
        "INSERT INTO sessions VALUES(?,?,?,?,?)",
        (fingerprint(token), data.role, csrf, now + TTL, mode),
    )
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        samesite="strict",
        max_age=TTL,
        path="/api/v1",
        secure=request.url.scheme == "https",
    )
    record(db, data.role, "session.created", mode)
    return {"role": data.role, "csrf": csrf}


def authorize(db: Connection, request: Request, mode: str, role: str | None = None) -> dict:
    token = fingerprint(request.cookies.get(COOKIE, ""))
    row = db.execute(
        "SELECT role,csrf FROM sessions WHERE token_hash=? AND mode=? AND expires_at>?",
        (token, mode, int(time.time())),
    ).fetchone()
    if not row:
        raise HTTPException(401, "Sign in to open this workspace.")
    if role and role != row["role"]:
        raise HTTPException(403, "This action belongs to a different role.")
    if request.method != "GET" and not secrets.compare_digest(
        request.headers.get("X-CSRF-Token", "").encode(), row["csrf"].encode()
    ):
        raise HTTPException(403, "Session check failed. Reload before trying again.")
    return dict(row)
