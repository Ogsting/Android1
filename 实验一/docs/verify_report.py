# -*- coding: utf-8 -*-
"""核对实验一报告：图数、代码清单与实际源码、各类声明是否与产物一致。"""
import os
import re
import sys
import io

from docx import Document

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
out = io.open(os.path.join(BASE, "docs", "verify_report.txt"), "w", encoding="utf-8")


def w(s=""):
    out.write(str(s) + "\n")


doc = Document(os.path.join(BASE, "实验一_实验报告.docx"))
texts = [p.text for p in doc.paragraphs]

w("=" * 70)
w("一、基本计数")
w("=" * 70)
w("段落数: %d" % len(texts))
w("内嵌图片数: %d" % len(doc.inline_shapes))
w("表格数: %d" % len(doc.tables))
w("【问】思考题数量: %d" % sum(1 for t in texts if "【问】" in t))
w("【答】数量: %d" % sum(1 for t in texts if "【答】" in t))
w("代码块标题数: %d" % sum(1 for t in texts if re.match(r"^代码 2-\d+", t)))
w("图注数量: %d" % sum(1 for t in texts if re.match(r"^图 \d+\u3000", t)))
w("")

w("=" * 70)
w("二、报告中出现的数量/版本类声明")
w("=" * 70)
for kw in ["22 张", "31 个", "17 个", "5.7 MB", "48 页", "JDK 17", "JDK 21",
           "AGP 8.4.2", "Gradle 8.7", "Spring Boot 3.2.5", "MySQL 8.0.46",
           "Java 17", "API 34"]:
    hit = [i for i, t in enumerate(texts) if kw in t]
    w("%-16s 出现 %d 次%s" % (kw, len(hit), ("  -> " + texts[hit[0]][:90]) if hit else ""))
w("")

w("=" * 70)
w("三、是否存在未实现/未验证但仍写成已做的工作")
w("=" * 70)
checks = {
    "launchMode 四种模式实测": ["launchMode", "singleTask", "四种启动模式"],
    "后台下载服务": ["下载", "DownloadService", "WorkManager", "IntentService"],
    "XML/RSS 解析": ["XmlPullParser", "RSS"],
    "跨 App 访问 Provider": ["第二个 App", "跨 App", "跨应用"],
    "记住密码联动登录": ["记住密码"],
    "加载中对话框/空数据提示": ["加载中对话框", "空数据"],
    "定位实测": ["暂无定位缓存", "getLastKnownLocation"],
}
for name, kws in checks.items():
    found = []
    for kw in kws:
        for i, t in enumerate(texts):
            if kw in t:
                found.append((kw, i, t[:100]))
                break
    if found:
        w("[提到] %s" % name)
        for kw, i, t in found:
            w("        (%s) %s" % (kw, t))
    else:
        w("[未提] %s" % name)
w("")

w("=" * 70)
w("四、关键代码清单与实际源码对比")
w("=" * 70)


def code_block_after(marker, max_lines=40):
    idx = None
    for i, t in enumerate(texts):
        if t.startswith(marker):
            idx = i
            break
    if idx is None:
        return None
    body = []
    for t in texts[idx + 1: idx + 1 + max_lines]:
        if t.startswith("代码 2-") or t.startswith("（3）") or t.startswith("图 "):
            break
        body.append(t)
    return "\n".join(body)


blk = code_block_after("代码 2-7")
w("--- 报告 代码 2-7（ContactDbHelper）---")
w(blk)
w("")

blk2 = code_block_after("代码 2-8")
w("--- 报告 代码 2-8（ContactDao）---")
w(blk2)
w("")

out.close()
print(open(os.path.join(BASE, "docs", "verify_report.txt"), encoding="utf-8").read())
