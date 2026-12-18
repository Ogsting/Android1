# 实验二：AI 赋能 UniApp 跨端开发综合实验

《移动应用开发（AI 赋能版）》课程实验二（8 学时，个人独立完成）。

选题：**员工资讯查询**（数据查询类，等价于指导书里的「简易资讯 App」），
数据直接复用实验一任务 9 的 Spring 后端。

## 一、工程结构

```
实验二/
├── EmpApp/                       # uni-app 工程（Vue 3 + Vite + uni-app CLI）
│   ├── src/
│   │   ├── main.js               # createSSRApp 入口
│   │   ├── App.vue               # 应用级生命周期 onLaunch / onShow / onHide
│   │   ├── pages.json            # 页面注册、tabBar、下拉刷新配置
│   │   ├── manifest.json         # 应用级配置（App 权限 / 小程序 appid / H5 路由）
│   │   ├── uni.scss
│   │   ├── pages/
│   │   │   ├── index/index.vue   # 首页：搜索栏 + 列表 + 底部操作栏（三段式）
│   │   │   ├── detail/detail.vue # 详情：onLoad 参数、收藏、EventChannel
│   │   │   ├── favorite/favorite.vue  # 收藏页（tabBar）
│   │   │   └── mine/mine.vue     # 我的：登录状态 / 搜索历史 / 路由演示
│   │   └── utils/request.js      # 统一请求封装（baseUrl / 超时 / 错误拦截）
│   ├── scripts/
│   │   ├── shots.mjs             # Chrome 无头 + 手机视口驱动 H5 并截图
│   │   └── shot_error.mjs        # 后端断开时的异常兜底截图
│   ├── dist/build/mp-weixin/     # 小程序端编译产物（22 个文件）
│   ├── package.json
│   └── vite.config.js
├── screenshots/                  # 原始截图 + 控制台/编译输出文本；fig/ 为排版用图
├── docs/                         # 报告生成脚本（python-docx）
└── 实验二_实验报告.docx
```

## 二、环境要求

| 组件 | 版本（本机实测） |
| --- | --- |
| Node.js / npm | v24.16.0 / 11.13.0 |
| uni-app 编译器 | 3.0.0-5030920261208003（Vue 3 + Vite 5.2.8） |
| Chrome | 本机 Chrome（无头模式，390×844 视口） |
| 后端 | Spring Boot 3.2.5 + MyBatis + MySQL 8.0（实验一/AndroidLabServer） |

> 指导书以 HBuilderX 默认模板为起点。本机的 HBuilderX 只有基础插件，没有 Android
> 标准基座与微信开发者工具插件，因此改用 uni-app 官方 CLI（Vue 3 + Vite）建立
> 等价结构的工程；HBuilderX 也可以直接打开 `EmpApp` 目录。

## 三、运行步骤

### 1. 启动后端

```powershell
cd 实验一\AndroidLabServer
$env:MYSQL_PASSWORD = "你的数据库密码"
java -jar target\android-lab-server-1.0.0.jar
```

后端在 8080 端口，提供 `/api/emps?page=&size=&keyword=` 与 `/api/emp/{id}`。

### 2. 跑 H5 端

```powershell
cd 实验二\EmpApp
npm install --registry=https://registry.npmmirror.com
npm run dev:h5
```

浏览器打开 <http://localhost:5173>，按 F12 切到手机视口（390×844）即可看到效果。

### 3. 编译小程序端

```powershell
npm run build:mp-weixin
```

产物在 `dist/build/mp-weixin`（22 个文件）。用微信开发者工具导入该目录即可预览；
本机没有装微信开发者工具，所以只做了编译验证。

### 4. 跑 App 端（需要 HBuilderX）

1. 用 HBuilderX 打开 `实验二\EmpApp`；
2. 菜单「运行 → 运行到手机或模拟器 → 运行到 Android App 基座」；
3. 首次运行会自动下载标准基座 APK 并安装到模拟器/真机；
4. `request.js` 里 App 端的 baseUrl 已按 `10.0.2.2`（模拟器访问宿主机）写好，
   真机请改成电脑的局域网 IP。

### 5. 重新生成报告

```powershell
cd 实验二\docs
python make_figures2.py     # 裁图 + 渲染控制台/编译输出
python build_report2.py     # 生成 实验二_实验报告.docx
```

## 四、本次踩到的坑（详见报告第四章）

1. **Vite 文件监听 EBUSY**：Windows 上编辑器写临时文件会被 Vite 监听，
   抛出 `EBUSY` 直接带崩 dev server。已在 `vite.config.js` 的
   `server.watch.ignored` 里排除 `scripts/`、`screenshots/`、`unpackage/`。
2. **底部操作栏被 100vh 挤出屏幕**：`.page{height:100vh}` 包含了 tabBar 高度，
   改为 `calc(100vh - var(--window-bottom))`。
3. **`element.click()` 点不到 uni-button**：uni-app 的 H5 组件是自定义标签，
   外层容器也会匹配文本；脚本改为按元素中心坐标发真实鼠标事件。
4. **搜索没有过滤**：后端 `/api/emps` 原来只有 `page/size`，给实验一后端补了
   可选的 `keyword` 参数（Mapper XML 里用 `<where><if>` 动态拼 LIKE），
   不传时行为不变。
5. **Maven 离线构建缺 surefire 插件依赖**：去掉 `-o` 联网构建并加 `-DskipTests`。

## 五、说明

- 界面截图都是在 Chrome 手机视口下真实运行 H5 端抓取的（脚本 `scripts/shots.mjs`）。
- 控制台日志与小程序编译输出是真实输出，排版成图；原始文本在 `screenshots/`。
- 小程序端与 App 端因本机缺工具链，只完成了编译验证，未实机运行，报告中已如实标注。
