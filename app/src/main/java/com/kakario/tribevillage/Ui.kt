package com.kakario.tribevillage

import android.app.Activity
import android.app.Dialog
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.Window
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import kotlin.math.cos
import kotlin.math.sin

/** 원작 느낌의 색·버튼·패널 모음 (임시 그래픽, 나중에 이미지로 교체 가능) */
object Skin {
    val PARCH = Color.rgb(247, 232, 196)
    val PARCH_DARK = Color.rgb(232, 210, 160)
    val PARCH_EDGE = Color.rgb(140, 92, 44)
    val INK = Color.rgb(84, 50, 22)
    val BLUE = Color.rgb(30, 70, 110)
    val BLUE_DARK = Color.rgb(20, 48, 80)
    val BLUE_ROW = Color.rgb(36, 84, 128)
    val GOLD = Color.rgb(228, 182, 86)
    val PILL = Color.rgb(78, 48, 26)
    val PILL_EDGE = Color.rgb(40, 24, 10)

    enum class Btn { TEAL, GREEN, ORANGE, GRAY, BROWN }

    fun dp(c: Context, v: Float) = v * c.resources.displayMetrics.density
    fun px(c: Context, v: Int) = (v * c.resources.displayMetrics.density).toInt()

    fun panel(c: Context, fillTop: Int, fillBottom: Int, edge: Int, radius: Float, edgeW: Float = 3f) =
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(fillTop, fillBottom)).apply {
            cornerRadius = dp(c, radius)
            setStroke(dp(c, edgeW).toInt(), edge)
        }

    fun parchment(c: Context, radius: Float = 16f) = panel(c, PARCH, PARCH_DARK, PARCH_EDGE, radius)
    fun bluePanel(c: Context, radius: Float = 18f) = panel(c, BLUE, BLUE_DARK, GOLD, radius, 3.5f)

    fun btnColors(kind: Btn): IntArray = when (kind) {
        Btn.TEAL -> intArrayOf(Color.rgb(64, 196, 186), Color.rgb(18, 116, 118), Color.rgb(10, 70, 72))
        Btn.GREEN -> intArrayOf(Color.rgb(136, 214, 74), Color.rgb(58, 146, 34), Color.rgb(30, 90, 16))
        Btn.ORANGE -> intArrayOf(Color.rgb(255, 196, 70), Color.rgb(230, 120, 20), Color.rgb(140, 64, 6))
        Btn.GRAY -> intArrayOf(Color.rgb(196, 190, 178), Color.rgb(140, 134, 122), Color.rgb(90, 84, 74))
        Btn.BROWN -> intArrayOf(Color.rgb(196, 140, 84), Color.rgb(134, 86, 42), Color.rgb(80, 48, 20))
    }

    /** 원작풍 둥근 그라데이션 버튼 */
    fun button(c: Context, label: String, kind: Btn = Btn.TEAL, sizeSp: Float = 15f, onClick: () -> Unit): TextView =
        TextView(c).apply {
            text = label
            textSize = sizeSp
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            typeface = Typeface.DEFAULT_BOLD
            setShadowLayer(3f, 0f, 2f, Color.argb(160, 0, 0, 0))
            val col = btnColors(kind)
            background = panel(c, col[0], col[1], col[2], 14f, 2.5f)
            setPadding(px(c, 16), px(c, 8), px(c, 16), px(c, 8))
            pressable(this)
            setOnClickListener { onClick() }
        }

    /** 눌렀을 때 살짝 작아지는 효과 */
    fun pressable(v: View) {
        v.setOnTouchListener { view, e ->
            when (e.action) {
                MotionEvent.ACTION_DOWN -> { view.scaleX = 0.93f; view.scaleY = 0.93f }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> { view.scaleX = 1f; view.scaleY = 1f }
            }
            false
        }
    }

    /** 돌·청록 테두리 네모 버튼 (하단 메뉴, 퀘스트 아이콘) */
    fun squareIcon(c: Context, icon: String, sizeDp: Int, onClick: () -> Unit): TextView = TextView(c).apply {
        text = icon
        textSize = sizeDp * 0.42f
        gravity = Gravity.CENTER
        background = panel(c, Color.rgb(92, 150, 156), Color.rgb(38, 84, 92), Color.rgb(214, 178, 96), 12f, 3f)
        layoutParams = LinearLayout.LayoutParams(px(c, sizeDp), px(c, sizeDp))
        pressable(this)
        setOnClickListener { onClick() }
    }

    fun label(c: Context, t: String, sp: Float = 14f, color: Int = INK, bold: Boolean = false) = TextView(c).apply {
        text = t
        textSize = sp
        setTextColor(color)
        if (bold) typeface = Typeface.DEFAULT_BOLD
    }
}

/** 최대 높이가 있는 스크롤 */
class MaxHeightScroll(c: Context, private val maxH: Int) : ScrollView(c) {
    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        super.onMeasure(widthMeasureSpec, MeasureSpec.makeMeasureSpec(maxH, MeasureSpec.AT_MOST))
    }
}

/** 금색 별 + 레벨 숫자 */
class StarBadge(c: Context) : View(c) {
    var level = 1
        set(v) { field = v; invalidate() }
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    private val path = Path()

    override fun onDraw(canvas: Canvas) {
        val cx = width / 2f; val cy = height / 2f
        val r = minOf(width, height) / 2f
        path.reset()
        for (i in 0 until 10) {
            val a = -Math.PI / 2 + i * Math.PI / 5
            val rr = if (i % 2 == 0) r else r * 0.5f
            val x = cx + (cos(a) * rr).toFloat(); val y = cy + (sin(a) * rr).toFloat()
            if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
        }
        path.close()
        p.style = Paint.Style.FILL
        p.shader = android.graphics.LinearGradient(0f, 0f, 0f, height.toFloat(),
            Color.rgb(255, 232, 110), Color.rgb(226, 146, 20), android.graphics.Shader.TileMode.CLAMP)
        canvas.drawPath(path, p)
        p.shader = null
        p.style = Paint.Style.STROKE; p.strokeWidth = r * 0.08f; p.color = Color.rgb(140, 70, 10)
        canvas.drawPath(path, p)
        p.style = Paint.Style.FILL
        p.textAlign = Paint.Align.CENTER
        p.typeface = Typeface.DEFAULT_BOLD
        p.textSize = r * 0.62f
        p.color = Color.rgb(110, 50, 0)
        canvas.drawText(level.toString(), cx + 1, cy + p.textSize * 0.38f + 1, p)
        p.color = Color.WHITE
        canvas.drawText(level.toString(), cx, cy + p.textSize * 0.38f, p)
    }
}

/** 원작 상단의 경험치·행복도 막대 */
class BarView(c: Context, private val fillTop: Int, private val fillBottom: Int, private val icon: String) : View(c) {
    var fraction = 0f
        set(v) { field = v.coerceIn(0f, 1f); invalidate() }
    var label = ""
        set(v) { field = v; invalidate() }
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)

    override fun onDraw(canvas: Canvas) {
        val h = height.toFloat(); val w = width.toFloat()
        val iconW = if (icon.isEmpty()) 0f else h
        val r = RectF(iconW, h * 0.12f, w - 2, h * 0.88f)
        val rad = r.height() / 2
        p.style = Paint.Style.FILL
        p.color = Skin.PILL_EDGE
        canvas.drawRoundRect(RectF(r.left - 2, r.top - 2, r.right + 2, r.bottom + 2), rad, rad, p)
        p.color = Color.rgb(46, 30, 18)
        canvas.drawRoundRect(r, rad, rad, p)
        if (fraction > 0f) {
            val f = RectF(r.left, r.top, r.left + r.width() * fraction, r.bottom)
            p.shader = android.graphics.LinearGradient(0f, f.top, 0f, f.bottom, fillTop, fillBottom, android.graphics.Shader.TileMode.CLAMP)
            canvas.drawRoundRect(f, rad, rad, p)
            p.shader = null
        }
        p.textAlign = Paint.Align.CENTER
        p.typeface = Typeface.DEFAULT_BOLD
        p.textSize = r.height() * 0.62f
        p.color = Color.argb(180, 0, 0, 0)
        canvas.drawText(label, r.centerX() + 1, r.centerY() + p.textSize * 0.36f + 1, p)
        p.color = Color.WHITE
        canvas.drawText(label, r.centerX(), r.centerY() + p.textSize * 0.36f, p)
        if (icon.isNotEmpty()) {
            p.textSize = h * 0.78f
            canvas.drawText(icon, h / 2f, h / 2f + p.textSize * 0.36f, p)
        }
    }
}

/**
 * 원작풍 팝업 창. 양피지(기본) 또는 파란 패널(퀘스트), 오른쪽 위 둥근 X 버튼.
 */
class TribeDialog(
    private val act: Activity, title: String, blue: Boolean = false, widthFrac: Float = 0.62f
) {
    private val dialog = Dialog(act)
    val body: LinearLayout = LinearLayout(act).apply { orientation = LinearLayout.VERTICAL }
    var onClose: () -> Unit = {}

    init {
        val c = act
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE)
        val root = FrameLayout(c)
        val panel = LinearLayout(c).apply {
            orientation = LinearLayout.VERTICAL
            background = if (blue) Skin.bluePanel(c) else Skin.parchment(c)
            setPadding(Skin.px(c, 16), Skin.px(c, 10), Skin.px(c, 16), Skin.px(c, 14))
        }
        val titleView = TextView(c).apply {
            text = title
            textSize = 19f
            gravity = Gravity.CENTER
            typeface = Typeface.create(Typeface.SERIF, Typeface.BOLD)
            setTextColor(if (blue) Skin.GOLD else Skin.INK)
            if (blue) setShadowLayer(3f, 0f, 2f, Color.BLACK)
            setPadding(Skin.px(c, 30), Skin.px(c, 2), Skin.px(c, 30), Skin.px(c, 8))
        }
        panel.addView(titleView)
        val maxH = (c.resources.displayMetrics.heightPixels * 0.74f).toInt()
        val scroll = MaxHeightScroll(c, maxH).apply { addView(body); isVerticalScrollBarEnabled = false }
        panel.addView(scroll)
        root.addView(panel, FrameLayout.LayoutParams(-1, -2).apply {
            topMargin = Skin.px(c, 14); rightMargin = Skin.px(c, 14)
        })
        val close = TextView(c).apply {
            text = "✕"
            textSize = 18f
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            typeface = Typeface.DEFAULT_BOLD
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                colors = intArrayOf(Color.rgb(64, 196, 186), Color.rgb(18, 116, 118))
                setStroke(Skin.px(c, 3), Skin.GOLD)
            }
            Skin.pressable(this)
            setOnClickListener { dismiss() }
        }
        root.addView(close, FrameLayout.LayoutParams(Skin.px(c, 40), Skin.px(c, 40), Gravity.TOP or Gravity.END))
        dialog.setContentView(root)
        dialog.window?.let { w ->
            w.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            w.setLayout((c.resources.displayMetrics.widthPixels * widthFrac).toInt(), ViewGroup.LayoutParams.WRAP_CONTENT)
            w.setDimAmount(0.45f)
        }
        dialog.setOnDismissListener { onClose() }
    }

    fun add(v: View, topDp: Int = 6): TribeDialog {
        body.addView(v, LinearLayout.LayoutParams(-1, -2).apply { topMargin = Skin.px(act, topDp) })
        return this
    }

    fun show(): TribeDialog { dialog.show(); return this }
    fun dismiss() { if (dialog.isShowing) dialog.dismiss() }
    val isShowing get() = dialog.isShowing
}
