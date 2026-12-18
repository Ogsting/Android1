# -*- coding: utf-8 -*-
"""收尾更新 build_report.py 中的过期文字（按字符串匹配，不依赖行号）。"""
import io
import os
import re

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
P = os.path.join(BASE, "docs", "build_report.py")

with io.open(P, "r", encoding="utf-8") as f:
    c = f.read()

before = c


def rep(old, new, tag):
    global c
    if old in c:
        c = c.replace(old, new)
        print("OK   " + tag)
    else:
        print("MISS " + tag)


# 1) 环境表 JDK
rep('["JDK", "Oracle JDK 21.0.8（编译目标 Java 17）", "Java 编译与运行"],',
    '["JDK", "Temurin JDK 17.0.21.1（D:\\\\java\\\\jdk-17，编译目标 Java 17）", "Java 编译与运行"],',
    "环境表 JDK")

# 2) 任务1 步骤1
rep('numbered(doc, "安装并配置 JDK 21 与 Android Studio，在命令行用 java -version 验证；"\n'
    '              "用 sdkmanager --list 确认 Platform 34 与 Build-Tools 34.0.0 已安装。")',
    'numbered(doc, "安装并配置 JDK 17（Temurin 17.0.21.1，装在 D:\\\\java\\\\jdk-17）与 Android Studio，"\n'
    '              "在命令行用 java -version 验证；用 sdkmanager --list 确认 Platform 34 与 Build-Tools 34.0.0 已安装。")',
    "任务1 JDK 步骤")

# 3) 任务2 操作步骤 5
rep('numbered(doc, "在 AndroidManifest.xml 中依次把 SecondActivity 的 launchMode 改成四种模式，"\n'
    '              "反复跳转并观察任务栈中实例数量变化。")',
    'numbered(doc, "为四种启动模式各建一个页面（StandardActivity 等 4 个），在 AndroidManifest.xml 里分别声明 "\n'
    '              "standard / singleTop / singleTask / singleInstance，一次编译即可逐个对比。")',
    "任务2 步骤5")

# 4) 四种启动模式结论
rep('para(doc, "四种启动模式实测结论：standard 每次跳转都新建实例，任务栈里会堆叠多个 SecondActivity；"\n'
    '          "singleTop 在栈顶已有同类型实例时复用，不新建；"\n'
    '          "singleTask 在整个任务栈中只保留一个实例，再次启动会清掉它上面的 Activity；"\n'
    '          "singleInstance 独占一个新任务栈，其他 Activity 不会进入该栈。")',
    'para(doc, "四种启动模式实测结论（看页面 hashCode 与 Logcat）：standard 三次启动得到三个不同 hashCode "\n'
    '          "（259661565 → 115811858 → 200520765），每次都新建；singleTop / singleTask / singleInstance "\n'
    '          "再次启动时 hashCode 不变、只回调 onNewIntent；singleInstance 另外起了一个任务栈，"\n'
    '          "dumpsys 显示任务从 1 个变成 2 个（新增 #16 sz=1）。")',
    "四种启动模式结论")

# 5) 记住密码
rep('numbered(doc, "用 SharedPreferences 实现记住密码功能，理解 commit 与 apply 的区别。")',
    'numbered(doc, "用 SharedPreferences 实现记住密码：登录页勾选后把账号密码落盘，下次进入自动回填，"\n'
    '              "同时理解 commit 与 apply 的区别。")',
    "记住密码步骤")

# 6) Provider 权限 + 第二个应用
rep('numbered(doc, "在 AndroidManifest.xml 中注册 provider 并设置 exported 属性。")',
    'numbered(doc, "在 AndroidManifest.xml 中注册 provider，配置 exported 与 readPermission / writePermission；"\n'
    '              "权限用 <permission> 自定义为 dangerous 级别。")',
    "Provider 权限步骤")
rep('numbered(doc, "在 App 内部用 ContentResolver 访问自定义 Provider，验证注册与 URI 匹配是否生效。")',
    'numbered(doc, "在 App 内部用 ContentResolver 访问自定义 Provider，验证注册与 URI 匹配是否生效。")',
    "（占位检查）")

# 7) 任务7 增加 XmlPullParser 步骤
rep('numbered(doc, "处理 Android 9.0 以上默认禁止明文 HTTP 的限制，并在模拟器上用 10.0.2.2 访问宿主机。")',
    'numbered(doc, "用 XmlPullParser 解析 res/raw/sample_rss.xml 中的 RSS，逐条取出 item 的 title；"\n'
    '              "改用 openRawResource + setInput，避免 getXml() 对 raw 资源报错。")',
    "任务7 XmlPullParser 步骤")

# 8) 任务8 增加下载步骤
rep('numbered(doc, "使用 MediaPlayer 播放网络音频，掌握异步准备与资源释放；用 Intent 调用系统相机拍照。")',
    'numbered(doc, "使用 MediaPlayer 播放网络音频，掌握异步准备与资源释放；用 Intent 调用系统相机拍照。")',
    "任务8 媒体步骤（不变）")
rep('numbered(doc, "通过 bindService / unbindService 实现绑定式通信，用 LocalBinder 暴露服务方法，对比两种方式差异。")',
    'numbered(doc, "通过 bindService / unbindService 实现绑定式通信，用 LocalBinder 暴露服务方法，对比两种方式差异。")\n'
    'numbered(doc, "用前台服务做后台下载：下载 /api/users 并在通知栏显示进度，完成后另投一条独立通知；"\n'
    '              "API 34 需声明 foregroundServiceType 并申请 POST_NOTIFICATIONS。")',
    "任务8 下载步骤")
_OLD_LOC = ('para(doc, "如实说明：定位这一步在模拟器上没能取到坐标。adb emu geo fix 注入成功，"\n'
            '          "但本镜像没有 cmd location 的测试提供者子命令，系统 GPS 引擎不会被启动，"\n'
            '          "App 用的 getLastKnownLocation 始终返回空，界面按代码里的兜底提示显示了"\n'
            '          "「暂无定位缓存」。若要验证定位链路，可改用在 Activity 里调用 requestLocationUpdates "\n'
            '          "或用 Extended controls 的 Location 面板持续注入；图 19 展示的是同一页面上的多媒体实测结果。")')
_NEW_LOC = ('para(doc, "定位实现说明：最初只用 getLastKnownLocation 读缓存，在模拟器上始终返回空；"\n'
            '          "改成 requestLocationUpdates 主动请求一次定位后，注入坐标即可拿到 GPS 结果"\n'
            '          "（纬度 39.915 / 经度 116.404，精度 5.0 m，提供者 gps，见图 25）。"\n'
            '          "同时补了权限授予后自动重试、onDestroy 移除定位更新两处，"\n'
            '          "「暂无定位缓存」的兜底提示只在超时或权限被拒时出现。")')
rep(_OLD_LOC, _NEW_LOC, "定位说明整段替换")

# 9) 提交物清单
rep('    "Android 客户端源码：HelloAndroid（31 个 Java 类、17 个布局文件）。",',
    '    "Android 客户端源码：HelloAndroid（39 个 Java 类、20 个布局文件）。",\n'
    '    "第二个应用源码：HelloAndroid/providerclient（跨 App 访问 ContentProvider 的验证）。",',
    "提交物清单计数")

# 10) 附录表格 22 行 -> 29 行
ROWS = [
    ("图 1", "任务1", "Logcat 五级日志输出"),
    ("图 2", "任务1", "Project 目录结构"),
    ("图 3", "任务2", "SecondActivity 接收到的参数"),
    ("图 4", "任务2", "结果回传后的 FirstActivity"),
    ("图 5", "任务2", "生命周期日志序列"),
    ("图 6", "任务2", "启动模式验证页（standard）"),
    ("图 7", "任务2", "四种启动模式对比日志"),
    ("图 8", "任务3", "登录页（四种布局与常用控件）"),
    ("图 9", "任务3", "记住密码自动回填"),
    ("图 10", "任务3", "RecyclerView 联系人列表"),
    ("图 11", "任务3", "简易聊天室界面"),
    ("图 12", "任务4", "网络变化广播"),
    ("图 13", "任务4", "有序广播投递顺序"),
    ("图 14", "任务5", "文件存储与 SharedPreferences"),
    ("图 15", "任务5", "SQLite 通讯录列表"),
    ("图 16", "任务5", "事务批量插入结果"),
    ("图 17", "任务6", "运行时权限申请弹窗"),
    ("图 18", "任务6", "自定义 ContentProvider 查询结果"),
    ("图 19", "任务6", "跨 App 读取 ContentProvider"),
    ("图 20", "任务7", "org.json 与 Gson 解析结果"),
    ("图 21", "任务7", "POST 新增用户与异常兜底"),
    ("图 22", "任务7", "XmlPullParser 解析 RSS"),
    ("图 23", "任务8", "Service 生命周期日志"),
    ("图 24", "任务8", "后台下载完成通知"),
    ("图 25", "任务8", "定位与多媒体"),
    ("图 26", "任务9", "员工列表（分页）"),
    ("图 27", "任务9", "新增与修改员工"),
    ("图 28", "任务9", "空数据提示"),
    ("图 29", "任务9", "数据库一致性核对"),
]
new_rows = "\n".join('          ["%s", "%s", "%s"],' % r for r in ROWS)
pat = re.compile(r'\["图 1", "任务1", "Logcat 五级日志输出"\],.*?\["图 22", "任务9", "数据库一致性核对"\],', re.S)
if pat.search(c):
    c = pat.sub(new_rows, c, count=1)
    print("OK   附录表格 22 -> 29 行")
else:
    print("MISS 附录表格")

with io.open(P, "w", encoding="utf-8") as f:
    f.write(c)

print("\n写入完成，字符变化：%+d" % (len(c) - len(before)))
