"""Xuất hồ sơ kiểm thử Excel ra các tệp CSV để nhập vào Jira.

Chạy (đóng file Excel trước):
    python jira/tao_csv_jira.py

Tạo trong jira/csv/:
    01_cong_viec.csv      Epic + Task chia việc (theo sheet 16 danh mục nộp)
    02_ca_kiem_thu.csv    66 ca kiểm thử (sheet 07 phần A) - nhập bằng Jira CSV importer
    02_ca_kiem_thu_xray.csv  Cùng 66 ca, mỗi bước một dòng - nhập bằng Xray Test Case Importer
    03_loi.csv            Lỗi (sheet 11) - issue type Bug
"""
import csv
from pathlib import Path

import openpyxl

GOC = Path(__file__).resolve().parent.parent
HO_SO = GOC / "INT1401_Nhom08_HoSoKiemThu.xlsx"
RA = Path(__file__).resolve().parent / "csv"

UU_TIEN = {"Cao": "High", "Trung bình": "Medium", "Thấp": "Low", "Rất cao": "Highest"}
MUC_LOI = {"Cao": "High", "Trung bình": "Medium", "Thấp": "Low", "Nghiêm trọng": "Highest"}

# Epic = giai đoạn của bài tập lớn; Task = sản phẩm phải nộp (sheet 16) + việc kỹ thuật.
# (summary, mô tả / tiêu chí xong, sheet, độ ưu tiên)
CONG_VIEC = {
    "Giai đoạn 1 – Khởi động và đặc tả": [
        ("Điền thông tin nhóm, nguồn hệ thống, phân công", "Sheet 02 có bằng chứng nguồn hợp lệ của hệ thống", "02", "High"),
        ("Viết đặc tả yêu cầu (SRS)", "Sheet 03: tối thiểu 30 yêu cầu, ít nhất 3 yêu cầu phi chức năng có ngưỡng đo được", "03", "High"),
        ("Lập kế hoạch kiểm thử", "Sheet 04 + tệp Word: đủ 15 mục, mục 12 tiêu chuẩn hoàn thành đo được", "04", "High"),
    ],
    "Giai đoạn 2 – Thiết kế kiểm thử": [
        ("Viết kịch bản kiểm thử", "Sheet 05 phủ đủ các cụm chức năng đã phân công", "05", "High"),
        ("Phân tích lớp tương đương và giá trị biên", "Sheet 06: mỗi điều kiện đầu vào quan trọng có một dòng", "06", "Medium"),
        ("Viết ca kiểm thử hộp đen", "Sheet 07 phần A: tối thiểu 60 ca, đủ tiền điều kiện, bước, kết quả mong đợi. Đưa ca lên Jira (02_ca_kiem_thu.csv)", "07", "High"),
        ("Viết ca kiểm thử hộp trắng và đo độ phủ", "Sheet 07 phần B: đủ số hàm được giao, có V(G) và số đo độ phủ thật", "07", "High"),
        ("Chuẩn bị dữ liệu kiểm thử", "Sheet 08: mọi bộ dữ liệu tái tạo được, dữ liệu cá nhân đã ẩn danh", "08", "Medium"),
        ("Viết thủ tục kiểm thử", "Sheet 09: thứ tự chạy rõ, có bước dọn dữ liệu", "09", "Medium"),
    ],
    "Giai đoạn 3 – Tự động hoá": [
        ("Dựng khung Selenium + pytest (Page Object, conftest)", "Thư mục kichban_tu_dong/ chạy được bằng lệnh pytest", "13", "High"),
        ("Tự động hoá KBA-01..KBA-07", "Mỗi KBA có test, gắn mã TC; ghi lệnh chạy ở sheet 13", "13", "High"),
    ],
    "Giai đoạn 4 – Chạy kiểm thử và báo lỗi": [
        ("Chạy lượt 1 và ghi sổ kết quả", "Sheet 10 có lượt 1; kết quả đưa lên Jira (Test Execution hoặc cập nhật trạng thái ca)", "10", "High"),
        ("Ghi báo cáo lỗi lên Jira", "Mỗi lỗi là một Bug trên Jira, trỏ về mã YC, có ảnh bằng chứng; đồng bộ sheet 11", "11", "High"),
        ("Chạy lượt xác nhận lại (re-test) sau khi lỗi được sửa", "Sheet 10 có lượt 2 sau khi lỗi được sửa; đóng hoặc mở lại Bug trên Jira", "10", "High"),
    ],
    "Giai đoạn 5 – Tổng kết và nộp bài": [
        ("Đánh giá rủi ro và 16 chỉ số", "Sheet 12: đủ 16 chỉ số, mỗi chỉ số có nhận xét (lấy số liệu từ dashboard Jira)", "12", "Medium"),
        ("Hoàn thiện ma trận truy vết", "Sheet 14: mỗi mã YC có đúng một dòng", "14", "High"),
        ("Viết báo cáo tổng kết", "Sheet 15 + tệp Word: đủ 13 mục, mục 5 và mục 8 không bỏ trống. Chèn ảnh báo cáo Jira", "15", "High"),
        ("Gom bằng chứng và nén bài nộp", "Ảnh đặt tên theo mã TC/mã lỗi; nén INT1401_Nhom08.zip", "16", "Medium"),
    ],
}


def ghi(ten, cot, dong):
    RA.mkdir(exist_ok=True)
    # UTF-8 không BOM: BOM làm Jira đọc sai tên cột đầu tiên.
    with open(RA / ten, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cot)
        w.writerows(dong)
    print(f"{ten}: {len(dong)} dòng")


def s(v):
    return "" if v is None else str(v).strip()


def nhan(*ma):
    """Mã như 'YC-01, YC-02' -> ['YC-01', 'YC-02'] (nhãn Jira không chứa dấu cách)."""
    ra = []
    for m in ma:
        ra += [x.strip().replace(" ", "_") for x in s(m).replace(";", ",").split(",") if x.strip() and x.strip() != "—"]
    return ra


def xuat_cong_viec():
    cot = ["Issue Id", "Issue Type", "Summary", "Description", "Priority", "Parent", "Labels", "Assignee"]
    dong, i = [], 0
    for epic, tasks in CONG_VIEC.items():
        i += 1
        ma_epic = i
        dong.append([ma_epic, "Epic", epic, "", "High", "", "giai_doan", ""])
        for ten, mota, sheet, ut in tasks:
            i += 1
            dong.append([i, "Task", ten, f"Tiêu chí xong: {mota}\nNơi nộp: sheet {sheet} trong INT1401_Nhom08_HoSoKiemThu.xlsx",
                         ut, ma_epic, f"sheet_{sheet}", ""])
    ghi("01_cong_viec.csv", cot, dong)


def doc_ca_kiem_thu(wb):
    ws = wb["07_CaKiemThu"]
    for r in ws.iter_rows(min_row=6, values_only=True):
        if s(r[0]).startswith("PHẦN B"):
            break
        if s(r[0]).startswith("TC_"):
            yield r


def xuat_ca_kiem_thu(wb):
    toi_da_nhan = 6
    cot = ["Issue Type", "Summary", "Description", "Priority"] + ["Labels"] * toi_da_nhan
    cot_xray = ["TCID", "Summary", "Priority", "Labels", "Precondition", "Action", "Data", "Expected Result"]
    dong, dong_xray = [], []
    for r in doc_ca_kiem_thu(wb):
        ma, kb, yc, pt, tieu_de, loai, tien_dk, du_lieu, buoc, mong_doi, hau_dk, ut, tu_dong = (s(x) for x in r[:13])
        tom_tat = f"[{ma}] {tieu_de}"
        mo_ta = (f"*Mã TC:* {ma} | *Kịch bản:* {kb} | *Yêu cầu:* {yc} | *Phân tích:* {pt or '—'}\n"
                 f"*Loại ca:* {loai} | *Tự động hoá:* {tu_dong}\n\n"
                 f"h3. Tiền điều kiện\n{tien_dk}\n\nh3. Dữ liệu đầu vào\n{du_lieu}\n\n"
                 f"h3. Các bước\n{buoc}\n\nh3. Kết quả mong đợi\n{mong_doi}\n\nh3. Hậu điều kiện cần dọn\n{hau_dk}")
        nh = ["testcase", ma] + nhan(kb, yc) + (["tu_dong"] if tu_dong == "Có" else [])
        nh = (nh + [""] * toi_da_nhan)[:toi_da_nhan]
        dong.append(["Task", tom_tat, mo_ta, UU_TIEN.get(ut, "Medium")] + nh)

        cac_buoc = [b.strip() for b in buoc.split("\n") if b.strip()] or [buoc]
        for j, b in enumerate(cac_buoc):
            cuoi = j == len(cac_buoc) - 1
            dong_xray.append([ma,
                              tom_tat if j == 0 else "",
                              UU_TIEN.get(ut, "Medium") if j == 0 else "",
                              " ".join(nhan(kb, yc)) if j == 0 else "",
                              tien_dk if j == 0 else "",
                              b,
                              du_lieu if j == 0 else "",
                              mong_doi if cuoi else ""])
    ghi("02_ca_kiem_thu.csv", cot, dong)
    ghi("02_ca_kiem_thu_xray.csv", cot_xray, dong_xray)


def xuat_loi(wb):
    ws = wb["11_BaoCaoLoi"]
    cot = ["Issue Type", "Summary", "Description", "Priority", "Labels", "Labels", "Labels", "Labels", "Environment"]
    dong = []
    for r in ws.iter_rows(min_row=4, values_only=True):
        if not s(r[0]).startswith(("BUG", "OBS")):
            continue
        (ma, ngay, nguoi, tc, yc, tieu_de, moi_truong, phien_ban, tien_dk, buoc,
         thuc_te, mong_doi, nghiem_trong, ut_sua, tan_suat, bang_chung, *_) = (s(x) for x in r[:20])
        cac_buoc = "\n".join(f"# {b.split('. ', 1)[-1]}" for b in buoc.split("|") if b.strip())
        mo_ta = (f"*Mã lỗi:* {ma} | *Phát hiện bởi ca:* {tc} | *Vi phạm yêu cầu:* {yc}\n"
                 f"*Mức nghiêm trọng:* {nghiem_trong} | *Tần suất:* {tan_suat} | *Phiên bản:* {phien_ban}\n\n"
                 f"h3. Tiền điều kiện\n{tien_dk}\n\nh3. Các bước tái hiện\n{cac_buoc}\n\n"
                 f"h3. Kết quả thực tế\n{thuc_te}\n\nh3. Kết quả mong đợi và căn cứ\n{mong_doi}\n\n"
                 f"h3. Bằng chứng\n{bang_chung} (đính kèm ảnh anh/{ma}.png sau khi nhập)")
        nh = ([ma] + nhan(tc, yc) + ["", "", "", ""])[:4]
        dong.append(["Bug", f"[{ma}] {tieu_de}", mo_ta, UU_TIEN.get(ut_sua, MUC_LOI.get(nghiem_trong, "Medium"))] + nh + [moi_truong])
    ghi("03_loi.csv", cot, dong)


if __name__ == "__main__":
    wb = openpyxl.load_workbook(HO_SO, read_only=True, data_only=True)
    xuat_cong_viec()
    xuat_ca_kiem_thu(wb)
    xuat_loi(wb)
    print(f"Xong. Tệp ở {RA}")
