"""Chạy bộ kiểm thử Sahafa song song, chọn theo từng hàm / mã test case.

Ví dụ:
    python run_tests.py                          # toàn bộ test an toàn, 6 luồng song song
    python run_tests.py TC_M1_01 TC_M3_02 TC_M7_05  # chỉ chạy các hàm này, cùng lúc
    python run_tests.py -m m3 -n 8               # cả module M3 với 8 luồng
    python run_tests.py --list -m m2             # xem danh sách hàm test của module M2
    python run_tests.py --show TC_M2_01          # mở cửa sổ Chrome để xem trực tiếp
    python run_tests.py --all                    # gồm cả test tải & test ghi dữ liệu
"""
import argparse
import subprocess
import sys

SAFE = "not load and not destructive"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Chạy kiểm thử Sahafa song song theo từng hàm test.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("tests", nargs="*", help="Mã test case hoặc từ khoá tên hàm (vd: TC_M1_01 search)")
    ap.add_argument("-n", "--workers", default="6", help="Số luồng chạy song song (mặc định 6, 'auto' = theo số CPU, 0 = tuần tự)")
    ap.add_argument("-m", "--marker", help="Lọc theo marker: m1..m7, e2e, smoke, ui, api, security, load ...")
    ap.add_argument("--all", action="store_true", help="Không loại trừ test tải (load) và test ghi dữ liệu (destructive)")
    ap.add_argument("--show", action="store_true", help="Hiện cửa sổ Chrome (mặc định chạy ẩn cho nhanh)")
    ap.add_argument("--list", action="store_true", help="Chỉ liệt kê các hàm test, không chạy")
    args, extra = ap.parse_known_args()

    cmd = [sys.executable, "-m", "pytest"]

    marks = []
    if args.marker:
        marks.append(f"({args.marker})")
    # Khi người dùng chỉ định cụ thể hàm test thì chạy đúng hàm đó, kể cả load/destructive
    if not args.all and not args.tests:
        marks.append(f"({SAFE})")
    if marks:
        cmd += ["-m", " and ".join(marks)]
    if args.tests:
        cmd += ["-k", " or ".join(args.tests)]

    if args.list:
        cmd += ["--collect-only", "-q", "-p", "no:xdist", "-o", "addopts="]
    else:
        cmd += ["-n", str(args.workers)]
        if not args.show:
            cmd.append("--headless")
    cmd += extra
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
