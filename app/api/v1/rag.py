import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.rag.exceptions import RAGError
from app.rag.rag_service import RAGService
from app.schemas.rag import (
    RAGIngestResponse,
    RAGIngestTextRequest,
    RAGSearchRequest,
    RAGSearchResponse,
    RAGSearchResultItem,
    RAGStatsResponse,
)

router = APIRouter(prefix="/rag", tags=["RAG"])


def get_rag_service() -> RAGService:
    return RAGService()


def _metadata_from_request(
    *,
    subtopic_id: int | None,
    topic_id: int | None,
    area_id: int | None,
    title: str | None,
) -> dict:
    meta: dict = {}
    if subtopic_id is not None:
        meta["subtopic_id"] = subtopic_id
    if topic_id is not None:
        meta["topic_id"] = topic_id
    if area_id is not None:
        meta["area_id"] = area_id
    if title:
        meta["title"] = title
    return meta


@router.post(
    "/ingest/text",
    response_model=RAGIngestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Indexar texto plano en ChromaDB",
)
def ingest_text(
    payload: RAGIngestTextRequest,
    service: RAGService = Depends(get_rag_service),
) -> RAGIngestResponse:
    try:
        metadata = _metadata_from_request(
            subtopic_id=payload.subtopic_id,
            topic_id=payload.topic_id,
            area_id=payload.area_id,
            title=payload.title,
        )
        result = service.ingest_text(
            payload.text,
            source=payload.source,
            metadata=metadata,
        )
        return RAGIngestResponse(
            source=result.source,
            chunks_indexed=result.chunks_indexed,
            chunk_ids=result.chunk_ids,
        )
    except RAGError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=exc.message) from exc


@router.post(
    "/ingest/file",
    response_model=RAGIngestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Indexar archivo (PDF, TXT, MD) en ChromaDB",
)
async def ingest_file(
    file: UploadFile = File(...),
    subtopic_id: int | None = Form(default=None),
    topic_id: int | None = Form(default=None),
    area_id: int | None = Form(default=None),
    title: str | None = Form(default=None),
    service: RAGService = Depends(get_rag_service),
) -> RAGIngestResponse:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".md", ".pdf"}:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"Unsupported format: {suffix}")

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        metadata = _metadata_from_request(
            subtopic_id=subtopic_id,
            topic_id=topic_id,
            area_id=area_id,
            title=title or file.filename,
        )
        result = service.ingest_file(tmp_path, metadata=metadata)
        Path(tmp_path).unlink(missing_ok=True)
        return RAGIngestResponse(
            source=result.source,
            chunks_indexed=result.chunks_indexed,
            chunk_ids=result.chunk_ids,
        )
    except RAGError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=exc.message) from exc


@router.post(
    "/search",
    response_model=RAGSearchResponse,
    summary="Búsqueda vectorial en la base de conocimiento",
)
def search_knowledge(
    payload: RAGSearchRequest,
    service: RAGService = Depends(get_rag_service),
) -> RAGSearchResponse:
    results = service.search(
        payload.query,
        top_k=payload.top_k,
        subtopic_id=payload.subtopic_id,
        topic_id=payload.topic_id,
        area_id=payload.area_id,
    )
    return RAGSearchResponse(
        query=payload.query,
        results=[
            RAGSearchResultItem(
                id=item.id,
                text=item.text,
                score=item.score,
                metadata=item.metadata,
            )
            for item in results
        ],
    )


@router.get(
    "/stats",
    response_model=RAGStatsResponse,
    summary="Estadísticas de la colección ChromaDB",
)
def rag_stats(service: RAGService = Depends(get_rag_service)) -> RAGStatsResponse:
    data = service.stats()
    return RAGStatsResponse(**data)
