package com.example.calculator

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 用 JVM 单元测试验证"和 iPhone 计算器一致"的运算规则。
 * 运行：`gradlew test`（或 Android Studio 里右键 Test 运行）。
 */
class CalculatorEngineTest {

    /** 按键串：数字、'.'、+ - * / (= ÷)、=、%、~ (= +/−)、C (= AC/C)。 */
    private fun CalculatorEngine.tap(keys: String) {
        for (key in keys) {
            when (key) {
                in '0'..'9' -> inputDigit(key - '0')
                '.' -> inputDot()
                '+' -> inputOperator(Operator.ADD)
                '-' -> inputOperator(Operator.SUBTRACT)
                '*' -> inputOperator(Operator.MULTIPLY)
                '/' -> inputOperator(Operator.DIVIDE)
                '=' -> equals()
                '%' -> percentage()
                '~' -> toggleSign()
                'C' -> clear()
                else -> throw IllegalArgumentException("未知按键: $key")
            }
        }
    }

    private fun press(keys: String): CalculatorEngine =
        CalculatorEngine().apply { tap(keys) }

    // ------------------------------------------------------------ 四则运算

    @Test
    fun 加法() = assertEquals("5", press("2+3=").display)

    @Test
    fun 减法() = assertEquals("7", press("10-3=").display)

    @Test
    fun 乘法() = assertEquals("12", press("3*4=").display)

    @Test
    fun 除法() = assertEquals("2.5", press("5/2=").display)

    @Test
    fun 小数运算() = assertEquals("0.3", press("0.1+0.2=").display)

    @Test
    fun 无限小数只显示九位有效数字() = assertEquals("0.333333333", press("1/3=").display)

    @Test
    fun 结果去掉多余的零() = assertEquals("7", press("3.5*2=").display)

    // -------------------------------------------------- iPhone 的即时运算规则

    @Test
    fun 即时运算_先算前面的式子再按下个运算符() {
        val engine = press("2+3*")
        // 按下 × 时 2+3 已经算出来了，屏幕上应该是 5
        assertEquals("5", engine.display)
        engine.tap("4=")
        assertEquals("20", engine.display)
    }

    @Test
    fun 连按运算符只替换运算符_不会重复计算() =
        assertEquals("4", press("2+*2=").display)

    @Test
    fun 重复按等号重复上一次运算() {
        val engine = press("2+3=")
        assertEquals("5", engine.display)
        engine.tap("=")
        assertEquals("8", engine.display)
        engine.tap("=")
        assertEquals("11", engine.display)
    }

    @Test
    fun 只有一个操作数时按等号_用自己相加() = assertEquals("4", press("2+=").display)

    // ------------------------------------------------------------ 百分号

    @Test
    fun 加法里的百分号是相对左边那个数的() = assertEquals("220", press("200+10%=").display)

    @Test
    fun 减法里的百分号() = assertEquals("45", press("50-10%=").display)

    @Test
    fun 乘法里的百分号只是除以一百() = assertEquals("20", press("200*10%=").display)

    @Test
    fun 没有待运算时百分号就是除以一百() = assertEquals("0.5", press("50%").display)

    // ------------------------------------------------------------ 正负号

    @Test
    fun 正负号切换() = assertEquals("-5", press("5~").display)

    @Test
    fun 正负号可以来回切() = assertEquals("5", press("5~~").display)

    @Test
    fun 结果取反后继续运算() = assertEquals("-13", press("5*3=~+2=").display)

    // ------------------------------------------------------------ 小数点

    @Test
    fun 直接按小数点是零点几() = assertEquals("0.5", press(".5").display)

    @Test
    fun 输入中的小数点保留() = assertEquals("0.", press(".").display)

    @Test
    fun 重复按小数点只有一个() = assertEquals("1.5", press("1..5").display)

    // ------------------------------------------------------------ 清除

    @Test
    fun 输入时清除键显示C() {
        val engine = press("12")
        assertTrue(engine.showsClearEntry)
        engine.tap("C")
        assertEquals("0", engine.display)
    }

    @Test
    fun C只清当前输入_保留待运算的运算符() = assertEquals("2", press("2+3C=").display)

    @Test
    fun 按等号之后清除键回到AC() {
        val engine = press("2+3=")
        assertFalse(engine.showsClearEntry)
        engine.tap("C")
        assertEquals("0", engine.display)
    }

    @Test
    fun C之后按等号等于原数加零() = assertEquals("12", press("12+34C=").display)

    // ------------------------------------------------------------ 错误处理

    @Test
    fun 除以零显示Error() {
        val engine = press("1/0=")
        assertEquals(CalculatorEngine.ERROR_TEXT, engine.display)
        assertTrue(engine.isError)
    }

    @Test
    fun 出错后按数字重新开始() {
        val engine = press("1/0=5")
        assertFalse(engine.isError)
        assertEquals("5", engine.display)
    }

    @Test
    fun 出错后按运算符没反应() {
        val engine = press("1/0=+")
        assertEquals(CalculatorEngine.ERROR_TEXT, engine.display)
    }

    @Test
    fun 超大数相乘溢出显示Error() {
        val engine = press("999999999*999999999=")
        assertEquals("9.99999998e17", engine.display)
        repeat(40) { engine.tap("=") }
        assertEquals(CalculatorEngine.ERROR_TEXT, engine.display)
    }

    // ------------------------------------------------------------ 显示格式

    @Test
    fun 整数加千位分隔符() = assertEquals("1,234,567", press("1234567").display)

    @Test
    fun 键盘最多输入九位数字() = assertEquals("123,456,789", press("1234567890").display)

    @Test
    fun 输入时保留用户敲的尾随零() = assertEquals("1,234.50", press("1234.50").display)

    @Test
    fun 大数用科学计数法() = assertEquals("1e9", press("999999999+1=").display)

    @Test
    fun 负数带千位分隔符() = assertEquals("-1,234", press("1234~").display)
}
