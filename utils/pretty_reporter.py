"""Bộ hiển thị kết quả gọn, có màu, dễ đọc cho pytest (hỗ trợ chạy song song pytest-xdist).

Mỗi hàm test in đúng 1 dòng ngay khi chạy xong:

    ✔ PASS  [ 12/146]  M1  TC_M1_01   homepage loads with title           1.8s  gw3

Cuối lượt chạy in bảng tổng hợp theo module, thời gian thực, mức tăng tốc
nhờ chạy song song và danh sách lỗi ngắn gọn (chi tiết đầy đủ nằm trong reports/report.html).

Tắt bằng tuỳ chọn ``--classic`` để quay lại output mặc định của pytest.
"""
from __future__ import annotations

import re
import sys
import time
from collections import defaultdict

import pytest
from _pytest.terminal import TerminalReporter, _get_raw_skip_reason

MODULE_NAMES = {
    "M1": "Home",
    "M2": "Account",
    "M3": "Catalog",
    "M4": "Cart",
    "M5": "Order",
    "M6": "Admin",
    "M7": "API-Sec",
    "E2E": "E2E-Flow",
}
MODULE_ORDER = list(MODULE_NAMES)

_TC_RE = re.compile(r"^test_(TC_(M\d|E2E)_\d+(?:_(?:to_)?\d+)*)_(.+)$")
_FILE_MODULE_RE = re.compile(r"test_(m\d|e2e)_", re.I)


def _supports_unicode() -> bool:
    enc = (getattr(sys.stdout, "encoding", "") or "").lower()
    return "utf" in enc


if _supports_unicode():
    SYM = {"passed": "✔", "failed": "✘", "error": "!", "skipped": "⊘",
           "xfailed": "◌", "xpassed": "★", "bar_full": "█", "bar_empty": "░",
           "branch": "└─", "h": "─", "v": "│"}
else:
    SYM = {"passed": "+", "failed": "x", "error": "!", "skipped": "-",
           "xfailed": "o", "xpassed": "*", "bar_full": "#", "bar_empty": ".",
           "branch": "`-", "h": "-", "v": "|"}

STATUS = {
    #  category  : (nhãn,   màu)
    "passed": ("PASS", "green"),
    "failed": ("FAIL", "red"),
    "error": ("LỖI ", "red"),
    "skipped": ("SKIP", "yellow"),
    "xfailed": ("XFAIL", "yellow"),
    "xpassed": ("XPASS", "yellow"),
}


def parse_nodeid(nodeid: str):
    """Tách nodeid thành (module, mã TC, mô tả, tham số)."""
    nodeid = nodeid.split("@", 1)[0]  # bỏ hậu tố nhóm xdist (vd: @shared_state)
    path, _, func = nodeid.partition("::")
    func, _, param = func.partition("[")
    param = param.rstrip("]")
    try:
        from utils.config import Config

        param = param.replace(Config.BASE_URL, "")
    except Exception:
        pass
    m = _TC_RE.match(func)
    if m:
        tc_id, module, desc = m.group(1), m.group(2), m.group(3)
    else:
        fm = _FILE_MODULE_RE.search(path)
        module = fm.group(1).upper() if fm else "?"
        tc_id, desc = "", func.removeprefix("test_")
    return module, tc_id, desc.replace("_", " "), param


def _short_message(rep, max_lines: int = 2) -> str:
    longrepr = rep.longrepr
    if longrepr is None:
        return ""
    if rep.skipped:
        return _get_raw_skip_reason(rep)
    crash = getattr(longrepr, "reprcrash", None)
    text = crash.message if crash is not None else str(longrepr)
    if "selenium.common.exceptions." in text and len(text.split("Message:", 1)[-1].split("Stacktrace:")[0].strip()) < 3:
        # Lỗi Selenium không kèm thông điệp: chỉ ra dòng code/locator gây lỗi
        exc = text.split(":", 1)[0].rsplit(".", 1)[-1]
        where = _project_frame(longrepr)
        label = "Hết thời gian chờ phần tử" if exc == "TimeoutException" else exc
        return f"{label} · {where}" if where else label
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if lines and lines[0].startswith("AssertionError:"):
        lines[0] = lines[0][len("AssertionError:"):].strip()
    # Bỏ phần giải thích "+  where ..." do pytest tự sinh cho gọn
    lines = [ln for ln in lines if not ln.startswith(("+", "where "))]
    msg = " ".join(lines[:max_lines])
    return msg.split(" +  where ")[0]


def _project_frame(longrepr) -> str:
    """Tìm dòng code cuối cùng thuộc dự án (pages/, tests/) trong traceback."""
    entries = getattr(getattr(longrepr, "reprtraceback", None), "reprentries", []) or []
    for entry in reversed(entries):
        loc = getattr(entry, "reprfileloc", None)
        if loc is None or "site-packages" in loc.path or "base_page" in loc.path:
            continue
        src = next((ln[1:].strip() for ln in getattr(entry, "lines", []) if ln.startswith(">")), "")
        if not src:
            src = next((ln.strip() for ln in getattr(entry, "lines", []) if ln.strip() and not ln.startswith("E ")), "")
        path = loc.path.replace("\\", "/")
        return f"{path}:{loc.lineno} → {src}" if src else f"{path}:{loc.lineno}"
    return ""


def _module_rank(nodeid: str) -> int:
    m = parse_nodeid(nodeid)[0]
    return MODULE_ORDER.index(m) if m in MODULE_ORDER else 99


def _fmt_secs(sec: float) -> str:
    if sec < 60:
        return f"{sec:.1f}s"
    m, s = divmod(int(round(sec)), 60)
    return f"{m}m{s:02d}s"


class PrettyReporter(TerminalReporter):
    def __init__(self, config):
        super().__init__(config, sys.stdout)
        self._t0 = time.perf_counter()
        self._durations = defaultdict(float)  # nodeid -> tổng setup+call+teardown
        self._final = {}  # nodeid -> (category, report) dùng cho bảng tổng hợp
        self._done = set()

    # ------------------------------------------------------------------ header
    @pytest.hookimpl(trylast=True)
    def pytest_sessionstart(self, session):
        from utils.config import Config

        self._session = session
        from _pytest import timing

        self._session_start = timing.Instant()
        width = min(self._tw.fullwidth, 100)
        h = SYM["h"]
        self._tw.line(h * width, cyan=True)
        self._tw.line("  SAHAFA BOOKSTORE  ·  BỘ KIỂM THỬ TỰ ĐỘNG (Selenium + pytest)", bold=True, cyan=True)
        self._tw.line(h * width, cyan=True)
        markexpr = self.config.option.markexpr or "(tất cả)"
        keyword = self.config.option.keyword or ""
        workers = self.config.getoption("numprocesses", None) if self._has_xdist() else None
        mode = f"song song {workers} luồng" if workers else "tuần tự 1 luồng"
        headless = "ẩn (headless)" if self.config.getoption("--headless") else "hiện cửa sổ"
        info = [
            ("Website", Config.BASE_URL),
            ("Chế độ", mode),
            ("Trình duyệt", f"Chrome – {headless}"),
            ("Bộ lọc", markexpr + (f"  ·  -k {keyword}" if keyword else "")),
        ]
        for k, v in info:
            self._tw.write(f"  {k:<12}", bold=True)
            self._tw.line(v)
        self._tw.line("")

    def _has_xdist(self) -> bool:
        return self.config.pluginmanager.hasplugin("xdist")

    def report_collect(self, final: bool = False) -> None:
        # Ẩn dòng "collecting ..." mặc định, chỉ in kết quả thu thập cuối cùng
        if not final:
            return
        super().report_collect(final)

    # ------------------------------------------------------------- mỗi test
    def pytest_runtest_logstart(self, nodeid, location):
        pass

    def _write_progress_information_filling_space(self):
        pass

    def _write_progress_information_if_past_edge(self):
        pass

    def pytest_runtest_logfinish(self, nodeid, location):
        pass

    def pytest_runtest_logreport(self, report):
        self._tests_ran = True
        rep = report
        self._durations[rep.nodeid] += getattr(rep, "duration", 0.0) or 0.0

        category, letter, word = self.config.hook.pytest_report_teststatus(report=rep, config=self.config)
        self._add_stats(category, [rep])
        if not letter and not word:
            return  # setup/teardown thành công

        if category in ("error",) and rep.nodeid in self._final:
            # lỗi teardown sau khi test đã có kết quả: vẫn in nhưng không tính trùng
            pass
        else:
            self._final[rep.nodeid] = (category, rep)
        self._done.add(rep.nodeid)
        self._progress_nodeids_reported.add(rep.nodeid)
        self._print_line(category, rep)

    def _print_line(self, category, rep):
        label, color = STATUS.get(category, (category.upper()[:5], "yellow"))
        sym = SYM.get(category, "?")
        module, tc_id, desc, param = parse_nodeid(rep.nodeid)
        total = self._session.testscollected if self._session else 0
        done = len(self._done)
        w = len(str(total or done))
        progress = f"[{done:>{w}}/{total}]" if total else f"[{done}]"
        worker = getattr(getattr(rep, "node", None), "gateway", None)
        worker_id = worker.id if worker is not None else ""
        dur = _fmt_secs(self._durations[rep.nodeid])

        fixed = 2 + 6 + 1 + len(progress) + 2 + 4 + 16 + 9 + 6
        width = max(self._tw.fullwidth, 80)
        room = max(20, width - fixed)
        suffix = f" [{param}]" if param else ""
        if len(suffix) > room // 2:
            suffix = suffix[: room // 2 - 2] + "…]"
        keep = room - len(suffix)
        if len(desc) > keep:
            desc = desc[: keep - 1] + "…"
        desc += suffix

        tw = self._tw
        tw.write(f" {sym} {label:<5} ", **{color: True, "bold": True})
        tw.write(f"{progress} ", cyan=True)
        tw.write(f"{module:<4}", bold=True)
        tw.write(f"{tc_id:<16}", **{color: True})
        tw.write(f"{desc:<{room}} ")
        tw.write(f"{dur:>6}", light=True)
        tw.line(f"  {worker_id}" if worker_id else "", light=True)

        branch = SYM["branch"]
        if category in ("failed", "error", "skipped", "xfailed"):
            msg = _short_message(rep)
            if msg:
                tw.line(f"          {branch} {msg[: width - 14]}", **{color: True})
            for key, val in getattr(rep, "user_properties", []) or []:
                if key == "screenshot":
                    tw.line(f"          {branch} Ảnh chụp: {val}", light=True)
        elif category == "passed":
            # In các dòng số liệu "[TC_xx] ..." của test tải/hiệu năng
            for ln in (rep.capstdout or "").splitlines():
                if ln.startswith("[TC_"):
                    tw.line(f"          {branch} {ln[: width - 14]}", light=True)
        self.flush()

    # ----------------------------------------------------------- tổng kết
    @pytest.hookimpl(wrapper=True)
    def pytest_terminal_summary(self):
        try:
            return (yield)
        finally:
            self._print_summary()

    def summary_stats(self):
        pass  # đã thay bằng _print_summary

    def _print_summary(self):
        tw = self._tw
        wall = time.perf_counter() - self._t0
        if not self._final:
            tw.line("")
            tw.line("  Không có test nào được chạy.", yellow=True, bold=True)
            return

        table = defaultdict(lambda: defaultdict(int))
        mod_time = defaultdict(float)
        for nodeid, (cat, _rep) in self._final.items():
            module = parse_nodeid(nodeid)[0]
            table[module][cat] += 1
            table[module]["total"] += 1
            mod_time[module] += self._durations[nodeid]

        h, v = SYM["h"], SYM["v"]
        cols = ["Module", "Tổng", "Pass", "Fail", "Lỗi", "Skip", "Tỷ lệ", "Thời gian"]
        widths = [16, 6, 6, 6, 6, 6, 8, 10]

        def row(cells, styles=None):
            styles = styles or [{}] * len(cells)
            tw.write("  ")
            for i, (c, wd) in enumerate(zip(cells, widths)):
                align = "<" if i == 0 else ">"
                tw.write(f"{c:{align}{wd}}", **styles[i])
                tw.write(f" {v} " if i < len(cells) - 1 else "", light=True)
            tw.line("")

        sep_len = sum(widths) + 3 * (len(widths) - 1) + 2
        tw.line("")
        tw.line(h * sep_len, cyan=True)
        tw.line("  TỔNG HỢP KẾT QUẢ THEO MODULE", bold=True, cyan=True)
        tw.line(h * sep_len, cyan=True)
        row(cols, [{"bold": True}] * len(cols))
        tw.line("  " + h * (sep_len - 2), light=True)

        tot = defaultdict(int)
        modules = sorted(table, key=lambda m: MODULE_ORDER.index(m) if m in MODULE_ORDER else 99)
        for m in modules:
            r = table[m]
            for k, val in r.items():
                tot[k] += val
            self._summary_row(row, f"{m} {MODULE_NAMES.get(m, '')}".strip(), r, mod_time[m])
        tw.line("  " + h * (sep_len - 2), light=True)
        self._summary_row(row, "TỔNG", tot, sum(mod_time.values()), bold=True)

        # Thanh tỷ lệ pass
        ran = tot["total"] - tot["skipped"]
        pct = (tot["passed"] / ran * 100) if ran else 0.0
        bar_w = 40
        filled = int(round(bar_w * pct / 100))
        color = "green" if tot["failed"] + tot["error"] == 0 else ("yellow" if pct >= 80 else "red")
        tw.line("")
        tw.write("  Tỷ lệ đạt  ", bold=True)
        tw.write(SYM["bar_full"] * filled, **{color: True})
        tw.write(SYM["bar_empty"] * (bar_w - filled), light=True)
        tw.line(f"  {pct:5.1f}%  ({tot['passed']}/{ran} test đã chạy)", **{color: True, "bold": True})

        busy = sum(self._durations.values())
        tw.write("  Thời gian  ", bold=True)
        tw.write(f"{_fmt_secs(wall)} thực tế", cyan=True, bold=True)
        if busy > wall * 1.05:
            tw.line(f"  ·  {_fmt_secs(busy)} nếu chạy tuần tự  ·  nhanh hơn x{busy / wall:.1f} nhờ chạy song song", cyan=True)
        else:
            tw.line("")

        # Danh sách lỗi ngắn gọn
        order = {it.nodeid: i for i, it in enumerate(getattr(self._session, "items", []) or [])}
        bad = sorted(
            ((n, c, r) for n, (c, r) in self._final.items() if c in ("failed", "error")),
            key=lambda x: (order.get(x[0], 10**6), _module_rank(x[0]), x[0]),
        )
        if bad:
            tw.line("")
            tw.line(f"  CÁC TEST CHƯA ĐẠT ({len(bad)})", red=True, bold=True)
            for nodeid, cat, rep in bad:
                module, tc_id, desc, param = parse_nodeid(nodeid)
                name = tc_id or desc
                if param:
                    name += f"[{param}]"
                if len(name) > 34:
                    name = name[:33] + "…"
                tw.write(f"   {SYM[cat]} {name:<35}", red=True, bold=True)
                tw.line(_short_message(rep, max_lines=1)[: max(self._tw.fullwidth, 80) - 42])
        tw.line("")
        tw.write("  Báo cáo chi tiết: ", bold=True)
        tw.line("reports/report.html  ·  reports/junit.xml  ·  reports/screenshots/", light=True)
        tw.line(h * sep_len, cyan=True)

    def _summary_row(self, row, name, r, secs, bold=False):
        ran = r["total"] - r["skipped"]
        pct = f"{r['passed'] / ran * 100:.0f}%" if ran else "-"
        b = {"bold": True} if bold else {}

        def num(key, color):
            val = r.get(key, 0)
            return (str(val) if val else "·", {**b, color: True} if val else {"light": True})

        cells = [(name, b), (str(r["total"]), b), num("passed", "green"), num("failed", "red"),
                 num("error", "red"), num("skipped", "yellow")]
        ok = r.get("failed", 0) + r.get("error", 0) == 0
        cells += [(pct, {**b, ("green" if ok else "red"): True}), (_fmt_secs(secs), {"light": True})]
        row([c for c, _ in cells], [s for _, s in cells])


def pytest_addoption(parser):
    parser.addoption("--classic", action="store_true", default=False,
                     help="Dùng output mặc định của pytest thay cho bảng kết quả rút gọn")


@pytest.hookimpl(trylast=True)
def pytest_configure(config):
    if config.getoption("--classic") or hasattr(config, "workerinput"):
        return
    if config.getoption("collectonly"):
        return
    standard = config.pluginmanager.getplugin("terminalreporter")
    if standard is None:
        return
    pretty = PrettyReporter(config)
    # Giữ lại trạng thái cần thiết từ reporter gốc
    pretty.reportchars = standard.reportchars
    config.pluginmanager.unregister(standard)
    config.pluginmanager.register(pretty, "terminalreporter")
