from __future__ import annotations

from uuid import UUID

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    status,
)
from fastapi.responses import FileResponse

from backend.schemas import (
    GenerationRequest,
    GenerationResponse,
)
from backend.services.music_service import (
    MusicGenerationService,
)


router = APIRouter(
    prefix="/api",
    tags=["music-generation"],
)


def get_music_service(
    request: Request,
) -> MusicGenerationService:
    return request.app.state.music_service


@router.post(
    "/generations",
    response_model=GenerationResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_music(
    payload: GenerationRequest,
    request: Request,
) -> GenerationResponse:
    service = get_music_service(request)

    try:
        return service.generate(payload)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.get(
    "/generations/{generation_id}/midi",
    response_class=FileResponse,
)
def download_midi(
    generation_id: UUID,
    request: Request,
) -> FileResponse:
    service = get_music_service(request)

    file_path = service.get_output_file(
        generation_id,
        "midi",
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated MIDI file was not found.",
        )

    return FileResponse(
        path=file_path,
        media_type="audio/midi",
        filename=(
            f"echoes-of-hellas-"
            f"{generation_id.hex}.mid"
        ),
    )


@router.get(
    "/generations/{generation_id}/json",
    response_class=FileResponse,
)
def download_json(
    generation_id: UUID,
    request: Request,
) -> FileResponse:
    service = get_music_service(request)

    file_path = service.get_output_file(
        generation_id,
        "json",
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated JSON file was not found.",
        )

    return FileResponse(
        path=file_path,
        media_type="application/json",
        filename=(
            f"echoes-of-hellas-"
            f"{generation_id.hex}.json"
        ),
    )