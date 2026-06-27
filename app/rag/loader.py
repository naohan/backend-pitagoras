from dataclasses import dataclass
from pathlib import Path

from app.rag.exceptions import DocumentLoadError, UnsupportedFormatError

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}


@dataclass
class LoadedDocument:
    text: str
    source: str
    source_type: str
    metadata: dict


class DocumentLoader:
    """Carga texto desde archivos o cadenas planas."""

    def load_text(self, text: str, *, source: str = "inline", metadata: dict | None = None) -> LoadedDocument:
        return LoadedDocument(
            text=text.strip(),
            source=source,
            source_type="text",
            metadata=metadata or {},
        )

    def load_file(self, file_path: str | Path, metadata: dict | None = None) -> LoadedDocument:
        path = Path(file_path)
        if not path.exists():
            raise DocumentLoadError(str(path), "file not found")

        extension = path.suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            raise UnsupportedFormatError(extension)

        if extension in {".txt", ".md"}:
            text = path.read_text(encoding="utf-8")
        elif extension == ".pdf":
            text = self._load_pdf(path)
        else:
            raise UnsupportedFormatError(extension)

        return LoadedDocument(
            text=text.strip(),
            source=str(path),
            source_type=extension.lstrip("."),
            metadata={**(metadata or {}), "filename": path.name},
        )

    def _load_pdf(self, path: Path) -> str:
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise DocumentLoadError(str(path), "pypdf is not installed") from exc

        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        if not text:
            raise DocumentLoadError(str(path), "no extractable text in PDF")
        return text
