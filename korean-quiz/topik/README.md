# Dữ liệu luyện đề TOPIK II (Đọc, Viết 51–53)

- Đề + đáp án: trang chính thức topik.go.kr → 학습하기 → 토픽 기출문제 풀어보기 (kỳ 64, 83, 91, 96, 102).
  Các đoạn văn mà trang chính thức không công khai (tác phẩm văn học, câu 42–43, và 23–24 của kỳ 102) cũng không được đưa vào đây.
- `img/`: ảnh câu 5–10 (nén JPG). `imgtext.json`: chữ trong ảnh (OCR + sửa tay) để tra nghĩa.
- `own/set*.txt`: đề luyện tự soạn (không chép từ đề thật). `own/eoj_fix.json`: sửa tay các từ bị tách sai.
- `gloss/grammar_rules.txt`: luật nhận diện ngữ pháp trên chuỗi hình vị; `gloss/grammar_extra.txt`: ngữ pháp ngoài 2A–4B. Mục 2A–4B lấy từ `../grammar-data.js`.
- `gloss/`: nghĩa tiếng Việt soạn cho các từ gốc (g1–g4), đuôi/tiểu từ (gram.txt), nghĩa theo từ loại (tagged.txt).

Tạo lại `../topik-exams.js` và `../topik-dict.js`:
1. Tải `exam_{N}_2_r.js` của từng kỳ vào `raw/`, rồi chạy `tools/1_parse_official.py` (chỉ đọc file như văn bản, không chạy JS) → `exams.json`, `imgs.txt`
2. `tools/2_morph_kiwi.py` (cần `pip install kiwipiepy`) → `eoj.json`, rồi `tools/2b_build_dict.py` → `dict_all.json`
3. `tools/3_pack.py` → `topik-exams.js`, `topik-dict.js`
   (trước bước 2: `tools/1b_add_own.py` thêm đề tự soạn vào `exams.json`)
4. `tools/4_grammar.py` → `topik-grammar.js`. Chạy lại bước này mỗi khi đổi đề hoặc luật ngữ pháp.
5. `tools/5_writing.py` → `topik-writing.js` (câu viết 51–53, từ `own/write.json`, nghĩa bổ sung ở `gloss/write.txt`). Chạy lại sau bước 3.
   Câu 51–52 của đề thật không chép vào đây: chỉ có mô tả, đáp án tự soạn và link mở đề gốc. Câu 53 chỉ dùng số liệu, trình bày lại.
