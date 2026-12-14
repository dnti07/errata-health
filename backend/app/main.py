"""Same-origin local research service."""

import json
import os
from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import auth, outputs, records, results, schemas, views
from .contract import describe_api
from .database import initialise, record, transaction

ROOT = Path(__file__).resolve().parents[2]
API = "/api/v1"
LIMIT = 65_536


async def guard(request: Request, call_next):
    response = None
    if request.method not in {"GET", "HEAD"} and request.url.path.startswith(API):
        origin = request.headers.get("origin")
        declared = request.headers.get("content-length", "")
        if (
            origin and origin != f"{request.url.scheme}://{request.headers['host']}"
        ) or request.headers.get("sec-fetch-site") == "cross-site":
            response = JSONResponse({"detail": "Use the local application origin."}, 403)
        elif (
            not declared.isascii()
            or not declared.isdigit()
            or len(declared) > 6
            or int(declared) > LIMIT
            or "transfer-encoding" in request.headers
        ):
            response = JSONResponse({"detail": "Use a fixed-size request up to 64 KiB."}, 413)
        elif (
            declared != "0"
            and request.headers.get("content-type", "").split(";")[0].strip().lower()
            != "application/json"
        ):
            response = JSONResponse({"detail": "Send JSON."}, 415)
    if response is None:
        response = await call_next(request)
    response.headers.update(
        {
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
            "Cache-Control": "no-store",
        }
    )
    return response


def create_app(db_path: Path | None = None, demo: bool | None = None) -> FastAPI:
    path = Path(db_path or os.getenv("ERRATA_DB", "local/errata.db")).resolve()
    if demo is None:
        demo = os.getenv("ERRATA_DEMO", "1") == "1"
    mode = "demo" if demo else "password"
    limits = auth.Throttle()
    initialise(path)
    app = FastAPI(
        title="Errata Health",
        version="0.2.0",
        docs_url=None,
        redoc_url=None,
        description="Local synthetic research exercise. Use the role cookie and send the CSRF token on every subsequent write.",
    )
    app.middleware("http")(guard)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )
    router = APIRouter(prefix=API)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse(
            {"detail": "Check the required fields, types and text lengths."}, 422
        )

    @router.get("/config", response_model=outputs.Mode)
    def config():
        return {"demo": demo}

    @router.post("/login", response_model=outputs.Session)
    def login(request: Request, response: Response, data: schemas.Login):
        with transaction(path) as db:
            return auth.login(db, request, response, data, mode, limits)

    @router.get("/session", response_model=outputs.Session)
    def session(request: Request):
        with transaction(path) as db:
            return auth.authorize(db, request, mode)

    @router.post("/logout", response_model=outputs.Ended)
    def logout(request: Request, response: Response):
        with transaction(path) as db:
            user = auth.authorize(db, request, mode)
            auth.revoke(db, request)
            response.delete_cookie(auth.COOKIE, path="/api/v1")
            record(db, user["role"], "session.ended", mode)
            return {"ended": True}

    @router.get("/workspace", response_model=outputs.Workspace)
    def workspace(request: Request):
        with transaction(path) as db:
            user = auth.authorize(db, request, mode)
            return views.workspace(db, user["role"])

    @router.get("/notes/{case_id}", response_model=outputs.Note)
    def note(request: Request, case_id: str):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            row = records.get_note(db, case_id)
            record(db, "clinician", "note.read", case_id)
            return records.describe(row, records.enabled(db))

    @router.get("/notes/{case_id}/history", response_model=outputs.History)
    def history(request: Request, case_id: str):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            records.get_note(db, case_id)
            record(db, "clinician", "history.read", case_id)
            rows = db.execute(
                "SELECT version,payload,created_at FROM revisions WHERE note_id=? ORDER BY version DESC",
                (case_id,),
            )
            return {
                "revisions": [
                    {
                        "version": r["version"],
                        "at": r["created_at"],
                        "decisions": json.loads(json.loads(r["payload"])["decisions"]),
                    }
                    for r in rows
                ]
            }

    @router.put("/notes/{case_id}", response_model=outputs.Saved)
    def review(request: Request, case_id: str, data: schemas.Review):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            return records.save(db, case_id, data)

    @router.post("/notes/{case_id}/sign", response_model=outputs.Signed)
    def sign(request: Request, case_id: str, data: schemas.Attestation):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            return records.sign(db, case_id, data)

    @router.post("/requests", response_model=outputs.Created)
    def create_request(request: Request, data: schemas.Correction):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "patient")
            return records.ask(db, data)

    @router.post("/requests/{request_id}/resolve", response_model=outputs.Answered)
    def resolve(request: Request, request_id: int, data: schemas.Reply):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            if not 1 <= request_id <= 2**63 - 1:
                raise HTTPException(404, "Question unavailable.")
            return records.answer(db, request_id, data.reply)

    @router.post("/consent", response_model=outputs.Permission)
    def consent(request: Request, data: schemas.Consent):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "patient")
            return records.toggle(db, "patient", "consent", data.granted)

    @router.post("/assistance", response_model=outputs.Switch)
    def assistance(request: Request, data: schemas.Assistance):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "governance")
            return records.toggle(db, "governance", "assistance", data.enabled)

    @router.post("/results/{result_id}/advance", response_model=outputs.Changed)
    def advance(request: Request, result_id: str, data: schemas.Step):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "laboratory")
            return results.change(db, result_id, data)

    @router.post("/results/{result_id}/acknowledge", response_model=outputs.Changed)
    def acknowledge(request: Request, result_id: str, data: schemas.Version):
        with transaction(path) as db:
            auth.authorize(db, request, mode, "clinician")
            return results.change(db, result_id, data)

    app.include_router(router)
    describe_api(app, API)
    app.mount(
        "/",
        StaticFiles(directory=ROOT / "frontend" / "dist", html=True, check_dir=False),
        name="site",
    )
    return app
