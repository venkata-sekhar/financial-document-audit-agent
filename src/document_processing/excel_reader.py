from pathlib import Path
import pandas as pd


def extract_data_from_excel(file_path: str) -> dict:
    """
    Read all sheets from an Excel file and return their data.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() not in [".xlsx", ".xls"]:
        raise ValueError("The provided file is not an Excel file.")

    sheets = pd.read_excel(
        path,
        sheet_name=None,
        dtype=str
    )

    extracted_data = {}

    for sheet_name, dataframe in sheets.items():
        dataframe = dataframe.fillna("")
        extracted_data[sheet_name] = dataframe.to_dict(orient="records")

    return extracted_data