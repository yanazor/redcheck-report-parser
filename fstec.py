from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


class VullistFormatError(ValueError):
    """Raised when the FSTEC workbook does not contain expected columns."""


def _normalize(value: object) -> str:
    return " ".join(str(value).replace("\n", " ").split()).strip().casefold()


def _find_header_row(path: Path, sheet_name: str, max_rows: int = 12) -> int:
    preview = pd.read_excel(
        path,
        sheet_name=sheet_name,
        header=None,
        nrows=max_rows,
        dtype=object,
    )

    for row_index, row in preview.iterrows():
        normalized = {_normalize(value) for value in row.tolist() if pd.notna(value)}
        if "идентификатор" in normalized:
            return int(row_index)

    raise VullistFormatError(
        "Не найдена строка заголовков с колонкой «Идентификатор»."
    )


def _pick_sheet(path: Path) -> str:
    workbook = pd.ExcelFile(path)
    if not workbook.sheet_names:
        raise VullistFormatError("В книге отсутствуют листы.")

    for sheet_name in workbook.sheet_names:
        if _normalize(sheet_name) == "уязвимости":
            return sheet_name

    for sheet_name in workbook.sheet_names:
        try:
            _find_header_row(path, sheet_name)
            return sheet_name
        except VullistFormatError:
            continue

    raise VullistFormatError(
        "Не найден лист с таблицей уязвимостей и колонкой «Идентификатор»."
    )


def load_vullist(path: str | Path) -> pd.DataFrame:
    """Load only the identifier and remediation columns from FSTEC vullist.xlsx."""

    workbook_path = Path(path).expanduser().resolve()
    if not workbook_path.is_file():
        raise FileNotFoundError(f"Файл БДУ ФСТЭК не найден: {workbook_path}")

    sheet_name = _pick_sheet(workbook_path)
    header_row = _find_header_row(workbook_path, sheet_name)

    frame = pd.read_excel(
        workbook_path,
        sheet_name=sheet_name,
        header=header_row,
        dtype=object,
    )

    normalized_columns = {_normalize(column): column for column in frame.columns}

    identifier_column = normalized_columns.get("идентификатор")
    remediation_column = normalized_columns.get("возможные меры по устранению")

    if identifier_column is None or remediation_column is None:
        raise VullistFormatError(
            "В выгрузке БДУ ФСТЭК нужны колонки «Идентификатор» "
            "и «Возможные меры по устранению»."
        )

    result = frame[[identifier_column, remediation_column]].copy()
    result.columns = ["ref_id", "Возможные меры по устранению"]

    result["ref_id"] = result["ref_id"].astype("string").str.strip()
    result = result.dropna(subset=["ref_id"])
    result = result[result["ref_id"] != ""]
    result = result.drop_duplicates(subset=["ref_id"], keep="last")
    result = result.reset_index(drop=True)

    return result


def find_default_vullist(search_paths: Iterable[str | Path]) -> Path | None:
    """Return the first existing vullist.xlsx from a list of directories/files."""

    for raw_path in search_paths:
        candidate = Path(raw_path).expanduser()
        if candidate.is_dir():
            candidate = candidate / "vullist.xlsx"
        if candidate.is_file():
            return candidate.resolve()
    return None
