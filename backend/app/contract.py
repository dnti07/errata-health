"""Add the middleware-based local cookie and CSRF guard to the public schema."""

from fastapi import FastAPI


def describe_api(app: FastAPI, prefix: str):
    spec = app.openapi()
    spec["components"]["securitySchemes"] = {
        "LocalSession": {"type": "apiKey", "in": "cookie", "name": "errata_sid"},
        "WriteToken": {"type": "apiKey", "in": "header", "name": "X-CSRF-Token"},
    }
    error_model = {
        "type": "object",
        "properties": {"detail": {"type": "string"}},
        "required": ["detail"],
    }
    errors = {
        401: "Sign in again",
        403: "Origin, role or CSRF check failed",
        404: "Object not found",
        409: "State conflict",
        413: "Body too large",
        415: "JSON required",
        422: "Invalid input",
        429: "Attempt limit reached",
    }
    for path, operations in spec["paths"].items():
        for method, detail in operations.items():
            if path == prefix + "/config":
                continue
            if path != prefix + "/login":
                detail["security"] = [
                    {"LocalSession": [], **({"WriteToken": []} if method != "get" else {})}
                ]
            for code, description in errors.items():
                if code == 429 and path != prefix + "/login":
                    continue
                if code in (413, 415, 409) and method == "get":
                    continue
                detail["responses"][str(code)] = {
                    "description": description,
                    "content": {"application/json": {"schema": error_model}},
                }
    app.openapi_schema = spec
