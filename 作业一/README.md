# 课上练习：Android + SpringMVC 实现 EMP 表增删改查

> 限时 120 分钟课上练习 · 网络请求 · Android 客户端对接 SpringMVC 接口数据交互 · 移动端用列表显示数据

本目录包含两个可独立运行的工程：

| 目录 | 说明 |
| --- | --- |
| `EmpServer/` | SpringMVC（Spring Boot 3.2.5 + MyBatis + MySQL 8）提供 EMP 表 RESTful JSON 接口 |
| `EmpClient/` | Android 原生客户端（Java + RecyclerView + Gson + HttpURLConnection） |

---

## 一、作业要求与实现对照

| 要求 | 实现位置 |
| --- | --- |
| 基于 SpringMVC 提供 EMP 表（EMPNO、ENAME、JOB、HIREDATE、SAL、COMM、DEPTNO）的 RESTful JSON 接口 | `EmpServer/.../controller/EmpController.java`、`resources/mapper/EmpMapper.xml` |
| Android 客户端对接接口，使用 Gson 完成数据交互 | `EmpClient/.../net/ApiClient.java`（`Gson.fromJson` / `toJson`） |
| 首页用 RecyclerView 展示列表 | `MainActivity` + `ui/EmpAdapter` + `res/layout/item_emp.xml` |
| 支持新增 | 右下角 `+` 悬浮按钮 → `EmpEditDialog` → `POST /api/emps` |
| 支持编辑 | 点按列表卡片 → 弹窗预填数据 → `PUT /api/emps/{empno}` |
| 支持长按删除 | 长按卡片 → 确认框 → `DELETE /api/emps/{empno}` |
| 操作后即时刷新 | 每个写操作成功后立即重新调用 `GET /api/emps` 并 `notifyDataSetChanged()` |
| 服务端数据须真实变更 | 全部操作落到 MySQL `emp_lab.emp` 表，可用 MySQL 客户端直接核对 |

额外实现：关键字搜索（姓名 / 职位）、下拉刷新、空数据占位、加载进度、错误提示与重试、参数校验、统一异常响应。

---

## 二、环境要求

| 组件 | 版本 |
| --- | --- |
| JDK | 17 及以上（本机 21） |
| Android SDK | Platform 34 / Build-Tools 34.0.0 |
| Android Gradle Plugin | 8.4.2（Gradle 8.7，wrapper 自动下载） |
| Spring Boot | 3.2.5 |
| MyBatis | 3.0.3（mybatis-spring-boot-starter） |
| MySQL | 8.0（端口 3306） |
| Maven | 3.9.x |

---

## 三、运行步骤

### 1. 初始化数据库

```bat
mysql -u root -p --default-character-set=utf8mb4 < EmpServer\sql\init.sql
```

执行后得到 `emp_lab` 库和 `emp` 表（14 条 scott 经典数据）。

### 2. 启动后端

数据库口令不写进仓库，通过环境变量注入：

```powershell
cd EmpServer
$env:MYSQL_PASSWORD="你的MySQL口令"
mvn -DskipTests package
java -jar target\emp-server-1.0.0.jar
```

也可以直接用一键脚本（未设置环境变量时会提示输入口令，缺 jar 时自动 `mvn package`）：

```powershell
powershell -ExecutionPolicy Bypass -File EmpServer\run.ps1
```

看到 `Tomcat started on port 8080` 即启动成功。自测：

```powershell
curl http://localhost:8080/api/ping
# {"code":0,"msg":"success","data":"pong","total":14}
```

### 3. 编译并运行 App

用 Android Studio 打开 `EmpClient` 目录，或在命令行：

```bat
cd EmpClient
gradlew.bat assembleDebug
```

产物：`app\build\outputs\apk\debug\app-debug.apk`

模拟器已启动时：

```bat
adb install -r app\build\outputs\apk\debug\app-debug.apk
adb shell am start -n com.example.empclient/.MainActivity
```

> **地址说明**：模拟器访问宿主机后端用 `10.0.2.2:8080`（见 `net/ApiConfig.java`）；
> 真机调试改成电脑局域网 IP，例如 `http://192.168.1.10:8080`，并保证同一 WiFi、防火墙放行 8080。

---

## 四、接口清单

统一响应结构：

```json
{ "code": 0, "msg": "success", "data": {}, "total": 14 }
```

`code = 0` 表示成功；失败时 `code` 与 HTTP 状态码一致，`msg` 是可直接展示给用户的中文提示。

| 方法 | 路径 | 说明 | 请求体 |
| --- | --- | --- | --- |
| GET | `/api/emps?keyword=CLERK` | 列表（keyword 可选，按 ENAME / JOB 模糊匹配） | - |
| GET | `/api/emps/{empno}` | 查询单个员工 | - |
| POST | `/api/emps` | 新增员工 | 完整 Emp JSON |
| PUT | `/api/emps/{empno}` | 修改员工（路径编号为准） | 完整 Emp JSON |
| PUT | `/api/emps` | 修改员工（兼容编号写在 body 里） | 完整 Emp JSON |
| DELETE | `/api/emps/{empno}` | 删除员工 | - |
| GET | `/api/ping` | 连通性自测 | - |

请求示例：

```json
{
  "empno": 9001,
  "ename": "甘雄升",
  "job": "Android开发",
  "hiredate": "2026-11-13",
  "sal": 8888.00,
  "comm": null,
  "deptno": 20
}
```

返回示例（新增）：

```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "empno": 9001,
    "ename": "甘雄升",
    "job": "Android开发",
    "hiredate": "2026-11-13",
    "sal": 8888.00,
    "comm": null,
    "deptno": 20
  }
}
```

错误示例（重复编号）：

```json
{ "code": 409, "msg": "员工编号已存在：9001" }
```

一键回归脚本：`EmpServer\test-api.ps1`（依次执行查询 / 新增 / 修改 / 删除，并打印每一步结果）。

---

## 五、关键实现说明

### 1. 服务端分层

```
controller/EmpController   接收 HTTP 请求，@RestController + @RequestMapping
service/EmpService         业务规则：编号重复 409、员工不存在 404
mapper/EmpMapper + XML     MyBatis SQL 映射，显式 resultMap 映射 7 个大写列名
entity/Emp                 @NotBlank / @Positive 等校验注解
common/Result              统一响应；GlobalExceptionHandler 统一异常转 JSON
```

### 2. Android 端网络层

`ApiClient` 用 `HttpURLConnection` 在子线程发请求，用 `Handler` 切回主线程回调，避免主线程网络异常和 `NetworkOnMainThreadException`：

```java
Type type = new TypeToken<ApiResult<List<Emp>>>() { }.getType();
ApiResult<List<Emp>> result = new Gson().fromJson(body, type);
```

请求体同样由 Gson 生成：`new Gson().toJson(emp)`，`Content-Type: application/json; charset=UTF-8` 保证中文不乱码。

### 3. 列表与交互

- `RecyclerView + LinearLayoutManager + EmpAdapter`，卡片展示 EMPNO / ENAME / JOB / HIREDATE / SAL / COMM / DEPTNO；
- 点按卡片 → 编辑弹窗（EMPNO 作为主键置灰）；
- 长按卡片 → 删除确认框 → 调用 DELETE；
- 每次增删改成功后立即 `loadEmps()` 重新拉取服务端数据，保证界面与数据库一致；
- 下拉刷新、搜索框（IME 搜索键触发）按关键字过滤。

---

## 六、验证记录

### 1. 接口层（对运行中的服务端真实执行）

`EmpServer\test-api.ps1` 依次执行：查询 → 新增（含中文姓名）→ 查单个 → 修改 → 删除 → 删除后再查询。

结果：全部通过。新增后 `total` 变为 15，删除后回到 14；删除后再查同一编号返回 **HTTP 404**，`msg` 为“员工不存在：9001”。

### 2. 数据库层

```sql
SELECT COUNT(*) FROM emp_lab.emp;            -- 14
SELECT * FROM emp_lab.emp WHERE EMPNO = 9001; -- 删除后为空
```

新增、修改、删除均直接作用于 MySQL 的 `emp` 表，不是前端假数据。

### 3. 客户端数据层（Gson 契约）

用客户端编译产物中的 `Emp` / `ApiResult` 类和 Gson，直接请求运行中的服务端，20 项断言全部通过：

- 列表 JSON → `List<Emp>`：EMPNO / ENAME / HIREDATE / SAL（COMM 为 null 时映射为 null）/ DEPTNO 均正确；
- `Gson.toJson(emp)` 生成的请求体被服务端正常接收，中文姓名、职位不乱码；
- PUT 返回修改后的最新记录；DELETE 后 GET 返回 404，`msg` 可正常解析用于界面提示。

### 4. 客户端（模拟器实机运行）

- AVD `Pixel_API_34`（Android 14，x86_64）位于 `D:\Android\Avd`，启用 AEHD 加速后冷启动约 36 秒；
- 安装 `app-debug.apk` 后，首页成功拉取服务端 14 条员工数据并渲染成卡片（`docs/screenshots/01-emp-list.png`）；
- 点右下角 `+` 打开新增弹窗，7 个字段、日期选择器与校验均正常（`docs/screenshots/02-emp-add-dialog.png`）；
- Android Studio 的 Device Manager 中可以看到并启动该 AVD（`docs/screenshots/03-android-studio-device-manager.png`），顶部设备选择器同样显示 `Pixel API 34`。

### 5. 构建与静态检查

- `gradlew assembleDebug`：BUILD SUCCESSFUL，产物 `app/build/outputs/apk/debug/app-debug.apk`（约 5.4 MB）；
- `gradlew lintDebug`：无 Error 级问题。

---

## 七、常见问题

| 现象 | 原因与处理 |
| --- | --- |
| App 提示“连不上服务器” | 后端未启动 / 地址写成了 localhost；模拟器请用 `10.0.2.2` |
| `Communications link failure` | MySQL 未启动或端口不是 3306 |
| 启动报 `Access denied for user 'root'` | 未设置 `MYSQL_PASSWORD` 环境变量或口令不对 |
| `Invalid bound statement (not found)` | `application.yml` 的 `mybatis.mapper-locations` 未生效，确认 XML 在 `resources/mapper/` 下 |
| 中文乱码 | 数据库使用 utf8mb4；请求头 `charset=UTF-8` |
| `cleartext HTTP traffic not permitted` | `AndroidManifest.xml` 已声明 `android:usesCleartextTraffic="true"` |
| 模拟器启动报 `x86_64 emulation currently requires hardware acceleration` | 见第八节：安装 AEHD 或启用 WHPX |

---

## 八、模拟器放在 D 盘（本机已配置）

要分清三件事，它们的控制方式不同：

| 目标 | 控制方式 | 本机现状 |
| --- | --- | --- |
| 模拟器程序 + 系统镜像在 D | SDK 安装路径选 `D:\Android\Sdk` | `emulator` 0.95 GB、`system-images` 12.3 GB，都在 D |
| AVD（虚拟硬盘 / 快照 / SD 卡）在 D | 环境变量 `ANDROID_AVD_HOME=D:\Android\Avd` | 已设置；AVD 约 3.3 GB，在 D |
| Android Studio 的 Device Manager 能看到 AVD | Studio **不认** `ANDROID_AVD_HOME`，只读默认路径 `%USERPROFILE%\.android\avd`；用「目录联接」把默认路径指向 D | `C:\Users\ogsting\.android\avd` → `D:\Android\Avd`（Junction） |

目录联接（不需要管理员）：

```bat
:: 若 %USERPROFILE%\.android\avd 已存在且为空，先删掉该空目录
mklink /J "C:\Users\<你的用户名>\.android\avd" "D:\Android\Avd"
```

硬件加速（本机已安装 AEHD 2.2，无需重启）：

```powershell
# 下载驱动包
D:\Android\Sdk\cmdline-tools\latest\bin\sdkmanager.bat "extras;google;Android_Emulator_Hypervisor_Driver"
# 以管理员身份运行安装脚本
D:\Android\Sdk\extras\google\Android_Emulator_Hypervisor_Driver\silent_install.bat
# 校验：应输出 AEHD (version 2.2) is installed and usable.
D:\Android\Sdk\emulator\emulator.exe -accel-check
```

> 若 AEHD 装不上，可改用 WHPX（管理员 PowerShell）：
> `dism /online /enable-feature /all /featurename:HypervisorPlatform`，然后重启。

AVD 参数（`D:\Android\Avd\Pixel_API_34.avd\config.ini`）：`hw.ramSize=2048`（占物理内存，不是磁盘）、
`disk.dataPartition.size=6442450944`（6 GB，按需增长）、已删除 `disk.dataPartition.path=<temp>`（否则数据分区可能落到 C 盘的 %TEMP%）。

启动：Device Manager 里点 ▶，或命令行 `emulator -avd Pixel_API_34`。

> 改过环境变量后必须**完全退出并重开 Android Studio**；若从开始菜单启动仍读不到变量，注销或重启一次即可。

