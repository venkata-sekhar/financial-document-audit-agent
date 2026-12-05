
from pathlib import Path
from docx import Document


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from a Word document.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() != ".docx":
        raise ValueError("The provided file is not a Word document.")

    document = Document(str(path))

    extracted_text = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            extracted_text.append(paragraph.text)

    # Extract tables
    for table in document.tables:
        for row in table.rows:
            row_data = [
                cell.text.strip()
                for cell in row.cells
            ]
            extracted_text.append(" | ".join(row_data))

    return "\n".join(extracted_text)
