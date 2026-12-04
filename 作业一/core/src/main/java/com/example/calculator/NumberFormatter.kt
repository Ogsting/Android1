package com.example.calculator

import java.math.BigDecimal
import java.math.MathContext
import java.math.RoundingMode
import java.util.Locale
import kotlin.math.abs

/**
 * 数字格式化工具，行为对齐 iPhone 计算器：
 *
 * - 最多显示 9 位有效数字（多余的位数四舍五入），例如 2 ÷ 3 → 0.666666667；
 * - 整数部分每三位加逗号，例如 1234567 → 1,234,567；
 * - 绝对值 ≥ 10^9 或 < 10^-8 时改用科学计数法，例如 1e9、1.5e-10；
 * - 用户正在输入时保留其输入的尾随 0 和小数点（"1.50" 不会被改成 "1.5"）。
 */
object NumberFormatter {

    /** iPhone 计算器键盘最多接受 9 位数字，显示也最多 9 位有效数字。 */
    const val MAX_DIGITS = 9

    /** 格式化一个运算结果（或由程序产生的数值）。 */
    fun format(value: Double): String {
        if (value.isNaN() || value.isInfinite()) return ""
        if (value == 0.0) return "0" // 顺带把 -0.0 也显示成 0
        val magnitude = abs(value)
        if (magnitude >= 1e9 || magnitude < 1e-8) return formatScientific(value)

        val rounded = BigDecimal(value.toString())
            .round(MathContext(MAX_DIGITS, RoundingMode.HALF_UP))
        return groupThousands(rounded.stripTrailingZeros().toPlainString())
    }

    /** 格式化用户正在输入的文本，保留用户敲的小数位（"0."、"1.50"）。 */
    fun formatEntry(text: String): String {
        val negative = text.startsWith("-")
        val body = if (negative) text.substring(1) else text
        val dot = body.indexOf('.')
        val integerPart = (if (dot >= 0) body.substring(0, dot) else body).ifEmpty { "0" }
        val fractionPart = if (dot >= 0) body.substring(dot) else ""
        return (if (negative) "-" else "") + groupInteger(integerPart) + fractionPart
    }

    /** 文本里已经输入了多少位数字（不含符号和小数点）。 */
    fun digitCount(text: String): Int = text.count { it in '0'..'9' }

    private fun formatScientific(value: Double): String {
        // %.8e 正好是 9 位有效数字，和上面的 MathContext(9) 保持一致
        val formatted = String.format(Locale.US, "%.${MAX_DIGITS - 1}e", value)
        val parts = formatted.split('e')
        val mantissa = parts[0].trimEnd('0').trimEnd('.')
        return mantissa + "e" + parts[1].toInt()
    }

    private fun groupThousands(plain: String): String {
        val negative = plain.startsWith("-")
        val body = if (negative) plain.substring(1) else plain
        val dot = body.indexOf('.')
        val integerPart = if (dot >= 0) body.substring(0, dot) else body
        val fractionPart = if (dot >= 0) body.substring(dot) else ""
        return (if (negative) "-" else "") + groupInteger(integerPart) + fractionPart
    }

    private fun groupInteger(integerPart: String): String {
        val sb = StringBuilder(integerPart.length + integerPart.length / 3)
        for ((i, c) in integerPart.withIndex()) {
            if (i > 0 && (integerPart.length - i) % 3 == 0) sb.append(',')
            sb.append(c)
        }
        return sb.toString()
    }
}
