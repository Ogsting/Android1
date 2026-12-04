# -*- coding: utf-8 -*-
"""按行号更新 build_report.py 中因本轮补做功能而失效的内容。"""
import io
import os

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
P = os.path.join(BASE, "docs", "build_report.py")

with io.open(P, "r", encoding="utf-8") as f:
    lines = f.readlines()


def show(n):
    return lines[n - 1].rstrip("\n")


def replace(start, end, new_lines):
    """把 start..end（1-based，含端点）替换为 new_lines。"""
    for n in range(start, end + 1):
        print("  旧 L%d: %s" % (n, show(n)[:78]))
    lines[start - 1:end] = [l + "\n" for l in new_lines]
    print("  -> 已替换为 %d 行" % len(new_lines))


# 实际产物计数，用于提交物清单
java_n = sum(len([x for x in fs if x.endswith(".java")])
             for _, _, fs in os.walk(os.path.join(BASE, "HelloAndroid", "app", "src", "main", "java")))
layout_n = len([x for x in os.listdir(os.path.join(BASE, "HelloAndroid", "app", "src", "main", "res", "layout"))
                if x.endswith(".xml")])
print("实际计数：Java %d 个、布局 %d 个" % (java_n, layout_n))

# 从后往前替换
print("[9] 提交物清单")
replace(1271, 1271, [
    '    "Android 客户端源码：HelloAndroid（%d 个 Java 类、%d 个布局文件）。",' % (java_n, layout_n),
    '    "第二个应用源码：providerclient（用于跨 App 访问 ContentProvider 的验证）。",',
    '    "两个安装包：HelloAndroid/app-debug.apk 与 providerclient/providerclient-debug.apk。",',
])

print("[8] 任务8 补后台下载")
replace(620, 620, [
    'numbered(doc, "使用 MediaPlayer 播放网络音频，掌握异步准备与资源释放；用 Intent 调用系统相机拍照。")',
    'numbered(doc, "用前台服务做后台文件下载：下载本机后端的 /api/users，通知栏显示百分比进度，'
    '完成后写入应用私有目录；API 34 需声明 foregroundServiceType 并申请 POST_NOTIFICATIONS。")',
])

print("[7] 任务7 补 XmlPullParser")
replace(547, 547, [
    'numbered(doc, "封装通用网络请求工具类 HttpUtil：GET / POST / PUT / DELETE、回调、主线程切换、异常统一处理。")',
    'numbered(doc, "用 XmlPullParser 解析 res/raw/sample_rss.xml 中的 RSS，逐条取出 item 的 title；'
    '事件驱动解析不必把整棵树读进内存。")',
])

print("[6] 任务6 Provider 权限")
replace(465, 465, [
    'numbered(doc, "在 AndroidManifest.xml 中注册 provider，并配置 exported 与 readPermission / writePermission；'
    '权限通过 <permission> 自定义为 dangerous 级别，未获授权方直接 query 会抛 SecurityException。")',
    'numbered(doc, "新建第二个应用 providerclient，申请上述读权限后通过 ContentResolver 跨 App 读取数据，'
    '验证权限管控确实生效。")',
])

print("[5] 任务5 记住密码")
replace(363, 363, [
    'numbered(doc, "用 SharedPreferences 实现记住密码：登录页勾选后把账号密码落盘，下次进入自动回填，'
    '同时理解 commit 与 apply 的区别。")',
])

print("[4] 任务2 实测结论")
replace(212, 215, [
    'para(doc, "四种启动模式实测结论（依据各页面显示的 hashCode 与 Logcat 中的 onCreate / onNewIntent）："',
    '          "standard 每次启动都新建实例，hashCode 变化且重新走 onCreate；"',
    '          "singleTop 在栈顶已是同类型实例时复用，hashCode 不变、只回调 onNewIntent；"',
    '          "singleTask 在整个任务栈中只保留一个实例，再次启动会清掉它上面的页面；"',
    '          "singleInstance 独占一个新任务栈，界面显示的 taskId 与其它模式不同。")',
])

print("[3] 任务2 操作步骤")
replace(169, 170, [
    'numbered(doc, "为四种启动模式各建一个页面（StandardActivity、SingleTopActivity、SingleTaskActivity、'
    'SingleInstanceActivity），在 AndroidManifest.xml 里分别声明 standard / singleTop / singleTask / singleInstance，'
    '这样一次编译就能把四个模式都装上逐个对比。")',
])

print("[2] 任务1 JDK 版本")
replace(119, 120, [
    'numbered(doc, "安装并配置 JDK 17（Temurin 17.0.21.1，装在 D:\\\\java\\\\jdk-17）与 Android Studio，'
    '在命令行用 java -version 验证；用 sdkmanager --list 确认 Platform 34 与 Build-Tools 34.0.0 已安装。")',
])

print("[1] 环境表 JDK 行")
replace(95, 95, [
    '          ["JDK", "Temurin JDK 17.0.21.1（D:\\\\java\\\\jdk-17，编译目标 Java 17）", "Java 编译与运行"],',
])

with io.open(P, "w", encoding="utf-8") as f:
    f.writelines(lines)
print("\n已写回 %s" % P)
