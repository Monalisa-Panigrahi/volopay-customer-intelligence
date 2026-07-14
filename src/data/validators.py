"""Validation helpers for source CSV datasets."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


class DataValidationError(ValueError):
    """Raised when a source dataset is missing required fields."""


def require_columns(frame: pd.DataFrame, required_columns: Iterable[str], dataset_name: str) -> None:
    """Validate that a dataframe contains all required columns."""

    missing = sorted(set(required_columns).difference(frame.columns))
    if missing:
        missing_text = ", ".join(missing)
        raise DataValidationError(f"{dataset_name} is missing required columns: {missing_text}")


def require_non_empty(frame: pd.DataFrame, dataset_name: str) -> None:
    """Validate that a dataframe contains at least one row."""

    if frame.empty:
        raise DataValidationError(f"{dataset_name} is empty. Add at least one record.")
