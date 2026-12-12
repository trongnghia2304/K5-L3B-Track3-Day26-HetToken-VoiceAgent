# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
TODO
```

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

TODO: 3 lỗi đáng chú ý nhất, nguyên nhân (STT / retrieval / prompt / TTS) và cách đã sửa
hoặc đề xuất sửa.

## 5. Bài nâng cao: đo latency tự động (bài C)

Nhóm viết `LatencyObserver` để ghi latency từng lượt vào transcript, và lệnh `voice-agent latency` để in
trung bình và p90. Code ở `src/voice_agent/latency.py` và `src/voice_agent/latency_observer.py`, test ở
`tests/test_latency.py` (12 test).

Số đo thật qua mic ngày 12/12/2026. Hai phiên dưới đây cùng dùng `deepseek-v4-pro` và cùng kịch bản 5 câu hỏi:

| | Trước khi sửa bộ đo (`db0139a9`) | Sau khi sửa (`bece74e5`) |
| --- | ---: | ---: |
| Số câu hỏi đo được | 4/5 | 5/5 |
| Latency trung bình (s) | 4,02 | 2,86 |
| p90 (s) | 5,98 | 5,07 |
| Chờ hết lượt + trả lời (s) | 1,15 + 2,86 | 0,48 + 2,37 |

- **Lỗi đã sửa:** ở câu hỏi về giấy tờ tạm trú, transcript của STT đến muộn và mở lại lượt nói, nên bộ đo mất mốc lúc
  người dùng ngừng nói và bỏ sót lượt đó. Bản sửa ở commit `069497b`, kèm test
  `test_late_transcript_reopening_the_turn_keeps_the_silence_mark`.
- **Cách đọc bảng:** bản sửa chỉ giúp đo đủ lượt, không làm bot nhanh hơn. Chênh lệch latency là do hai lần chạy khác nhau.
- **Trước khi có lệnh này** phải bấm giờ từng lượt bằng tay. Nhóm không đo theo cách đó nên không có số để so sánh.
- **Ích lợi khi tuning:** tách được phần chờ hết lượt và phần trả lời. Nhờ vậy thấy `LLM_MAX_TOKENS=150` có tổng thấp hơn
  baseline (1,98 so với 2,42 giây) nhưng phần trả lời không nhanh hơn (1,59 so với 1,37 giây).
