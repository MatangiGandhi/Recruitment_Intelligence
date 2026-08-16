from pathlib import Path

from pypdf import PdfReader
from docx import Document


class ResumeParserService:
    """
    Extracts raw text from PDF and DOCX resumes.
    """

    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}

    def extract_text(self, file_path):
        """
        Extract text from a PDF or DOCX resume.
        """

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"Resume file not found: {file_path}"
            )

        extension = file_path.suffix.lower()

        if extension == ".pdf":
            return self._extract_pdf_text(file_path)

        if extension == ".docx":
            return self._extract_docx_text(file_path)

        raise ValueError(
            f"Unsupported resume format: {extension}"
        )

    def _extract_pdf_text(self, file_path):
        """
        Extract text from all pages of a PDF.
        """

        reader = PdfReader(str(file_path))

        pages = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        return self._clean_text("\n".join(pages))

    def _extract_docx_text(self, file_path):
        """
        Extract text from paragraphs in a DOCX file.
        """

        document = Document(str(file_path))

        paragraphs = []

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                paragraphs.append(text)

        return self._clean_text("\n".join(paragraphs))

    def _clean_text(self, text):
        """
        Basic text cleaning.
        """

        lines = []

        for line in text.splitlines():
            line = " ".join(line.split())

            if line:
                lines.append(line)

        return "\n".join(lines)


def extract_resume_text(file_path):
    """
    Backward-compatible helper function.
    """

    service = ResumeParserService()

    return service.extract_text(file_path)