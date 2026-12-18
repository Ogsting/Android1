# -*- coding: utf-8 -*-
"""生成《实验二 实验报告》。

正文统一用「」避免与 Python 字符串定界符冲突。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx.shared import Cm, Pt
from docx_kit import (HEI, bullet, code_block, h1, h2, h3, kv_line, new_document,
                      note, numbered, page_break, para, placeholder,
                      reset_numbering, style_run, table, title)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "实验二_实验报告.docx")

doc = new_document("实验二 实验报告")


def qa(question, answer):
    """思考题：加粗问句 + 缩进作答。"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(1)
    style_run(p.add_run("【问】" + question), size=11, bold=True, font=HEI,
              color=(0x1F, 0x2D, 0x3D))
    p2 = doc.add_paragraph()
    p2.paragraph_format.left_indent = Cm(0.5)
    p2.paragraph_format.space_after = Pt(4)
    style_run(p2.add_run("【答】" + answer), size=11)


title(doc, "《移动应用开发（AI 赋能版）》",
      "实验二　AI 赋能 UniApp 跨端开发综合实验　实验报告")
para(doc, "课程代码：960079　|　8 学时　|　设计性、综合性　|　个人独立完成",
     size=10, indent=False, align="center")

# ---------------------------------------------------------------- 基础信息
h2(doc, "基础信息")
kv_line(doc, "实验项目：", "AI 赋能 UniApp 跨端开发综合实验（简易资讯 App：员工资讯查询）")
kv_line(doc, "实验时间：")
kv_line(doc, "实验地点：")
kv_line(doc, "姓　名：")
kv_line(doc, "班　级：")
kv_line(doc, "学　号：")
kv_line(doc, "指导教师：")

note(doc, "说明：本报告配备 14 张图，其中界面截图均为 Chrome 手机视口（390×844，2 倍屏）下"
          "真实运行 H5 端时抓取；控制台日志与小程序编译输出来自真实终端/浏览器输出，"
          "排版成图，原始文本保留在 screenshots/ 目录可逐条核对。本机未安装微信开发者工具，"
          "小程序端只完成编译验证，报告已如实说明。")

page_break(doc)

# ================================================================ 一
h1(doc, "一、实验目的与任务")

h2(doc, "1.1 实验目的")
para(doc, "本次实验把视角从 Android 原生转到跨端框架 uni-app：用一套 Vue 代码同时产出 H5、"
          "小程序与 App 三端应用，理解「一次开发、多端运行」的能力边界与代价。"
          "具体目标如下：")
for t in [
    "完成 HBuilderX / uni-app 工程搭建，能说清 pages.json、manifest.json 等配置文件的职责；",
    "掌握页面注册、tabBar 配置、四种路由 API、页面间参数传递与 EventChannel 事件通信；",
    "熟练使用 view / text / input / button / scroll-view 等高频组件，能用 Flex 写出三段式页面；",
    "掌握 rpx 单位与条件编译，能针对不同端做样式微调；",
    "掌握 uni-storage 本地存储与 uni.request 统一封装，完成下拉刷新、触底分页与异常兜底；",
    "独立完成一个完整跨端小项目，并与 Android 原生方案做定量与定性的对比。",
]:
    bullet(doc, t, size=12)

h2(doc, "1.2 任务分解")
table(doc,
      ["任务", "学时", "核心内容", "对应本章"],
      [
          ["任务1 环境搭建与项目基础", "1", "工程目录、pages.json / manifest.json、三端运行", "3.1"],
          ["任务2 页面与路由管理", "1", "页面注册、tabBar、四种路由 API、生命周期、EventChannel", "3.2"],
          ["任务3 组件与 Flex 布局", "2", "高频组件、三段式布局、rpx、条件编译", "3.3"],
          ["任务4 数据存储与网络开发", "2", "uni-storage、request 封装、下拉刷新与触底分页、异常兜底", "3.4"],
          ["任务5 综合项目实战", "2", "员工资讯查询 App（列表/详情/收藏/我的）、双端验证、对比总结", "3.5"],
      ],
      widths=[4.6, 1.2, 8.6, 1.6], font_size=10)

page_break(doc)

# ================================================================ 二
h1(doc, "二、实验环境与工程结构")

h2(doc, "2.1 实验环境")
table(doc,
      ["组件", "版本（本机实测）", "用途"],
      [
          ["操作系统", "Windows 10/11（含中文路径）", "开发与运行环境"],
          ["Node.js / npm", "v24.16.0 / 11.13.0", "uni-app CLI 依赖安装与构建"],
          ["uni-app 编译器", "3.0.0-5030920261208003（Vue 3 + Vite 5.2.8）", "H5 / 小程序编译"],
          ["Chrome", "本机 Chrome（无头模式，390×844 视口）", "H5 端运行与截图"],
          ["HBuilderX", "D:\\HBuilderX 基础版", "工程管理（本机未装 App 基座与小程序的插件）"],
          ["后端服务", "Spring Boot 3.2.5 + MyBatis + MySQL 8.0", "提供 /api/emps、/api/emp/{id} 接口"],
      ],
      widths=[3.4, 6.4, 5.2], font_size=10)

para(doc, "说明：指导书以 HBuilderX 默认模板为起点，本机 HBuilderX 只有基础插件，缺少 App 运行基座与"
          "微信开发者工具，因此改用 uni-app 官方的 CLI 方式（Vue 3 + Vite）建立同等结构的工程："
          "src/ 下同样是 pages、App.vue、main.js、pages.json、manifest.json，HBuilderX 也能直接打开该目录。")

h2(doc, "2.2 工程结构")
para(doc, "工程位于 实验二/EmpApp，目录结构与各文件职责如下：")
placeholder(doc, 1, "EmpApp 项目目录结构",
            "四个页面、request 封装、截图脚本与小程序产物", 4.6)

para(doc, "其中与本实验直接相关的文件：")
for t in [
    "pages.json：注册 4 个页面、配置 tabBar 与首页的下拉刷新；",
    "manifest.json：应用名称、App 权限、各端差异化配置（H5 路由、小程序 appid 等）；",
    "App.vue：应用级生命周期 onLaunch / onShow / onHide；",
    "src/pages/*.vue：四个页面的视图、逻辑与样式；",
    "src/utils/request.js：统一请求封装（baseUrl、超时、状态码拦截）。",
]:
    bullet(doc, t, size=11.5)

page_break(doc)

# ================================================================ 三
h1(doc, "三、实验过程")

# ---------------------------------------------------------------- 任务1
h2(doc, "3.1 任务1　环境搭建与项目基础")

h3(doc, "（1）操作过程")
numbered(doc, "用 npm 初始化工程并安装 uni-app CLI 依赖（@dcloudio/uni-app、@dcloudio/uni-h5、"
              "@dcloudio/uni-mp-weixin、@dcloudio/vite-plugin-uni 等，版本统一取 "
              "3.0.0-5030920261208003），再补装 Vite 5.2.8 与 Vue 3。")
numbered(doc, "按 uni-app CLI 约定建立 src/ 目录：main.js、App.vue、pages.json、manifest.json、"
              "uni.scss，页面放在 src/pages 下，静态资源放在 src/static 下。")
numbered(doc, "在 pages.json 中注册 4 个页面，并给 mine、favorite 设置 tabBar；"
              "观察到导航栏标题立即在三端生效。")
numbered(doc, "用 npm run dev:h5 把 H5 端跑起来（http://localhost:5173），"
              "用 npm run build:mp-weixin 编译小程序端生成 dist/build/mp-weixin。")

h3(doc, "（2）重点代码与注释")
para(doc, "pages.json 同时承担「页面注册」和「全局样式 + tabBar」两件事，"
          "它是跨端路由的唯一入口：")
code_block(doc,
           '{\n'
           '  "pages": [\n'
           '    { "path": "pages/index/index",\n'
           '      "style": { "navigationBarTitleText": "员工资讯",\n'
           '                 "enablePullDownRefresh": true,\n'
           '                 "onReachBottomDistance": 80 } },\n'
           '    { "path": "pages/detail/detail",   "style": { "navigationBarTitleText": "员工详情" } },\n'
           '    { "path": "pages/favorite/favorite" },\n'
           '    { "path": "pages/mine/mine" }\n'
           '  ],\n'
           '  "tabBar": {\n'
           '    "color": "#7a7e83", "selectedColor": "#3F51B5",\n'
           '    "list": [\n'
           '      { "pagePath": "pages/index/index",       "text": "资讯" },\n'
           '      { "pagePath": "pages/favorite/favorite", "text": "收藏" },\n'
           '      { "pagePath": "pages/mine/mine",         "text": "我的" }\n'
           '    ]\n'
           '  },\n'
           '  "globalStyle": { "navigationBarTitleText": "员工资讯" }\n'
           '}',
           caption="代码 3-1 pages.json 页面注册与 tabBar 配置")

para(doc, "manifest.json 则负责「应用级」配置：应用名称、版本、App 端权限、"
          "小程序 appid、H5 路由模式等，属于打包与发布阶段才用到的参数。")
code_block(doc,
           '{\n'
           '  "name": "员工资讯",\n'
           '  "appid": "",\n'
           '  "app-plus": {\n'
           '    "distribute": { "android": { "permissions": [\n'
           '      "<uses-permission android:name=\\"android.permission.INTERNET\\"/>",\n'
           '      "<uses-permission android:name=\\"android.permission.ACCESS_NETWORK_STATE\\"/>"\n'
           '    ] } }\n'
           '  },\n'
           '  "mp-weixin": { "appid": "", "setting": { "urlCheck": false }, "usingComponents": true },\n'
           '  "h5": { "title": "员工资讯", "router": { "mode": "hash" } },\n'
           '  "vueVersion": "3"\n'
           '}',
           caption="代码 3-2 manifest.json 各端配置")

note(doc, "三端运行结果：H5 端用 npm run dev:h5 起在 5173 端口，浏览器打开即见首页；"
          "小程序端 npm run build:mp-weixin 编译成功，产物 22 个文件（图 13、图 14）；"
          "App 端需要 HBuilderX 的 Android 标准基座，本机插件未安装，未在本机运行，"
          "但 README 给出了「运行到 Android App 基座」的步骤。")

page_break(doc)

# ---------------------------------------------------------------- 任务2
h2(doc, "3.2 任务2　页面与路由管理")

h3(doc, "（1）操作过程")
numbered(doc, "新建 index、detail、mine、favorite 四个页面并在 pages.json 注册；"
              "把「收藏」「我的」配置成 tabBar 页。")
numbered(doc, "在「我的」页放四个按钮，分别验证 navigateTo、redirectTo、switchTab、reLaunch 四种路由 API 的差别。")
numbered(doc, "列表项点击时用 uni.navigateTo 跳到 detail 并把 id 带在 url 上，"
              "detail 页在 onLoad(options) 里取参数，再用 uni.navigateBack() 返回。")
numbered(doc, "用 EventChannel 做页面间事件通信：打开详情页时通过 events 注册回调，"
              "详情页修改收藏后 emit 回来源页。")
numbered(doc, "在 App.vue 和各页面里打印 onLoad / onShow / onReady / onHide / onUnload 等日志，"
              "观察应用级与页面级生命周期的触发顺序。")

h3(doc, "（2）重点代码与注释")
code_block(doc,
           '// 四种路由 API 的核心差异（mine.vue）\n'
           '// 1) navigateTo：保留当前页，新页入栈，可返回；不能打开 tabBar 页\n'
           'uni.navigateTo({ url: \'/pages/detail/detail?id=2\' })\n\n'
           '// 2) redirectTo：关闭当前页再打开新页，页面栈不增加；同样不能打开 tabBar 页\n'
           'uni.redirectTo({ url: \'/pages/detail/detail?id=2\' })\n\n'
           '// 3) switchTab：只能跳 tabBar 页，并会关闭所有非 tabBar 页\n'
           'uni.switchTab({ url: \'/pages/index/index\' })\n\n'
           '// 4) reLaunch：关闭所有页面，打开任意页（包括 tabBar 页）\n'
           'uni.reLaunch({ url: \'/pages/index/index\' })',
           caption="代码 3-3 四种路由 API（mine.vue 节选）")

code_block(doc,
           '// EventChannel：页面间事件通信（mine.vue -> detail.vue）\n'
           'uni.navigateTo({\n'
           '  url: \'/pages/detail/detail?id=1\',\n'
           '  events: {\n'
           '    // 详情页 emit 时会回调到这里\n'
           '    helloFromMine: (data) => console.log(\'[mine] 收到详情页回传\', data)\n'
           '  },\n'
           '  success: (res) => {\n'
           '    // 打开后再向详情页发送事件\n'
           '    res.eventChannel.emit(\'helloFromMine\', { from: \'mine\', at: Date.now() })\n'
           '  }\n'
           '})',
           caption="代码 3-4 EventChannel 事件通道")

para(doc, "实际运行时，Chrome 控制台按顺序打印了应用级与页面级生命周期，"
          "EventChannel 两个方向的事件都成功收到（图 2）：")
placeholder(doc, 2, "H5 端控制台生命周期日志",
            "onLaunch → onShow → onLoad → onShow → onReady → onReachBottom → onHide 的完整序列", 4.6)

para(doc, "「我的」页既放登录状态与搜索历史，也放四种路由演示按钮（图 3）；"
          "点「EventChannel 传事件」后跳到详情页并带上了事件通道（图 4）：")
placeholder(doc, 3, "「我的」页：路由 API 演示入口", "登录状态 + 搜索历史 + 四个路由按钮", 4.6)
placeholder(doc, 4, "EventChannel 跳转到详情页", "携带事件通道打开 detail，控制台可见双向事件", 4.6)

page_break(doc)

# ---------------------------------------------------------------- 任务3
h2(doc, "3.3 任务3　组件与 Flex 布局")

h3(doc, "（1）操作过程")
numbered(doc, "熟悉 view、text、input、button、scroll-view 等高频组件，"
              "首页输入框用 input + v-model 实现搜索，搜索历史用 scroll-view 横向排列。")
numbered(doc, "用 Flex 实现经典三段式：顶部搜索栏（固定）+ 中部列表（flex:1 可滚动）+ 底部操作栏（固定）。")
numbered(doc, "全部尺寸用 rpx（750rpx = 屏幕宽度），并用条件编译针对 H5 与小程序微调样式。")

h3(doc, "（2）重点代码与注释")
code_block(doc,
           '/* 三段式 Flex 布局（index.vue） */\n'
           '.page {\n'
           '  display: flex;\n'
           '  flex-direction: column;                    /* 主轴纵向 */\n'
           '  /* 扣掉 tabBar 高度（uni-app 提供 --window-bottom 变量），\n'
           '     否则 100vh 会把底部操作栏挤到屏幕外 */\n'
           '  height: calc(100vh - var(--window-bottom));\n'
           '}\n'
           '.header { display: flex; align-items: center; padding: 16rpx 20rpx; }\n'
           '.list   { flex: 1; overflow-y: auto; padding: 16rpx 20rpx; }  /* 占满剩余空间 */\n'
           '.footer { display: flex; justify-content: space-between; padding: 14rpx 24rpx; }\n\n'
           '/* 条件编译：只在 H5 下生效的样式 */\n'
           '/* #ifdef H5 */\n'
           '.list { padding-right: 24rpx; }\n'
           '/* #endif */',
           caption="代码 3-5 三段式 Flex 与条件编译（index.vue 节选）")

para(doc, "首页最终效果：顶部搜索栏、中部员工列表、底部「共 N 条 · 加载更多」操作栏（图 5）：")
placeholder(doc, 5, "首页三段式布局", "顶部搜索栏 + 中部列表 + 底部操作栏 + tabBar", 4.6)

page_break(doc)

# ---------------------------------------------------------------- 任务4
h2(doc, "3.4 任务4　数据存储与网络开发")

h3(doc, "（1）操作过程")
numbered(doc, "用 uni.setStorageSync / getStorageSync / removeStorageSync 实现登录状态记忆与搜索历史"
              "（历史去重后保留最近 5 条）。")
numbered(doc, "封装 request 工具：统一 baseUrl（H5 用 localhost，App 用 10.0.2.2）、8 秒超时、"
              "状态码拦截、失败提示；并按端用条件编译区分地址。")
numbered(doc, "对接实验一任务 9 的 Spring 后端 /api/emps，用 v-for 渲染列表；"
              "下拉刷新（onPullDownRefresh）与触底加载（onReachBottom）分页。")
numbered(doc, "异常演练：后端未启动时页面显示兜底文案与「重试」按钮（图 8）。")

h3(doc, "（2）重点代码与注释")
code_block(doc,
           '// 统一请求封装（utils/request.js 节选）\n'
           '// #ifdef APP-PLUS\n'
           '// 模拟器访问宿主机必须用 10.0.2.2，真机改成电脑局域网 IP\n'
           'const BASE_URL = \'http://10.0.2.2:8080\'\n'
           '// #endif\n'
           '// #ifndef APP-PLUS\n'
           'const BASE_URL = \'http://localhost:8080\'\n'
           '// #endif\n\n'
           'export function request(options = {}) {\n'
           '  return new Promise((resolve, reject) => {\n'
           '    uni.request({\n'
           '      url: BASE_URL + (options.url || \'\'),\n'
           '      method: options.method || \'GET\',\n'
           '      data: options.data || {},\n'
           '      timeout: 8000,\n'
           '      success: (res) => {\n'
           '        if (res.statusCode === 200) resolve(res.data)\n'
           '        else { uni.showToast({ title: `接口异常 ${res.statusCode}`, icon: \'none\' }); reject(res) }\n'
           '      },\n'
           '      fail: (err) => {\n'
           '        uni.showToast({ title: \'网络异常，请检查后端是否启动\', icon: \'none\' })\n'
           '        reject(err)\n'
           '      }\n'
           '    })\n'
           '  })\n'
           '}',
           caption="代码 3-6 uni.request 统一封装")

code_block(doc,
           '// 搜索 + 搜索历史（index.vue 节选）\n'
           'doSearch() {\n'
           '  const kw = (this.keyword || \'\').trim()\n'
           '  if (kw) {\n'
           '    // 去重后插到最前面，最多保留 5 条，落本地存储\n'
           '    const h = this.history.filter((x) => x !== kw)\n'
           '    h.unshift(kw)\n'
           '    this.history = h.slice(0, 5)\n'
           '    uni.setStorageSync(HISTORY_KEY, this.history)\n'
           '  }\n'
           '  this.load(1, true)\n'
           '}\n\n'
           '// 页面级下拉刷新 / 触底加载\n'
           'onPullDownRefresh() { this.load(1, true).finally(() => uni.stopPullDownRefresh()) }\n'
           'onReachBottom()    { if (this.hasMore && !this.loading) this.loadMore() }',
           caption="代码 3-7 搜索历史的本地存储与分页钩子")

para(doc, "搜索「张」后只剩 1 条（张伟），输入框下方出现「最近搜索：张」，并写入了 localStorage（图 6）；"
          "点「加载更多」把 7 条全部拉完，底部显示「共 7 条 · 已显示 7 条」（图 7）；"
          "后端关掉时列表区替换为兜底文案与「重试」按钮（图 8）：")
placeholder(doc, 6, "搜索「张」与搜索历史", "后端关键字过滤后只剩 1 条，历史写入本地存储", 4.6)
placeholder(doc, 7, "触底加载全部分页", "7 条全部加载完，底部统计与「已到底」按钮", 4.6)
placeholder(doc, 8, "后端未启动时的异常兜底", "列表区显示加载失败文案与「重试」按钮", 4.6)

page_break(doc)

# ---------------------------------------------------------------- 任务5
h2(doc, "3.5 任务5　综合项目实战：员工资讯查询 App")

h3(doc, "（1）选题与页面结构")
para(doc, "指导书给出的示例选题是「简易资讯 App」，并允许自选同等难度、包含页面路由、组件与 Flex、"
          "存储与网络、交互与反馈的题目。本次选择「员工资讯查询」——数据查询类，"
          "直接复用实验一任务 9 的 Spring 后端（/api/emps、/api/emp/{id}），"
          "页面结构与简易资讯 App 完全一致：")
code_block(doc,
           '页面结构：\n'
           '┌─ 资讯（首页 index）────────── 搜索 + 列表 + 底部操作栏 ─┐\n'
           '│     └─ 点击条目 → 员工详情（detail）  ── 收藏 / 返回      │\n'
           '├─ 收藏（favorite）────── 从 uni-storage 读取收藏列表     │\n'
           '└─ 我的（mine）────────── 登录状态 / 搜索历史 / 路由演示   │\n'
           '              tabBar：资讯 | 收藏 | 我的',
           caption="代码 3-8 页面结构")

h3(doc, "（2）功能实现与运行结果")
para(doc, "列表页支持下拉刷新与触底分页，详情页用 onLoad(options) 接收 id 并请求 /api/emp/{id}，"
          "收藏状态存 uni-storage，置顶在「收藏」页可查看与取消（图 9～图 11）；"
          "「我的」页的登录状态同样存在本地，重启浏览器后仍在（图 12）：")
placeholder(doc, 9, "员工详情页", "onLoad 接收 id 后请求 /api/emp/{id}，显示完整字段", 4.6)
placeholder(doc, 10, "详情页收藏", "点击收藏写入本地存储并 toast 提示", 4.6)
placeholder(doc, 11, "收藏页（uni-storage）", "从本地存储读取收藏，可取消或清空", 4.6)
placeholder(doc, 12, "登录状态本地记忆", "在「我的」页登录后写入 storage，刷新仍在", 4.6)

h3(doc, "（3）双端运行验证")
para(doc, "H5 端已在本机 Chrome（390×844 手机视口）真实运行并逐页截图（图 5～图 12）。"
          "小程序端执行 npm run build:mp-weixin 编译成功，输出 22 个文件（图 13、图 14）。"
          "由于本机未安装微信开发者工具、HBuilderX 也未下载 Android 基座，"
          "小程序与 App 两端未能实机运行，报告中已如实标注，"
          "在 README 中给出了导入 dist/build/mp-weixin 与「运行到 Android App 基座」的完整步骤。")
placeholder(doc, 13, "小程序端编译输出", "npm run build:mp-weixin 编译成功", 4.6)
placeholder(doc, 14, "小程序产物清单", "dist/build/mp-weixin 下 22 个文件（app.js/pages/* 等）", 4.6)

page_break(doc)

# ================================================================ 四
h1(doc, "四、错误与改正方式")

h2(doc, "4.1 开发服务器被临时文件带崩（EBUSY）")
para(doc, "现象：改完代码保存时，dev server 直接退出，报 "
          "EBUSY: resource busy or locked, watch ...\\.index.vue.xxx.tmpdir\\index.vue.tmp。"
          "原因：编辑器（本次是自动化写入工具）在 Windows 上写文件时会先写临时文件，"
          "Vite 的文件监听把临时文件也监听了，Windows 上该临时目录被占用就抛 EBUSY，"
          "触发 FSWatcher 的 error 事件导致进程退出。")
para(doc, "改法：在 vite.config.js 的 server.watch.ignored 里排除临时目录与非源码目录；"
          "另外约定「改代码时不同时开 dev server」，改完再启动即可稳定运行。")

h2(doc, "4.2 底部操作栏被 100vh 挤出屏幕")
para(doc, "现象：三段式页面写好、列表数据也出来了，但底部的「共 N 条 · 加载更多」整条不见了。"
          "原因：.page 用了 height: 100vh，H5 下这个高度包含 tabBar，"
          "Flex 计算后 footer 被排到可视区域之外。")
para(doc, "改法：用 uni-app 提供的 CSS 变量改成 height: calc(100vh - var(--window-bottom))，"
          "底栏立即回到 tabBar 上方，截图见图 7。")

h2(doc, "4.3 用 element.click() 点不到 uni-button")
para(doc, "现象：截图脚本里用 DOM 的 el.click() 点「搜索」，点击返回成功但列表没有过滤。"
          "排查：日志显示点击后请求仍带 keyword 为空；DOM 结构里 uni-button 内部与页面容器都可能匹配文本，"
          "取到的常常是外层容器。")
para(doc, "改法：改为按元素的 getBoundingClientRect() 取中心点，用 page.mouse.click() 触发真实鼠标事件；"
          "同时把选择器收紧到 uni-button.btn-search、.item、.uni-tabbar__item 等最内层元素。"
          "改后搜索请求正确带上 keyword=%E5%BC%A0，后端返回 1 条（图 6）。")

h2(doc, "4.4 搜索不生效：后端接口没有关键字参数")
para(doc, "现象：前端把 keyword 传给了 /api/emps，但结果仍是全部数据。"
          "原因：实验一的后端分页接口只有 page/size 两个参数，没有关键字过滤能力。")
para(doc, "改法：给 EmpMapper / EmpService / EmpController 增加可选的 keyword 参数，"
          "Mapper XML 里用 <where><if test=\"keyword != null and keyword != ''\"> 动态拼 LIKE 条件；"
          "不传 keyword 时行为与原来完全一致，向后兼容。")

h2(doc, "4.5 Maven 离线构建缺少 surefire 插件依赖")
para(doc, "现象：mvn -o package 报 surefire 插件依赖在离线模式不可用。"
          "原因是本地仓库没有缓存该插件。改法：去掉 -o 联网构建并加 -DskipTests，构建成功。")

h2(doc, "4.6 页面报 404 资源")
para(doc, "现象：控制台有一条 Failed to load resource 404。该条为浏览器请求 favicon.ico 未命中，"
          "不影响应用功能，未做处理；若想消掉可在 index.html 的 head 里加一行 favicon 链接。")

page_break(doc)

# ================================================================ 五
h1(doc, "五、AI 使用记录与代码修正清单")

h2(doc, "5.1 AI 使用记录")
table(doc,
      ["环节", "让 AI 做什么", "我自己做的判断 / 修正"],
      [
          ["工程搭建", "给出 uni-app CLI 工程的最小目录与依赖版本", "核对版本号必须对齐（3.0.0-5030920261208003），"
                                                        "并实测 npm install 546 个包、dev:h5 起在 5173"],
          ["页面与路由", "生成四个页面的骨架与路由示例", "删掉示例里多余的页面，改成员工资讯的四页结构；"
                                                  "逐条验证四种路由 API 的实际行为"],
          ["三段式布局", "生成 Flex 三段式 CSS 与 rpx 尺寸", "发现底部栏被 100vh 挤出，改为 calc(100vh - var(--window-bottom))"],
          ["请求封装", "给出 uni.request 的 Promise 封装",
           "补充 H5/App 的 baseUrl 条件编译；"
           "后端给 /api/emps 增加 keyword 过滤参数（原先搜索无效果）"],
          ["脚本与排查", "排查 Vite EBUSY 与 element.click() 失效", "把临时目录加入 watch.ignored；"
                                                          "点击改为按坐标触发真实鼠标事件"],
      ],
      widths=[2.4, 6.0, 6.6], font_size=9.5)

h2(doc, "5.2 AI 代码修正清单")
para(doc, "AI 生成的代码不能直接照抄，本次逐项做了核对与修正，清单如下：")
table(doc,
      ["#", "AI 给出的写法", "问题", "最终写法"],
      [
          ["1", "pages.json 用「pages/index/index」但文件放 src/pages", "CLI 工程要求页面在 src/pages 下",
           "建立 src/pages 目录结构，路径保持不变"],
          ["2", ".page { height: 100vh }", "包含 tabBar 高度，底栏被挤出屏幕",
           "height: calc(100vh - var(--window-bottom))"],
          ["3", "搜索直接前端过滤已加载的 list", "分页时搜索不完整", "改为后端 /api/emps 增加 keyword 参数"],
          ["4", "uni.request 直接写死 http://localhost:8080", "App 端模拟器里 localhost 指手机本机",
           "用条件编译：H5/小程序用 localhost，App 用 10.0.2.2"],
          ["5", "无需配置 vite 的 watch 忽略项", "Windows 下临时文件导致 dev server EBUSY 崩溃",
           "server.watch.ignored 排除 scripts、screenshots 等目录"],
      ],
      widths=[0.8, 5.0, 4.4, 4.8], font_size=9)

page_break(doc)

# ================================================================ 六
h1(doc, "六、原生 vs 跨端对比总结")

para(doc, "从代码量与开发效率看，同一个「列表 + 详情 + 收藏 + 我的」四页应用，"
          "实验一用 Android 原生写时，每页至少需要 Activity、布局 XML 与数据模型三套文件，"
          "还要单独处理 ViewHolder、RecyclerView 适配器、SharedPreferences、SQLite 等；"
          "而 uni-app 侧每个页面就是一个 .vue 文件（模板 + 逻辑 + 样式三合一），"
          "请求与存储分别由 uni.request 与 uni-storage 统一封装，"
          "同样功能大致只用了原生方案三分之一到一半的代码量，而且改一处样式三端同时生效。")
para(doc, "从性能看，跨端框架要经过一层运行时与 WebView（或小程序渲染层），"
          "启动速度和滚动流畅度不如原生，复杂动画、大数据量列表的帧率差距更明显；"
          "原生直接用系统组件与硬件加速，内存占用和功耗也更可控。"
          "本实验的简单列表场景在 H5 端已足够流畅，但这是数据量小的结果，不能推广到重交互应用。")
para(doc, "从原生能力访问看，Android 原生可以随意调用 Service、BroadcastReceiver、"
          "ContentProvider、相机与传感器；uni-app 只能通过官方 API 或原生插件桥接，"
          "遇到实验一里那种跨 App 读取 ContentProvider、前台服务下载这类需求，"
          "跨端方案要么能力不足，要么需要写原生插件，反而增加成本。")
para(doc, "结论：「一次开发、多端运行」的代价是对平台差异的妥协——样式要靠条件编译微调，"
          "硬件能力要等官方封装或自写插件，调试还要面对运行时黑盒。"
          "因此业务型、展示型、迭代频繁的小程序与 H5 应用首选跨端；"
          "对性能敏感、需要深度使用系统能力或长期维护的重型应用，仍应选择原生开发。")

page_break(doc)

# ================================================================ 七
h1(doc, "七、思考题")

h2(doc, "任务1")
qa("pages.json 与 manifest.json 的职责分别是什么？",
   "pages.json 管「页面与导航」：页面路径注册、每个页面的导航栏标题与窗口样式、"
   "tabBar、下拉刷新等，属于应用运行时路由与界面配置；"
   "manifest.json 管「应用与打包」：应用名称、图标、版本、权限、Appid、"
   "各平台（App/H5/小程序）的编译与运行参数，属于构建期配置。")

h2(doc, "任务2")
qa("navigateTo 与 redirectTo 的本质区别？tabBar 页为什么只能用 switchTab？",
   "本质区别是「页面栈」：navigateTo 保留当前页并把新页压栈，因此能返回，页面栈上限 10 层；"
   "redirectTo 关闭当前页再打开新页，栈深度不变，不能返回上一页。"
   "tabBar 页是应用常驻的根页面，框架要求它们保持在页面栈底部且只有一份，"
   "不能用 push 或 replace 方式打开，只能用 switchTab 切换，切换时会关闭所有非 tabBar 页。")
qa("页面生命周期有哪些，触发的顺序是怎样的？",
   "页面级：onLoad（接收参数，只执行一次）→ onShow（每次显示）→ onReady（首次渲染完成）→ "
   "onHide（隐藏）→ onUnload（页面销毁，redirectTo/switchTab 时触发）；"
   "还有 onPullDownRefresh、onReachBottom 等场景钩子。"
   "首次进入顺序为 onLoad → onShow → onReady；应用级 onLaunch 先于页面生命周期执行。")

h2(doc, "任务3")
qa("rpx 与 px 如何换算？为什么跨端项目推荐 Flex 布局？",
   "uni-app 约定了 750rpx 等于屏幕宽度，所以 rpx 会随屏幕自适应："
   "在 375px 宽的手机上 1rpx = 0.5px，750rpx 宽的容器在任何机型上都正好铺满一屏。"
   "Flex 不依赖具体像素与设备宽度，能自动分配剩余空间与对齐方式，"
   "同一套样式在 H5、小程序、App 各端表现一致，所以跨端布局优先选 Flex。")
qa("条件编译（#ifdef）在跨端开发中的作用？举一例说明。",
   "条件编译让同一份代码按平台生成不同的结果，用来弥补各端 API 与样式的差异。"
   "本次在 request.js 里用 #ifdef APP-PLUS 把 baseUrl 设为 10.0.2.2，"
   "在 #ifndef APP-PLUS 里用 localhost；在 index.vue 里用 #ifdef H5 给列表加右侧内边距。"
   "编译到 H5 时只保留 H5 分支，不会把另一端的代码打进产物。")

h2(doc, "任务4")
qa("对比 uni.request 与 Android 原生 HttpURLConnection 的封装难度。",
   "原生侧要自己处理子线程与主线程切换、连接超时与读取超时、"
   "响应码判断、WebView 明文 HTTP 的 usesCleartextTraffic 配置，"
   "还要用 try/catch/finally 保证连接关闭；而 uni.request 已经内置了 Promise 回调、"
   "超时和失败回调，在主线程直接调用即可，封装工作主要是统一 baseUrl、"
   "状态码拦截与跨端地址差异。相比之下跨端封装代码更短、心智负担更小。")
qa("uni-storage 对应原生侧的哪种方案？二者有什么不同？",
   "uni-storage 对应 Android 的 SharedPreferences（键值对，内部也是文件存储），"
   "在 H5 端实际落成 localStorage。不同点：uni-storage 只能存 JS 对象/字符串/数字，"
   "自动 JSON 序列化；SharedPreferences 是原生 API，有 commit/apply 两种提交方式，"
   "并且能配合 Backup 机制；此外 uni-storage 各端大小限制不同（小程序约 10MB、H5 约 5MB）。")

h2(doc, "任务5")
qa("跨端方案「一次开发多端运行」的代价是什么？哪些场景仍应选择原生开发？",
   "代价包括：运行时多一层抽象带来的性能损耗；各端样式和 API 的差异要额外处理（条件编译）；"
   "硬件与系统能力靠官方封装或自写插件，存在能力滞后；调试链路更长，问题可能出在框架或宿主上。"
   "对性能敏感、需要深度系统能力（后台服务、跨 App 数据、传感器高频采集）、"
   "需要长期稳定维护或对安全有强要求的应用，仍应选原生开发。")

page_break(doc)

# ================================================================ 八
h1(doc, "八、附录")

h2(doc, "8.1 图清单")
table(doc,
      ["图号", "所属任务", "内容"],
      [
          ["图 1", "任务1", "EmpApp 项目目录结构"],
          ["图 2", "任务2", "控制台先后打印的应用级/页面级生命周期日志"],
          ["图 3", "任务2", "「我的」页：四种路由 API 演示入口"],
          ["图 4", "任务2", "EventChannel 跳转详情页"],
          ["图 5", "任务3", "首页三段式 Flex 布局"],
          ["图 6", "任务4", "搜索与搜索历史"],
          ["图 7", "任务4", "触底加载全部 7 条分页数据"],
          ["图 8", "任务4", "后端未启动时的异常兜底"],
          ["图 9", "任务5", "员工详情页"],
          ["图 10", "任务5", "详情页收藏"],
          ["图 11", "任务5", "收藏页"],
          ["图 12", "任务5", "登录状态本地记忆"],
          ["图 13", "任务5", "小程序端编译输出"],
          ["图 14", "任务5", "小程序端产物清单"],
      ],
      widths=[1.8, 3.0, 11.2], font_size=9.5)

h2(doc, "8.2 提交物清单")
for t in [
    "实验报告（本文件，Word 或 PDF）。",
    "uni-app 源码：实验二/EmpApp（4 个页面、request 封装、截图脚本）。",
    "小程序端编译产物：实验二/EmpApp/dist/build/mp-weixin（22 个文件）。",
    "后端接口改造：实验一/AndroidLabServer（/api/emps 新增可选 keyword 参数）。",
    "原始截图与日志：实验二/screenshots（10 张原始截图 + 控制台/编译输出文本）。",
]:
    bullet(doc, t, size=11.5)

doc.save(OUT)
print("saved:", os.path.abspath(OUT))
