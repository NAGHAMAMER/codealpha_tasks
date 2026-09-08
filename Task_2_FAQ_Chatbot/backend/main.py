from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

from routes import router


def create_matcher():
    # Lazy imports keep API tests independent of the model and vector database.
    from services.embeddings import get_model
    from services.faq_matcher import FAQMatcher

    matcher = FAQMatcher()
    get_model()
    return matcher


def create_app(matcher_factory: Callable = create_matcher) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.matcher = await run_in_threadpool(matcher_factory)
        yield
        del app.state.matcher

    app = FastAPI(
        title="CodeAlpha FAQ Chatbot", version="0.2.0",
        description="English FAQ retrieval using local sentence embeddings and ChromaDB.",
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()
