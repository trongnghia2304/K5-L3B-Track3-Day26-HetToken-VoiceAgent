# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: HetToken
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Trọng Nghĩa | 2A202603835 | Trưởng nhóm | Knowledge base, đo latency, thử lỗi, tài liệu kiến trúc, video demo |
| 2 | | | Thành viên | |
| 3 | | | Thành viên | |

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

## HoVaTen-MSSV

- Phần việc đã làm:
- Commit / file chính:
- Điều học được:
