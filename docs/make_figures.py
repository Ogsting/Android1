# -*- coding: utf-8 -*-
"""把真实抓取的 Logcat / MySQL 输出 / 目录树渲染成图片，并裁剪设备截图。

数据全部来自实机运行（screenshots/log_*.txt、mysql_emp.txt、tree.txt），
这里只做排版，不编造任何内容。
"""
import os
import re
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screenshots")
BASE = os.path.abspath(BASE)
FIG = os.path.join(BASE, "fig")
os.makedirs(FIG, exist_ok=True)

FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/simhei.ttf",
]


def get_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def read_text(name):
    p = os.path.join(BASE, name)
    if not os.path.exists(p):
        return []
    with open(p, "r", encoding="utf-8-sig", errors="replace") as f:
        return [ln.rstrip("\n").rstrip("\r") for ln in f]


LEVEL_COLOR = {
    "V": (0x8A, 0x8F, 0x98),
    "D": (0x1E, 0x6F, 0xD9),
    "I": (0x1B, 0x8B, 0x3A),
    "W": (0xC7, 0x77, 0x00),
    "E": (0xC6, 0x28, 0x28),
}

LOGCAT_RE = re.compile(r"^(\d\d-\d\d\s+[\d:.]+)\s+(\d+)\s+(\d+)\s+([VDIWE])\s+([^:]+):\s?(.*)$")


def parse_log_line(line):
    """解析 adb logcat 的一行，返回 (时间, pid, tid, 级别, tag, 内容)。"""
    m = LOGCAT_RE.match(line.strip())
    if not m:
        return None
    return (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5).strip(), m.group(6))


def merge_logs(files):
    """合并多个日志文件，按时间戳排序去重。"""
    rows = []
    seen = set()
    for f in files:
        for ln in read_text(f):
            r = parse_log_line(ln)
            if r and r not in seen:
                seen.add(r)
                rows.append(r)
    rows.sort(key=lambda r: r[0])
    return rows


def draw_logcat(out_name, title, rows, width=1180):
    fs = 19
    font = get_font(fs)
    lh = int(fs * 1.75)
    pad = 26
    header_h = 74
    height = header_h + pad + lh * max(len(rows), 1) + pad
    img = Image.new("RGB", (width, height), (0xFF, 0xFF, 0xFF))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, width, header_h], fill=(0xEC, 0xEE, 0xF1))
    d.line([0, header_h, width, header_h], fill=(0xD0, 0xD4, 0xD9), width=2)
    d.text((pad, 14), title, font=get_font(22), fill=(0x1F, 0x23, 0x28))
    d.text((pad, 44), "Logcat 输出（实机抓取：adb logcat -d）",
           font=get_font(15), fill=(0x6A, 0x73, 0x7D))

    y = header_h + pad
    for (ts, pid, tid, lvl, tag, msg) in rows:
        x = pad
        d.text((x, y), ts, font=font, fill=(0x6A, 0x73, 0x7D))
        x += 210
        d.text((x, y), pid, font=font, fill=(0x8A, 0x8F, 0x98))
        x += 72
        d.text((x, y), tid, font=font, fill=(0x8A, 0x8F, 0x98))
        x += 72
        d.text((x, y), lvl, font=font, fill=LEVEL_COLOR.get(lvl, (0, 0, 0)))
        x += 26
        d.text((x, y), tag + ":", font=get_font(fs), fill=(0x6F, 0x42, 0xC1))
        x += int(len(tag) * fs * 0.58) + 16
        # 内容过长时折行，避免超出画布
        max_w = width - x - pad
        cur = ""
        for ch in msg:
            if d.textlength(cur + ch, font=font) > max_w:
                d.text((x, y), cur, font=font, fill=(0x1F, 0x23, 0x28))
                y += lh
                cur = ""
            cur += ch
        d.text((x, y), cur, font=font, fill=(0x1F, 0x23, 0x28))
        y += lh

    d.rectangle([0, 0, width - 1, height - 1], outline=(0xC8, 0xCD, 0xD4), width=2)
    img.save(os.path.join(FIG, out_name))
    return out_name


def draw_terminal(out_name, title, lines, width=1180, prompt=None):
    fs = 19
    font = get_font(fs)
    lh = int(fs * 1.7)
    pad = 26
    header_h = 66
    height = header_h + pad + lh * (len(lines) + (1 if prompt else 0)) + pad
    img = Image.new("RGB", (width, height), (0x1E, 0x1E, 0x1E))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, header_h], fill=(0x2D, 0x2D, 0x2D))
    d.text((pad, 18), title, font=get_font(21), fill=(0xE6, 0xE6, 0xE6))
    y = header_h + pad
    if prompt:
        d.text((pad, y), prompt, font=font, fill=(0x4E, 0xC9, 0xB0))
        y += lh
    for ln in lines:
        d.text((pad, y), ln, font=font, fill=(0xD4, 0xD4, 0xD4))
        y += lh
    d.rectangle([0, 0, width - 1, height - 1], outline=(0x3C, 0x3C, 0x3C), width=2)
    img.save(os.path.join(FIG, out_name))
    return out_name


def draw_tree(out_name, title):
    lines = read_text("tree.txt")
    fs = 20
    font = get_font(fs)
    lh = int(fs * 1.5)
    pad = 26
    header_h = 66
    width = 1120
    height = header_h + pad + lh * len(lines) + pad
    img = Image.new("RGB", (width, height), (0xFF, 0xFF, 0xFF))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, header_h], fill=(0xEC, 0xEE, 0xF1))
    d.text((pad, 18), title, font=get_font(21), fill=(0x1F, 0x23, 0x28))
    y = header_h + pad
    for ln in lines:
        if ln.endswith("/"):
            d.text((pad, y), ln, font=font, fill=(0x1F, 0x6F, 0xEB))
        else:
            d.text((pad, y), ln, font=font, fill=(0x1F, 0x23, 0x28))
        y += lh
    d.rectangle([0, 0, width - 1, height - 1], outline=(0xC8, 0xCD, 0xD4), width=2)
    img.save(os.path.join(FIG, out_name))
    return out_name


def autocrop(src, dst, pad=10):
    """裁掉截图四周的纯白边，减少无意义留白，同时保留少量内边距。"""
    im = Image.open(os.path.join(BASE, src)).convert("RGB")
    w, h = im.size
    px = im.load()
    top, bottom = 0, h - 1
    for y in range(h):
        row_white = all(px[x, y] == (255, 255, 255) for x in range(0, w, 4))
        if not row_white:
            top = y
            break
    # 从底部导航栏上方开始向上找最后一行非空白，裁掉截图尾部的大片留白
    start = max(0, h - 1 - 120)
    for y in range(start, -1, -1):
        row_white = all(px[x, y] == (255, 255, 255) for x in range(0, w, 4))
        if not row_white:
            bottom = y
            break
    top = max(0, top - pad)
    bottom = min(h - 1, bottom + pad)
    im.crop((0, top, w, bottom + 1)).save(os.path.join(FIG, dst))
    return dst


def main():
    made = []

    # 图1 任务1 Logcat 五级日志（只取一次 onCreate 的五条）
    rows = [r for r in merge_logs(["log_task1.txt"]) if r[4] == "HelloAndroid"]
    first_ts = rows[0][0] if rows else None
    five = [r for r in rows if r[0] == first_ts]
    made.append(draw_logcat("fig_logcat_task1.png", "Logcat · tag:HelloAndroid · Verbose", five))

    # 图2 项目目录树
    made.append(draw_tree("fig_tree.png", "Project 视图（真实目录结构）"))

    # 图5 任务2 生命周期日志
    life = merge_logs(["log_task2_first.txt", "log_task2_second.txt", "log_task2_back.txt"])
    made.append(draw_logcat("fig_logcat_lifecycle.png",
                            "Logcat · FirstActivity / SecondActivity 生命周期", life))

    # 图10 任务4 有序广播
    ordered = merge_logs(["log_ordered_A.txt", "log_ordered_B.txt"])
    made.append(draw_logcat("fig_logcat_ordered.png",
                            "Logcat · 有序广播 A(priority=100) → B(priority=50)", ordered))

    # 图18 任务8 Service 生命周期
    svc = merge_logs(["log_task8_service.txt"])
    made.append(draw_logcat("fig_logcat_service.png",
                            "Logcat · tag:MyService 生命周期", svc))

    # 新增：四种启动模式对比日志
    made.append(draw_logcat("fig_logcat_launchmode.png",
                            "Logcat · 四种启动模式对比（看 hashCode 是否变化）",
                            merge_logs(["log_lm_standard.txt", "log_lm_singleTop.txt",
                                        "log_lm_singleTask.txt", "log_lm_singleInstance.txt"])))

    # 图22 MySQL 数据核对
    mysql_lines = [ln for ln in read_text("mysql_emp.txt") if ln.strip()]
    made.append(draw_terminal(
        "fig_mysql.png", "命令提示符 · MySQL 8.0 数据核对", mysql_lines,
        prompt='mysql> USE android_lab; SELECT emp_id, emp_name, dept, post, salary FROM emp ORDER BY emp_id;'))

    # 设备截图裁剪
    pairs = [
        ("03_params.png", "fig03.png"), ("04_reply.png", "fig04.png"),
        ("06_login.png", "fig06.png"), ("08_rv.png", "fig07.png"),
        ("09_chat.png", "fig08.png"), ("10_network.png", "fig09.png"),
        ("13_file.png", "fig11.png"), ("15_db_list.png", "fig12.png"),
        ("17_db_tx.png", "fig13.png"), ("18_perm.png", "fig14.png"),
        ("20_provider.png", "fig15.png"), ("21_orgjson.png", "fig16.png"),
        ("23_post.png", "fig17.png"), ("28_media.png", "fig19.png"),
        ("29_emp_list.png", "fig20.png"), ("30_emp_add.png", "fig21.png"),
        ("07_toast.png", "fig23.png"), ("16_db_search.png", "fig24.png"),
        ("31_emp_edit.png", "fig25.png"), ("24_neterror.png", "fig26.png"),
        ("23_launch_standard.png", "fig_launch.png"),
        ("25_login_remember.png", "fig_login_remember.png"),
        ("26_cross_app.png", "fig_cross_app.png"),
        ("27_xml_rss.png", "fig_xml.png"),
        ("28_download_notify.png", "fig_download.png"),
        ("29_emp_empty.png", "fig_emp_empty.png"),
    ]
    for src, dst in pairs:
        if os.path.exists(os.path.join(BASE, src)):
            made.append(autocrop(src, dst))

    for m in made:
        p = os.path.join(FIG, m)
        im = Image.open(p)
        print("%-28s %dx%d  %.0f KB" % (m, im.size[0], im.size[1], os.path.getsize(p) / 1024))


if __name__ == "__main__":
    main()
