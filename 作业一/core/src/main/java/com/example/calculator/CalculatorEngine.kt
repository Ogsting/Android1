package com.example.calculator

/**
 * 计算引擎，完整复刻 iPhone 自带计算器（竖屏基础键盘）的运算语义：
 *
 * 1. **即时运算（immediate execution）**：每按一个运算符，就把前面的式子算出来。
 *    2 + 3 × 会先显示 5，再等下一个数，而不是按数学优先级算成 2 + (3 × 4)。
 * 2. **连按运算符只换运算符**：2 + × 不会把 2 和 2 相加，只是把 "+" 换成 "×"。
 * 3. **重复按等号重复上一次运算**：2 + 3 = 得 5，再 = 得 8，再 = 得 11。
 * 4. **"2 + =" 等于 2 + 2**（没有第二个操作数时用左操作数自己）。
 * 5. **百分号是带上下文的**：200 + 10 % 得 220（10% 指 200 的 10%），
 *    200 × 10 % 得 20（×/÷ 时只是把 10 变成 0.1）。
 * 6. **除以 0 或溢出显示 "Error"**，此时再按运算符无反应，按 AC 或数字重新开始。
 * 7. **键盘最多输入 9 位数字**，与 iPhone 一致（第 10 位被忽略）。
 *
 * 这个类不依赖任何 Android API，因此可以直接用 JVM 单元测试验证（见 CalculatorEngineTest）。
 */
class CalculatorEngine {

    /** 上一次运算的结果，同时也是下一次运算的左操作数。 */
    private var accumulator: Double? = null

    /** 当前显示的数字值。 */
    private var current: Double = 0.0

    /** 用户正在敲的原始文本（可能含 "-" 和 "."）；null 表示当前显示的是运算结果。 */
    private var entryText: String? = null

    /** 等待计算的运算符。 */
    private var pending: Operator? = null

    /** 下一个数字键是否要重新开始一个数。 */
    private var freshEntry = true

    /** 是否已经有一个可以参与运算的操作数（刚按完运算符后为 false）。 */
    private var operandReady = false

    /** 重复按 "=" 时需要用到的上一次运算符和操作数。 */
    private var lastOperator: Operator? = null
    private var lastOperand = 0.0

    private var hasError = false

    /** 显示区的文本（已格式化，可能是 "Error"）。 */
    var display: String = "0"
        private set

    /** iPhone 上被按下的运算符会反白高亮，这里记录它。 */
    var activeOperator: Operator? = null
        private set

    /** AC 键当前应该显示 "C"（只清当前输入）还是 "AC"（全部清零）。 */
    var showsClearEntry = false
        private set

    val isError: Boolean get() = hasError

    // ---------------------------------------------------------------- 按键入口

    /** 数字键 0-9。 */
    fun inputDigit(digit: Int) {
        require(digit in 0..9) { "digit must be 0..9" }
        if (hasError) reset()
        // 开始输入下一个数，之前按下的运算符不再高亮（iOS 的高亮只持续到输入新数字为止）
        activeOperator = null

        val text = entryText
        if (freshEntry || text == null) {
            entryText = digit.toString()
            freshEntry = false
            operandReady = true
        } else {
            // iPhone 的键盘最多输入 9 位数字，第 10 位直接忽略
            if (NumberFormatter.digitCount(text) >= NumberFormatter.MAX_DIGITS) return
            var body = if (text.startsWith("-")) text.substring(1) else text
            body = when {
                body.contains('.') -> body + digit
                body == "0" -> digit.toString() // 避免出现 0123
                else -> body + digit
            }
            entryText = (if (text.startsWith("-")) "-" else "") + body
        }
        current = parseEntry(entryText!!)
        refresh()
    }

    /** 小数点。 */
    fun inputDot() {
        if (hasError) reset()
        activeOperator = null

        val text = entryText
        when {
            freshEntry || text == null -> entryText = "0."
            !text.contains('.') -> entryText = "$text."
            else -> return // 已经有小数点，忽略
        }
        freshEntry = false
        operandReady = true
        current = parseEntry(entryText!!)
        refresh()
    }

    /** 正负号切换（+/−）。 */
    fun toggleSign() {
        if (hasError) return
        activeOperator = null

        val text = entryText
        if (text != null) {
            entryText = if (text.startsWith("-")) text.substring(1) else "-$text"
            current = parseEntry(entryText!!)
        } else {
            current = -current
            // 显示的是上一次结果、又没有待运算时，取反要作用在结果本身上
            if (pending == null) accumulator = current
        }
        refresh()
    }

    /** 百分号。 */
    fun percentage() {
        if (hasError) return
        activeOperator = null

        current = if (pending == Operator.ADD || pending == Operator.SUBTRACT) {
            // 加减法时按"百分数"理解：200 + 10% -> 20
            (accumulator ?: 0.0) * current / 100.0
        } else {
            // 乘除法（以及没有待运算符）时只是除以 100：200 × 10% -> 0.1
            current / 100.0
        }
        entryText = null
        operandReady = true
        freshEntry = true
        refresh()
    }

    /** 四则运算符。 */
    fun inputOperator(op: Operator) {
        if (hasError) return

        val waiting = pending
        if (waiting != null && operandReady) {
            // 前面还有一个没算完的式子，先把它算出来再挂上新运算符
            val result = apply(accumulator ?: 0.0, current, waiting)
            if (result == null) {
                showError()
                return
            }
            current = result
            accumulator = result
            entryText = null
        } else if (waiting == null) {
            // 第一次按运算符：把当前显示的数字当作左操作数
            accumulator = current
            entryText = null
        }
        // waiting != null && !operandReady 表示连按运算符，只换符号，数值不动

        pending = op
        activeOperator = op
        freshEntry = true
        operandReady = false
        refresh()
    }

    /** 等号。 */
    fun equals() {
        if (hasError) return

        val waiting = pending
        val op = waiting ?: lastOperator
        if (op == null) {
            // 没有任何运算，按等号只是把数字定下来
            entryText = null
            operandReady = true
            freshEntry = true
            refresh()
            return
        }

        val leftOperand: Double
        val rightOperand: Double
        if (waiting != null) {
            leftOperand = accumulator ?: current
            // "2 + =" 时没有右操作数，就用左操作数自己，得 4
            rightOperand = if (operandReady) current else leftOperand
            lastOperator = waiting
            lastOperand = rightOperand
        } else {
            // 连按等号：用上一次的运算符和操作数接着算
            leftOperand = current
            rightOperand = lastOperand
        }

        val result = apply(leftOperand, rightOperand, op)
        if (result == null) {
            showError()
            return
        }

        current = result
        accumulator = result
        entryText = null
        pending = null
        activeOperator = null
        operandReady = true
        freshEntry = true
        refresh()
    }

    /**
     * AC / C 键。
     *
     * 显示 "C" 时（用户正在输入）只清掉当前输入，保留待运算的运算符，
     * 相当于 iPhone 上 "2 + 3 C" 之后仍然可以按 "=" 得到 2。
     * 显示 "AC" 时全部归零。
     */
    fun clear() {
        if (hasError || entryText == null) {
            reset()
            return
        }
        entryText = "0"
        current = 0.0
        freshEntry = false
        operandReady = true
        refresh()
    }

    // ---------------------------------------------------------------- 内部实现

    private fun reset() {
        accumulator = null
        current = 0.0
        entryText = null
        pending = null
        freshEntry = true
        operandReady = false
        lastOperator = null
        lastOperand = 0.0
        hasError = false
        activeOperator = null
        refresh()
    }

    private fun showError() {
        hasError = true
        accumulator = null
        entryText = null
        pending = null
        freshEntry = true
        operandReady = false
        lastOperator = null
        activeOperator = null
        refresh()
    }

    private fun refresh() {
        display = when {
            hasError -> ERROR_TEXT
            entryText != null -> NumberFormatter.formatEntry(entryText!!)
            else -> NumberFormatter.format(current)
        }
        showsClearEntry = !hasError && entryText != null
    }

    /** 返回 null 表示结果非法（除以 0、溢出），需要显示 Error。 */
    private fun apply(a: Double, b: Double, op: Operator): Double? {
        val result = when (op) {
            Operator.ADD -> a + b
            Operator.SUBTRACT -> a - b
            Operator.MULTIPLY -> a * b
            Operator.DIVIDE -> a / b
        }
        return if (result.isNaN() || result.isInfinite()) null else result
    }

    private fun parseEntry(text: String): Double {
        val normalized = when {
            text.isEmpty() || text == "-" -> "0"
            text.endsWith(".") -> "${text}0"
            else -> text
        }
        return normalized.toDoubleOrNull() ?: 0.0
    }

    // ------------------------------------------------- 屏幕旋转 / 进程重建时保存状态

    /** 引擎的全部状态，用于 onSaveInstanceState。 */
    data class State(
        val current: Double,
        val entryText: String?,
        val accumulator: Double?,
        val pending: Operator?,
        val freshEntry: Boolean,
        val operandReady: Boolean,
        val lastOperator: Operator?,
        val lastOperand: Double,
        val hasError: Boolean
    )

    fun snapshot(): State = State(
        current = current,
        entryText = entryText,
        accumulator = accumulator,
        pending = pending,
        freshEntry = freshEntry,
        operandReady = operandReady,
        lastOperator = lastOperator,
        lastOperand = lastOperand,
        hasError = hasError
    )

    fun restore(state: State) {
        current = state.current
        entryText = state.entryText
        accumulator = state.accumulator
        pending = state.pending
        freshEntry = state.freshEntry
        operandReady = state.operandReady
        lastOperator = state.lastOperator
        lastOperand = state.lastOperand
        hasError = state.hasError
        activeOperator = null // 高亮不跨重建保留，和 iPhone 上切回来一样
        refresh()
    }

    companion object {
        /** iPhone 除零时显示的字样。 */
        const val ERROR_TEXT = "Error"
    }
}

/** 四则运算符，符号使用 iPhone 上的字形（−×÷ 不是减号/字母 x）。 */
enum class Operator(val glyph: String) {
    ADD("+"),
    SUBTRACT("\u2212"),
    MULTIPLY("\u00D7"),
    DIVIDE("\u00F7")
}
