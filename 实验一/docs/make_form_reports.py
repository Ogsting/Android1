# -*- coding: utf-8 -*-
"""以「天津理工大学实验报告」模板为底座，生成实验一/实验二两份报告。

模板来自 D:\\HOMEWORK\\HomeWork\\操作系统\\实验2\\*.docx：
- 单表格 8 列：左侧 0~5 列是「学院/姓名/学号…」信息表 + 「实验内容」长格，
  第 7 列是跨整表的「实验任务」长格（纵向合并）；
- 页脚是 PAGE 域 + 静态 "共6页" + "天津理工大学教务处制表"；
- 左上角校名/标题图是锚定在第一个单元格里的图片，不能清掉。

做法：复制模板 → 改信息表字段 → 清空两个长格 → 写入本次实验的内容与截图。
两栏各自成栏，为了不让一栏太空，内容按「左：目的/环境/步骤 + 少量图；右：任务/结果/错误/总结」分配。
"""
import glob
import os
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

TPL_DIR = r"D:\HOMEWORK\HomeWork\操作系统\实验2"
TPL = glob.glob(os.path.join(TPL_DIR, "*.docx"))[0]

BASE = r"D:\HOMEWORK\HomeWork\安卓"
FIG1 = os.path.join(BASE, "实验一", "screenshots", "fig")
FIG2 = os.path.join(BASE, "实验二", "screenshots", "fig")

PHONE_W = 4.2      # 手机竖屏截图宽度，一页可放两张
WIDE_W = 12.5      # Logcat / 目录树 / 终端类图


# ---------------------------------------------------------------- 基础工具
def style_run(run, size=12, bold=False, font="宋体"):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = font
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia"):
        rFonts.set(qn(k), font)


def set_cell_text(cell, text):
    """只换文字，保留原 run 格式，删除多余段落。"""
    paras = cell.paragraphs
    p = paras[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        p.add_run(text)
    for extra in paras[1:]:
        extra._p.getparent().remove(extra._p)


def clear_cell(cell):
    tc = cell._tc
    for el in list(tc):
        if el.tag in (qn("w:p"), qn("w:tbl")):
            tc.remove(el)


def add_par(cell, text, size=12, bold=False, font="宋体", align=None,
            indent=True, before=0, after=3, spacing=1.25):
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = spacing
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    style_run(run, size=size, bold=bold, font=font)
    return p


def add_h1(cell, text):
    return add_par(cell, text, size=15, bold=True, font="黑体",
                   indent=False, before=10, after=4, spacing=1.15)


def add_h2(cell, text):
    return add_par(cell, text, size=12.5, bold=True, font="黑体",
                   indent=False, before=6, after=3, spacing=1.15)


def add_img(cell, path, width_cm, caption):
    if not os.path.exists(path):
        add_par(cell, "[缺图] " + os.path.basename(path), size=10, indent=False)
        return
    # 按长宽比挑宽度：竖屏手机截图（高/宽 > 1.2）用窄宽度，否则用宽图宽度
    try:
        from PIL import Image
        w_px, h_px = Image.open(path).size
        width_cm = PHONE_W if (h_px / float(w_px)) > 1.2 else WIDE_W
    except Exception:
        pass
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    cap = cell.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    style_run(cap.add_run(caption), size=9, bold=False, font="宋体")


def fill(cell, items):
    clear_cell(cell)
    for it in items:
        kind = it[0]
        if kind == "h1":
            add_h1(cell, it[1])
        elif kind == "h2":
            add_h2(cell, it[1])
        elif kind == "p":
            add_par(cell, it[1])
        elif kind == "note":
            add_par(cell, it[1], size=10.5, indent=False)
        elif kind == "img":
            add_img(cell, it[1], it[2], it[3])
        else:
            raise ValueError(kind)


def fix_footer_pages(doc):
    """把页脚里静态的「共6页」的 6 换成 NUMPAGES 域，页码会自动统计。"""
    for sec in doc.sections:
        for p in sec.footer.paragraphs:
            for r in p.runs:
                if r.text.strip() == "6":
                    fld = OxmlElement("w:fldSimple")
                    fld.set(qn("w:instr"), " NUMPAGES ")
                    nr = OxmlElement("w:r")
                    t = OxmlElement("w:t")
                    t.text = "1"
                    nr.append(t)
                    fld.append(nr)
                    r._r.addnext(fld)
                    r._r.getparent().remove(r._r)
                    break
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def set_info(tbl, mapping):
    for ri in range(0, 6):
        row = tbl.rows[ri]
        uniq, seen = [], set()
        for c in row.cells:
            if id(c._tc) in seen:
                continue
            seen.add(id(c._tc))
            uniq.append(c)
        for i, c in enumerate(uniq[:-1]):
            label = c.text.strip().replace(" ", "")
            if label in mapping:
                set_cell_text(uniq[i + 1], mapping[label])


def build(out_path, info, left_items, right_items):
    tmp = out_path + ".tmp.docx"
    shutil.copyfile(TPL, tmp)
    doc = Document(tmp)
    tbl = doc.tables[0]
    set_info(tbl, info)

    left_cell = tbl.rows[7].cells[0]
    right_cell = tbl.rows[0].cells[7]

    fill(left_cell, left_items)
    fill(right_cell, right_items)
    fix_footer_pages(doc)
    doc.save(tmp)
    os.replace(tmp, out_path)
    print("saved:", out_path)


# ================================================================ 实验一
INFO1 = {
    "实验项目": "实验一 AI 赋能 Android 原生开发综合实验",
    "课程名称": "移动应用开发（AI 赋能版）",
    "课程代码": "960079",
    "实验时间": "2026 年 12 月 18 日",
    "实验地点": "华信软件学院实验室",
}

LEFT1 = [
    ("note", "实验内容"),
    ("h1", "一、实验目的"),
    ("p", "本次实验以 Android 原生开发为主线，把课程理论的九个知识模块串成一个可运行的综合案例，"
          "目标是把「看得懂」变成「写得出、跑得通、讲得清」。具体目标如下："),
    ("p", "（1）掌握 Activity 生命周期、Intent 传参与回传、四种启动模式的实际差异；"),
    ("p", "（2）掌握常用布局与控件、RecyclerView 与自定义适配器；"),
    ("p", "（3）掌握广播（动态/静态/有序）、文件存储、SharedPreferences 与 SQLite；"),
    ("p", "（4）掌握运行时权限、自定义 ContentProvider 与跨应用数据读取；"),
    ("p", "（5）掌握 HttpURLConnection 网络请求与 org.json / Gson / XmlPullParser 解析；"),
    ("p", "（6）掌握 Service 生命周期、前台服务通知、定位与多媒体；"),
    ("p", "（7）能独立完成客户端与 Spring Boot + MySQL 后端的联调与增删改查。"),

    ("h1", "二、实验环境"),
    ("p", "• 开发环境：Windows 10/11；JDK 17（Temurin 17.0.21.1，安装在 D:\\java\\jdk-17）；"
          "Android Studio；Gradle 8.7；AGP 8.4.2；compileSdk / targetSdk 34，minSdk 24。"),
    ("p", "• 运行环境：Android 14（API 34）模拟器 Pixel_API_34（x86_64）；"
          "模拟器内通过 10.0.2.2 访问宿主机。"),
    ("p", "• 后端：Spring Boot 3.2.5 + SpringMVC + MyBatis 3.0.3 + MySQL 8.0.46，"
          "数据库 android_lab，表 t_user、emp；Maven 3.9.9；构建与运行均使用 JDK 17。"),

    ("h1", "三、实验步骤"),
    ("h2", "任务 1　环境搭建与 Logcat"),
    ("p", "新建 HelloAndroid 工程（包名 com.example.helloandroid），在 gradle.properties 中加入 "
          "android.overridePathCheck=true 绕过中文路径检查；在 MainActivity 中按 Log.v/d/i/w/e "
          "输出五级日志，用 Logcat 过滤确认（图 1）；工程目录结构见图 2。"),
    ("img", os.path.join(FIG1, "fig_logcat_task1.png"), 13.0, "图 1  Logcat 五级日志"),
    ("img", os.path.join(FIG1, "fig_tree.png"), 11.0, "图 2  工程目录结构"),

    ("h2", "任务 2　生命周期、Intent 与启动模式"),
    ("p", "FirstActivity 用 putExtra 传参、用 registerForActivityResult 接收 SecondActivity 的"
          "回传结果；通过日志验证 onPause → onStop → onRestart 序列（图 3）。"
          "四种启动模式各建一个页面分别声明 standard / singleTop / singleTask / singleInstance，"
          "反复自启动并对比 hashCode 与 onNewIntent（图 4）。"),
    ("img", os.path.join(FIG1, "fig_logcat_lifecycle.png"), 13.0, "图 3  生命周期日志序列"),
    ("img", os.path.join(FIG1, "fig_launch.png"), PHONE_W, "图 4  启动模式验证页（standard）"),

    ("h2", "任务 3　布局控件与聊天室"),
    ("p", "用 LinearLayout / RelativeLayout / ConstraintLayout 实现登录页（图 5），"
          "用 RecyclerView + 自定义 Adapter 实现通讯录列表，用 EditText + Button 实现简易聊天室。"),
    ("img", os.path.join(FIG1, "fig06.png"), PHONE_W, "图 5  登录页（四种布局与常用控件）"),

    ("h2", "任务 4　广播"),
    ("p", "动态注册网络变化广播、静态注册自定义广播，并用 sendOrderedBroadcast 验证有序广播的"
          "优先级与中止（结果见 Logcat，图略）。"),

    ("h2", "任务 5　数据持久化"),
    ("p", "用 openFileOutput / SharedPreferences 保存设置；用 SQLiteOpenHelper 建 contact 表"
          "（id、name、phone、email、gender），用事务批量插入并对比耗时；"
          "通讯录列表与数据库一致，见图 6。"),

    ("h2", "任务 6　权限与 ContentProvider"),
    ("p", "运行时申请权限（图 7），自定义 ContentProvider 并用 readPermission / writePermission "
          "与自定义 dangerous 权限保护；再用第二个应用 ProviderClient 跨 App 读取，"
          "授权后读到 3 条联系人。"),

    ("h2", "任务 7　网络技术"),
    ("p", "用 HttpURLConnection 发起 GET/POST，分别用 org.json 与 Gson 解析同一份 JSON（图 8），"
          "并用 XmlPullParser 解析 res/raw/sample_rss.xml 得到 4 条 item。"),

    ("h2", "任务 8　服务、下载与定位"),
    ("p", "MyService 演示 startService/stopService 与 bindService/unbindService；"
          "用前台服务做后台下载并在通知栏显示进度（图 9）；用 MediaPlayer 播放网络音频、"
          "调用系统相机；用 LocationManager 主动请求一次定位得到 GPS 坐标（图 10）。"),

    ("h2", "任务 9　与后端联调"),
    ("p", "封装 HttpURLConnection/JSON 请求，对接 Spring Boot 的 /api/emps（分页 + 可选 keyword 搜索）"
          "与 /api/emp/{id}，实现列表、新增、修改、删除与异常兜底（图 11、图 12）；"
          "用 MySQL 客户端核对数据一致（图 13）。"),
]

RIGHT1 = [
    ("h1", "四、实验任务"),
    ("p", "按实验指导书的要求完成 9 个任务：1 环境搭建与 Log 日志；2 生命周期、Intent 与启动模式；"
          "3 布局控件与列表；4 广播；5 数据持久化；6 权限与 ContentProvider；7 网络技术；"
          "8 服务、下载与定位多媒体；9 与 Spring Boot + MySQL 后端联调。"),

    ("h1", "五、实验结果与分析"),
    ("p", "九个任务的功能均已在 Android 14（API 34）模拟器上跑通，关键结果与结论如下："),
    ("p", "（1）生命周期与启动模式：日志完整记录了 onPause → onStop → onRestart 序列；"
          "standard 三次启动得到三个不同 hashCode（259661565 / 115811858 / 200520765），"
          "singleTop / singleTask / singleInstance 只回调 onNewIntent，"
          "singleInstance 额外起了第二个任务栈（dumpsys 显示任务从 1 个变 2 个）。"),
    ("p", "（2）数据持久化：SQLite 建表补上 gender 列后，事务批量插入成功，"
          "通讯录列表显示 3 条记录（图 6）。"),
    ("img", os.path.join(FIG1, "fig12.png"), PHONE_W, "图 6  SQLite 通讯录列表"),
    ("p", "（3）权限与跨应用：自定义权限为 dangerous，未授权时跨 App 查询被拒绝，"
          "授权后读到 3 条联系人（图 7）。"),
    ("img", os.path.join(FIG1, "fig14.png"), PHONE_W, "图 7  运行时权限申请弹窗"),
    ("p", "（4）网络与解析：同一份数据 org.json 与 Gson 都解出 4 个用户（图 8）；"
          "XmlPullParser 解析 res/raw 下 RSS 得到 4 条 item。"),
    ("img", os.path.join(FIG1, "fig16.png"), WIDE_W, "图 8  org.json 与 Gson 解析结果"),
    ("p", "（5）服务与定位：前台服务下载完成并留下独立通知（图 9）；定位改用主动请求后拿到 "
          "北纬 39.915 / 东经 116.404、精度 5.0 m 的 GPS 结果（图 10）。"),
    ("img", os.path.join(FIG1, "fig_download.png"), PHONE_W, "图 9  后台下载完成通知"),
    ("img", os.path.join(FIG1, "fig19.png"), PHONE_W, "图 10  定位与多媒体（定位成功）"),
    ("p", "（6）联调：分页、搜索、新增、修改、删除均正常（图 11），空数据与断网都有兜底提示（图 12），"
          "MySQL 中数据与界面一致（图 13）。"),
    ("img", os.path.join(FIG1, "fig20.png"), PHONE_W, "图 11  员工列表（分页）"),
    ("img", os.path.join(FIG1, "fig_emp_empty.png"), PHONE_W, "图 12  空数据提示"),
    ("img", os.path.join(FIG1, "fig_mysql.png"), WIDE_W, "图 13  数据库一致性核对"),

    ("h1", "六、错误与改正"),
    ("p", "1. AGP 拒绝中文路径构建：在 gradle.properties 中加入 android.overridePathCheck=true。"),
    ("p", "2. SQLite 建表缺 gender 列导致查询报 no such column：补列并重建表，"
          "报告中的建表代码同步更新。"),
    ("p", "3. 定位始终取不到坐标：getLastKnownLocation 只读缓存，缓存为空时永远拿不到；"
          "改为 requestLocationUpdates 主动请求一次定位，并补上授权回调重试与 onDestroy 移除监听。"),
    ("p", "4. res/raw 下的 XML 用 getResources().getXml() 解析报错：改用 openRawResource + "
          "setInput 显式指定编码。"),
    ("p", "5. 前台服务下载完成后通知随 stopSelf 一起被撤掉：完成后另投一条独立通知。"),

    ("h1", "七、实验总结"),
    ("p", "本次实验把九个知识模块串成一条完整的开发链路，从界面到数据、从本地到后端都亲手跑了一遍。"
          "最大的体会是：日志和数据库要经常对照看，界面上的「正常」不代表数据真的对；"
          "遇到拿不准的 API 行为，先查官方文档再动手改，比反复试错省时间。"),
    ("p", "思考题要点：Activity 生命周期与启动模式决定任务栈里实例的复用方式；"
          "SQLite 事务能显著减少批量插入的 I/O 次数；ContentProvider 的权限体系与运行时权限要配合使用；"
          "网络请求必须在子线程执行，Android 9 以上默认禁止明文 HTTP；"
          "前台服务的通知是用户感知后台任务的唯一入口，不能随便省。"),
]

build(r"D:\HOMEWORK\HomeWork\安卓\实验一\实验一_实验报告_新格式.docx",
      INFO1, LEFT1, RIGHT1)

# ================================================================ 实验二
INFO2 = {
    "实验项目": "实验二 AI 赋能 UniApp 跨端开发综合实验",
    "课程名称": "移动应用开发（AI 赋能版）",
    "课程代码": "960079",
    "实验时间": "2026 年 12 月 18 日",
    "实验地点": "华信软件学院实验室",
}

LEFT2 = [
    ("note", "实验内容"),
    ("h1", "一、实验目的"),
    ("p", "本次实验把视角从 Android 原生转到跨端框架 uni-app：用一套 Vue 代码同时产出 H5、"
          "小程序与 App 三端应用，理解「一次开发、多端运行」的能力边界与代价。具体目标如下："),
    ("p", "（1）完成 HBuilderX / uni-app 工程搭建，能说清 pages.json、manifest.json 等配置文件的职责；"),
    ("p", "（2）掌握页面注册、tabBar 配置、四种路由 API、页面间参数传递与 EventChannel 事件通信；"),
    ("p", "（3）熟练使用 view / text / input / button / scroll-view 等高频组件，能用 Flex 写出三段式页面；"),
    ("p", "（4）掌握 rpx 单位与条件编译，能针对不同端做样式与接口地址的微调；"),
    ("p", "（5）掌握 uni-storage 本地存储与 uni.request 统一封装，完成下拉刷新、触底分页与异常兜底；"),
    ("p", "（6）独立完成一个完整跨端小项目，并与 Android 原生方案做对比。"),

    ("h1", "二、实验环境"),
    ("p", "• 开发环境：Windows 10/11；Node.js v24.16.0 / npm 11.13.0；"
          "uni-app 编译器 3.0.0-5030920261208003（Vue 3 + Vite 5.2.8）；"
          "Chrome（无头模式，390×844 手机视口）；HBuilderX 4.45。"),
    ("p", "• 后端：复用实验一的 Spring Boot 服务（端口 8080），"
          "/api/emps 增加可选 keyword 参数供搜索使用。"),

    ("h1", "三、实验步骤"),
    ("h2", "任务 1　环境搭建与项目基础"),
    ("p", "用 npm 初始化工程并安装 uni-app CLI 依赖（版本统一为 3.0.0-5030920261208003），"
          "建立 src/ 目录：main.js、App.vue、pages.json、manifest.json、pages/、static/。"
          "pages.json 负责页面注册、tabBar 与下拉刷新配置；manifest.json 负责应用级与各端打包配置。"
          "H5 端用 npm run dev:h5 起在 5173 端口，小程序端用 npm run build:mp-weixin 生成 "
          "dist/build/mp-weixin。工程结构见图 1。"),
    ("img", os.path.join(FIG2, "fig_tree.png"), 11.5, "图 1  EmpApp 工程目录结构"),

    ("h2", "任务 2　页面与路由管理"),
    ("p", "新建 index、detail、favorite、mine 四个页面并在 pages.json 注册（index、favorite、mine "
          "配置为 tabBar 页）；在「我的」页用四个按钮分别验证 navigateTo、redirectTo、switchTab、"
          "reLaunch 的差异；列表项用 navigateTo 携带 id 跳转详情，详情页在 onLoad(options) 里取参、"
          "用 navigateBack 返回；用 EventChannel 做页面间事件通信；"
          "在 App.vue 与各页面打印 onLoad/onShow/onReady/onHide/onUnload 日志观察触发顺序。"),

    ("h2", "任务 3　组件与 Flex 布局"),
    ("p", "首页用 Flex 实现经典三段式：顶部搜索栏（固定）+ 中部列表（flex:1）+ 底部操作栏（固定）；"
          "全部尺寸用 rpx（750rpx = 屏幕宽度）；用条件编译 #ifdef APP-PLUS / #ifndef APP-PLUS 区分 "
          "H5 与 App 的请求地址与样式，并用 calc(100vh - var(--window-bottom)) 扣掉 tabBar 高度。"
          "首页效果见图 2。"),
    ("img", os.path.join(FIG2, "fig01.png"), PHONE_W, "图 2  首页三段式列表"),

    ("h2", "任务 4　数据存储与网络开发"),
    ("p", "用 uni.setStorageSync / getStorageSync / removeStorageSync 实现登录状态记忆与搜索历史"
          "（去重后保留最近 5 条，见图 3）；封装 request 工具：统一 baseUrl、8 秒超时、状态码拦截、失败提示；"
          "对接 /api/emps 用 v-for 渲染列表，onPullDownRefresh 下拉刷新、onReachBottom 触底分页"
          "（图 4）；后端未启动时页面显示兜底文案与「重试」按钮。"),
    ("img", os.path.join(FIG2, "fig02.png"), PHONE_W, "图 3  搜索「张」与搜索历史"),
    ("img", os.path.join(FIG2, "fig03.png"), PHONE_W, "图 4  触底加载全部分页"),

    ("h2", "任务 5　综合项目实战"),
    ("p", "选题「员工资讯查询」（数据查询类，等价于指导书里的简易资讯 App）："
          "列表页 index、详情页 detail、收藏页 favorite、我的页 mine；收藏状态存 uni-storage；"
          "搜索走 /api/emps 的 keyword 参数。"
          "H5 端在 Chrome 手机视口下真实运行并逐页截图（图 5～图 9）；"
          "小程序端编译输出 22 个文件（图 10）；App 端用 HBuilderX「运行到 Android App 基座」验证，"
          "本机模拟器为 x86_64 时基座只有 arm64 / armeabi-v7a / x86 的 so，"
          "改用 32 位 x86 系统镜像（Android 11）后基座可正常加载。"),
]

RIGHT2 = [
    ("h1", "四、实验任务"),
    ("p", "任务1 环境搭建与项目基础；任务2 页面与路由管理；任务3 组件与 Flex 布局；"
          "任务4 数据存储与网络开发；任务5 综合项目实战（简易资讯 App：列表页 / 详情页 / "
          "收藏页 / 我的页，下拉刷新与分页，收藏本地存储，接口对接，双端运行验证，"
          "原生 vs 跨端对比不少于 300 字）。"),

    ("h1", "五、实验结果与分析"),
    ("p", "（1）首页三段式布局：顶部搜索栏、中部 5 条列表、底部「共 7 条 · 已显示 5 条」操作栏，"
          "tabBar 三个入口正常（图 2）；点「加载更多」后 7 条全部加载完、底部变为「已到底」（图 4）。"),
    ("p", "（2）搜索与搜索历史：输入「张」后后端按 keyword 过滤只剩 1 条（张伟），"
          "输入框下方出现「最近搜索：张」，并写入 localStorage（图 3）。"),
    ("p", "（3）详情与收藏：详情页按 id 请求 /api/emp/{id} 显示完整字段（图 5），"
          "点收藏写入本地存储并提示，「收藏」页可查看与取消（图 6）。"),
    ("p", "（4）我的页与路由：登录状态存在本地、刷新后仍在（图 7）；"
          "四个路由按钮与 EventChannel 跳转均按预期工作，控制台可见双向事件（图 8）。"),
    ("p", "（5）异常兜底：后端关闭时列表区显示「加载失败：请确认后端已启动」与重试按钮（图 9）。"),
    ("p", "（6）小程序端：npm run build:mp-weixin 编译成功，产物 22 个文件（图 10）。"),
    ("img", os.path.join(FIG2, "fig04.png"), PHONE_W, "图 5  员工详情页"),
    ("img", os.path.join(FIG2, "fig06.png"), PHONE_W, "图 6  收藏页"),
    ("img", os.path.join(FIG2, "fig07.png"), PHONE_W, "图 7  「我的」页：登录状态与路由演示"),
    ("img", os.path.join(FIG2, "fig09.png"), PHONE_W, "图 8  EventChannel 跳转详情"),
    ("img", os.path.join(FIG2, "fig10.png"), PHONE_W, "图 9  后端未启动时的异常兜底"),
    ("img", os.path.join(FIG2, "fig_mp_dist.png"), WIDE_W, "图 10  小程序端产物清单（22 个文件）"),

    ("h1", "六、错误与改正"),
    ("p", "1. Vite 监听临时文件报 EBUSY 把 dev server 带崩：在 vite.config.js 的 server.watch.ignored "
          "里排除 scripts / screenshots / unpackage 等目录。"),
    ("p", "2. 底部操作栏被 100vh 挤出屏幕：.page 的高度改为 calc(100vh - var(--window-bottom))。"),
    ("p", "3. 截图脚本用 element.click() 点不到 uni-button：改为按元素中心坐标触发真实鼠标事件。"),
    ("p", "4. 搜索没有过滤效果：给后端 /api/emps 增加可选 keyword 参数（Mapper XML 里用 <where><if> "
          "动态拼 LIKE），不传时行为不变。"),
    ("p", "5. Maven 离线构建缺 surefire 插件依赖：去掉 -o 联网构建并加 -DskipTests。"),
    ("p", "6. HBuilderX 基座「同步资源失败，未得到同步资源的授权」：adb reverse 端口转发丢失，"
          "把 HBuilderX 的 adb 路径设为 SDK 的 adb，统一版本后重跑即成功同步。"),
    ("p", "7. 基座在 x86_64 模拟器上停在「同步手机端程序文件完成」：基座 APK 只有 arm64-v8a / "
          "armeabi-v7a / x86 的 so，x86_64 模拟器只能靠 ARM 翻译，weex JS 引擎子进程超时；"
          "改用 32 位 x86 系统镜像（Android 11）后正常。"),

    ("h1", "七、实验总结"),
    ("p", "从代码量与开发效率看：实验一用 Android 原生写同样的四页应用，每页需要 Activity、"
          "布局 XML 与数据模型三套文件，还要单独处理 RecyclerView 适配器、SharedPreferences、"
          "SQLite 等；而 uni-app 每个页面就是一个 .vue 文件（模板 + 逻辑 + 样式三合一），"
          "请求与存储由 uni.request / uni-storage 统一封装，同样功能大约只用了原生方案的三分之一到"
          "一半代码量，且改一处样式三端同时生效。"),
    ("p", "从性能看：跨端框架要经过一层运行时与 WebView（或小程序渲染层），启动速度与滚动流畅度"
          "不如原生，复杂动画与大数据量列表的帧率差距更明显。"
          "从原生能力访问看：Android 原生可以随意调用 Service、BroadcastReceiver、ContentProvider、"
          "相机与传感器；uni-app 只能通过官方 API 或原生插件桥接，遇到实验一那种跨 App 读取 "
          "ContentProvider、前台服务下载等需求，跨端方案要么能力不足，要么要写原生插件。"),
    ("p", "结论：「一次开发、多端运行」的代价是对平台差异的妥协——样式要靠条件编译微调，"
          "硬件能力要等官方封装或自写插件，调试还要面对运行时黑盒。"
          "因此业务型、展示型、迭代频繁的小程序与 H5 应用首选跨端；"
          "对性能敏感、需要深度使用系统能力或长期维护的重型应用，仍应选择原生开发。"),
    ("p", "思考题要点：pages.json 管页面路由与界面，manifest.json 管应用级与打包配置；"
          "navigateTo 保留当前页入栈可返回，redirectTo 关闭当前页替换；"
          "tabBar 页是常驻根页面只能用 switchTab；rpx 按 750rpx = 屏宽换算，随屏幕自适应；"
          "uni-storage 对应原生 SharedPreferences，在 H5 端落成 localStorage；"
          "跨端的代价是性能、平台差异与原生能力访问受限。"),
]

build(r"D:\HOMEWORK\HomeWork\安卓\实验二\实验二_实验报告_新格式.docx",
      INFO2, LEFT2, RIGHT2)
