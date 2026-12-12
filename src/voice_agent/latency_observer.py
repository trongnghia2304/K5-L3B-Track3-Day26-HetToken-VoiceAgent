"""Observer Pipecat đo latency của từng lượt hỏi đáp.

Mốc bắt đầu là lúc người dùng **thật sự** ngừng nói, không phải lúc có
``UserStoppedSpeakingFrame``. Frame đó chỉ xuất hiện sau khi đã chờ xong VAD và smart-turn,
nên nếu lấy nó làm mốc thì đổi ``VAD_STOP_SECS`` sẽ không thấy latency thay đổi. Thời điểm
ngừng nói được tính từ ``VADUserStoppedSpeakingFrame``: lúc VAD kết luận trừ đi ``stop_secs``.

Mốc kết thúc là lúc server bắt đầu phát âm thanh, chưa gồm mạng và loa của người dùng.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    TTSSpeakFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .latency import TurnLatency


class LatencyObserver(BaseObserver):
    """Gọi ``on_turn`` một lần cho mỗi lượt, khi bot bắt đầu nói.

    Câu chào và câu báo lỗi (``TTSSpeakFrame``) không được tính vì không phải câu trả lời của
    LLM; câu báo lỗi thường tới rất nhanh nên sẽ kéo lệch số trung bình. Lượt mà VAD
    không bắt được tiếng nói cũng bị bỏ qua, vì không biết người dùng ngừng nói lúc nào.
    """

    def __init__(
        self, on_turn: Callable[[TurnLatency], None], *, clock: Callable[[], float] = time.time
    ):
        super().__init__(observe_every_push=False)
        self._on_turn = on_turn
        self._clock = clock
        self._silence_at: float | None = None
        # (lúc ngừng nói, lúc chốt lượt) của lượt đang chờ bot trả lời.
        self._pending: tuple[float, float] | None = None

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self._silence_at = None
            self._pending = None
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            self._silence_at = frame.timestamp - frame.stop_secs
        elif isinstance(frame, UserStartedSpeakingFrame):
            # STT trả phần cuối câu sau khi đã chốt lượt thì Pipecat mở lượt mới dù người dùng
            # không nói thêm (không có VAD start): vẫn tính từ lần ngừng nói trước đó.
            if self._pending is not None:
                self._silence_at = self._pending[0]
                self._pending = None
        elif isinstance(frame, TTSSpeakFrame):
            self._pending = None
        elif isinstance(frame, UserStoppedSpeakingFrame):
            # Frame được phát theo cả hai chiều pipeline; lần thứ hai _silence_at đã là None.
            if self._silence_at is not None:
                self._pending = (self._silence_at, self._clock())
                self._silence_at = None
        elif isinstance(frame, BotStartedSpeakingFrame) and self._pending is not None:
            user_stopped_at, turn_ended_at = self._pending
            self._pending = None
            self._on_turn(TurnLatency(user_stopped_at, turn_ended_at, self._clock()))
