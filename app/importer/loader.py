"""은행 거래 내역 파일 가져오기."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import BinaryIO

import pandas as pd

REQUIRED_COLUMNS = ["date", "description", "amount"]

COLUMN_ALIASES = {
    "date": [
        "date",
        "거래일",
        "거래일시",
        "날짜",
        "일자",
        "거래일자",
    ],
    "description": [
        "description",
        "적요",
        "거래내용",
        "내용",
        "가맹점명",
        "거래점",
    ],
    "amount": [
        "amount",
        "거래금액",
        "금액",
    ],
    "deposit": [
        "입금액",
        "입금",
        "입금금액",
    ],
    "withdrawal": [
        "출금액",
        "출금",
        "출금금액",
    ],
    "memo": [
        "memo",
        "메모",
        "비고",
    ],
}


def _clean_amount(value) -> int:
    """금액 문자열을 정수로 변환한다."""

    if pd.isna(value) or str(value).strip() == "":
        return 0

    text = str(value).strip().replace(" ", "").replace("−", "-").removesuffix("원")
    text = text.removeprefix("₩")
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1].removesuffix("원")
    match = re.fullmatch(r"([+-]?)₩?(\d+|\d{1,3}(?:,\d{3})+)(?:\.0+)?", text)
    if not match:
        raise ValueError("금액 형식이 올바르지 않습니다.")
    amount = int(match[1] + match[2].replace(",", ""))
    if abs(amount) > 2**63 - 1:
        raise ValueError("금액이 SQLite 정수 범위를 초과했습니다.")
    return amount


def _amounts(column: pd.Series) -> pd.Series:
    values = []
    for index, value in column.items():
        try:
            values.append(_clean_amount(value))
        except ValueError as exc:
            raise ValueError(f"금액을 읽을 수 없는 행이 있습니다: {index + 2}") from exc
    return pd.Series(values, index=column.index)


def _find_column(
    df: pd.DataFrame,
    names: list[str],
) -> str | None:
    """컬럼 이름을 비교하여 해당 컬럼을 찾는다."""

    normalized = {str(col).strip().casefold(): col for col in df.columns}

    for name in names:
        if name.casefold() in normalized:
            return normalized[name.casefold()]

    return None


def load_file(
    source: str | Path | BinaryIO,
    filename: str | None = None,
) -> pd.DataFrame:
    """CSV 또는 Excel 파일을 표준 DataFrame으로 변환한다."""

    if filename:
        extension = Path(filename).suffix.lower()
    elif isinstance(source, (str, Path)):
        extension = Path(source).suffix.lower()
    else:
        extension = Path(getattr(source, "name", "")).suffix.lower()

    if extension == ".csv":
        try:
            df = pd.read_csv(
                source,
                encoding="utf-8-sig",
                dtype=object,
                keep_default_na=False,
            )
        except UnicodeDecodeError:
            if hasattr(source, "seek"):
                source.seek(0)

            df = pd.read_csv(
                source,
                encoding="cp949",
                dtype=object,
                keep_default_na=False,
            )

    elif extension == ".xlsx":
        df = pd.read_excel(source, dtype=object, keep_default_na=False)

    else:
        raise ValueError("CSV 또는 XLSX 파일만 지원합니다.")

    date_col = _find_column(
        df,
        COLUMN_ALIASES["date"],
    )

    description_col = _find_column(
        df,
        COLUMN_ALIASES["description"],
    )

    if date_col is None or description_col is None:
        raise ValueError("날짜 또는 거래내용 컬럼을 찾을 수 없습니다.")

    amount_col = _find_column(
        df,
        COLUMN_ALIASES["amount"],
    )

    deposit_col = _find_column(
        df,
        COLUMN_ALIASES["deposit"],
    )

    withdrawal_col = _find_column(
        df,
        COLUMN_ALIASES["withdrawal"],
    )

    if amount_col is not None:
        amount = _amounts(df[amount_col])
        amount_columns = [amount_col]

    elif deposit_col is not None or withdrawal_col is not None:
        amount_columns = [c for c in (deposit_col, withdrawal_col) if c is not None]
        deposit = _amounts(df[deposit_col]) if deposit_col is not None else 0

        withdrawal = (
            _amounts(df[withdrawal_col]).abs() if withdrawal_col is not None else 0
        )

        amount = deposit - withdrawal

    else:
        raise ValueError("금액 컬럼을 찾을 수 없습니다.")

    memo_col = _find_column(
        df,
        COLUMN_ALIASES["memo"],
    )

    dates = pd.to_datetime(
        df[date_col].astype(str).str.strip(),
        errors="coerce",
        format="mixed",
    )
    descriptions = df[description_col].fillna("").astype(str).str.strip()

    filled = df[amount_columns].apply(lambda col: col.astype(str).str.strip().ne(""))
    has_amount = filled.any(axis=1)
    incomplete = has_amount != descriptions.ne("")
    if incomplete.any():
        rows = ", ".join(str(i + 2) for i in df.index[incomplete])
        raise ValueError(f"거래내용 또는 금액이 없는 행이 있습니다: {rows}")

    invalid_dates = dates.isna() & descriptions.ne("")
    if invalid_dates.any():
        row_numbers = [str(index + 2) for index in df.index[invalid_dates]]
        raise ValueError("날짜를 읽을 수 없는 행이 있습니다: " + ", ".join(row_numbers))

    result = pd.DataFrame(
        {
            "date": dates.dt.strftime("%Y-%m-%d"),
            "description": descriptions,
            "amount": amount,
        }
    )

    result["memo"] = df[memo_col].fillna("").astype(str) if memo_col is not None else ""

    result = result.dropna(subset=["date"])
    result = result[result["description"] != ""]

    return result.reset_index(drop=True)


def remove_duplicates(
    new: pd.DataFrame,
    existing: pd.DataFrame,
) -> pd.DataFrame:
    """기존 DB 거래와 중복되는 거래를 제거한다."""

    if new.empty:
        return new.copy()

    result = new.copy()

    if existing is not None and not existing.empty:
        existing_keys = list(
            zip(
                existing["date"].astype(str),
                existing["description"].astype(str),
                pd.to_numeric(existing["amount"], errors="coerce").fillna(0),
                strict=True,
            )
        )

        new_keys = list(
            zip(
                result["date"].astype(str),
                result["description"].astype(str),
                pd.to_numeric(
                    result["amount"],
                    errors="coerce",
                ).fillna(0),
                strict=True,
            )
        )

        existing_counts = Counter(existing_keys)
        seen_counts = Counter()
        keep = []
        for key in new_keys:
            seen_counts[key] += 1
            keep.append(seen_counts[key] > existing_counts[key])

        result = result.loc[keep]

    return result.reset_index(drop=True)
