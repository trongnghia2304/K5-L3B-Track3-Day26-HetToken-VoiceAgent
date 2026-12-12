# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: HetToken
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Trọng Nghĩa | 2A202603835 | Trưởng nhóm | Knowledge base, đo latency, thử lỗi, tài liệu kiến trúc, video demo |
| 2 | Võ Hồng Lương | 2A202603839 | Thành viên | Tài liệu nguồn, soát KB, bộ câu hỏi eval, bảng tuning & kết luận, báo cáo đánh giá |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## NguyenTrongNghia-2A202603835

- Phần việc đã làm:
  - Cài đặt và chạy agent với DeepSeek, Deepgram và Cartesia.
  - Làm `knowledge/faq.md` (26 mục) và bộ câu hỏi eval ban đầu (22 câu), đối chiếu lại số liệu với trang nguồn.
  - Thêm lệnh `voice-agent latency` để đo latency tự động, và câu xin lỗi bằng giọng nói khi LLM lỗi.
  - Đo baseline và 3 cấu hình qua mic, mỗi cấu hình cùng 5 câu hỏi.
  - Thử các tình huống lỗi, hỏi bằng giọng nói đủ 27 câu đánh giá và quay video demo.
  - Viết `ARCHITECTURE.md` mục 1, 2, 3, 5, 6.
  - Có dùng Claude Code để viết code, test và soạn tài liệu. Các câu hỏi qua mic do mình tự nói, số đo lấy từ log thật.
- Commit / file chính:
  - `2878424`: `knowledge/faq.md`, `eval/questions.json`
  - `ee9e238`, `069497b`: `src/voice_agent/latency.py`, `src/voice_agent/latency_observer.py`, `tests/test_latency.py`
  - `ab54209`, `5a0a482`, `53c96ce`: `ARCHITECTURE.md`
  - `ac512d0`: `knowledge/sources.md`
- Điều học được:
  - Latency gồm hai phần: chờ người dùng nói xong và chờ bot trả lời. Cấu hình `LLM_MAX_TOKENS=150` có tổng thấp
    nhất (1,98 giây) nhưng phần trả lời lại chậm hơn baseline (1,59 so với 1,37 giây), nên chỉ nhìn tổng sẽ chọn sai.
  - Model lớn hơn chưa chắc hợp với voice: `deepseek-v4-pro` trả lời mất 2,37 giây mà số câu đúng không tăng.
  - Bot trả lời sai không phải lúc nào cũng do nghe sai. Câu "Đi làm căn cước thì tới chỗ nào?" được nghe đúng,
    nhưng LLM viết lại từ khoá quá dài nên tìm không ra mục cần tìm.
  - Phải kiểm tra bot đang chạy đúng cấu hình trước khi đo. Mình từng hỏi đủ 27 câu trên một tiến trình cũ và phải
    hỏi lại từ đầu.

## VoHongLuong-2A202603839

- Phần việc đã làm:
  - Thu thập và tổng hợp tài liệu nguồn chính thống từ Cổng Dịch vụ công Quốc gia và Cổng Thông tin Chính phủ cho 5 nhóm thủ tục hành chính (`knowledge/sources.md`).
  - Cập nhật tên, câu chào và persona của agent trong `.env.example`.
  - Đọc soát 26 mục trong `knowledge/faq.md` đối chiếu với nguồn pháp lý.
  - Góp 5 câu hỏi kiểu văn nói, cập nhật `eval/questions.json` (27 câu) và chạy `voice-agent eval` offline (đạt 93%, 25/27).
  - Điền bảng tuning và viết kết luận chọn cấu hình chốt kèm phân tích trade-off trong `ARCHITECTURE.md` mục 4 từ số đo thật.
  - Tổng hợp bảng kết quả hỏi bằng giọng nói (29 lượt / 27 câu) và phân tích 3 lỗi tiêu biểu trong `docs/EVALUATION.md` mục 1–4.
  - Hoàn thiện báo cáo nộp bài (`report/README.md`) và chạy kiểm tra cuối (`ruff`, `pytest`, `voice-agent submission-check`).
- Commit / file chính:
  - `e919b3c`: `knowledge/sources.md`
  - `e0a687d`: `.env.example`, `eval/questions.json`, `ARCHITECTURE.md`
  - Commit CP5: `docs/EVALUATION.md`, `report/README.md`, `TEAM.md`
- Điều học được:
  - Tìm kiếm theo từ khoá (IDF) rất nhạy với cách diễn đạt: các câu văn nói dùng từ đồng nghĩa như "chuyển hộ khẩu" hoặc truy vấn quá dài làm loãng điểm có thể khiến retrieval trượt dù tài liệu có sẵn thông tin.
  - Khi đánh giá voice agent phải tách rõ lỗi STT, lỗi retrieval và lỗi prompt — cùng một câu trả lời sai nhưng cách sửa hoàn toàn khác nhau.
  - Khi đọc kết quả tuning, cần nhìn cả thời gian chờ hết lượt (VAD/smart-turn) lẫn thời gian trả lời của LLM/TTS, đồng thời kiểm tra độ đầy đủ nội dung (tránh bị cắt cụt khi hạ `LLM_MAX_TOKENS`).
