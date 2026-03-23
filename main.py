"""Contacts REST API application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from database import Base, engine
from routes import auth, contacts, users

Base.metadata.create_all(bind=engine)

# ── Rate limiter ─────────────────────────────────────────────────────────────

limiter = Limiter(
    key_func=get_remote_address, default_limits=["200/minute"]
)

# ── Application ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="Contacts API",
    description=(
        "REST API for managing contacts built with FastAPI and SQLAlchemy"
    ),
    version="2.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# ── CORS ─────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(contacts.router)

# ── Custom OpenAPI (strip 422 from selected routes) ──────────────────────────

_REMOVE_422 = {
    "/contacts/": ["get"],
    "/contacts/{contact_id}": ["get", "delete"],
}


def custom_openapi():
    """Build and cache a customised OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    for path, methods in _REMOVE_422.items():
        for method in methods:
            schema["paths"].get(path, {}).get(method, {}).get(
                "responses", {}
            ).pop("422", None)

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
