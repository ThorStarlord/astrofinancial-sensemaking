"""Selected Hermetic Alpha 0.1.8 functions, extracted into a standalone module.

Source: wauputr4/hermetic-alpha-library @ ce8d6d169c8188de3592841e1a9f0ddeb32c9a48.
Bodies from labels/market.py (22-49), models/market.py (EventStudyResult),
and analysis/event_study.py (365-389, 473-537; unused helpers omitted).
Imports consolidated; see HERMETIC_LICENSE.txt. Not the full upstream package.
"""
from __future__ import annotations
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from statistics import mean, median


@dataclass(frozen=True)
class EventStudyResult:
    """Summary of market behavior after selected astro events."""

    events: int
    horizon: int
    baseline_bullish_probability: float | None
    conditional_bullish_probability: float | None
    average_return: float | None
    median_return: float | None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def add_forward_returns(closes: Sequence[float], horizons: Sequence[int]) -> list[dict[str, float | bool | None]]:
    """Create forward return and bullish labels for a sequence of close prices.

    Non-positive base closes (for example zero) are treated as invalid for return
    calculation and produce ``None`` labels for that row.
    """
    rows: list[dict[str, float | bool | None]] = []
    for index, close in enumerate(closes):
        row: dict[str, float | bool | None] = {}
        for horizon in horizons:
            if horizon <= 0:
                raise ValueError("horizons must be positive integers")
            future_index = index + horizon
            return_key = f"return_{horizon}d"
            bullish_key = f"bullish_{horizon}d"
            if future_index >= len(closes):
                row[return_key] = None
                row[bullish_key] = None
                continue
            if close <= 0:
                row[return_key] = None
                row[bullish_key] = None
                continue
            forward_return = (closes[future_index] / close) - 1
            row[return_key] = forward_return
            row[bullish_key] = forward_return > 0
        rows.append(row)
    return rows


def summarize_event_study(
    all_labels: Sequence[dict[str, float | bool | None]],
    event_indexes: Sequence[int],
    horizon: int,
) -> EventStudyResult:
    """Summarize forward market behavior after selected event indexes."""
    horizon_value = _validated_event_study_horizon(horizon)
    label_rows = _validated_event_study_label_rows(all_labels)
    selected_indexes = _validated_event_indexes(event_indexes)
    return_key = f"return_{horizon_value}d"
    bullish_key = f"bullish_{horizon_value}d"

    event_rows = [label_rows[index] for index in selected_indexes if 0 <= index < len(label_rows)]
    baseline_values = _event_study_bullish_values(label_rows, bullish_key)
    event_returns = _event_study_return_values(event_rows, return_key)
    event_bullish = _event_study_bullish_values(event_rows, bullish_key)

    return EventStudyResult(
        events=len(event_bullish),
        horizon=horizon_value,
        baseline_bullish_probability=(sum(1 for value in baseline_values if value is True) / len(baseline_values)) if baseline_values else None,
        conditional_bullish_probability=(sum(1 for value in event_bullish if value is True) / len(event_bullish)) if event_bullish else None,
        average_return=mean(event_returns) if event_returns else None,
        median_return=median(event_returns) if event_returns else None,
    )


def _event_study_return_values(label_rows: Sequence[Mapping[str, object]], return_key: str) -> list[float]:
    values: list[float] = []
    for index, row in enumerate(label_rows):
        value = row.get(return_key)
        if value is None:
            continue
        if type(value) not in (int, float):
            raise ValueError(
                "event-study label field values must be numeric returns or boolean bullish flags; "
                f"{return_key} at row {index} has type {type(value).__name__}"
            )
        values.append(float(value))
    return values


def _event_study_bullish_values(label_rows: Sequence[Mapping[str, object]], bullish_key: str) -> list[bool]:
    values: list[bool] = []
    for index, row in enumerate(label_rows):
        value = row.get(bullish_key)
        if value is None:
            continue
        if type(value) is not bool:
            raise ValueError(
                "event-study label field values must be numeric returns or boolean bullish flags; "
                f"{bullish_key} at row {index} has type {type(value).__name__}"
            )
        values.append(value)
    return values


def _validated_event_study_horizon(horizon: int) -> int:
    if type(horizon) is not int or horizon <= 0:
        raise ValueError("event-study horizons must be positive integers")
    return horizon


def _validated_event_study_label_rows(
    all_labels: Sequence[dict[str, float | bool | None]],
) -> list[Mapping[str, object]]:
    label_rows: list[Mapping[str, object]] = []
    for index, row in enumerate(all_labels):
        if not isinstance(row, Mapping):
            raise ValueError(
                "event-study label rows must be mapping-like; "
                f"label at index {index} has type {type(row).__name__}"
            )
        label_rows.append(row)
    return label_rows


def _validated_event_indexes(event_indexes: Sequence[int]) -> list[int]:
    selected_indexes: list[int] = []
    for position, index in enumerate(event_indexes):
        if type(index) is not int:
            raise ValueError(
                "event indexes must be integers; "
                f"event index at position {position} has type {type(index).__name__}"
            )
        selected_indexes.append(index)
    return selected_indexes
