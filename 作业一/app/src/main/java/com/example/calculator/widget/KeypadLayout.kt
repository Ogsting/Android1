package com.example.calculator.widget

import android.content.Context
import android.util.AttributeSet
import android.view.View
import android.view.ViewGroup
import com.example.calculator.R
import kotlin.math.min

/**
 * iPhone 计算器那样的键盘布局：5 行 × 4 列等大方格。
 *
 * 每个按键都按"正方形"来测量，配合圆角背景就得到正圆；最后一个"0"键
 * 用 `app:layout_span="2"` 跨两列，变成 iOS 上的胶囊形按键。
 * 键盘高度由宽度算出来（4 个格子 + 3 个间隙），所以任何屏幕上都和 iPhone 一样是棋盘的形状，
 * 不会因为屏幕变长而把按键拉成椭圆。
 */
class KeypadLayout @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : ViewGroup(context, attrs, defStyleAttr) {

    private val gap: Int = (GAP_DP * resources.displayMetrics.density).toInt()

    /** 一格（= 一个圆形按键）的边长，由可用宽度算出。 */
    private var cellSize = 0

    init {
        // 纯布局容器，自己不需要绘制
        setWillNotDraw(true)
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val width = MeasureSpec.getSize(widthMeasureSpec)
        val usable = width - paddingLeft - paddingRight - gap * (COLUMNS - 1)
        cellSize = (usable / COLUMNS).coerceAtLeast(0)

        val desiredHeight = paddingTop + paddingBottom + cellSize * ROWS + gap * (ROWS - 1)
        val height = when (MeasureSpec.getMode(heightMeasureSpec)) {
            MeasureSpec.EXACTLY -> MeasureSpec.getSize(heightMeasureSpec)
            MeasureSpec.AT_MOST -> min(desiredHeight, MeasureSpec.getSize(heightMeasureSpec))
            else -> desiredHeight
        }
        setMeasuredDimension(width, height)

        for (i in 0 until childCount) {
            val child = getChildAt(i)
            if (child.visibility == GONE) continue
            val span = spanOf(child)
            val childWidth = cellSize * span + gap * (span - 1)
            if (span > 1) {
                // 跨列的"0"键：右侧留出一格的内边距，让文字落在左边那一格的中心（iOS 的胶囊键就是这样）
                val target = cellSize + gap
                if (child.paddingRight != target) {
                    child.setPadding(child.paddingLeft, child.paddingTop, target, child.paddingBottom)
                }
            }
            child.measure(
                MeasureSpec.makeMeasureSpec(childWidth, MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec(cellSize, MeasureSpec.EXACTLY)
            )
        }
    }

    override fun onLayout(changed: Boolean, l: Int, t: Int, r: Int, b: Int) {
        var index = 0
        for (row in 0 until ROWS) {
            var x = paddingLeft
            val y = paddingTop + row * (cellSize + gap)
            var column = 0
            while (column < COLUMNS && index < childCount) {
                val child = getChildAt(index)
                val span = spanOf(child)
                val childWidth = cellSize * span + gap * (span - 1)
                child.layout(x, y, x + childWidth, y + cellSize)
                x += childWidth + gap
                column += span
                index++
            }
        }
    }

    private fun spanOf(child: View): Int {
        val params = child.layoutParams
        return if (params is LayoutParams) params.span.coerceIn(1, COLUMNS) else 1
    }

    override fun generateDefaultLayoutParams(): LayoutParams = LayoutParams(1)

    override fun generateLayoutParams(attrs: AttributeSet?): LayoutParams = LayoutParams(context, attrs)

    override fun checkLayoutParams(params: ViewGroup.LayoutParams): Boolean = params is LayoutParams

    /** 按键的布局参数：span 表示这个键跨几列。 */
    class LayoutParams : ViewGroup.LayoutParams {
        var span: Int = 1

        constructor(span: Int) : super(0, 0) {
            this.span = span
        }

        constructor(context: Context, attrs: AttributeSet?) : super(context, attrs) {
            val typed = context.obtainStyledAttributes(attrs, R.styleable.KeypadLayout_Layout)
            span = typed.getInt(R.styleable.KeypadLayout_Layout_layout_span, 1)
            typed.recycle()
        }
    }

    private companion object {
        const val ROWS = 5
        const val COLUMNS = 4

        /** 按键间隙，iPhone 计算器约为 8pt。 */
        const val GAP_DP = 8f
    }
}
