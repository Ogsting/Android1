package com.example.calculator

import org.junit.Assert.assertEquals
import org.junit.Test

/** 显示格式（千位分隔、9 位有效数字、科学计数法）的单元测试。 */
class NumberFormatterTest {

    @Test
    fun 整数加千位分隔符() = assertEquals("1,234,567", NumberFormatter.format(1234567.0))

    @Test
    fun 小数不加千位分隔符到小数部分() = assertEquals("1,234.5", NumberFormatter.format(1234.5))

    @Test
    fun 零显示为零() {
        assertEquals("0", NumberFormatter.format(0.0))
        assertEquals("0", NumberFormatter.format(-0.0))
    }

    @Test
    fun 只保留九位有效数字() = assertEquals("0.666666667", NumberFormatter.format(2.0 / 3.0))

    @Test
    fun 浮点误差被抹平() = assertEquals("0.3", NumberFormatter.format(0.1 + 0.2))

    @Test
    fun 十亿以上用科学计数法() = assertEquals("1e9", NumberFormatter.format(1e9))

    @Test
    fun 科学计数法保留有效数字() = assertEquals("1.23456789e10", NumberFormatter.format(1.23456789012345e10))

    @Test
    fun 很小的数用科学计数法() = assertEquals("-1.5e-10", NumberFormatter.format(-1.5e-10))

    @Test
    fun 一亿分之一仍然用小数显示() = assertEquals("0.00000001", NumberFormatter.format(1e-8))

    @Test
    fun 输入时的文本保留尾随零和小数点() {
        assertEquals("1,234.50", NumberFormatter.formatEntry("1234.50"))
        assertEquals("0.", NumberFormatter.formatEntry("0."))
        assertEquals("-0.5", NumberFormatter.formatEntry("-0.5"))
    }
}
