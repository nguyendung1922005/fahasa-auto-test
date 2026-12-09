# Làm việc với Jira – Bài tập lớn INT1401, Nhóm 08 (Sahafa Book Store)

Jira là **nơi nhóm làm việc hằng ngày**: chia việc, giữ ca kiểm thử, ghi lỗi, xem tiến độ.
Hồ sơ Excel `INT1401_Nhom08_HoSoKiemThu.xlsx` vẫn là **bản nộp chính**. Mọi thứ trên Jira dùng **cùng mã** với Excel (TC_…, BUG-…, YC-…, KB-…), nên đối chiếu hai bên rất dễ.

| Trong hồ sơ Excel | Trên Jira |
|---|---|
| Sheet 02 – phân công | Assignee của từng Task |
| Sheet 03 – YC-01…YC-40 | Nhãn `YC-xx` (hoặc issue Requirement nếu dùng Xray) |
| Sheet 05 – KB-01… | Nhãn `KB-xx` + Component theo cụm chức năng |
| Sheet 07 – 66 ca hộp đen | 66 issue ca kiểm thử (Task nhãn `testcase`, hoặc Test của Xray) |
| Sheet 09/10 – thủ tục, sổ kết quả | Sprint "Chạy kiểm thử" + Test Execution (Xray) |
| Sheet 11 – BUG-01…BUG-09 | 9 issue loại Bug |
| Sheet 12, 14, 15 – chỉ số, truy vết, tổng kết | Dashboard + bộ lọc JQL + báo cáo Xray, chụp ảnh chèn vào Word |

Các tệp đã chuẩn bị sẵn trong thư mục `jira/`:

| Tệp | Dùng để |
|---|---|
| `tao_csv_jira.py` | Đọc hồ sơ Excel, sinh lại các CSV bên dưới (chạy lại mỗi khi sửa Excel) |
| `csv/01_cong_viec.csv` | 5 Epic (giai đoạn) + 18 Task (sản phẩm nộp ở sheet 16) |
| `csv/02_ca_kiem_thu.csv` | 66 ca kiểm thử, nhập bằng trình nhập CSV có sẵn của Jira |
| `csv/02_ca_kiem_thu_xray.csv` | Cùng 66 ca, mỗi bước một dòng, cho Xray Test Case Importer |
| `csv/03_loi.csv` | 9 lỗi BUG-01…BUG-09 |

```powershell
python jira/tao_csv_jira.py
```

---

## 1. Tạo site và dự án (nhóm trưởng làm, 15 phút)

1. Vào https://www.atlassian.com/software/jira/free → tạo site miễn phí (gói Free cho tối đa **10 người**, đủ cho nhóm).
2. **Create project** → chọn mẫu **Scrum** → chọn **Company-managed** (cần để có Component và sửa được workflow).
   - Tên: `Sahafa – Kiểm thử Nhóm 08`, Key: **`SHF`**.
3. **Project settings → Access / People** → mời thành viên bằng email. Nhóm trưởng là *Administrator*, còn lại là *Member*. Mời thêm giảng viên ở quyền *Viewer* nếu thầy/cô yêu cầu xem.
4. **Project settings → Components**, tạo đúng các cụm chức năng của sheet 03/05:
   `Trang chủ`, `Tìm kiếm & lọc`, `Chi tiết sách`, `Giỏ hàng & thanh toán`, `Đăng nhập/Đăng ký`, `API`, `Trang tĩnh`, `Giao diện điện thoại`.
   Đặt *Component lead* = người đứng tên cụm đó ở sheet 02 → issue mới trong cụm tự giao cho người này.

### Quy ước chung (dán vào trang Summary của project)

- Tiêu đề issue luôn bắt đầu bằng mã: `[TC_SEARCH_03] …`, `[BUG-04] …`.
- Nhãn: `testcase`, `TC_xxx`, `KB-xx`, `YC-xx`, `BUG-xx`, `tu_dong` (ca đã tự động hoá), `sheet_07`…
- Độ ưu tiên: Cao → **High**, Trung bình → **Medium**, Thấp → **Low**.
- Không ai sửa Excel mà không cập nhật Jira, và ngược lại. Cuối mỗi buổi, người đứng tên cụm tự đối chiếu.

---

## 2. Chia việc

### 2.1. Nhập danh sách công việc

**⚙ Settings → System → External system import → CSV** (cần quyền admin site) → chọn `csv/01_cong_viec.csv`, encoding **UTF-8**, dấu phân cách `,` → chọn project `SHF` → ghép cột:

| Cột CSV | Trường Jira |
|---|---|
| Issue Id | Issue ID |
| Issue Type | Issue Type |
| Summary / Description / Priority / Labels | trường cùng tên |
| Parent | Parent (đưa Task vào Epic) |
| Assignee | Assignee (đang để trống) |

Nếu ghép `Parent` báo lỗi: bỏ cột đó, nhập xong thì chọn các Task → **Bulk change → Edit → Parent** để gán Epic.

### 2.2. Giao việc

Sau khi nhập, nhóm trưởng mở **Backlog**, gán Assignee cho từng Task theo sheet 02 (cột "Cụm chức năng đứng tên" và "Việc thêm ngoài cụm"). Gợi ý cho nhóm 5 người:

| Người | Phụ trách |
|---|---|
| Nhóm trưởng | Sheet 02, 04, 12, 15; quản lý Jira, dashboard, nộp bài |
| TV2 | Trang chủ + Trang tĩnh + Giao diện điện thoại (KB-01…03, KBA-01/06/07) |
| TV3 | Tìm kiếm & lọc (KBA-02), sheet 06 |
| TV4 | Chi tiết sách + Giỏ hàng/thanh toán (KBA-03), sheet 08 |
| TV5 | Đăng nhập/Đăng ký + API (KBA-04/05), khung Selenium, sheet 13 |

Việc lớn (ví dụ "Viết ca kiểm thử hộp đen") nên tách **Sub-task** theo từng người: "Ca TC_SEARCH_* – TV3", "Ca TC_AUTH_* – TV5"…

### 2.3. Sprint

Mỗi giai đoạn (Epic) là một Sprint 1 tuần:

| Sprint | Epic | Kết thúc khi |
|---|---|---|
| Sprint 1 | Khởi động và đặc tả | Sheet 02–04 xong |
| Sprint 2 | Thiết kế kiểm thử | 66 ca có trên Jira, sheet 05–09 xong |
| Sprint 3 | Tự động hoá | `pytest` chạy hết KBA-01…07 |
| Sprint 4 | Chạy kiểm thử và báo lỗi | Đủ 2 lượt chạy, mọi lỗi có Bug trên Jira |
| Sprint 5 | Tổng kết và nộp | Sheet 12–16 xong, nén bài |

Mỗi người: kéo thẻ trên **Board** `To Do → In Progress → Done` ngay khi bắt đầu/xong; ghi **Log work** (giờ thực tế) trên issue — cộng lại là số "tổng giờ công cả nhóm" cho sheet 15 mục 3.

---

## 3. Up ca kiểm thử

Chọn **một** trong hai cách. Cách B đẹp hơn và có báo cáo truy vết, nhưng cần cài app.

### Cách A – Không cần app (Jira trần)

1. Nhập `csv/02_ca_kiem_thu.csv` như mục 2.1, chọn Issue Type = **Task** (đã ghi sẵn trong tệp). Mỗi ca có nhãn `testcase`, mã TC, KB, YC.
2. Mô tả của mỗi ca đã có đủ: tiền điều kiện, dữ liệu, các bước, kết quả mong đợi, hậu điều kiện.
3. Ghi kết quả chạy: thêm 2 trạng thái **Passed** và **Failed** vào workflow (Project settings → Workflows → Edit), hoặc dùng nhãn `L1_dat` / `L1_khong_dat`. Ca Failed thì **Link issue → "is blocked by"** tới Bug tương ứng.

### Cách B – Dùng Xray (khuyên dùng nếu cài được)

1. **Apps → Explore more apps → Xray Test Management** → cài (xem giá/bản dùng thử trên Marketplace; Zephyr là lựa chọn thay thế tương tự).
2. **Project settings → Xray settings → bật các issue type** Test, Test Set, Test Plan, Test Execution, Precondition.
3. **Testing board → Test Case Importer → CSV** → chọn `csv/02_ca_kiem_thu_xray.csv`, ghép cột:
   - `TCID` → *Test Case Identifier* (các dòng cùng TCID gộp thành 1 Test nhiều bước)
   - `Summary`, `Priority`, `Labels` → trường cùng tên; `Precondition` → Description (hoặc Precondition)
   - `Action` → *Action*, `Data` → *Data*, `Expected Result` → *Expected Result*
   - Test type: **Manual**
4. Tạo **Test Set** theo kịch bản (`KB-01`, `KB-02`…) và một **Test Plan** "Kế hoạch kiểm thử Sahafa" chứa cả 66 Test.
5. Mỗi lượt chạy (L1, L2…) là một **Test Execution** trong Test Plan. Người chạy mở từng Test → bấm **PASS / FAIL**, đính kèm ảnh; FAIL thì bấm **Create Defect** để sinh Bug liên kết sẵn.

**Đẩy kết quả pytest tự động lên Xray.** Bộ kiểm thử đã sinh `kichban_tu_dong/bao_cao/junit_lan1.xml`. Tạo API key ở **Apps → Xray → API Keys**, rồi:

```powershell
$env:XRAY_CLIENT_ID="..."; $env:XRAY_CLIENT_SECRET="..."
```

```powershell
$token = Invoke-RestMethod -Method Post -Uri "https://xray.cloud.getxray.app/api/v2/authenticate" -ContentType "application/json" -Body (@{client_id=$env:XRAY_CLIENT_ID; client_secret=$env:XRAY_CLIENT_SECRET} | ConvertTo-Json)
Invoke-RestMethod -Method Post -Uri "https://xray.cloud.getxray.app/api/v2/import/execution/junit?projectKey=SHF" -Headers @{Authorization="Bearer $token"} -ContentType "text/xml" -InFile "kichban_tu_dong/bao_cao/junit_lan1.xml"
```

Xray tự tạo một Test Execution và các Test loại *Generic* (mỗi hàm pytest một Test). Đặt tên Test Execution là "L1 – tự động 08/12". Đừng commit client secret vào mã.

---

## 4. Báo lỗi

### 4.1. Đưa 9 lỗi hiện có lên

1. Nhập `csv/03_loi.csv` (Issue Type = **Bug**, cột `Environment` → trường Environment).
2. Mở từng Bug → **Attach** ảnh từ `kichban_tu_dong/bao_cao/anh/` (đổi tên thành `BUG-01.png`… đúng quy ước nộp bài).
3. **Link issue**: Bug **"is caused by"/"relates to"** ca kiểm thử (TC) đã phát hiện ra nó (cách B: dùng nút Create Defect hoặc link loại *Defect*).
4. Ghi key Jira (ví dụ `SHF-87`) vào cột *Ghi chú* của sheet 11 để hai bên trỏ được tới nhau.

### 4.2. Ghi lỗi mới (mẫu bắt buộc)

```
Tiêu đề: [BUG-10] <hành động> thì <hậu quả sai>, ngắn, nói được lỗi
Môi trường: Windows 11, Chrome 158, 1366x768 – sahafa.dungcan.id.vn ngày dd/mm
Mã TC phát hiện: TC_xxx    Mã YC vi phạm: YC-xx
Tiền điều kiện: ...
Các bước tái hiện: 1. ... 2. ...
Kết quả thực tế: ...
Kết quả mong đợi + căn cứ: ... (theo YC-xx / thông báo của hệ thống)
Mức nghiêm trọng: Cao/Trung bình/Thấp   Tần suất: Luôn / x trên y lần
Bằng chứng: ảnh BUG-10.png (đính kèm)
```

Mỗi lỗi **phải trỏ về một mã YC** và **có ảnh/video** (yêu cầu sheet 16, mục 11).

### 4.3. Vòng đời lỗi

Sửa workflow của Bug (Project settings → Workflows) cho khớp cột *Trạng thái* sheet 11:

```
Mới → Đã xác nhận → Đang sửa → Đã sửa (chờ kiểm lại) → Đóng
                                        ↘ Mở lại → Đang sửa
```

- Người phát hiện tạo ở **Mới**; người thứ hai tái hiện được thì chuyển **Đã xác nhận** (tránh báo nhầm).
- Website không phải của nhóm, nên khi bên vận hành báo đã sửa (hoặc có bản mới), chạy **lượt xác nhận lại** → đạt thì **Đóng**, không thì **Mở lại**. Ghi lượt chạy vào trường *Fix version* hoặc comment, đồng bộ cột "Lượt chạy xác nhận lại" ở sheet 11.
- Lỗi chưa đủ căn cứ (như OBS-01 thời gian tải) ghi nhãn `theo_doi`, không tính vào số lỗi.

---

## 5. Tạo báo cáo

### 5.1. Bộ lọc JQL (Filters → Advanced → Save filter)

| Tên filter | JQL |
|---|---|
| Ca kiểm thử | `project = SHF AND labels = testcase` |
| Ca chưa tự động | `project = SHF AND labels = testcase AND labels != tu_dong` |
| Lỗi đang mở | `project = SHF AND issuetype = Bug AND status not in (Đóng)` |
| Lỗi mức Cao | `project = SHF AND issuetype = Bug AND priority in (Highest, High)` |
| Lỗi theo yêu cầu | `project = SHF AND issuetype = Bug AND labels = YC-25` |
| Việc của tôi | `project = SHF AND assignee = currentUser() AND statusCategory != Done` |
| Việc trễ | `project = SHF AND duedate < now() AND statusCategory != Done` |

### 5.2. Dashboard "Nhóm 08 – Tiến độ kiểm thử"

**Dashboards → Create dashboard** → thêm gadget, mỗi gadget dùng một filter ở trên:

| Gadget | Cấu hình | Dùng cho |
|---|---|---|
| Pie Chart | Filter "Lỗi đang mở", theo *Priority* | Sheet 12, 15: phân bố lỗi theo mức độ |
| Two Dimensional Filter Statistics | Bug × Component / Status | Lỗi theo cụm chức năng |
| Created vs Resolved Chart | Filter tất cả Bug, theo ngày | Xu hướng tìm/sửa lỗi |
| Sprint Burndown | Board SHF | Tiến độ từng tuần |
| Assigned to me / Workload Pie Chart | theo Assignee | Phân công đều chưa |
| Xray Test Runs Summary / Test Coverage (nếu có Xray) | Test Plan | Tỉ lệ đạt, độ phủ yêu cầu |

### 5.3. Đưa số liệu vào hồ sơ

- **Sheet 12 (16 chỉ số)**: lấy số từ dashboard, ví dụ tỉ lệ đạt = 67/81 test tự động đã chạy, mật độ lỗi = số Bug / số YC, tỉ lệ lỗi mức Cao = 4/9.
- **Sheet 14 (ma trận truy vết)**: Xray → **Traceability report** (YC → Test → Execution → Bug); không có Xray thì xuất filter "Ca kiểm thử" ra CSV và lọc theo nhãn YC.
- **Sheet 15 + Word**: chụp dashboard, Sprint report (Reports → Sprint report), Burndown; chèn vào mục kết quả. Tổng giờ công: Reports → *Time tracking* hoặc xuất *Log work*.
- **Xuất dữ liệu**: mở filter → **Export → CSV (all fields)** để làm phụ lục hoặc kiểm tra chéo với Excel.

---

## 6. Nhịp làm việc hằng tuần

| Khi | Việc |
|---|---|
| Đầu tuần (họp 15 phút) | Mở Sprint mới, kéo Task từ Backlog, gán người, đặt Due date |
| Mỗi ngày | Kéo thẻ trên Board, comment chỗ vướng, Log work |
| Mỗi lượt chạy | Chạy `cd kichban_tu_dong; python chay_kiem_thu.py` → đẩy JUnit lên Xray (hoặc cập nhật trạng thái ca) → tạo Bug cho ca mới không đạt |
| Cuối tuần | Complete sprint, chụp Sprint report; chạy `python jira/tao_csv_jira.py` nếu Excel đổi; đối chiếu số ca/số lỗi Jira = Excel |
| Trước khi nộp | Mọi Bug có ảnh + YC, mọi Task Done, chụp dashboard cuối cùng |

---

## 7. Để Claude thao tác Jira trực tiếp

Có thể để Claude tự tạo issue, gán người, ghi lỗi thay vì nhập CSV tay: bật kết nối **Atlassian** (gõ `/mcp` trong Claude Code, chọn atlassian, đăng nhập). Sau đó chỉ cần nói "đưa 66 ca kiểm thử lên project SHF" hoặc "tạo Bug cho các ca không đạt ở lượt 2".
