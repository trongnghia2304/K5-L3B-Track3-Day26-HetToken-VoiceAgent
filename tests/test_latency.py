from __future__ import annotations

import json
import os

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    TTSSpeakFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.filters.identity_filter import IdentityFilter
from pipecat.tests.utils import run_test

from voice_agent.cli import main
from voice_agent.latency import (
    LATENCY_EVENT,
    LatencyError,
    TurnLatency,
    latency_rows,
    mean,
    p90,
    resolve_paths,
)
from voice_agent.latency_observer import LatencyObserver
from voice_agent.transcript import TranscriptLogger, read_transcript

USER_SPEAKS = [VADUserStartedSpeakingFrame, UserStartedSpeakingFrame]


def vad_stop(at: float, stop_secs: float = 0.2) -> VADUserStoppedSpeakingFrame:
    return VADUserStoppedSpeakingFrame(stop_secs=stop_secs, timestamp=at)


async def observe(frames, clock_values) -> list[TurnLatency]:
    """Cho frame chạy qua pipeline Pipecat thật; đồng hồ trả lần lượt ``clock_values``."""
    turns: list[TurnLatency] = []
    ticks = iter(clock_values)
    observer = LatencyObserver(turns.append, clock=lambda: next(ticks))
    frames = [f() if isinstance(f, type) else f for f in frames]
    await run_test(IdentityFilter(), frames_to_send=frames, observers=[observer])
    return turns


async def test_latency_starts_when_user_goes_silent_not_when_turn_ends():
    turns = await observe(
        [*USER_SPEAKS, vad_stop(100.6, 0.6), UserStoppedSpeakingFrame, BotStartedSpeakingFrame],
        [100.8, 102.0],
    )
    assert len(turns) == 1
    assert turns[0].latency_s == pytest.approx(2.0)  # gồm cả 0.6s VAD
    assert turns[0].turn_wait_s == pytest.approx(0.8)
    assert turns[0].response_s == pytest.approx(1.2)


async def test_greeting_is_not_measured():
    assert await observe([BotStartedSpeakingFrame], []) == []


async def test_late_transcript_reopening_the_turn_keeps_the_silence_mark():
    """Phần cuối câu tới trễ mở lượt mới mà không có VAD start; lượt đó vẫn phải được đo."""
    started, stopped = UserStartedSpeakingFrame, UserStoppedSpeakingFrame
    frames = [*USER_SPEAKS, vad_stop(10.2), stopped, started, stopped, BotStartedSpeakingFrame]
    turns = await observe(frames, [10.5, 10.8, 13.0])
    assert [t.latency_s for t in turns] == pytest.approx([3.0])
    assert turns[0].turn_wait_s == pytest.approx(0.8)


async def test_error_reply_is_not_measured():
    frames = [*USER_SPEAKS, vad_stop(10.2), UserStoppedSpeakingFrame]
    frames += [TTSSpeakFrame("Xin lỗi"), BotStartedSpeakingFrame]
    assert await observe(frames, [10.5]) == []


async def test_duplicate_frames_give_one_measurement():
    """Pipecat phát frame theo cả hai chiều, và bot có thể nói thành nhiều đoạn."""
    stop, bot = UserStoppedSpeakingFrame, BotStartedSpeakingFrame
    turns = await observe([*USER_SPEAKS, vad_stop(10.2), stop, stop, bot, bot], [10.5, 11.0])
    assert [t.latency_s for t in turns] == pytest.approx([1.0])


async def test_pause_mid_sentence_measures_from_last_silence():
    turns = await observe(
        [
            *USER_SPEAKS,
            vad_stop(10.2),
            VADUserStartedSpeakingFrame,
            vad_stop(15.2),
            UserStoppedSpeakingFrame,
            BotStartedSpeakingFrame,
        ],
        [15.5, 16.0],
    )
    assert [t.latency_s for t in turns] == pytest.approx([1.0])


async def test_user_speaking_again_before_reply_drops_old_turn():
    turns = await observe(
        [
            *USER_SPEAKS,
            vad_stop(10.2),
            UserStoppedSpeakingFrame,
            *USER_SPEAKS,
            vad_stop(20.2),
            UserStoppedSpeakingFrame,
            BotStartedSpeakingFrame,
        ],
        [10.5, 20.5, 21.5],
    )
    assert [t.latency_s for t in turns] == pytest.approx([1.5])


def test_mean_and_p90():
    values = [float(v) for v in range(10, 0, -1)]
    assert mean(values) == 5.5
    assert p90(values) == 9.0
    assert p90([1.5]) == 1.5


def write_session(log_dir, session: str, latencies: list[float]) -> TranscriptLogger:
    log = TranscriptLogger(session, log_dir=log_dir)
    log.write("assistant", "Xin chào", greeting=True)
    for i, latency in enumerate(latencies, 1):
        log.write("user", f"câu {i}")
        log.write_event(LATENCY_EVENT, **TurnLatency(100.0, 100.5, 100.0 + latency).as_record())
        log.write("assistant", "trả lời")
    return log


def test_rows_are_paired_with_the_question(tmp_path):
    log = write_session(tmp_path, "a", [1.0, 2.0])
    rows = latency_rows(read_transcript(log.path))
    assert [(r.question, r.latency_s) for r in rows] == [("câu 1", 1.0), ("câu 2", 2.0)]


def test_resolve_paths_expands_glob_and_defaults_to_latest(tmp_path):
    old = write_session(tmp_path, "old", [1.0]).path
    new = write_session(tmp_path, "new", [2.0]).path
    os.utime(old, (1, 1))
    assert set(resolve_paths([str(tmp_path / "transcript-*.jsonl")])) == {old, new}
    assert resolve_paths([], log_dir=tmp_path) == [new]
    with pytest.raises(LatencyError, match="Không tìm thấy"):
        resolve_paths([str(tmp_path / "khong-co.jsonl")])


def test_cli_latency_prints_mean_and_p90(tmp_path, capsys):
    write_session(tmp_path, "a", [1.0, 2.0])
    write_session(tmp_path, "b", [3.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "Latency trung bình: 2.00s · p90: 3.00s · 3 lượt" in out


def test_cli_latency_fails_cleanly(tmp_path, capsys):
    """Transcript cũ chưa có số đo, hoặc file hỏng: báo lỗi rõ, không traceback."""
    old = write_session(tmp_path, "old", []).path
    assert main(["latency", str(old)]) == 1
    broken = tmp_path / "broken.jsonl"
    broken.write_text(json.dumps({"role": "user", "text": "a"}) + "\n{hỏng", encoding="utf-8")
    assert main(["latency", str(broken)]) == 1
    assert "Không đọc được" in capsys.readouterr().out
