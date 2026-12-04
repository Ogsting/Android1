# -*- coding: utf-8 -*-
"""把新增的 7 张图插入 build_report.py，并把全篇图号按出现顺序重排为 1..29。

同时重写 docx_kit.py 里的 _FIG_FILES 映射与 _figure_width 的宽度规则。
"""
import io
import os
import re

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPORT = os.path.join(BASE, "docs", "build_report.py")
KIT = os.path.join(BASE, "docs", "docx_kit.py")

INSERTS = [
    (5, 0, "任务 2　启动模式验证页（standard）",
     "界面显示启动模式、行为要点、当前实例 hashCode 与 taskId", 4.6),
    (5, 1, "任务 2　四种启动模式对比日志",
     "Logcat 中 standard 出现三个不同 hashCode，singleTop/singleTask/singleInstance 只回调 onNewIntent", 4.6),
    (6, 0, "任务 3　记住密码自动回填",
     "重启应用后再进登录页，账号密码已自动回填且勾选框为选中状态", 4.6),
    (15, 0, "任务 6　跨 App 读取 ContentProvider",
     "ProviderClient 申请自定义读权限后，读到 HelloAndroid 的 3 条联系人", 4.6),
    (17, 0, "任务 7　XmlPullParser 解析 RSS",
     "解析 res/raw 下的 RSS，逐条取出 4 个 item 的 title", 4.6),
    (18, 0, "任务 8　后台下载完成通知",
     "通知栏显示「后台下载完成：users.json（351 字节）」", 4.6),
    (21, 0, "任务 9　空数据提示",
     "后端返回 0 条数据时，列表下方显示「暂无数据」提示", 4.6),
]

FIG_ORDER = [
    "fig_logcat_task1.png", "fig_tree.png", "fig03.png", "fig04.png",
    "fig_logcat_lifecycle.png", "fig_launch.png", "fig_logcat_launchmode.png",
    "fig06.png", "fig_login_remember.png", "fig07.png", "fig08.png", "fig09.png",
    "fig_logcat_ordered.png", "fig11.png", "fig12.png", "fig13.png", "fig14.png",
    "fig15.png", "fig_cross_app.png", "fig16.png", "fig17.png", "fig_xml.png",
    "fig_logcat_service.png", "fig_download.png", "fig19.png", "fig20.png",
    "fig21.png", "fig_emp_empty.png", "fig_mysql.png",
]

with io.open(REPORT, "r", encoding="utf-8") as f:
    lines = f.readlines()


def find_call(start_line):
    i = start_line
    while i < len(lines):
        if lines[i].rstrip().endswith(")"):
            return i
        i += 1
    return start_line


positions = {}
for i, ln in enumerate(lines):
    m = re.match(r"\s*placeholder\(doc,\s*(\d+),", ln)
    if m:
        positions.setdefault(int(m.group(1)), i)
print("原有图调用 %d 个" % len(positions))

temp = 101
inserts_done = 0
for anchor in sorted({a for a, _, _, _, _ in INSERTS}, reverse=True):
    if anchor not in positions:
        print("  跳过：未找到 图%d 的调用" % anchor)
        continue
    end = find_call(positions[anchor])
    batch = sorted([x for x in INSERTS if x[0] == anchor], key=lambda x: x[1], reverse=True)
    for _, rank, title, what, h in batch:
        call = ('placeholder(doc, %d, "%s",\n'
                '            "%s", %.1f)\n' % (temp, title, what, h))
        lines.insert(end + 1, call)
        temp += 1
        inserts_done += 1
print("已插入 %d 个新图调用" % inserts_done)

order = []
for i, ln in enumerate(lines):
    m = re.match(r"\s*placeholder\(doc,\s*(\d+),", ln)
    if m:
        order.append((i, int(m.group(1))))
print("重排前共 %d 个图调用，预期 %d 个" % (len(order), len(FIG_ORDER)))
if len(order) != len(FIG_ORDER):
    raise SystemExit("图数量不匹配，未写回文件")

for new_no, (line_no, old_no) in enumerate(order, start=1):
    lines[line_no] = re.sub(r"(placeholder\(doc,\s*)\d+(,)", r"\g<1>%d\g<2>" % new_no,
                            lines[line_no])

with io.open(REPORT, "w", encoding="utf-8") as f:
    f.writelines(lines)
print("已重排为 1..%d" % len(FIG_ORDER))

with io.open(KIT, "r", encoding="utf-8") as f:
    kit = f.read()

mapping_lines = ["_FIG_FILES = {"]
for idx, name in enumerate(FIG_ORDER, start=1):
    mapping_lines.append('    %d: "%s",' % (idx, name))
mapping_lines.append("}")
kit = re.sub(r"_FIG_FILES = \{.*?\n\}", "\n".join(mapping_lines), kit, flags=re.S)

new_width = '''def _figure_width(path):
    """按内容类型选宽度：手机截图窄，Logcat/命令行铺满版心，目录树居中。"""
    base = os.path.basename(path).lower()
    if "tree" in base:
        return 13.0
    if base.startswith("fig_logcat") or base == "fig_mysql.png":
        return 14.6
    return 5.6            # 手机竖屏截图


'''
m = re.search(r"def _figure_width\(path\):.*?\n\n", kit, re.S)
if m:
    kit = kit[:m.start()] + new_width + kit[m.end():]
    print("已更新宽度规则")
else:
    print("警告：未找到 _figure_width")

with io.open(KIT, "w", encoding="utf-8") as f:
    f.write(kit)
print("已更新 _FIG_FILES（%d 项）" % len(FIG_ORDER))
