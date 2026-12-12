
from pathlib import Path

from src.document_processing.pdf_reader import extract_text_from_pdf
from src.document_processing.excel_reader import extract_data_from_excel
from src.document_processing.docx_reader import extract_text_from_docx
from src.document_processing.text_normalizer import normalize_text


def extract_text_from_txt(file_path: str) -> str:
    """
    Read text from a plain text file.
    """

    return Path(file_path).read_text(encoding="utf-8")


def read_document(file_path: str):
    """
    Automatically select the correct reader
    based on the document extension.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    elif extension in [".xlsx", ".xls"]:
        return extract_data_from_excel(file_path)

    elif extension == ".docx":
        return extract_text_from_docx(file_path)

    elif extension == ".txt":
        return extract_text_from_txt(file_path)

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )


def read_document_as_text(file_path: str) -> str:
    """
    Read any supported financial document
    and return normalized text.
    """

    data = read_document(file_path)

    # PDF, DOCX and TXT return strings
    if isinstance(data, str):
        text = data

    # Convert Excel dictionaries into readable text
    elif isinstance(data, dict):
        extracted_lines = []

        for sheet_name, rows in data.items():
            extracted_lines.append(f"Sheet: {sheet_name}")

            for row in rows:
                row_text = " | ".join(
                    f"{key}: {value}"
                    for key, value in row.items()
                    if str(value).strip()
                )

                if row_text:
                    extracted_lines.append(row_text)

        text = "\n".join(extracted_lines)

    else:
        raise TypeError("Unsupported document data type.")

    return normalize_text(text)
