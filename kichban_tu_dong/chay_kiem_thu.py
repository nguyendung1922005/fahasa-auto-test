"""Chạy một đợt kiểm thử đúng theo kế hoạch (sheet 04) và thủ tục (sheet 09).

  Bước 2 : kiểm tra nhanh (pytest -m smoke). Không đạt thì tạm dừng, không chạy tiếp.
  Bước 3–9: chạy toàn bộ bộ kiểm thử N lượt liên tiếp (mặc định 3). Mỗi lượt gồm 2 phần:
            mặc định chạy TUẦN TỰ. Có thể chạy song song (--song-song N, dùng pytest-xdist): khi đó
            các ca đo thời gian (marker tuan_tu) chạy RIÊNG sau cùng để số đo không bị nhiễu.
            Đã đo ngày 09/12/2026: máy chủ Sahafa không chịu được 2–4 Chrome tải trang cùng lúc,
            sinh thêm 8–12 ca timeout giả, nên KHÔNG dùng song song khi lấy kết quả chính thức.
            Gộp lại thành bao_cao/junit_lan<N>.xml; output lưu ở bao_cao/console_lan<N>.txt.
            Kết quả cũ chỉ bị thay khi chạy xong cả đợt; dừng giữa chừng thì kết quả cũ vẫn còn.
  Bước 10: điền hồ sơ Excel, tạo run_log.md, rồi kiểm 5 tiêu chuẩn hoàn thành (mục 12).

Cách chạy (trong thư mục kichban_tu_dong, nhớ đóng file Excel hồ sơ trước):
  python chay_kiem_thu.py                 # đủ quy trình, 3 lượt
  python chay_kiem_thu.py --song-song 4   # thử chạy song song 4 Chrome (nhanh nhưng dễ timeout giả)
  python chay_kiem_thu.py --chi-danh-gia  # không chạy lại, chỉ đánh giá kết quả đã có
"""
import argparse
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

import fill_excel as hs

HERE = os.path.dirname(os.path.abspath(__file__))
BAO_CAO = os.path.join(HERE, "bao_cao")
DANG_CHAY = os.path.join(BAO_CAO, "dang_chay")  # nơi ghi tạm trong lúc chạy


def pytest(args, log=None):
    """Chạy pytest, in ra màn hình và (nếu có) ghi dần output vào tệp log đang mở."""
    cmd = [sys.executable, "-m", "pytest", *args]
    print("\n>>", " ".join(cmd[2:]), flush=True)
    proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace",
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if log:
        log.write(">> " + " ".join(cmd[2:]) + "\n")
    for line in proc.stdout:
        print(line, end="", flush=True)
        if log:
            log.write(line)
            log.flush()
    proc.wait()
    return proc.returncode


def gop_junit(paths, out):
    """Gộp các tệp JUnit XML (phần song song + phần tuần tự) thành một lượt chạy."""
    roots = [ET.parse(p).getroot() for p in paths if os.path.exists(p)]
    suites = [next(r.iter("testsuite")) for r in roots]
    main_suite = suites[0]
    for other in suites[1:]:
        for tc in list(other.iter("testcase")):
            main_suite.append(tc)
        for key in ("tests", "failures", "errors", "skipped"):
            main_suite.set(key, str(int(main_suite.get(key, 0)) + int(other.get(key, 0))))
        main_suite.set("time", f"{float(main_suite.get('time', 0)) + float(other.get('time', 0)):.3f}")
    ET.ElementTree(roots[0]).write(out, encoding="utf-8", xml_declaration=True)


def chay_mot_luot(i, song_song, extra):
    """Một lượt = phần song song + phần tuần tự. Trả về 3 nếu phải tạm dừng."""
    a, b = os.path.join(DANG_CHAY, f"a{i}.xml"), os.path.join(DANG_CHAY, f"b{i}.xml")
    html = ["--self-contained-html", *extra]
    with open(os.path.join(DANG_CHAY, f"console_lan{i}.txt"), "w", encoding="utf-8") as log:
        if song_song > 1:
            ca = pytest(["-n", str(song_song), "-m", "not tuan_tu", f"--junitxml={a}",
                         f"--html={DANG_CHAY}/report.html", *html], log)
            if ca == 3:
                return 3
            cb = pytest(["-m", "tuan_tu", "--bo-qua-kiem-tra-nhanh", f"--junitxml={b}",
                         f"--html={DANG_CHAY}/report_do_thoi_gian.html", *html], log)
        else:
            ca, cb = pytest([f"--junitxml={a}", f"--html={DANG_CHAY}/report.html", *html], log), 0
    if ca == 3:
        return 3
    gop_junit([a, b], os.path.join(DANG_CHAY, f"junit_lan{i}.xml"))
    for p in (a, b):
        if os.path.exists(p):
            os.remove(p)
    return 0


def chuyen_ket_qua():
    """Chạy xong cả đợt: thay kết quả cũ trong bao_cao/ bằng kết quả mới."""
    for name in os.listdir(BAO_CAO):
        if name.startswith(("junit_lan", "console_lan", "report_do_thoi_gian")):
            os.remove(os.path.join(BAO_CAO, name))
    for name in os.listdir(DANG_CHAY):
        shutil.move(os.path.join(DANG_CHAY, name), os.path.join(BAO_CAO, name))
    os.rmdir(DANG_CHAY)


def danh_gia(runs, so_lan):
    """Tiêu chuẩn hoàn thành ở kế hoạch kiểm thử, mục 12. Trả về danh sách (tiêu chuẩn, đạt?, chi tiết)."""
    last = runs[-1]["tests"] if runs else []
    codes = [tc[0] for tc in hs.TCS]

    thieu = [c for r in runs for c in codes if not hs.match(r["tests"], c)]
    du_luot = len(runs) >= so_lan and len({len(r["tests"]) for r in runs}) == 1 and not thieu
    c1 = (f"100% ca kiểm thử đã chạy đủ {so_lan} lượt", du_luot,
          f"{len(runs)} lượt, {len(last)} test mỗi lượt" + (f"; thiếu: {sorted(set(thieu))}" if thieu else ""))

    cao = [tc[0] for tc in hs.TCS if tc[8] == "Cao"]
    cao_bo_qua = [c for c in cao if all(t["status"] == "skipped" for t in hs.match(last, c))]
    c2 = ("Mọi ca ưu tiên Cao đã chạy", not cao_bo_qua,
          f"{len(cao) - len(cao_bo_qua)}/{len(cao)} ca" + (f"; bị bỏ qua: {cao_bo_qua}" if cao_bo_qua else ""))

    status = {}
    for r in runs:
        for t in r["tests"]:
            status.setdefault(t["title"], set()).add(t["status"])
    flaky = sorted(k for k, v in status.items() if {"passed", "failed"} <= v)
    c3 = ("Không có ca lúc đạt lúc không", not flaky, ", ".join(flaky) or "0 ca")

    bug_of = {tc[0]: tc[10] for tc in hs.TCS}
    fail_codes = sorted({c for c in codes for t in hs.match(last, c) if t["status"] == "failed"})
    chua_ghi = [c for c in fail_codes if not bug_of[c]]
    c4 = ("Mọi ca không đạt đã gắn với lỗi ở sheet 11", not chua_ghi,
          f"{len(fail_codes)} ca không đạt" + (f"; chưa có mã lỗi: {chua_ghi}" if chua_ghi else ""))

    files = [os.path.join(BAO_CAO, "report.html"), os.path.join(HERE, "run_log.md")]
    thieu_file = [os.path.relpath(f, HERE) for f in files if not os.path.exists(f)]
    c5 = ("Có report.html và run_log.md làm bằng chứng", not thieu_file, ", ".join(thieu_file) or "đủ")
    return [c1, c2, c3, c4, c5]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--so-lan", type=int, default=3, help="số lượt chạy liên tiếp (mặc định 3)")
    ap.add_argument("--chi-danh-gia", action="store_true", help="không chạy lại, chỉ đánh giá kết quả đã có")
    ap.add_argument("--headed", action="store_true", help="mở cửa sổ Chrome để xem")
    ap.add_argument("--song-song", type=int, default=1, help="số Chrome chạy cùng lúc (mặc định 1 = tuần tự)")
    opt = ap.parse_args()
    extra = ["--headed"] if opt.headed else []
    os.makedirs(BAO_CAO, exist_ok=True)

    if not opt.chi_danh_gia:
        print("=== Bước 2: kiểm tra nhanh website và API ===")
        if pytest(["-m", "smoke", "--html=bao_cao/kiem_tra_nhanh.html", "--self-contained-html", *extra]) != 0:
            print("\nTẠM DỪNG: kiểm tra nhanh không đạt (kế hoạch, mục 11). Chạy lại khi website hoạt động bình thường.")
            return 3
        try:
            shutil.rmtree(DANG_CHAY, ignore_errors=False) if os.path.exists(DANG_CHAY) else None
            os.makedirs(DANG_CHAY)
        except OSError:
            print("\nĐANG CÓ MỘT ĐỢT CHẠY KHÁC (thư mục bao_cao/dang_chay đang được dùng). "
                  "Đợi đợt đó chạy xong rồi chạy lại. Nếu chắc chắn không còn đợt nào, xoá thư mục bao_cao/dang_chay.")
            return 4
        for i in range(1, opt.so_lan + 1):
            print(f"\n=== Lượt {i}/{opt.so_lan}: chạy toàn bộ bộ kiểm thử (bước 3–9) ===")
            if chay_mot_luot(i, opt.song_song, extra) == 3:
                print("\nTẠM DỪNG giữa chừng: website hoặc API ngừng phản hồi. Kết quả cũ vẫn giữ nguyên; chạy lại cả đợt sau.")
                return 3
        chuyen_ket_qua()

    print("\n=== Bước 10: điền hồ sơ Excel và run_log.md ===")
    try:
        hs.main()
    except PermissionError:
        print("Không ghi được file Excel hồ sơ: hãy đóng file trong Excel rồi chạy: python chay_kiem_thu.py --chi-danh-gia")
    runs = hs.load_runs()
    hs.write_run_log(runs)

    print("\n=== Tiêu chuẩn hoàn thành kiểm thử (kế hoạch, mục 12) ===")
    ket_qua = danh_gia(runs, opt.so_lan)
    for i, (ten, dat, chi_tiet) in enumerate(ket_qua, 1):
        print(f"({i}) [{'ĐẠT ' if dat else 'CHƯA'}] {ten}: {chi_tiet}")
    xong = all(dat for _, dat, _ in ket_qua)
    print("\nKẾT LUẬN:", "đủ điều kiện hoàn thành kiểm thử." if xong else "chưa đủ điều kiện hoàn thành kiểm thử.")
    return 0 if xong else 1


if __name__ == "__main__":
    sys.exit(main())
