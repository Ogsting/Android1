# 苹果风格计算器 · Android

用 Kotlin 写的安卓计算器，目标是把 **iPhone 自带计算器（竖屏基础键盘）** 的界面和运算规则原样搬到 Android 上：
同样的黑色背景、圆形按键配色、橙色运算符反白，以及同样"反直觉"的运算规则（即时运算、重复等号、上下文百分号、除以 0 显示 Error）。

| 启动 | 输入九位数（自动缩小字号 + 千分位） | 运算符反白 | 除以 0 |
| --- | --- | --- | --- |
| ![启动](screenshots/01-start.png) | ![九位数](screenshots/02-nine-digits.png) | ![运算符选中](screenshots/03-operator-selected.png) | ![Error](screenshots/04-error.png) |

> 截图来自本机 Pixel 6 模拟器（1080×2400，420dpi，Android 14 / API 34）。

---

## 一、与 iPhone 计算器的行为对照

下面每一条都同时写进了单元测试（`core/src/test`），并在模拟器上逐条点按验证过：

| 功能 | iPhone 的行为 | 本应用 |
| --- | --- | --- |
| 即时运算 | `2 + 3 ×` 时先算出 5，不是按数学优先级 | ✅ 相同 |
| 连按运算符 | `2 + ×` 只把 `+` 换成 `×`，不会先把 2+2 算掉 | ✅ 相同 |
| 重复等号 | `2 + 3 =` 得 5，再 `=` 得 8，再 `=` 得 11 | ✅ 相同 |
| 缺右操作数 | `2 + =` 得 4（用左操作数自己） | ✅ 相同 |
| 百分号（加减） | `200 + 10 %` 得 220（10% 指 200 的 10%） | ✅ 相同 |
| 百分号（乘除） | `200 × 10 %` 得 20（只是把 10 变成 0.1） | ✅ 相同 |
| 除以 0 | 显示 `Error`，此时按运算符无反应，按数字可重新开始 | ✅ 相同 |
| 键盘上限 | 最多输入 9 位数字，第 10 位被忽略 | ✅ 相同 |
| 显示上限 | 最多 9 位有效数字，`1 ÷ 3` → `0.333333333` | ✅ 相同 |
| 千分位 | `1234567` → `1,234,567` | ✅ 相同 |
| 大数 | 超过 10 亿转科学计数法，`999999999 + 1` → `1e9` | ✅ 相同 |
| 清除键 | 输入过程中显示 `C`（只清当前数字），否则显示 `AC` | ✅ 相同 |
| 运算符高亮 | 按下的运算符变白底橙字，输入下一个数字后恢复 | ✅ 相同 |
| 按下反馈 | 按键按下瞬间底色变浅（无涟漪、无缩放） | ✅ 相同 |
| 显示区字号 | 数字变长自动缩小，九位数铺满整行 | ✅ 相同（自适应字号） |
| 正负号 | 可作用于正在输入的数、运算结果，并参与后续运算 | ✅ 相同 |
| 小数输入 | `.` → `0.`，输入中的尾随 0 保留（`1,234.50`） | ✅ 相同 |
| 长按显示区 | 长按可复制当前数字 | ✅ 相同 |

## 二、怎么运行

**方式一：Android Studio（推荐）**

1. `File → Open` 选择本目录（`作业一`），等待 Gradle Sync 完成；
2. 右上角设备列表选 `Pixel_API_34`；
3. 点绿色 ▶ Run。

**方式二：命令行**

```bat
gradlew installDebug          :: 编译并安装到已启动的模拟器
gradlew assembleDebug         :: 只打 APK
```

生成的安装包：`app/build/outputs/apk/debug/app-debug.apk`

**单元测试**（44 个，覆盖上面表格里的每条规则）

```bat
gradlew test
```

Android Studio 里也可以直接右键 `core/src/test/.../CalculatorEngineTest.kt` → Run。

## 三、工程结构

```
作业一/
├── app/                                界面层（Activity + 布局 + 资源）
│   └── src/main/
│       ├── java/com/example/calculator/
│       │   ├── MainActivity.kt         按键 → 引擎 → 刷新界面；状态保存/恢复
│       │   └── widget/KeypadLayout.kt  5×4 键盘布局：正圆按键 + 跨两列的胶囊 0 键
│       └── res/
│           ├── layout/activity_main.xml   显示区 + 20 个按键
│           ├── drawable/bg_key_*.xml      三种按键背景（普通/按下/选中）
│           ├── color/key_text_operator.xml 运算符文字颜色（选中时变橙）
│           └── values/                    颜色、字号、主题、字符串
├── core/                               纯逻辑层（不依赖 Android，可跑 JVM 单元测试）
│   └── src/
│       ├── main/java/com/example/calculator/
│       │   ├── CalculatorEngine.kt     计算引擎：状态机 + iOS 运算规则
│       │   └── NumberFormatter.kt      数字格式化：9 位有效数字/千分位/科学计数法
│       └── test/java/com/example/calculator/
│           ├── CalculatorEngineTest.kt 34 个用例
│           └── NumberFormatterTest.kt  10 个用例
└── screenshots/                        模拟器截图
```

分两个模块的原因：运算逻辑和界面解耦，`core` 不碰任何 Android API，改计算规则时不用开模拟器就能验证。

## 四、几个实现要点

**1. 计算引擎是一个状态机**（`CalculatorEngine.kt`）

引擎只保存 9 个字段：当前值、正在输入的文本、累加器、待运算的运算符、"是否要开始新数字"、"是否有可用操作数"、上一次的运算符/操作数、错误标记。iOS 那些"奇怪"的规则就藏在这几个字段的更新顺序里，例如：

- 按运算符时如果 `operandReady == false`，说明是连按运算符，只换符号不计算；
- 按等号时如果 `operandReady == false`，右操作数取左操作数（所以 `2 + =` 得 4）；
- 百分号看 `pending` 是 `+`/`−` 还是 `×`/`÷`，分别走"相对百分数"和"除以 100"两条路。

**2. 9 位有效数字的格式化**（`NumberFormatter.kt`）

`BigDecimal(value.toString()).round(MathContext(9, HALF_UP))` 先截到 9 位有效数字，再 `stripTrailingZeros()` 去掉多余的 0。这样 `0.1 + 0.2` 会显示 `0.3` 而不是 `0.30000000000000004`，`2 ÷ 3` 显示 `0.666666667`（最后一位四舍五入），与 iPhone 一致。超过 10 亿或小于 10⁻⁸ 时改用 `%.8e` 科学计数法。

**3. 键盘为什么不是 GridLayout**（`KeypadLayout.kt`）

要保证按键在任何屏幕上都是**正圆**（而不是被拉伸成椭圆），必须让"宽 = 高"。`KeypadLayout` 用可用宽度算出格子边长，再按这个边长精确测量每个子 View；"0" 键用 `app:layout_span="2"` 跨两列变成胶囊形，并把文字留在左边那一格的中心（iOS 就是这样）。

**4. 配色用一个 selector 搞定**

`bg_key_operator.xml` 里三种状态按顺序排列：`state_selected`（白底，配合 `color/key_text_operator.xml` 让文字变橙）→ `state_pressed`（浅一点的橙）→ 默认橙。iOS 上"按下运算符后反白"的效果就是 `isSelected` 一个属性。

## 五、与 iOS 仍有差异的地方（已知）

- **字体**：iOS 用 SF Pro，Android 上用的是系统自带 Roboto（显示区用 `sans-serif-light` 模拟细体），字形略有差别；
- **只做了竖屏基础键盘**：横屏的科学计算模式（sin/cos/x²/1÷x 等）、iOS 18 的历史记录面板都没有实现；
- **运算符字形**沿用系统字体里的 `÷ × −`，笔画粗细和 SF Pro 不完全一样。

## 六、构建环境

| 项目 | 版本 |
| --- | --- |
| Android Gradle Plugin | 9.3.1 |
| Gradle | 9.5 |
| compileSdk / targetSdk | 36.1 / 36 |
| minSdk | 24（Android 7.0） |
| JDK | 21 |
| 语言 / 界面 | Kotlin / XML 布局（View 体系） |

`gradle.properties` 里有两项为兼容本机环境加的设置，已在文件内注明原因：

1. `android.overridePathCheck=true` —— 工程放在中文路径（`作业一`）下，AGP 默认拒绝构建；
2. `org.gradle.jvmargs=... -Dfile.encoding=GBK` —— 中文 Windows 的 JDK 按系统 ANSI 编码读取 Gradle 传给测试进程的 `@argfile`，
   用 UTF-8 写会导致单元测试报 `ClassNotFoundException`（Gradle 上游 issue #30304）。若系统编码不是 GBK，把它改回 `UTF-8` 即可。
