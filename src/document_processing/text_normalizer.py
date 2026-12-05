
import unicodedata
import re


def normalize_text(text: str) -> str:
    """
    Normalize extracted document text.
    """

    if not text:
        return ""

    # Step 1: Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Step 2: Remove unwanted control characters
    text = "".join(
        char for char in text
        if char.isprintable() or char in "\n\t"
    )

    # Step 3: Remove extra spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Step 4: Remove unnecessary blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Step 5: Remove leading and trailing spaces
    text = text.strip()

    return text
