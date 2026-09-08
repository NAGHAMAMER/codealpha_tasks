import logging

from fastapi import APIRouter, HTTPException, Request

from schemas import ChatRequest, ChatResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    try:
        return request.app.state.matcher.match(payload.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("FAQ matching failed")
        raise HTTPException(
            status_code=503, detail="The search service is unavailable. Please try again."
        ) from exc
