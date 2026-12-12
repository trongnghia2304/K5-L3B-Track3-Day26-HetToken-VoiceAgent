"""Thống kê latency từ transcript JSONL (offline, không import Pipecat).

``bot.py`` ghi một dòng sự kiện cho mỗi lượt bot trả lời (xem ``latency_observer.py``)::

    {"ts": ..., "session": "ab12cd34", "event": "latency",
     "user_stopped_at": ..., "turn_ended_at": ..., "bot_started_at": ...,
     "latency_s": 1.62, "turn_wait_s": 0.45, "response_s": 1.17}

- ``latency_s``: từ lúc người dùng ngừng nói đến lúc bot phát tiếng đầu tiên.
- ``turn_wait_s``: phần chờ để chắc người dùng đã nói xong (VAD + smart-turn + chờ STT chốt câu).
- ``response_s``: phần còn lại (LLM + tool + TTS).
"""

from __future__ import annotations

import glob
import json
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from .transcript import LOG_DIR, read_transcript

LATENCY_EVENT = "latency"
TRANSCRIPT_GLOB = "transcript-*.jsonl"


class LatencyError(ValueError):
    pass


@dataclass(frozen=True)
class TurnLatency:
    """Mốc thời gian (Unix, giây) của một lượt hỏi đáp."""

    user_stopped_at: float
    turn_ended_at: float
    bot_started_at: float

    @property
    def latency_s(self) -> float:
        return self.bot_started_at - self.user_stopped_at

    @property
    def turn_wait_s(self) -> float:
        return self.turn_ended_at - self.user_stopped_at

    @property
    def response_s(self) -> float:
        return self.bot_started_at - self.turn_ended_at

    def as_record(self) -> dict[str, float]:
        names = (
            "user_stopped_at",
            "turn_ended_at",
            "bot_started_at",
            "latency_s",
            "turn_wait_s",
            "response_s",
        )
        return {name: round(getattr(self, name), 3) for name in names}


@dataclass(frozen=True)
class LatencyRow:
    question: str
    latency_s: float
    turn_wait_s: float
    response_s: float


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def p90(values: Sequence[float]) -> float:
    """Phân vị 90 theo nearest-rank: luôn là một giá trị đo thật, không nội suy."""
    return sorted(values)[math.ceil(0.9 * len(values)) - 1]


def latency_rows(records: Iterable[dict]) -> list[LatencyRow]:
    """Ghép mỗi sự kiện latency với câu người dùng nói ngay trước đó."""
    rows: list[LatencyRow] = []
    question = ""
    for record in records:
        if record.get("role") == "user":
            question = record["text"]
        elif record.get("event") == LATENCY_EVENT:
            rows.append(
                LatencyRow(
                    question, record["latency_s"], record["turn_wait_s"], record["response_s"]
                )
            )
    return rows


def load_rows(path: Path) -> list[LatencyRow]:
    try:
        return latency_rows(read_transcript(path))
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        raise LatencyError(f"Không đọc được transcript {path}: {exc!r}") from exc


def resolve_paths(patterns: Sequence[str], log_dir: Path = LOG_DIR) -> list[Path]:
    """Danh sách transcript cần đọc. Không truyền gì thì lấy phiên mới nhất.

    Tự mở rộng ``*`` vì PowerShell và cmd không làm việc này như bash.
    """
    if not patterns:
        files = sorted(log_dir.glob(TRANSCRIPT_GLOB), key=lambda p: p.stat().st_mtime)
        if not files:
            raise LatencyError(f"Chưa có transcript nào trong {log_dir}")
        return files[-1:]
    paths: list[Path] = []
    for pattern in patterns:
        matches = [pattern] if Path(pattern).is_file() else sorted(glob.glob(pattern))
        if not matches:
            raise LatencyError(f"Không tìm thấy file: {pattern}")
        paths.extend(Path(match) for match in matches)
    return list(dict.fromkeys(paths))
