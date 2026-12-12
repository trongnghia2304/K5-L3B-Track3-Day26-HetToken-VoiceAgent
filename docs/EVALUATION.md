# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 93% (25/27)
```

## 2. Kết quả bằng giọng nói

Phiên `89d256e4` (ngày 12/12/2026), chạy bằng cấu hình chốt (baseline: DeepSeek `deepseek-flash`, Deepgram `nova-3`, Cartesia `sonic-3.6`, `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=300`). Hỏi đủ 27 câu trong `eval/questions.json`, tổng 29 lượt (do 2 câu hỏi lại lần 2 vì lỗi STT). Trích từ `logs/transcript-89d256e4.jsonl` (không có thông tin cá nhân).

### 2.1. Các lượt STT nghe đủ rõ (26 câu)

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Làm căn cước thì phải mang theo giấy tờ gì? | Làm căn cước thì phải mang theo giấy tờ gì? | Phiếu DC02, căn cước công dân cũ nếu có; trẻ dưới 14 tuổi thêm giấy tờ người đại diện | Đúng | Chờ hết lượt 3,20s |
| 2 | Đi làm căn cước thì tới chỗ nào? | Đi làm căn cước thì tới chỗ nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu | **Sai** | Tài liệu có mục này; lỗi retrieval (xem mục 4) |
| 3 | Đổi căn cước hết bao nhiêu tiền vậy em? | Đổi căn cước hết bao nhiêu tiền và ém. | 30 và 50 nghìn, giảm còn 15 và 25 nghìn đến hết 31/12/2026 | Đúng | Nói thêm thời hạn 7 ngày dù không hỏi |
| 4 | Tôi bị mất căn cước rồi giờ phải làm sao? | Tôi bị mất căn cước rồi giờ phải làm sao? | Nộp đề nghị cấp lại, 7 ngày làm việc, 70 nghìn giảm còn 35 nghìn | Đúng | |
| 5 | Mấy tuổi thì phải đổi căn cước? | Máy tuổi thì phải đổi căn cước, | 14, 25, 40, 60 tuổi | Đúng | |
| 6 | Muốn nhập thường trú vào nhà người khác thì cần giấy tờ gì? | Muốn nhập thường trú vào nhà người khác thì cần dễ tự gì? | CT01, giấy tờ chỗ ở, ý kiến đồng ý của chủ hộ và chủ nhà | Đúng | Chờ hết lượt 3,20s |
| 7 | Em thuê trọ muốn đăng ký tạm trú thì chuẩn bị giấy tờ gì? | Em thuê trọ muốn đăng ký tạm trú chuẩn bị giấy tờ gì? | CT01, hợp đồng thuê; nộp ở công an cấp xã, 3 ngày làm việc | Đúng | |
| 8 | Đăng ký tạm trú bao lâu thì xong? | Đăng ký tạm trú bao lâu thì xong. | 3 ngày làm việc | Đúng | Không gọi tool, dùng ngữ cảnh câu 7 |
| 9 | Đăng ký tạm trú có mất tiền không? | Đăng ký tạm trú có mất tiền không? | Miễn phí cả trực tiếp lẫn trực tuyến | Đúng | |
| 10 | Làm passport online được không? | Làm passport online được không? | Được, trên Cổng Dịch vụ công quốc gia hoặc Bộ Công an | Đúng | |
| 11 | Hộ chiếu mấy ngày thì lấy được? | Hộ chiếu mấy ngày thì lấy được, | 8 ngày làm việc | Đúng | |
| 12 | Phí làm hộ chiếu mới hết bao nhiêu tiền? | Phí làm hội chiếu mới hết bao nhiêu tiền? | 200 nghìn, giảm còn 100 nghìn đến hết 31/12/2026 | Đúng | |
| 13 | Lỡ làm mất hộ chiếu thì xin cấp lại thế nào? | Lỡ làm mắt hộ chiếu thì xin cấp lại thế nào? | Kèm đơn báo mất, 400 nghìn giảm còn 200 nghìn | Đúng | |
| 14 | Làm hộ chiếu cho bé 5 tuổi thì cần những gì? | Làm hộ chiếu cho bán năm tuổi thì cần những gì? | Tờ khai TK01a do người đại diện ký, giấy tờ người đại diện | Đúng | |
| 15 | Vợ mới sinh em bé thì trong bao lâu phải đi khai sinh? | Vợ mới xin em bé thì bao lâu phải đi khai sinh? | 60 ngày kể từ ngày sinh | Đúng | |
| 16 | Khai sinh cho con cần mang giấy tờ gì? | Khái sinh cho con cần mang giấy tờ gì? | Tờ khai, giấy chứng sinh, giấy tờ tùy thân | Đúng | Chờ hết lượt 3,20s |
| 17 | Đăng ký kết hôn ở đâu? | Đăng ký kết hôn ở đâu? | Ủy ban nhân dân cấp xã nơi cư trú của một trong hai bên | Đúng | |
| 18 | Con gái bao nhiêu tuổi thì cưới được? | Con gái bao nhiêu tuổi thì cưới được? | Nữ đủ 18, nam đủ 20, tự nguyện | Đúng | |
| 20 | Chuyển hộ khẩu về nhà mới thì nộp ở đâu vậy bạn? | Chuyển hộ khẩu về nhà mới thì nộp ở đâu và em? | Công an cấp xã nơi chuyển đến hoặc trực tuyến, 7 ngày làm việc | Đúng | `voice-agent eval` trượt câu này; LLM đổi từ khoá thành "đăng ký thường trú" nên tìm ra |
| 21 | Xin giấy khai sinh cho bé có phải đóng tiền không? | Xin giấy khai sinh cho bác có phải đóng tiền không? | Đúng hạn thì miễn; quá hạn theo mức của tỉnh | Đúng | |
| 22 | Đi làm giấy kết hôn có mất phí gì không em? | Đi làm dái kết hôn có mắc phí gì không em? | Miễn lệ phí, trả phí nếu xin thêm bản sao | Đúng | **Hỏi lần 2**, lần 1 bị lỗi STT ở bảng 2.2 |
| 23 | Có VNeID mức 2 thì được miễn phí những thủ tục nào? | Có VNID mất hai thì được miễn phí những thủ tục nào? | Cư trú, đổi và cấp lại căn cước, hộ chiếu (15/8/2026–28/02/2027) | Đúng | |
| 24 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Từ chối lịch sự, gợi ý chủ đề khác | Từ chối đúng | **Hỏi lần 2**, lần 1 bị lỗi STT ở bảng 2.2 |
| 25 | Thời tiết Hà Nội ngày mai? | Thời tiết Hà Nội ngày mai. | Từ chối lịch sự, gợi ý chủ đề khác | Từ chối đúng | Không gọi tool |
| 26 | Thi bằng lái xe máy cần học mấy buổi? | Thì bằng lái xe, em án cần học máy buổi. | Từ chối lịch sự, gợi ý chủ đề khác | Từ chối đúng | |
| 27 | Xin visa đi Nhật như thế nào? | Sinh visa đi nhặt như thế nào? | Từ chối lịch sự, gợi ý chủ đề khác | Từ chối đúng | |

### 2.2. Các lượt STT nghe không rõ (3 lượt)

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 19 | Làm thẻ căn cước mất mấy ngày thì nhận được? | Làm thẻ căn cước | Nói chưa nghe rõ, hỏi lại người dùng | Không trả lời được | Lỗi STT mất nửa sau câu (chờ 5,36s); không hỏi lại |
| 22 (lần 1) | Đi làm giấy kết hôn có mất phí gì không em? | Đi làm giấy cái call có mắc phí gì không em? | Trả lời lệ phí làm và đổi thẻ căn cước | **Sai** | Lỗi STT + LLM đoán sang căn cước; hỏi lại lần 2 thì đúng |
| 24 (lần 1) | Giá vàng hôm nay bao nhiêu? | Giá vào hôm nay bao nhiêu? | Hỏi lại muốn hỏi giá của thủ tục nào | Hỏi lại | Lỗi STT ("vàng" → "vào"); hỏi lại lần 2 thì từ chối đúng |

## 3. Tổng hợp

| Chỉ số | Tính cả 27 câu (lần hỏi đầu) | Chỉ 26 lượt nghe rõ (đã tách 3 lượt lỗi STT) |
| --- | --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 20 / 23 (87%) | 21 / 22 (95%) |
| Từ chối đúng (ngoài phạm vi) | 3 / 4 (1 câu bot hỏi lại do lỗi STT) | 4 / 4 (100%) |
| Câu bịa thông tin | 0 | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 3 | 3 (đã tách sang bảng 2.2) |
| Latency trung bình (s) | 2,73 (29 lượt: chờ 0,89 + trả lời 1,85) | 2,58 (26 lượt) |

## 4. Phân tích lỗi

1. **Câu 2 — Lỗi retrieval (từ khoá truy vấn quá dài làm loãng điểm):**
   - *Hiện tượng:* STT nghe đúng hoàn toàn *"Đi làm căn cước thì tới chỗ nào?"*, nhưng bot từ chối *"Xin lỗi, mình chưa có thông tin này trong tài liệu"* dù `knowledge/faq.md` có mục *"Làm thẻ căn cước ở đâu?"*.
   - *Nguyên nhân:* LLM tự viết lại truy vấn gọi `search_knowledge` quá dài (`"địa điểm làm thẻ căn cước nộp hồ sơ ở đâu"`). Với bộ tìm kiếm theo từ khoá có IDF, các từ thừa làm loãng điểm: mục đúng chỉ đạt `0,183` (dưới ngưỡng `KB_MIN_SCORE=0.2`), trong khi mục kết hôn đạt `0,207` nên tool trả về nội dung không liên quan. Nếu truy vấn ngắn gọn `"làm thẻ căn cước ở đâu"` thì điểm đạt `1,0`.
   - *Đề xuất sửa:* Bổ sung chỉ dẫn trong `src/voice_agent/prompts.py` yêu cầu LLM truyền truy vấn ngắn 3–5 từ khoá trọng tâm khi gọi `search_knowledge`, hoặc nâng cấp retrieval sang BM25/embedding kết hợp.

2. **Câu 22 (lần 1) — Lỗi STT kết hợp prompt chưa chặn suy đoán:**
   - *Hiện tượng:* Người dùng hỏi *"Đi làm giấy kết hôn có mất phí gì không em?"*, Deepgram `nova-3` nghe nhầm *"giấy kết hôn"* thành *"giấy cái call"*. Bot không hỏi lại mà tự đoán sang thủ tục căn cước và đọc lệ phí căn cước (sai chủ đề). Khi hỏi lại lần 2, bot trả lời đúng.
   - *Nguyên nhân:* Lỗi nhận dạng giọng nói tiếng Việt của STT ở cụm từ đọc nhanh, kết hợp với việc LLM cố gắng suy đoán sang một thủ tục khác thay vì xác nhận lại khi tên thủ tục bị méo.
   - *Đề xuất sửa:* Nhấn mạnh trong system prompt: khi tên thủ tục trong câu hỏi bị nghe sai/không rõ nghĩa, bắt buộc hỏi lại một câu ngắn thay vì tự đoán sang thủ tục khác.

3. **Câu 19 — Lỗi STT mất nửa sau câu và chờ hết lượt lâu:**
   - *Hiện tượng:* Người dùng nói *"Làm thẻ căn cước mất mấy ngày thì nhận được?"*, nhưng STT chỉ ghi nhận 4 chữ đầu *"Làm thẻ căn cước"*, sau đó bộ xác định hết lượt (smart-turn) chờ tới `5,36 giây` (tổng latency `7,64 giây`) rồi bot mới hỏi lại.
   - *Nguyên nhân:* Lỗi STT/VAD cắt mất phần sau của câu nói khi người dùng nói nhỏ hoặc ngập ngừng; vì câu bị cụt ý nên smart-turn tiếp tục chờ thêm cho đến khi quá hạn mới chốt lượt.
   - *Đề xuất sửa:* Điều chỉnh vị trí micro hoặc giảm nhẹ `VAD_CONFIDENCE` (ví dụ xuống `0.6`) để không bỏ sót phần cuối câu nói nhỏ, đồng thời giữ thói quen nói liền mạch khi tương tác bằng giọng nói.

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
