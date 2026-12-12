# Ticket 002: Chỉ số nổi tiếng để chia độ khó

Ngày chạy: 2026-12-12. Mọi số liệu dưới đây lấy từ API thật (Wikidata, Wikimedia Pageviews) trong phiên này. Script ở `research/scripts/popularity_*`.

## Kết luận

**Dùng điểm ghép từ 2 chỉ số rẻ, cùng khoá theo Wikidata QID:**

```
điểm = 3 * log10(sitelinks_wp) + log10(max(pv_en_12th, 1))
```

- `sitelinks_wp` = số bản Wikipedia (ngôn ngữ) có bài về cầu thủ, đếm trên Wikidata (bỏ commons, wikidata, species...).
- `pv_en_12th` = tổng lượt xem en.wikipedia (all-access, user) của 12 tháng gần nhất (tháng 12/2025 đến 11/2026).
- Tỉ lệ 3:1 chọn theo độ lệch chuẩn của hai đại lượng log (sitelinks trải ~1.1 đến 2.3, lượt xem trải ~3.5 đến 7.2), không chỉnh theo kết quả test.
- Trên 40 cầu thủ test, điểm này xếp **đúng 100% cặp** theo mức nổi tiếng tôi gán tay (0 / 591 cặp đảo). Sitelinks đơn lẻ đảo 9 cặp, lượt xem en 12th đơn lẻ đảo 5 cặp.
- Nếu muốn rẻ hơn nữa: chỉ **sitelinks** (1 truy vấn SPARQL ~15 giây cho cả bộ) vẫn tách sạch nhóm vô danh khỏi nhóm "nghe quen" (khoảng trống 35 đến 43). Yếu ở đầu bảng (Haaland, Pedri, Vinícius bị xếp thấp).
- Thêm **file override tay** (vài chục dòng boost/hạ) làm lưới an toàn sau khi chơi thử với bạn bè: không chỉ số nào đo được "người VN biết ai".

Gợi ý ngưỡng (để ticket 004 chốt, chỉ là số đo được ở test set): Dễ ≥ 11.1, Vừa 9.8 đến 11.1, Khó < 9.8. Trên tập thật, Dễ tương ứng khoảng top 200 đến 300 (sitelinks ≥ 60 đến 65).

## Khoá join

- Khoá chính: **Wikidata QID**. Mỗi cầu thủ đều có `sitelinks`, ra cùng lúc với danh sách từ SPARQL.
- Trên 23.157 cầu thủ có P54 ở CLB Premier League/La Liga: **63% có Transfermarkt ID (P2446), 46% có FBref ID (P5750)**. Nếu nguồn data ticket 001 khoá theo TM ID thì join qua P2446 được ~63%, phần còn lại phải khớp tên + ngày sinh. Nên khoá theo QID.
- Pageviews cần **tiêu đề bài en.wikipedia**, lấy từ sitelink `enwiki` của chính QID đó. Không cần tìm theo tên.

## Bảng test 40 cầu thủ

"Tier tay" là phán đoán của tôi về độ nổi tiếng với người xem bóng đá VN (5 = ai cũng biết, 4 = quen, 3 = nghe tên, 1 = vô danh). Vu nên xem lại, đây là chuẩn duy nhất để chấm. Trong ngoặc là hạng (1 = cao nhất) theo từng chỉ số.

| Hạng điểm | Cầu thủ | Tier tay | sitelinks (hạng) | en 12th (hạng) | 8 ngôn ngữ 12th (hạng) | en từ 2015 (hạng) | Điểm 3·log(sl)+log(en12) |
|---|---|---|---|---|---|---|---|
| 1 | Lionel Messi | 5 | 198 (1) | 15.31M (2) | 27.12M (1) | 136.27M (2) | 14.08 |
| 2 | Cristiano Ronaldo | 5 | 186 (2) | 15.53M (1) | 25.54M (2) | 171.37M (1) | 14.00 |
| 3 | Erling Haaland | 5 | 94 (10) | 13.48M (3) | 22.16M (3) | 44.28M (4) | 13.05 |
| 4 | David Beckham | 5 | 119 (4) | 4.12M (4) | 5.89M (8) | 50.97M (3) | 12.84 |
| 5 | Zinedine Zidane | 5 | 123 (3) | 3.60M (7) | 7.32M (5) | 30.62M (7) | 12.83 |
| 6 | Ronaldo (R9) | 5 | 107 (5) | 3.64M (6) | 6.58M (6) | 29.85M (8) | 12.65 |
| 7 | Mohamed Salah | 5 | 100 (7) | 3.93M (5) | 6.19M (7) | 34.97M (5) | 12.59 |
| 8 | Ronaldinho | 5 | 101 (6) | 3.52M (8) | 7.67M (4) | 28.73M (9) | 12.56 |
| 9 | Thierry Henry | 5 | 88 (15) | 3.11M (9) | 4.70M (10) | 24.89M (10) | 12.33 |
| 10 | Wayne Rooney | 5 | 94 (11) | 2.34M (11) | 2.93M (11) | 30.98M (6) | 12.29 |
| 11 | Frank Lampard | 4 | 96 (8) | 1.47M (14) | 1.86M (16) | 18.11M (12) | 12.11 |
| 12 | Kevin De Bruyne | 4 | 90 (13) | 1.68M (12) | 2.85M (12) | 18.73M (11) | 12.09 |
| 13 | Vinícius Júnior | 4 | 75 (22) | 2.48M (10) | 4.80M (9) | 14.07M (17) | 12.02 |
| 14 | Son Heung-min | 4 | 76 (20) | 1.65M (13) | 2.41M (13) | 17.94M (13) | 11.86 |
| 15 | Steven Gerrard | 4 | 87 (16) | 1.08M (17) | 1.43M (21) | 16.05M (14) | 11.85 |
| 16 | Xavi | 4 | 89 (14) | 993k (20) | 1.76M (19) | 2.06M (26) | 11.84 |
| 17 | Cesc Fàbregas | 4 | 82 (18) | 1.26M (16) | 2.31M (14) | 12.08M (19) | 11.84 |
| 18 | Andrés Iniesta | 4 | 96 (9) | 772k (21) | 1.48M (20) | 13.31M (18) | 11.83 |
| 19 | Fernando Torres | 4 | 85 (17) | 1.06M (18) | 1.85M (17) | 14.84M (15) | 11.81 |
| 20 | Iker Casillas | 4 | 94 (12) | 733k (22) | 1.43M (22) | 10.12M (20) | 11.78 |
| 21 | Michael Owen | 4 | 76 (21) | 1.32M (15) | 1.78M (18) | 14.24M (16) | 11.76 |
| 22 | Pedri | 4 | 68 (23) | 1.02M (19) | 1.99M (15) | 6.50M (23) | 11.50 |
| 23 | Raúl | 4 | 77 (19) | 345k (26) | 967k (23) | 486k (34) | 11.20 |
| 24 | Dimitar Berbatov | 3 | 60 (25) | 485k (24) | 726k (24) | 6.99M (22) | 11.02 |
| 25 | Kieran Trippier | 3 | 53 (26) | 531k (23) | 637k (25) | 8.29M (21) | 10.90 |
| 26 | Santi Cazorla | 3 | 62 (24) | 291k (27) | 586k (26) | 4.56M (25) | 10.84 |
| 27 | Robbie Fowler | 3 | 43 (30) | 405k (25) | 462k (27) | 5.44M (24) | 10.51 |
| 28 | Joaquín | 3 | 46 (29) | 147k (28) | 345k (28) | 1.78M (27) | 10.16 |
| 29 | Jerzy Dudek | 3 | 48 (27) | 127k (29) | 197k (30) | 1.53M (28) | 10.15 |
| 30 | Gaizka Mendieta | 3 | 47 (28) | 97k (31) | 211k (29) | 1.37M (30) | 10.00 |
| 31 | Max Aarons | 1 | 35 (31) | 91k (32) | 100k (32) | 1.13M (31) | 9.59 |
| 32 | Vitaly Janelt | 1 | 24 (33) | 105k (30) | 195k (31) | 410k (35) | 9.16 |
| 33 | Jlloyd Samuel | 1 | 23 (34) | 68k (33) | 71k (33) | 1.46M (29) | 8.91 |
| 34 | Ricardo Fuller | 1 | 24 (32) | 41k (36) | 42k (36) | 582k (33) | 8.75 |
| 35 | Jack Stephens | 1 | 23 (35) | 43k (34) | 46k (34) | 652k (32) | 8.72 |
| 36 | Dean Kiely | 1 | 21 (37) | 20k (38) | 22k (39) | 215k (38) | 8.27 |
| 37 | Ben Thatcher | 1 | 16 (39) | 41k (35) | 44k (35) | 406k (36) | 8.23 |
| 38 | Michael Ricketts | 1 | 14 (40) | 24k (37) | 25k (38) | 275k (37) | 7.83 |
| 39 | Jon Moncayola | 1 | 21 (38) | 7k (39) | 17k (40) | 68k (39) | 7.82 |
| 40 | Aitor Ocio | 1 | 22 (36) | 3k (40) | 28k (37) | 52k (40) | 7.53 |

Khoảng điểm theo tier: tier 5 ≥ 12.29; tier 4 từ 11.20 đến 12.11; tier 3 từ 10.00 đến 11.02; tier 1 ≤ 9.59. Khoảng trống rõ ở ~12.2 và ~9.8; ranh tier 4/3 hẹp (Raúl 11.20, Berbatov 11.02).

Tương quan hạng Spearman với tier tay, và số cặp đảo (người tier cao bị xếp dưới người tier thấp, trên 591 cặp):

| Chỉ số | Spearman | Cặp đảo |
|---|---|---|
| Điểm ghép 3·log(sl)+log(en12) | 0.964 | 0 |
| sitelinks + lượt xem 8 ngôn ngữ 12th | 0.964 | 0 |
| Lượt xem 8 ngôn ngữ 12th | 0.960 | 2 |
| Lượt xem en 12th | 0.954 | 5 |
| Sitelinks Wikipedia | 0.942 | 9 |
| Đỉnh 12 tháng liên tiếp từ 2015 (8 ngôn ngữ) | 0.941 | 12 |
| Tổng lượt xem en từ 2015 | 0.923 | 18 |
| Số giải thưởng Wikidata (P166) | 0.886 | 10 |
| Lượt xem vi.wikipedia | 0.877 | 34 |
| Số trận ở CLB theo Wikidata (P1350) | 0.539 | 151 |

(8 ngôn ngữ = en, es, vi, de, fr, pt, it, ar. Không lấy hết ~50 ngôn ngữ vì rate limit, xem dưới.)

## Đánh giá từng chỉ số

- **Sitelinks (Wikidata):** ổn định theo thời gian, lấy cả bộ trong 1 truy vấn. Tách tier 1 (14 đến 35) khỏi tier 3 (43 đến 62) sạch. Điểm yếu: bão hoà ở đầu (Henry 88 < Lampard 96; Haaland 94, Pedri 68, Vinícius 75 thấp hơn độ nổi tiếng thật vì còn trẻ).
- **Lượt xem en 12 tháng:** tách tốt ở đầu bảng (Messi, Ronaldo, Haaland nổi hẳn) nhưng ở đáy lẫn lộn: Janelt (tier 1, 105k) xếp trên Mendieta (97k, tier 3), vì lượt xem phản ánh cả độ "hot" tạm thời của cầu thủ đang đá. Ghép với sitelinks sửa được.
- **Lượt xem vi.wikipedia:** không dùng. 11/40 cầu thủ không có bài tiếng Việt (0 lượt), Zidane chỉ 42k trong khi Aarons (tier 1) có 3k. Mẫu quá thưa để đo "người VN biết".
- **Tổng lượt xem từ 2015 và "đỉnh 12 tháng":** kém hơn 12 tháng gần nhất và **bị hỏng bởi đổi tên bài**: API tính theo tiêu đề, không theo bài. Xavi hiện ở "Xavi (footballer, born 1980)" chỉ có dữ liệu từ 2024-07 (tổng từ 2015 chỉ 2.1M so với 12 tháng gần 1.0M, xếp 26 thay vì top 15); Raúl ở "Raúl González" ~117 lượt/tháng đến 9/2025 rồi mới nhảy (bài mới đổi tên). Dùng cửa sổ ngắn gần đây với tiêu đề hiện hành thì ít bị hơn, và tỉ trọng 3:1 cho sitelinks (không bị ảnh hưởng) giảm tác hại thêm (Raúl vẫn xếp đúng tier 4).
- **Giá trị chuyển nhượng đỉnh Transfermarkt:** **chưa đo trực tiếp.** Không scrape Transfermarkt (điều khoản + chặn bot) và không tải dataset. Nguồn hợp lệ có sẵn là dataset `dcaribou/transfermarkt-datasets` (`player_valuations.csv`, hàng trăm nghìn dòng, cập nhật hàng tuần). Dự đoán theo lý thuyết: giá trị bị lạm phát mạnh sau ~2015 (Haaland, Pedri cao hơn cả Henry, Zidane thời đỉnh) và cầu thủ trước ~2003 thiếu dữ liệu, nên cần chia theo trung vị mỗi mùa mới dùng được. Không bù được thiên lệch "cầu thủ già nổi tiếng nhưng giá thấp". Không đáng công khi sitelinks + lượt xem đã đạt 0 cặp đảo.
- **Số trận / phút ở giải:** đo longevity chứ không đo độ nổi tiếng. Dữ liệu Wikidata (P1350) thưa (Aarons 0, Janelt 0) và đảo 151/591 cặp (Kiely 675 trận > Haaland 343). Không dùng làm điểm chính. Có thể dùng làm điều kiện tối thiểu để loại cầu thủ chưa ra sân.
- **Số trận đội tuyển:** chưa đo (Wikidata không có số cap sạch, cần nguồn khác). Sitelinks đã phản ánh một phần.
- **Số giải thưởng Wikidata (P166):** 0.886 nhưng đa số cầu thủ có 0 đến 1 giải nên không phân biệt tier 1/3/4. Bỏ.

## Thiên lệch cũ / mới

- **Lượt xem ưu ái người đang đá.** Thấy rõ: Raúl 345k (12 tháng) chỉ gấp ~3 lần Janelt 105k dù tầm vóc cách xa; Dudek 127k ≈ Janelt. Bù bằng cách chỉ cho lượt xem trọng số 1 so với 3 của sitelinks (sitelinks do người thuộc nhiều ngôn ngữ tạo, ít phụ thuộc cầu thủ còn đá hay không).
- **Sitelinks cũng nghiêng về cầu thủ gần đây:** theo năm cuối ở giải (tập 8.405 cầu thủ có ngày), tỉ lệ có ≥ 60 sitelinks là 0.7% (rời giải 2000 đến 04), 1.6% (05 đến 09), 2.2% (10 đến 14), 5.6% (15 đến 19), 10.8% (20 đến 24). Một phần là thật (ngôi sao gần đây nhiều hơn trong nhóm này), một phần là bài mới tạo nhiều ngôn ngữ hơn. Test set không đủ để tách hai nguyên nhân.
- **Cách sửa nếu playtest thấy thiếu huyền thoại cũ ở mức Dễ:** (1) tính hạng phần trăm **trong từng khoảng 5 năm** rồi lấy ngưỡng theo phần trăm; (2) thêm danh sách override tay; (3) dùng điểm sitelinks của bản en+es+de+fr làm nguồn thứ hai. Chưa làm vì chưa có bằng chứng cần thiết.
- Peak 12 tháng từ 2015 không giúp (Spearman thấp hơn 12 tháng gần nhất) và chỉ nhìn được từ 2015-07.

## Bulk: vài nghìn cầu thủ

### Bước 1: danh sách và sitelinks (rẻ)

- 1 truy vấn SPARQL (`popularity_both.rq`, chạy bằng `popularity_sparql_both.sh`) trả về **23.157 cầu thủ** có P54 ở CLB thuộc Premier League hoặc La Liga, gồm sitelinks, TM ID, FBref ID, năm đầu/cuối (từ qualifier P580/P582). Mất **~15 giây**, file 15 MB.
- 5.687 trong số đó **không có ngày** ở P54, không lọc được theo mùa bằng Wikidata. Lọc theo mùa là việc của ticket nguồn data (và danh sách này gồm cả trẻ, mượn, huấn luyện viên từng đá, nên cần nguồn data chính lọc lại).
- Giới hạn gặp phải: WDQS trả 429 "1 req / min" (thông báo nói luật này lập trong lúc sự cố WDQS, có thể chỉ là tạm thời). Một POST mỗi phút vẫn đủ. Truy vấn gộp cả hai giải gửi bằng POST chạy tốt (15 giây); bản đầu của tôi dùng helper retry với timeout ngắn nên bị treo, không phải do truy vấn.

### Bước 2: lượt xem (đắt hơn, chỉ cho nhóm trên)

- Mỗi cầu thủ 1 lời gọi `per-article/en.wikipedia/all-access/user/<title>/monthly/20251201/20261130`. Sau 12 tháng cộng lại.
- **Tốc độ thực đo được:** 1 req/giây được lúc ngắn, nhưng chạy liên tục bị 429 (Retry-After 25 đến 50 giây); 301 lời gọi mất 26 phút (~0.19 lời gọi/giây). IP thực nghiệm có thể là IP chia sẻ và dùng User-Agent chung chung; khi build thật nên dùng User-Agent có liên hệ theo khuyến nghị của Wikimedia để được hạn mức tốt hơn.
- Ước lượng cho bộ thật: chỉ lấy lượt xem cho ứng viên **sitelinks ≥ 35** (~1.500 đến 2.000 người; phần còn lại luôn là Khó), khoảng **1.500 đến 2.000 lời gọi**: ~25 phút nếu 1 req/giây, ~2,5 đến 3 giờ nếu như tốc độ thực tế đo được. Chạy offline qua đêm, có cache theo (project, title) nên chạy lại mỗi mùa chỉ gọi người mới. Lấy cả ~50 ngôn ngữ cho vài nghìn người là không khả thi (~100k lời gọi), nên chỉ en (hoặc en+es).
- Phương án không bị rate limit: file dump `pageview_complete/monthly/2026/2026-10/pageviews-202610-user.bz2` (~3,9 GB, mọi dự án). Đọc luồng một lần, lọc `en.wikipedia`, ra lượt xem cả triệu bài. Bù lại phải tải ~4 GB mỗi tháng và chỉ được 1 tháng (nhiễu hơn 12 tháng). Giữ làm phương án dự phòng.

### Phân bố sitelinks trên tập thật

Tập 8.405 cầu thủ có ngày hoạt động ≥ 2000 ở PL/La Liga theo Wikidata:

| Top | sitelinks ≥ |
|---|---|
| 100 | 76 |
| 200 | 65 |
| 300 | 60 |
| 500 | 53 |
| 750 | 47 |
| 1000 | 43 |
| 1500 | 36 |
| 2000 | 31 |
| 3000 | 23 |

Đối chiếu test set vào phân bố: Messi/Ronaldo (186 đến 198) top 5; Henry (88) khoảng top 50; Pedri (68) ~top 200; Cazorla (62) ~top 270; Trippier (53) ~top 500; Dudek (48) ~top 700; Fowler (43) ~top 1000; Aarons (35) ~top 1700; Janelt/Samuel (23 đến 24) ~top 3000; Ricketts (14) ngoài top 3500. Nghĩa là: **Dễ ≈ top 200 đến 300, Vừa ≈ top 300 đến 1000, Khó ≈ phần còn lại.** Số tuyệt đối còn đổi khi bộ cầu thủ được lọc theo mùa thật (tập thô còn lẫn người ít tên).

Chưa tính được phân bố của **điểm ghép** trên tập thật (chưa lấy lượt xem cho vài nghìn người, xem bước 2). Cần làm khi build script (ticket 005).

## Hạn chế

- 40 cầu thủ, tier tay do một người gán. Đủ để loại chỉ số kém (apps, vi pageviews) và chọn hướng, chưa đủ để chốt ngưỡng chính xác.
- Trọng số 3:1 chưa được kiểm trên tập lớn.
- Thiếu nhóm cầu thủ La Liga cũ vô danh trong test (chỉ có Ocio, Moncayola).
- Chưa đo Transfermarkt value, số cap, danh hiệu CLB.
- Đổi tên bài (page move) có thể làm sai lượt xem của một số cầu thủ; nên rà các trường hợp lượt xem 12 tháng thấp bất thường so với sitelinks.

## Script (đều ở `research/scripts/`)

- `popularity_resolve.py`: tìm QID theo tên (wbsearchentities), có backoff.
- `popularity_test30.py`: lấy sitelinks, claims, pageviews cho 40 cầu thủ; ghi cache `*.pv.json`.
- `popularity_rank.py`: xếp hạng từng chỉ số, Spearman, cặp đảo.
- `popularity_table.py`: in bảng Markdown ở trên.
- `popularity_both.rq` + `popularity_sparql_both.sh`: truy vấn bulk (1 POST WDQS).
- `popularity_bulk_stats.py`: phân bố sitelinks, độ phủ TM/FBref, thiên lệch theo thập niên.
- `popularity_http.py`: helper HTTP với Retry-After, User-Agent chung chung.

Dữ liệu trung gian (JSON) nằm ở thư mục scratchpad của phiên, không lưu trong repo.

## Nguồn

- Wikidata: `wbgetentities`, `wbsearchentities`, SPARQL `wikibase:sitelinks`, property P54 (member of sports team), P118 (league), P2446 (Transfermarkt player ID), P5750 (FBref player ID), P1350 (matches played), P166 (award received). https://www.wikidata.org, https://query.wikidata.org
- Wikimedia Pageviews REST API: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/...` Chính sách truy cập (cần User-Agent, hạn mức theo danh tính): https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html
- Dump lượt xem hàng tháng: https://dumps.wikimedia.org/other/pageview_complete/monthly/
- Dataset Transfermarkt (chưa tải): https://github.com/dcaribou/transfermarkt-datasets
