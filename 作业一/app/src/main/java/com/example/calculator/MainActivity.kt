package com.example.calculator

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.graphics.Color
import android.os.Bundle
import android.view.HapticFeedbackConstants
import android.view.View
import android.widget.TextView
import android.widget.Toast
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

/**
 * iPhone 计算器界面。
 *
 * 这里只负责"事件 -> 引擎 -> 刷新界面"这条链路，运算规则全部在 [CalculatorEngine] 里，
 * 显示格式全部在 [NumberFormatter] 里，布局在 activity_main.xml + KeypadLayout。
 */
class MainActivity : AppCompatActivity() {

    private lateinit var engine: CalculatorEngine
    private lateinit var display: TextView
    private lateinit var clearKey: TextView

    /** 运算符键，用来做 iOS 的"选中反白"高亮。 */
    private val operatorKeys = LinkedHashMap<Operator, TextView>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // 黑底 + 白色状态栏图标，让状态栏和纯黑背景连成一片（和 iPhone 一样）
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(Color.TRANSPARENT)
        )
        setContentView(R.layout.activity_main)

        engine = CalculatorEngine()
        savedInstanceState?.let { engine.restore(readState(it)) }

        display = findViewById(R.id.tv_display)
        clearKey = findViewById(R.id.btn_clear)

        applySystemBarInsets(findViewById(R.id.root))
        bindKeys()
        bindDisplay()
        render()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        // 横竖屏切换 / 进程被回收后重建时，把算式状态原样恢复
        saveState(outState, engine.snapshot())
    }

    // ------------------------------------------------------------------ 按键

    private fun bindKeys() {
        val digitKeys = listOf(
            R.id.btn_0 to 0,
            R.id.btn_1 to 1,
            R.id.btn_2 to 2,
            R.id.btn_3 to 3,
            R.id.btn_4 to 4,
            R.id.btn_5 to 5,
            R.id.btn_6 to 6,
            R.id.btn_7 to 7,
            R.id.btn_8 to 8,
            R.id.btn_9 to 9
        )
        for ((id, digit) in digitKeys) {
            findViewById<View>(id).onKeyTap { engine.inputDigit(digit) }
        }

        findViewById<View>(R.id.btn_dot).onKeyTap { engine.inputDot() }
        findViewById<View>(R.id.btn_sign).onKeyTap { engine.toggleSign() }
        findViewById<View>(R.id.btn_percent).onKeyTap { engine.percentage() }
        findViewById<View>(R.id.btn_clear).onKeyTap { engine.clear() }
        findViewById<View>(R.id.btn_equals).onKeyTap { engine.equals() }

        operatorKeys[Operator.DIVIDE] = findViewById(R.id.btn_divide)
        operatorKeys[Operator.MULTIPLY] = findViewById(R.id.btn_multiply)
        operatorKeys[Operator.SUBTRACT] = findViewById(R.id.btn_minus)
        operatorKeys[Operator.ADD] = findViewById(R.id.btn_plus)
        for ((operator, key) in operatorKeys) {
            key.onKeyTap { engine.inputOperator(operator) }
        }
    }

    /** 统一的按键处理：执行动作 -> 轻微震动 -> 刷新界面。 */
    private fun View.onKeyTap(action: () -> Unit) {
        setOnClickListener { view ->
            action()
            view.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)
            render()
        }
    }

    // ------------------------------------------------------------------ 显示

    private fun bindDisplay() {
        // iPhone 上长按显示区可以复制当前数字
        display.setOnLongClickListener {
            val value = engine.display
            val clipboard = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            clipboard.setPrimaryClip(ClipData.newPlainText(getString(R.string.app_name), value))
            Toast.makeText(this, getString(R.string.copied, value), Toast.LENGTH_SHORT).show()
            true
        }
    }

    private fun render() {
        display.text = engine.display
        clearKey.setText(
            if (engine.showsClearEntry) R.string.key_clear_entry else R.string.key_clear_all
        )
        for ((operator, key) in operatorKeys) {
            key.isSelected = engine.activeOperator == operator
        }
    }

    /** 让显示区和键盘避开状态栏、导航栏、刘海。 */
    private fun applySystemBarInsets(root: View) {
        ViewCompat.setOnApplyWindowInsetsListener(root) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }
    }

    // ------------------------------------------------------------ 状态保存/恢复

    private fun saveState(outState: Bundle, state: CalculatorEngine.State) {
        outState.putDouble(KEY_CURRENT, state.current)
        outState.putString(KEY_ENTRY, state.entryText)
        outState.putBoolean(KEY_HAS_ACCUMULATOR, state.accumulator != null)
        outState.putDouble(KEY_ACCUMULATOR, state.accumulator ?: 0.0)
        outState.putString(KEY_PENDING, state.pending?.name)
        outState.putBoolean(KEY_FRESH_ENTRY, state.freshEntry)
        outState.putBoolean(KEY_OPERAND_READY, state.operandReady)
        outState.putString(KEY_LAST_OPERATOR, state.lastOperator?.name)
        outState.putDouble(KEY_LAST_OPERAND, state.lastOperand)
        outState.putBoolean(KEY_ERROR, state.hasError)
    }

    private fun readState(bundle: Bundle): CalculatorEngine.State = CalculatorEngine.State(
        current = bundle.getDouble(KEY_CURRENT),
        entryText = bundle.getString(KEY_ENTRY),
        accumulator = if (bundle.getBoolean(KEY_HAS_ACCUMULATOR)) {
            bundle.getDouble(KEY_ACCUMULATOR)
        } else {
            null
        },
        pending = bundle.getString(KEY_PENDING)?.let { Operator.valueOf(it) },
        freshEntry = bundle.getBoolean(KEY_FRESH_ENTRY, true),
        operandReady = bundle.getBoolean(KEY_OPERAND_READY),
        lastOperator = bundle.getString(KEY_LAST_OPERATOR)?.let { Operator.valueOf(it) },
        lastOperand = bundle.getDouble(KEY_LAST_OPERAND),
        hasError = bundle.getBoolean(KEY_ERROR)
    )

    private companion object {
        const val KEY_CURRENT = "engine.current"
        const val KEY_ENTRY = "engine.entry"
        const val KEY_HAS_ACCUMULATOR = "engine.hasAccumulator"
        const val KEY_ACCUMULATOR = "engine.accumulator"
        const val KEY_PENDING = "engine.pending"
        const val KEY_FRESH_ENTRY = "engine.freshEntry"
        const val KEY_OPERAND_READY = "engine.operandReady"
        const val KEY_LAST_OPERATOR = "engine.lastOperator"
        const val KEY_LAST_OPERAND = "engine.lastOperand"
        const val KEY_ERROR = "engine.error"
    }
}
