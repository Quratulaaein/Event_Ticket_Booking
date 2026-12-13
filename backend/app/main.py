"""FastAPI application factory.

`create_app` wires settings, the database and the routers together so tests
can build a fully isolated app (own database, own secret) per test.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app import models  # noqa: F401  (imported so its tables register on Base.metadata)
from app.database import Base, build_session_factory
from app.errors import DomainError
from app.routers import auth, bookings, events


def create_app(
    database_url: str | None = None,
    admin_emails: set[str] | None = None,
    jwt_secret: str | None = None,
) -> FastAPI:
    defaults = Settings.from_env()
    settings = Settings(
        database_url=database_url or defaults.database_url,
        jwt_secret=jwt_secret or defaults.jwt_secret,
        admin_emails=frozenset(e.lower() for e in admin_emails) if admin_emails is not None else defaults.admin_emails,
    )

    session_factory = build_session_factory(settings.database_url)
    Base.metadata.create_all(bind=session_factory.kw["bind"])

    engine = session_factory.kw["bind"]

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield
        engine.dispose()  # close pooled connections when the app shuts down

    app = FastAPI(title="Event Ticket Booking API", version="1.0.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.session_factory = session_factory

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(DomainError)
    def handle_domain_error(_: Request, error: DomainError) -> JSONResponse:
        return JSONResponse(status_code=error.status_code, content={"detail": error.message})

    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
