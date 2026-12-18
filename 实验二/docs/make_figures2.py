# -*- coding: utf-8 -*-
"""实验二：把实机截图裁边、把真实控制台/编译输出渲染成图。

复用实验一 docs/make_figures.py 里的绘制函数（同一套排版风格），
只把 BASE/FIG 指到实验二自己的 screenshots 目录。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP2 = os.path.abspath(os.path.join(HERE, ".."))
EXP1_DOCS = os.path.abspath(os.path.join(HERE, "..", "..", "实验一", "docs"))
sys.path.insert(0, EXP1_DOCS)

import make_figures as mf  # noqa: E402

mf.BASE = os.path.join(EXP2, "screenshots")
mf.FIG = os.path.join(mf.BASE, "fig")
os.makedirs(mf.FIG, exist_ok=True)

# 1) 手机截图：裁掉白边
SHOTS = [
    ("01_index_list.png", "fig01.png"),
    ("02_index_search.png", "fig02.png"),
    ("03_index_more.png", "fig03.png"),
    ("04_detail.png", "fig04.png"),
    ("05_detail_favorite.png", "fig05.png"),
    ("06_favorite.png", "fig06.png"),
    ("07_mine.png", "fig07.png"),
    ("08_mine_login.png", "fig08.png"),
    ("09_eventchannel_detail.png", "fig09.png"),
    ("10_error_state.png", "fig10.png"),
]
for src, dst in SHOTS:
    mf.autocrop(src, dst)
    print("crop %-26s -> %s" % (src, dst))

# 2) 项目目录树
mf.draw_tree("fig_tree.png", "EmpApp 项目目录结构（已排除 node_modules / dist）")
print("tree -> fig_tree.png")

def read_lines(name):
    """read_text() 返回行列表，这里统一成去空行的列表。"""
    r = mf.read_text(name)
    if isinstance(r, str):
        r = r.split("\n")
    return [ln.rstrip() for ln in r if ln.strip()]


# 3) 控制台日志（来自 shots.mjs 抓取的 console_log.txt）
raw = read_lines("console_log.txt")
console_lines = []
for ln in raw:
    if ln.startswith("debug:"):
        continue
    if ln.startswith("error:"):
        console_lines.append("error  " + ln[6:].strip())
    elif ln.startswith("log:"):
        console_lines.append("log    " + ln[4:].strip())
    else:
        console_lines.append(ln.strip())
mf.draw_terminal("fig_console.png", "H5 端浏览器控制台日志（Chrome 实机捕获）",
                 console_lines, prompt="> 页面生命周期与 EventChannel 输出")
print("console -> fig_console.png (%d 行)" % len(console_lines))

# 4) 小程序端编译输出
mp_lines = read_lines("mp_build.txt")
mf.draw_terminal("fig_mp_build.png", "小程序端编译输出（npm run build:mp-weixin）",
                 mp_lines, prompt="> build:mp-weixin")
print("mp build -> fig_mp_build.png (%d 行)" % len(mp_lines))

# 5) 小程序编译产物清单
dist_lines = read_lines("mp_dist.txt")
mf.draw_terminal("fig_mp_dist.png", "dist/build/mp-weixin 产物清单（22 个文件）",
                 dist_lines, prompt="> dist/build/mp-weixin")
print("mp dist -> fig_mp_dist.png (%d 行)" % len(dist_lines))
