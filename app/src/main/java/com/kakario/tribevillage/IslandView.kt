package com.kakario.tribevillage

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.view.GestureDetector
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import kotlin.math.floor
import kotlin.math.min
import kotlin.math.sin

private class DrawItem(val key: Float, val draw: () -> Unit)

/** 아이소메트릭 섬 화면 (임시 도형 그래픽) */
@SuppressLint("ViewConstructor")
class IslandView(ctx: Context, private val game: GameState) : View(ctx) {

    // 건설 모드 미리보기
    var ghost: BuildingDef? = null
    var ghostX = 0
    var ghostY = 0
    var onTileTap: (Int, Int) -> Unit = { _, _ -> }

    private val density = resources.displayMetrics.density
    private val TW = 64f
    private val TH = 32f
    private var scale = 1.1f * density / 2f + 0.6f
    private var camX = 0f
    private var camY = 0f
    private var centered = false

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = 1f }
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER }
    private val path = Path()

    // ---------------- 좌표 변환 ----------------
    private fun sx(x: Float, y: Float) = (x - y) * TW / 2f * scale + camX
    private fun sy(x: Float, y: Float) = (x + y) * TH / 2f * scale + camY

    fun screenToTile(px: Float, py: Float): Pair<Int, Int> {
        val ix = (px - camX) / scale
        val iy = (py - camY) / scale
        val a = ix / (TW / 2f)
        val b = iy / (TH / 2f)
        return Pair(floor((a + b) / 2f).toInt(), floor((b - a) / 2f).toInt())
    }

    fun centerOn(x: Float, y: Float) {
        val cx = (x - y) * TW / 2f * scale
        val cy = (x + y) * TH / 2f * scale
        camX = width / 2f - cx
        camY = height / 2f - cy
    }

    // ---------------- 입력 ----------------
    private val gesture = GestureDetector(ctx, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(e: MotionEvent) = true
        override fun onScroll(e1: MotionEvent?, e2: MotionEvent, dx: Float, dy: Float): Boolean {
            camX -= dx; camY -= dy
            invalidate()
            return true
        }
        override fun onSingleTapUp(e: MotionEvent): Boolean {
            val (tx, ty) = screenToTile(e.x, e.y)
            onTileTap(tx, ty)
            return true
        }
    })

    private val scaler = ScaleGestureDetector(ctx, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
        override fun onScale(d: ScaleGestureDetector): Boolean {
            val old = scale
            scale = (scale * d.scaleFactor).coerceIn(0.5f, 4f)
            val f = scale / old
            camX = d.focusX - (d.focusX - camX) * f
            camY = d.focusY - (d.focusY - camY) * f
            invalidate()
            return true
        }
    })

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        scaler.onTouchEvent(event)
        if (!scaler.isInProgress) gesture.onTouchEvent(event)
        return true
    }

    // ---------------- 그리기 ----------------
    private fun diamond(x: Float, y: Float, w: Float, h: Float, lift: Float = 0f) {
        path.reset()
        path.moveTo(sx(x, y), sy(x, y) - lift)
        path.lineTo(sx(x + w, y), sy(x + w, y) - lift)
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h) - lift)
        path.lineTo(sx(x, y + h), sy(x, y + h) - lift)
        path.close()
    }

    private fun shade(c: Int, f: Float): Int =
        Color.rgb((Color.red(c) * f).toInt().coerceIn(0, 255), (Color.green(c) * f).toInt().coerceIn(0, 255), (Color.blue(c) * f).toInt().coerceIn(0, 255))

    override fun onDraw(canvas: Canvas) {
        if (!centered && width > 0) {
            game.buildings.firstOrNull { it.type == "main" }?.let { centerOn(it.x + 2f, it.y + 2f) }
            centered = true
        }
        canvas.drawColor(Color.rgb(79, 163, 199))

        val n = GameState.MAP
        // 바닥 타일
        for (y in 0 until n) for (x in 0 until n) {
            val cx = sx(x + 0.5f, y + 0.5f)
            val cy = sy(x + 0.5f, y + 0.5f)
            if (cx < -TW * scale || cx > width + TW * scale || cy < -TH * scale || cy > height + TH * scale) continue
            val unlocked = game.isUnlocked(x, y)
            fill.color = if (unlocked) {
                if ((x + y) % 2 == 0) Color.rgb(140, 198, 101) else Color.rgb(132, 190, 94)
            } else {
                if ((x + y) % 2 == 0) Color.rgb(84, 128, 70) else Color.rgb(78, 120, 64)
            }
            diamond(x.toFloat(), y.toFloat(), 1f, 1f)
            canvas.drawPath(path, fill)
        }
        // 영토 경계선
        stroke.color = Color.argb(140, 255, 255, 220)
        stroke.strokeWidth = 2f * density
        for (a in game.areas) {
            diamond(a.x0.toFloat(), a.y0.toFloat(), (a.x1 - a.x0).toFloat(), (a.y1 - a.y0).toFloat())
            canvas.drawPath(path, stroke)
        }

        // 오브젝트 정렬 후 그리기
        val items = ArrayList<DrawItem>()
        for (o in game.obstacles) items += DrawItem((o.x + o.def.w + o.y + o.def.h).toFloat() - 0.01f) { drawObstacle(canvas, o) }
        for (b in game.buildings) items += DrawItem((b.x + b.def.w + b.y + b.def.h).toFloat()) { drawBuilding(canvas, b) }
        items.sortBy { it.key }
        items.forEach { it.draw() }

        ghost?.let { drawGhost(canvas, it) }
    }

    private fun drawBuilding(canvas: Canvas, b: BuildingInst) {
        val d = b.def
        val x = b.x.toFloat(); val y = b.y.toFloat()
        val w = d.w.toFloat(); val h = d.h.toFloat()
        val building = b.state == "construct"
        val base = if (building) Color.rgb(170, 160, 140) else d.color
        val lift = (10f + 9f * min(w, h)) * scale * if (building) 0.5f else 1f

        // 옆면
        path.reset()
        path.moveTo(sx(x, y + h), sy(x, y + h))
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h))
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h) - lift)
        path.lineTo(sx(x, y + h), sy(x, y + h) - lift)
        path.close()
        fill.color = shade(base, 0.7f); canvas.drawPath(path, fill)
        path.reset()
        path.moveTo(sx(x + w, y), sy(x + w, y))
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h))
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h) - lift)
        path.lineTo(sx(x + w, y), sy(x + w, y) - lift)
        path.close()
        fill.color = shade(base, 0.85f); canvas.drawPath(path, fill)
        // 윗면
        diamond(x, y, w, h, lift)
        fill.color = base; canvas.drawPath(path, fill)
        stroke.color = shade(base, 0.5f); stroke.strokeWidth = 1f * density
        canvas.drawPath(path, stroke)

        val cx = sx(x + w / 2f, y + h / 2f)
        val cy = sy(x + w / 2f, y + h / 2f) - lift
        text.textSize = 13f * scale * min(w, h)
        canvas.drawText(if (building) "🚧" else d.emoji, cx, cy + text.textSize * 0.35f, text)

        // 이름/레벨
        if (scale > 0.9f) {
            text.textSize = 9f * scale
            text.color = Color.WHITE
            val label = if (b.level > 0) "${d.name} Lv${b.level}" else d.name
            val tw = text.measureText(label)
            val ly = sy(x + w, y + h) + 11f * scale
            fill.color = Color.argb(150, 0, 0, 0)
            canvas.drawRoundRect(RectF(cx - tw / 2 - 4, ly - text.textSize, cx + tw / 2 + 4, ly + 4), 6f, 6f, fill)
            canvas.drawText(label, cx, ly, text)
            text.color = Color.BLACK
        }

        val topY = cy - 14f * scale * min(w, h)
        when (b.state) {
            "construct", "upgrade", "deal" -> drawProgress(canvas, cx, topY, b.jobStart, b.jobEnd,
                if (b.state == "deal") game.currentDeal(b)?.emoji ?: "⏱️" else "🔨")
            "ready" -> drawBubble(canvas, cx, topY, game.currentDeal(b)?.emoji ?: "✅")
            else -> if (game.taxReady(b)) drawBubble(canvas, cx, topY, "💰")
        }
    }

    private fun drawObstacle(canvas: Canvas, o: ObstacleInst) {
        val d = o.def
        val x = o.x.toFloat(); val y = o.y.toFloat()
        val cx = sx(x + d.w / 2f, y + d.h / 2f)
        val cy = sy(x + d.w / 2f, y + d.h / 2f)
        if (cx < -60 || cx > width + 60 || cy < -60 || cy > height + 80) return
        val locked = !game.isUnlocked(o.x, o.y)
        text.textSize = (if (locked) 18f else 20f) * scale * d.w
        text.alpha = when {
            o.state == "regrow" -> 110
            else -> 255
        }
        canvas.drawText(if (o.state == "regrow" && d.id == "berry_bush") "🌿" else d.emoji, cx, cy, text)
        text.alpha = 255
        if (o.state == "work") drawProgress(canvas, cx, cy - text.textSize, o.jobStart, o.jobEnd, "🪓")
    }

    private fun drawProgress(canvas: Canvas, cx: Float, cy: Float, start: Double, end: Double, icon: String) {
        val total = (end - start).coerceAtLeast(0.001)
        val p = ((game.clock - start) / total).toFloat().coerceIn(0f, 1f)
        val bw = 46f * scale
        val bh = 7f * scale
        fill.color = Color.argb(200, 30, 30, 30)
        canvas.drawRoundRect(RectF(cx - bw / 2, cy - bh, cx + bw / 2, cy), bh, bh, fill)
        fill.color = Color.rgb(250, 200, 60)
        canvas.drawRoundRect(RectF(cx - bw / 2, cy - bh, cx - bw / 2 + bw * p, cy), bh, bh, fill)
        text.textSize = 9f * scale
        text.color = Color.WHITE
        val left = (end - game.clock).toLong().coerceAtLeast(0)
        canvas.drawText("$icon ${Fmt.time(left)}", cx, cy - bh - 3f * scale, text)
        text.color = Color.BLACK
    }

    private fun drawBubble(canvas: Canvas, cx: Float, cy: Float, icon: String) {
        val bob = (sin(System.currentTimeMillis() / 250.0) * 3.0 * scale).toFloat()
        val r = 13f * scale
        fill.color = Color.WHITE
        canvas.drawCircle(cx, cy - r + bob, r, fill)
        stroke.color = Color.rgb(230, 170, 40); stroke.strokeWidth = 2f * density
        canvas.drawCircle(cx, cy - r + bob, r, stroke)
        text.textSize = 15f * scale
        canvas.drawText(icon, cx, cy - r + bob + text.textSize * 0.35f, text)
    }

    private fun drawGhost(canvas: Canvas, d: BuildingDef) {
        val ok = game.canPlace(d, ghostX, ghostY)
        diamond(ghostX.toFloat(), ghostY.toFloat(), d.w.toFloat(), d.h.toFloat())
        fill.color = if (ok) Color.argb(150, 80, 220, 80) else Color.argb(150, 230, 60, 60)
        canvas.drawPath(path, fill)
        text.textSize = 13f * scale * min(d.w, d.h)
        text.alpha = 200
        canvas.drawText(d.emoji, sx(ghostX + d.w / 2f, ghostY + d.h / 2f), sy(ghostX + d.w / 2f, ghostY + d.h / 2f), text)
        text.alpha = 255
    }
}
