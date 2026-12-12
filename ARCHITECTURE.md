# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

`LatencyObserver` theo dõi pipeline từ bên ngoài, không nằm trên đường đi của âm thanh. Mỗi lượt
bot trả lời, nó ghi một dòng `"event": "latency"` vào `logs/transcript-<session>.jsonl`.

- **Domain:** thủ tục hành chính cho công dân Việt Nam ở trong nước.
- **Người dùng mục tiêu:** người dân cần hỏi nhanh giấy tờ, nơi nộp, thời hạn và lệ phí trước khi đi làm
  thủ tục, nhất là người ngại đọc văn bản dài.
- **Trong phạm vi:** căn cước, đăng ký thường trú và tạm trú, hộ chiếu phổ thông, khai sinh, kết hôn.
- **Ngoài phạm vi:** các thủ tục khác (ly hôn, đất đai, bằng lái, visa), tư vấn pháp lý cho trường hợp
  riêng, tra cứu hoặc nộp hồ sơ thay người dùng.

## 2. Thành phần và cấu hình chốt

Nhóm chốt giữ cấu hình baseline, lý do và số đo ở mục 4. Tên, tính cách và câu chào của agent nằm trong
`.env.example` (`AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING`).

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-3` | `AGENT_LANGUAGE=vi` | Nhận dạng streaming, có tiếng Việt, có credit dùng thử |
| LLM | DeepSeek `deepseek-flash` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300`, tắt thinking | Hỗ trợ gọi tool, chi phí thấp; tắt thinking để bot nói sớm hơn |
| TTS | Cartesia `sonic-3.6` (mặc định của Pipecat) | Giọng Lien `8e8f222d-c817-4cc5-822b-8bf76ca7e98d` | Phát âm thanh streaming, có giọng tiếng Việt, có gói miễn phí |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Chạy trên máy, không tốn phí; smart-turn chờ thêm khi người dùng ngập ngừng giữa câu |
| Knowledge base | `knowledge/faq.md`: 26 mục, nguồn trong `knowledge/sources.md` | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm theo từ khoá, không cần thêm API; `voice-agent eval` đo được offline |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc gọi `search_knowledge` trước mọi câu trả
  lời kiến thức, chỉ dùng thông tin tool trả về, trả lời tối đa 3 câu ngắn và không dùng markdown.
  Chào hỏi, cảm ơn, tạm biệt thì không cần gọi tool.
- **Không tìm thấy:** khi không mục nào đạt `KB_MIN_SCORE`, tool trả `found=false` cùng danh sách rỗng.
  Bot nói "Xin lỗi, mình chưa có thông tin này trong tài liệu" rồi gợi ý chủ đề khác.
- **Giới hạn đã biết:** tìm theo từ khoá có thể trả `found=true` cho câu ngoài phạm vi. Ví dụ "ly hôn
  cần giấy tờ gì" khớp mục đăng ký kết hôn với điểm 0.69. Lúc đó việc từ chối phụ thuộc vào LLM đọc
  nội dung và nhận ra không liên quan, nên cần hỏi thử nhóm câu "gần phạm vi" khi đánh giá.
  Ngược lại, từ đồng nghĩa không có trong tài liệu thì không khớp: "chuyển hộ khẩu" không ra mục thường trú.
  `voice-agent eval` đạt 25/27 câu.
- **Số liệu có thời hạn:** mức phí giảm 50% hết hiệu lực sau 31/12/2026, nên câu trả lời về phí luôn nêu
  mức gốc kèm ngày hết ưu đãi.
- **Log:** `logs/` chứa nội dung hội thoại và latency, không ghi audio và API key, và nằm trong
  `.gitignore`. Nội dung câu nói vẫn có thể chứa thông tin cá nhân, nên phải xoá trước khi đưa vào báo cáo.

## 4. Thí nghiệm tuning

Đo latency = từ lúc người dùng ngừng nói đến lúc server phát tiếng đầu tiên của bot, lấy từ
`voice-agent latency` (chưa gồm mạng và loa). Mốc ngừng nói là lúc VAD kết luận trừ đi
`VAD_STOP_SECS`, nên thời gian chờ của VAD được tính vào latency. Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`deepseek-flash`, `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=300`, phiên `5e1295e9`) | 2,42 (chờ 1,05 + trả lời 1,37) | 0 | 5/5 | Trả lời đầy đủ, ổn định; câu 2 bị smart-turn chờ thêm ~3s nên kéo tổng TB lên |
| 1 | `VAD_STOP_SECS=0.6` (phiên `5521af61`) | 2,75 (chờ 1,31 + trả lời 1,44) | 0 | 5/5 | Chậm hơn baseline 0,33s do tăng thời gian chờ; câu 5 bot hỏi lại rồi mới trả lời |
| 2 | `LLM_MODEL=deepseek-v4-pro` (phiên `bece74e5`) | 2,86 (chờ 0,48 + trả lời 2,37) | 0 | 5/5 | Phần trả lời chậm hơn baseline rõ (+1,00s); câu 5 hỏi lại thay vì suy từ ngữ cảnh |
| 3 | `LLM_MAX_TOKENS=150` (phiên `e8fc7199`) | 1,98 (chờ 0,39 + trả lời 1,59) | 0 | 5/5 | Tổng thấp hơn chỉ vì không bị cộng ~3s chờ ở câu 2; câu 1 bị cắt cụt, thiếu mức giảm còn 100 nghìn |

*Ghi chú: Số đo qua mic ngày 12/12/2026 trên cùng 5 câu hỏi (baseline dùng DeepSeek + Deepgram + Cartesia, không tính các lượt phát sinh). Nên so cột thời gian trả lời vì phần chờ hết lượt đôi lúc bị smart-turn cộng thêm ~3s ở câu 2.*

Kết luận cấu hình chốt và trade-off: **Chốt giữ cấu hình Baseline** (`LLM_PROVIDER=deepseek`, `LLM_MODEL=deepseek-flash`, `LLM_MAX_TOKENS=300`, `VAD_STOP_SECS=0.2`, `STT_PROVIDER=deepgram` `nova-3`, `TTS_PROVIDER=cartesia` `sonic-3.6`). Lý do: phần thời gian trả lời nhanh nhất (`1,37s`), đạt `5/5` câu đúng và đủ ý, không bị cắt lời (`0` lần). Đánh đổi với các cấu hình còn lại: tăng `VAD_STOP_SECS=0.6` làm chậm phản hồi (`2,75s`) trong khi `0.2s` kết hợp smart-turn đã không cắt lời; nâng lên `deepseek-v4-pro` làm thời gian trả lời tăng mạnh (`2,37s`) nhưng chất lượng không hơn; hạ `LLM_MAX_TOKENS=150` không giúp LLM nhanh hơn (`1,59s` so với `1,37s`) mà lại cắt cụt câu trả lời quan trọng về mức lệ phí giảm 50%. Vì mỗi cấu hình chỉ đo 5 câu, chênh lệch vài phần mười giây có thể chịu nhiễu mạng/smart-turn nên ưu tiên đánh giá theo thời gian trả lời và độ đầy đủ của nội dung.

## 5. Failure policy

Kiểm tra ngày 12/12/2026 trên pipeline và provider thật. "Qua mic" là giọng người, phiên `5e1295e9`.
"Giọng máy" là câu hỏi do TTS đọc; số latency của các bài này không dùng cho mục 4.

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Qua mic: hỏi thời tiết, bot từ chối và gợi ý chủ đề khác. Giọng máy: hỏi ly hôn, bot từ chối |
| STT nghe sai / câu mơ hồ | Dùng ngữ cảnh nếu đủ rõ, nếu không thì hỏi lại một câu ngắn | Cùng câu "Cái đó lệ phí bao nhiêu?". Qua mic: bot hiểu theo thủ tục vừa hỏi là tạm trú và trả lời đúng. Giọng máy: bot hỏi lại là hộ chiếu hay tạm trú |
| Người dùng ngắt lời | Bot dừng nói ngay và trả lời câu mới | Qua mic: bot dừng ngay khi nghe "Khoan đã", lượt đó ghi `interrupted: true`, câu sau được trả lời đúng |
| Provider lỗi 401/429/timeout | LLM lỗi: bot nói câu xin lỗi cố định (`LLM_ERROR_REPLY` trong `prompts.py`), lượt đó không tính vào latency. STT hoặc TTS lỗi: bot im lặng, chỉ log ghi rõ service lỗi | Giọng máy: thử lỗi 401 với từng key sai: LLM lỗi thì lượt nào bot cũng xin lỗi; STT hoặc TTS lỗi thì bot im lặng. Chưa thử 429 và timeout |
| Người dùng im lặng lâu | Bot im lặng chờ, không nhắc lại. Sau 300 giây Pipecat tự đóng phiên để không giữ kết nối tới provider | Đã thử: phiên tự đóng sau khoảng 5 phút không ai nói |

## 6. Reproducibility

- Python 3.12.10, `pipecat-ai` 1.18.0, Windows 11. Model: xem mục 2.
- Cài đặt: theo `README.md`, rồi sao chép `.env.example` thành `.env` và điền ba key
  `DEEPSEEK_API_KEY`, `DEEPGRAM_API_KEY`, `CARTESIA_API_KEY`.
- Đổi trong `.env`: `LLM_PROVIDER=deepseek`, `LLM_MODEL=deepseek-flash`, `STT_PROVIDER=deepgram`,
  `STT_MODEL=nova-3`, `TTS_PROVIDER=cartesia`, `TTS_MODEL=` (để trống), `TTS_VOICE` là giọng ở mục 2.

```bash
voice-agent check --online   # kiểm tra cấu hình và key
voice-agent eval             # đo retrieval offline
voice-agent run              # mở http://localhost:7860/client
voice-agent latency          # thống kê latency của phiên mới nhất
```

Máy dùng để đo latency: CPU Intel Core i7-1185G7, RAM 16 GB, mạng Wi-Fi.
