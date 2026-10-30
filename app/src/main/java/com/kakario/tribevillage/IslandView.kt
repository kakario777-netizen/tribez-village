package com.kakario.tribevillage

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.DashPathEffect
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.view.GestureDetector
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

private class DrawItem(val key: Float, val draw: () -> Unit)

/** 걸어다니는 주민 */
private class Walker(var x: Float, var y: Float) {
    var tx = x
    var ty = y
    var wait = 0f
    val speed = 0.55f + Random.nextFloat() * 0.35f
    val look = listOf("🧔🏽", "👩🏽", "🧑🏽", "👨🏽‍🦱", "👩🏽‍🦰")[Random.nextInt(5)]
}

/** 아이소메트릭 섬 화면. 그림(sprites)이 없으면 임시 도형으로 그린다. */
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
    private val OY = 60f
    private val n get() = Data.mapSize
    private val OX get() = n * TW / 2f

    private val zooms = listOf(0.6f, 1.0f, 1.6f)
    var scale = density * 0.55f
        private set
    private var camX = 0f
    private var camY = 0f
    private var centered = false

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = 1f }
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER }
    private val bmpPaint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val path = Path()

    private var terrain: Bitmap? = null
    private var terrainSig = ""
    private val shimmer = ArrayList<IntArray>()
    private val clouds = ArrayList<FloatArray>()
    private val walkers = ArrayList<Walker>()
    private var lastFrame = 0L

    // =====================================================
    // 좌표
    // =====================================================
    private fun bx(x: Float, y: Float) = (x - y) * TW / 2f + OX
    private fun by(x: Float, y: Float) = (x + y) * TH / 2f + OY
    private fun sx(x: Float, y: Float) = bx(x, y) * scale + camX
    private fun sy(x: Float, y: Float) = by(x, y) * scale + camY

    fun screenToTile(px: Float, py: Float): Pair<Int, Int> {
        val ix = (px - camX) / scale - OX
        val iy = (py - camY) / scale - OY
        val a = ix / (TW / 2f)
        val b = iy / (TH / 2f)
        return Pair(floor((a + b) / 2f).toInt(), floor((b - a) / 2f).toInt())
    }

    fun centerOn(x: Float, y: Float) {
        camX = width / 2f - bx(x, y) * scale
        camY = height / 2f - by(x, y) * scale
        invalidate()
    }

    /** 원작의 100% 버튼처럼 확대 단계 순환 */
    fun cycleZoom(): Int {
        val base = density * 0.55f
        val cur = zooms.indexOfFirst { abs(it * base - scale) < 0.05f }
        val next = zooms[(if (cur < 0) 1 else cur + 1) % zooms.size]
        setScaleAround(next * base, width / 2f, height / 2f)
        return (next * 100).toInt()
    }

    private fun setScaleAround(s: Float, fx: Float, fy: Float) {
        val f = s / scale
        scale = s
        camX = fx - (fx - camX) * f
        camY = fy - (fy - camY) * f
        invalidate()
    }

    // =====================================================
    // 입력
    // =====================================================
    private val gesture = GestureDetector(ctx, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(e: MotionEvent) = true
        override fun onScroll(e1: MotionEvent?, e2: MotionEvent, dx: Float, dy: Float): Boolean {
            camX -= dx; camY -= dy
            clampCamera()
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
            val base = density * 0.55f
            setScaleAround((scale * d.scaleFactor).coerceIn(base * 0.45f, base * 2.2f), d.focusX, d.focusY)
            return true
        }
    })

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        scaler.onTouchEvent(event)
        if (!scaler.isInProgress) gesture.onTouchEvent(event)
        return true
    }

    private fun clampCamera() {
        val wpx = n * TW * scale
        val hpx = (n * TH + OY) * scale
        camX = camX.coerceIn(width - wpx - 200f, 200f)
        camY = camY.coerceIn(height - hpx - 200f, 200f)
    }

    // =====================================================
    // 지형 비트맵 (격자 없이 한 번 그려 둠)
    // =====================================================
    private fun hash(x: Int, y: Int, s: Int): Float {
        var h = x * 374761393 + y * 668265263 + s * 982451653
        h = (h xor (h ushr 13)) * 1274126177
        return ((h xor (h ushr 16)) and 0xffff) / 65535f
    }

    private fun vnoise(x: Float, y: Float, s: Int): Float {
        val i = floor(x).toInt(); val j = floor(y).toInt()
        val fx = x - i; val fy = y - j
        val ux = fx * fx * (3 - 2 * fx); val uy = fy * fy * (3 - 2 * fy)
        val a = hash(i, j, s) + (hash(i + 1, j, s) - hash(i, j, s)) * ux
        val b = hash(i, j + 1, s) + (hash(i + 1, j + 1, s) - hash(i, j + 1, s)) * ux
        return a + (b - a) * uy
    }

    private fun mul(c: Int, f: Float) = Color.rgb(
        (Color.red(c) * f).toInt().coerceIn(0, 255),
        (Color.green(c) * f).toInt().coerceIn(0, 255),
        (Color.blue(c) * f).toInt().coerceIn(0, 255))

    private fun mix(a: Int, b: Int, t: Float) = Color.rgb(
        (Color.red(a) + (Color.red(b) - Color.red(a)) * t).toInt(),
        (Color.green(a) + (Color.green(b) - Color.green(a)) * t).toInt(),
        (Color.blue(a) + (Color.blue(b) - Color.blue(a)) * t).toInt())

    private lateinit var seaDist: Array<IntArray>

    private fun computeSeaDist() {
        val d = Array(n) { IntArray(n) { 99 } }
        val q = ArrayDeque<Int>()
        for (y in 0 until n) for (x in 0 until n) if (Data.tile(x, y) != Terrain.SEA) { d[y][x] = 0; q.add(y * n + x) }
        while (q.isNotEmpty()) {
            val v = q.removeFirst()
            val x = v % n; val y = v / n
            for ((dx, dy) in listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)) {
                val nx = x + dx; val ny = y + dy
                if (nx in 0 until n && ny in 0 until n && d[ny][nx] > d[y][x] + 1) {
                    d[ny][nx] = d[y][x] + 1; q.add(ny * n + nx)
                }
            }
        }
        seaDist = d
    }

    private fun tileColor(t: Char, x: Int, y: Int): Int {
        val v = vnoise(x * 0.33f, y * 0.33f, 1) - 0.5f
        val v2 = vnoise(x * 0.9f, y * 0.9f, 2) - 0.5f
        val f = 1f + v * 0.16f + v2 * 0.06f
        return when (t) {
            Terrain.SEA -> {
                val d = seaDist[y][x].coerceIn(1, 5)
                mix(Color.rgb(96, 192, 206), Color.rgb(34, 104, 160), (d - 1) / 4f)
            }
            Terrain.SAND -> mul(Color.rgb(230, 210, 152), 1f + v * 0.08f)
            Terrain.GRASS -> mul(Color.rgb(124, 184, 72), f)
            Terrain.FLOWER -> mul(Color.rgb(134, 192, 78), f)
            Terrain.FOREST -> mul(Color.rgb(84, 140, 58), f)
            Terrain.PATH -> mul(Color.rgb(200, 168, 112), 1f + v * 0.1f)
            Terrain.ROCK -> mul(Color.rgb(150, 136, 112), f)
            Terrain.WATER -> Color.rgb(84, 172, 200)
            else -> Color.rgb(124, 184, 72)
        }
    }

    private fun tdiamond(c: Canvas, x: Float, y: Float, w: Float, h: Float, p: Paint, lift: Float = 0f) {
        path.reset()
        path.moveTo(bx(x, y), by(x, y) - lift)
        path.lineTo(bx(x + w, y), by(x + w, y) - lift)
        path.lineTo(bx(x + w, y + h), by(x + w, y + h) - lift)
        path.lineTo(bx(x, y + h), by(x, y + h) - lift)
        path.close()
        c.drawPath(path, p)
    }

    private fun renderTerrain() {
        computeSeaDist()
        val bmp = Bitmap.createBitmap((n * TW).toInt(), (n * TH + OY + 30).toInt(), Bitmap.Config.RGB_565)
        val c = Canvas(bmp)
        c.drawColor(Color.rgb(34, 104, 160))
        val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL_AND_STROKE; strokeWidth = 2.5f }
        val order = (0 until n * n).sortedBy { (it % n) + (it / n) }

        // 1) 바닥색
        for (i in order) {
            val x = i % n; val y = i / n
            p.color = tileColor(Data.tile(x, y), x, y)
            tdiamond(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
        }
        // 2) 경계 부드럽게 (격자 지우기)
        p.style = Paint.Style.FILL
        for (i in order) {
            val x = i % n; val y = i / n
            val t = Data.tile(x, y)
            if (t == Terrain.ROCK) continue
            p.color = tileColor(t, x, y); p.alpha = 120
            val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
            val r = 0.55f + hash(x, y, 3) * 0.25f
            c.drawOval(RectF(cx - TW * r, cy - TH * r, cx + TW * r, cy + TH * r), p)
        }
        p.alpha = 255
        // 3) 잔디·꽃·자갈·파도 장식
        val rnd = Random(77)
        for (i in order) {
            val x = i % n; val y = i / n
            val t = Data.tile(x, y)
            val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
            fun spot() = Pair(cx + (rnd.nextFloat() - 0.5f) * TW * 0.8f, cy + (rnd.nextFloat() - 0.5f) * TH * 0.8f)
            when (t) {
                Terrain.GRASS, Terrain.FOREST, Terrain.FLOWER -> {
                    p.color = mul(tileColor(t, x, y), 0.78f)
                    repeat(4) {
                        val (px, py) = spot()
                        c.drawLine(px, py, px - 2f, py - 6f, p.apply { strokeWidth = 1.6f; style = Paint.Style.STROKE })
                        c.drawLine(px, py, px + 2f, py - 5f, p)
                    }
                    p.style = Paint.Style.FILL
                    if (t == Terrain.FLOWER) repeat(5) {
                        val (px, py) = spot()
                        p.color = listOf(Color.rgb(255, 120, 160), Color.rgb(255, 230, 90), Color.WHITE, Color.rgb(190, 140, 255))[rnd.nextInt(4)]
                        c.drawCircle(px, py, 2.6f, p)
                    }
                    if (t == Terrain.FOREST) repeat(2) {
                        val (px, py) = spot()
                        p.color = Color.argb(90, 30, 60, 20)
                        c.drawOval(RectF(px - 9, py - 4, px + 9, py + 4), p)
                    }
                }
                Terrain.PATH -> repeat(5) {
                    val (px, py) = spot()
                    p.color = if (rnd.nextBoolean()) Color.rgb(222, 196, 146) else Color.rgb(170, 140, 96)
                    c.drawCircle(px, py, 1.8f + rnd.nextFloat() * 1.6f, p)
                }
                Terrain.SAND -> repeat(4) {
                    val (px, py) = spot()
                    p.color = Color.rgb(242, 226, 178)
                    c.drawCircle(px, py, 1.5f, p)
                }
                Terrain.SEA -> if (seaDist[y][x] == 1) {
                    p.color = Color.argb(150, 255, 255, 255)
                    p.style = Paint.Style.STROKE; p.strokeWidth = 2f
                    c.drawArc(RectF(cx - 18, cy - 6, cx + 18, cy + 6), 200f, 140f, false, p)
                    p.style = Paint.Style.FILL
                }
                Terrain.WATER -> {
                    p.color = Color.argb(110, 200, 240, 255)
                    p.style = Paint.Style.STROKE; p.strokeWidth = 1.6f
                    val (px, py) = spot()
                    c.drawLine(px - 7, py, px + 7, py, p)
                    p.style = Paint.Style.FILL
                }
            }
        }
        // 4) 바위 절벽 (솟은 블록)
        for (i in order) {
            val x = i % n; val y = i / n
            val t = Data.tile(x, y)
            if (t == Terrain.WATER && (Data.tile(x - 1, y) == Terrain.ROCK || Data.tile(x + 1, y) == Terrain.ROCK) && Data.tile(x, y - 1) != Terrain.SEA) {
                // 폭포
                val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
                p.color = Color.rgb(170, 225, 245)
                c.drawRect(cx - 9, cy - 34, cx + 9, cy + 4, p)
                p.color = Color.WHITE
                c.drawRect(cx - 3, cy - 34, cx + 1, cy + 4, p)
                continue
            }
            if (t != Terrain.ROCK) continue
            val lift = 14f + hash(x, y, 5) * 20f
            val base = tileColor(t, x, y)
            path.reset()
            path.moveTo(bx(x.toFloat(), y + 1f), by(x.toFloat(), y + 1f))
            path.lineTo(bx(x + 1f, y + 1f), by(x + 1f, y + 1f))
            path.lineTo(bx(x + 1f, y + 1f), by(x + 1f, y + 1f) - lift)
            path.lineTo(bx(x.toFloat(), y + 1f), by(x.toFloat(), y + 1f) - lift)
            path.close()
            p.color = mul(base, 0.62f); c.drawPath(path, p)
            path.reset()
            path.moveTo(bx(x + 1f, y.toFloat()), by(x + 1f, y.toFloat()))
            path.lineTo(bx(x + 1f, y + 1f), by(x + 1f, y + 1f))
            path.lineTo(bx(x + 1f, y + 1f), by(x + 1f, y + 1f) - lift)
            path.lineTo(bx(x + 1f, y.toFloat()), by(x + 1f, y.toFloat()) - lift)
            path.close()
            p.color = mul(base, 0.78f); c.drawPath(path, p)
            p.color = mul(base, 1.08f)
            tdiamond(c, x.toFloat(), y.toFloat(), 1f, 1f, p, lift)
            p.color = mul(base, 0.85f)
            val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f) - lift
            c.drawOval(RectF(cx - 8, cy - 3, cx + 6, cy + 3), p)
            if (hash(x, y, 9) > 0.7f) {
                p.color = Color.rgb(96, 150, 66)
                c.drawCircle(cx + 6, cy - 2, 5f, p)
            }
        }
        // 5) 잠긴 땅은 살짝 어둡게, 열린 영토 경계는 점선
        p.color = Color.argb(55, 0, 20, 0)
        for (y in 0 until n) for (x in 0 until n) {
            val t = Data.tile(x, y)
            if (t != Terrain.SEA && !game.isUnlocked(x, y)) tdiamond(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
        }
        val dash = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE; strokeWidth = 3f; color = Color.argb(170, 255, 250, 210)
            pathEffect = DashPathEffect(floatArrayOf(14f, 9f), 0f)
        }
        for (a in game.areas) tdiamond(c, a.x0.toFloat(), a.y0.toFloat(), (a.x1 - a.x0).toFloat(), (a.y1 - a.y0).toFloat(), dash)

        terrain?.recycle()
        terrain = bmp

        // 물결 반짝임 위치, 구름 위치
        shimmer.clear()
        for (y in 0 until n) for (x in 0 until n) {
            val t = Data.tile(x, y)
            if ((t == Terrain.SEA && seaDist[y][x] in 1..3) || t == Terrain.WATER) if (hash(x, y, 11) > 0.55f) shimmer += intArrayOf(x, y)
        }
        clouds.clear()
        val terr = Data.islands.first().territories
        for (y in 0 until n step 3) for (x in 0 until n step 3) {
            if (Data.tile(x, y) == Terrain.SEA || game.isUnlocked(x, y)) continue
            if (terr.any { it.area?.contains(x, y) == true }) continue
            clouds += floatArrayOf(x + 0.5f, y + 0.5f, 0.9f + hash(x, y, 13) * 0.8f)
        }
    }

    // =====================================================
    // 그리기
    // =====================================================
    override fun onDraw(canvas: Canvas) {
        val sig = game.areas.joinToString { "${it.x0},${it.y0},${it.x1},${it.y1}" }
        if (terrain == null || sig != terrainSig) { renderTerrain(); terrainSig = sig }
        if (!centered && width > 0) {
            game.buildings.firstOrNull { it.type == "main" }?.let { centerOn(it.x + 2f, it.y + 2f) }
            centered = true
        }
        val now = System.currentTimeMillis()
        val dt = if (lastFrame == 0L) 0f else ((now - lastFrame) / 1000f).coerceAtMost(0.2f)
        lastFrame = now
        val tsec = now / 1000.0

        canvas.drawColor(Color.rgb(34, 104, 160))
        terrain?.let {
            val m = Matrix()
            m.setScale(scale, scale)
            m.postTranslate(camX, camY)
            canvas.drawBitmap(it, m, bmpPaint)
        }

        // 물 반짝임
        stroke.color = Color.argb(140, 255, 255, 255); stroke.strokeWidth = 1.6f * density
        for (s in shimmer) {
            val ph = sin(tsec * 1.6 + s[0] * 0.7 + s[1] * 1.3).toFloat()
            if (ph < 0.55f) continue
            val cx = sx(s[0] + 0.5f, s[1] + 0.5f); val cy = sy(s[0] + 0.5f, s[1] + 0.5f)
            if (cx < -20 || cx > width + 20 || cy < -20 || cy > height + 20) continue
            val l = 8f * scale * (ph - 0.5f) * 2f
            canvas.drawLine(cx - l, cy, cx + l, cy, stroke)
        }

        updateWalkers(dt)

        val items = ArrayList<DrawItem>()
        for (o in game.obstacles) items += DrawItem((o.x + o.def.w + o.y + o.def.h).toFloat() - 0.02f) { drawObstacle(canvas, o, tsec) }
        for (b in game.buildings) items += DrawItem((b.x + b.def.w + b.y + b.def.h).toFloat()) { drawBuilding(canvas, b, tsec) }
        for (w in walkers) items += DrawItem(w.x + w.y + 1.2f) { drawWalker(canvas, w, tsec) }
        items.sortBy { it.key }
        items.forEach { it.draw() }

        ghost?.let { drawGhost(canvas, it) }
        drawSigns(canvas)
        drawClouds(canvas, tsec)
    }

    // ---------------- 건물 ----------------
    private fun footprintWidthPx(w: Int, h: Int) = (sx(w.toFloat(), 0f) - sx(0f, h.toFloat()))

    private fun drawBuilding(canvas: Canvas, b: BuildingInst, t: Double) {
        val d = b.def
        val x = b.x.toFloat(); val y = b.y.toFloat()
        val w = d.w.toFloat(); val h = d.h.toFloat()
        val constructing = b.state == "construct"

        val sprite = Sprites.building(d.id, b.level, constructing)
        if (sprite != null) {
            val fw = footprintWidthPx(d.w, d.h)
            val sh = fw * sprite.height / sprite.width
            val cxp = (sx(x, y + h) + sx(x + w, y)) / 2f
            canvas.drawBitmap(sprite, null, RectF(cxp - fw / 2f, sy(x + w, y + h) - sh, cxp + fw / 2f, sy(x + w, y + h)), bmpPaint)
        } else {
            drawPlaceholderBuilding(canvas, d, x, y, w, h, constructing, b, t)
        }

        val cx = sx(x + w / 2f, y + h / 2f)
        val topY = sy(x + w / 2f, y + h / 2f) - (26f + 16f * min(w, h)) * scale
        when (b.state) {
            "construct", "upgrade", "deal" -> {
                drawProgress(canvas, cx, topY, b.jobStart, b.jobEnd)
                drawWorkerAt(canvas, sx(x + w, y + h * 0.5f), sy(x + w, y + h * 0.5f), t,
                    if (b.state == "deal") (game.currentDeal(b)?.emoji ?: "⏱️") else "🔨")
            }
            "ready" -> drawBubble(canvas, cx, topY, game.currentDeal(b)?.emoji ?: "✅", t)
            else -> if (game.taxReady(b)) drawBubble(canvas, cx, topY, "🪙", t)
        }
    }

    private fun drawPlaceholderBuilding(canvas: Canvas, d: BuildingDef, x: Float, y: Float, w: Float, h: Float,
                                        constructing: Boolean, b: BuildingInst?, t: Double) {
        // 흙 바닥
        fill.color = Color.rgb(176, 142, 96)
        diamond(x + 0.04f, y + 0.04f, w - 0.08f, h - 0.08f)
        canvas.drawPath(path, fill)

        if (d.id == "patch" && !constructing) {
            // 밭고랑
            stroke.color = Color.rgb(120, 86, 52); stroke.strokeWidth = 2f * scale
            for (k in 1..5) {
                val yy = y + h * k / 6f
                canvas.drawLine(sx(x + 0.15f, yy), sy(x + 0.15f, yy), sx(x + w - 0.15f, yy), sy(x + w - 0.15f, yy), stroke)
            }
            val crop = when {
                b != null && b.state == "deal" -> "🌱"
                b != null && b.state == "ready" -> game.currentDeal(b)?.emoji ?: "🌱"
                else -> null
            }
            if (crop != null) {
                text.textSize = 11f * scale
                for (i in 0 until 3) for (j in 0 until 3) {
                    val px = x + w * (i + 0.5f) / 3f; val py = y + h * (j + 0.5f) / 3f
                    canvas.drawText(crop, sx(px, py), sy(px, py) + 3f * scale, text)
                }
            }
            return
        }

        val inset = if (min(w, h) <= 1f) 0.18f else 0.22f
        val x0 = x + inset; val y0 = y + inset; val x1 = x + w - inset; val y1 = y + h - inset
        val k = min(w, h)
        var wallH = (8f + 7f * k) * scale
        val roofH = (10f + 9f * k) * scale
        val wall = Color.rgb(196, 152, 98)
        val roof = d.color

        if (constructing && b != null) {
            val p = ((game.clock - b.jobStart) / (b.jobEnd - b.jobStart).coerceAtLeast(0.001)).toFloat().coerceIn(0f, 1f)
            wallH *= 0.25f + 0.75f * p
        }

        // 벽 (앞 두 면)
        path.reset()
        path.moveTo(sx(x0, y1), sy(x0, y1)); path.lineTo(sx(x1, y1), sy(x1, y1))
        path.lineTo(sx(x1, y1), sy(x1, y1) - wallH); path.lineTo(sx(x0, y1), sy(x0, y1) - wallH); path.close()
        fill.color = mul(wall, 0.82f); canvas.drawPath(path, fill)
        path.reset()
        path.moveTo(sx(x1, y0), sy(x1, y0)); path.lineTo(sx(x1, y1), sy(x1, y1))
        path.lineTo(sx(x1, y1), sy(x1, y1) - wallH); path.lineTo(sx(x1, y0), sy(x1, y0) - wallH); path.close()
        fill.color = mul(wall, 1.0f); canvas.drawPath(path, fill)
        // 문
        val dx = (x0 + x1) / 2f
        fill.color = Color.rgb(92, 60, 34)
        val dw = 0.18f * (x1 - x0)
        path.reset()
        path.moveTo(sx(dx - dw, y1), sy(dx - dw, y1)); path.lineTo(sx(dx + dw, y1), sy(dx + dw, y1))
        path.lineTo(sx(dx + dw, y1), sy(dx + dw, y1) - wallH * 0.65f); path.lineTo(sx(dx - dw, y1), sy(dx - dw, y1) - wallH * 0.65f)
        path.close(); canvas.drawPath(path, fill)

        if (constructing) {
            // 비계
            stroke.color = Color.rgb(120, 82, 44); stroke.strokeWidth = 2.2f * scale
            for ((px, py) in listOf(x0 to y1, x1 to y1, x1 to y0)) {
                canvas.drawLine(sx(px, py), sy(px, py), sx(px, py), sy(px, py) - wallH - 12f * scale, stroke)
            }
            canvas.drawLine(sx(x0, y1), sy(x0, y1) - wallH * 0.6f, sx(x1, y1), sy(x1, y1) - wallH * 0.6f, stroke)
            return
        }

        // 지붕 (초가 피라미드)
        val o = 0.1f
        val ax = (x0 + x1) / 2f; val ay = (y0 + y1) / 2f
        val apx = sx(ax, ay); val apy = sy(ax, ay) - wallH - roofH
        val lX = sx(x0 - o, y1 + o); val lY = sy(x0 - o, y1 + o) - wallH
        val bX = sx(x1 + o, y1 + o); val bY = sy(x1 + o, y1 + o) - wallH
        val rX = sx(x1 + o, y0 - o); val rY = sy(x1 + o, y0 - o) - wallH
        path.reset(); path.moveTo(lX, lY); path.lineTo(bX, bY); path.lineTo(apx, apy); path.close()
        fill.color = mul(roof, 0.85f); canvas.drawPath(path, fill)
        path.reset(); path.moveTo(bX, bY); path.lineTo(rX, rY); path.lineTo(apx, apy); path.close()
        fill.color = mul(roof, 1.08f); canvas.drawPath(path, fill)
        stroke.color = mul(roof, 0.6f); stroke.strokeWidth = 1.4f * scale
        canvas.drawLine(bX, bY, apx, apy, stroke)
        // 초가 결
        stroke.color = mul(roof, 0.72f); stroke.strokeWidth = 1f * scale
        for (i in 1..3) {
            val f = i / 4f
            canvas.drawLine(lX + (apx - lX) * f, lY + (apy - lY) * f, bX + (apx - bX) * f, bY + (apy - bY) * f, stroke)
            canvas.drawLine(bX + (apx - bX) * f, bY + (apy - bY) * f, rX + (apx - rX) * f, rY + (apy - rY) * f, stroke)
        }
        // 간판(이모지)
        text.textSize = (9f + 4f * k) * scale
        val signX = sx(x1, (y0 + y1) / 2f); val signY = sy(x1, (y0 + y1) / 2f) - wallH * 0.45f
        canvas.drawText(d.emoji, signX, signY + text.textSize * 0.35f, text)

        if (d.id == "cauldron") {
            val fl = (sin(t * 8) * 1.5).toFloat()
            text.textSize = 8f * scale
            canvas.drawText("🔥", sx(x + 0.5f, y + 0.5f), sy(x + 0.5f, y + 0.5f) + fl, text)
        }
    }

    // ---------------- 장애물 ----------------
    private fun drawObstacle(canvas: Canvas, o: ObstacleInst, t: Double) {
        val d = o.def
        val x = o.x.toFloat(); val y = o.y.toFloat()
        val cx = sx(x + d.w / 2f, y + d.h / 2f)
        val cy = sy(x + d.w / 2f, y + d.h / 2f)
        if (cx < -80 || cx > width + 80 || cy < -40 || cy > height + 120) return

        val sprite = Sprites.obstacle(d.id)
        val size = when (d.id) {
            "tree", "apple_tree" -> 26f
            "big_tree" -> 24f
            "grass", "bush", "berry_bush" -> 15f
            "stump" -> 13f
            else -> 17f
        } * scale * d.w
        // 그림자
        fill.color = Color.argb(60, 0, 30, 0)
        canvas.drawOval(RectF(cx - size * 0.45f, cy - size * 0.16f, cx + size * 0.45f, cy + size * 0.16f), fill)
        if (sprite != null) {
            val fw = footprintWidthPx(d.w, d.h) * 1.2f
            val sh = fw * sprite.height / sprite.width
            canvas.drawBitmap(sprite, null, RectF(cx - fw / 2, cy + size * 0.1f - sh, cx + fw / 2, cy + size * 0.1f), bmpPaint)
        } else {
            text.textSize = size
            text.alpha = if (o.state == "regrow") 120 else 255
            val sway = if (d.id == "tree" || d.id == "big_tree") (sin(t * 1.3 + o.uid) * 0.8).toFloat() else 0f
            val em = if (o.state == "regrow" && d.id == "berry_bush") "🌿" else if (d.id == "tree" && o.uid % 3 == 0) "🌳" else d.emoji
            canvas.drawText(em, cx + sway, cy + size * 0.12f, text)
            text.alpha = 255
        }
        if (o.state == "work") {
            drawProgress(canvas, cx, cy - size * 0.9f, o.jobStart, o.jobEnd)
            drawWorkerAt(canvas, cx + size * 0.45f, cy + 2f * scale, t, "🪓")
        }
    }

    // ---------------- 주민 ----------------
    private fun updateWalkers(dt: Float) {
        val want = game.freeWorkers.coerceIn(0, 40)
        val area = game.areas.firstOrNull() ?: return
        while (walkers.size < want) {
            val m = game.buildings.firstOrNull { it.type == "main" }
            walkers += Walker((m?.x ?: area.x0) + 2.2f, (m?.y ?: area.y0) + 4.2f)
        }
        while (walkers.size > want) walkers.removeAt(walkers.size - 1)
        for (w in walkers) {
            if (w.wait > 0) { w.wait -= dt; continue }
            val dx = w.tx - w.x; val dy = w.ty - w.y
            val dist = hypot(dx, dy)
            if (dist < 0.05f) {
                w.wait = 1f + Random.nextFloat() * 3f
                for (k in 0 until 20) {
                    val tx = Random.nextInt(area.x0, area.x1); val ty = Random.nextInt(area.y0, area.y1)
                    if (Terrain.walkable(Data.tile(tx, ty)) && game.buildingAt(tx, ty) == null && game.obstacleAt(tx, ty) == null) {
                        w.tx = tx + 0.5f; w.ty = ty + 0.5f; break
                    }
                }
            } else {
                val step = min(dist, w.speed * dt)
                w.x += dx / dist * step; w.y += dy / dist * step
            }
        }
    }

    private fun drawWalker(canvas: Canvas, w: Walker, t: Double) {
        val cx = sx(w.x, w.y); val cy = sy(w.x, w.y)
        if (cx < -30 || cx > width + 30 || cy < -30 || cy > height + 30) return
        val moving = w.wait <= 0
        val bob = if (moving) (abs(sin(t * 9 + w.speed * 10)) * 2.5f * scale).toFloat() else 0f
        fill.color = Color.argb(70, 0, 0, 0)
        canvas.drawOval(RectF(cx - 6 * scale, cy - 2.5f * scale, cx + 6 * scale, cy + 2.5f * scale), fill)
        val sp = Sprites.get("villager")
        if (sp != null) {
            val hh = 26f * scale; val ww = hh * sp.width / sp.height
            canvas.drawBitmap(sp, null, RectF(cx - ww / 2, cy - hh - bob, cx + ww / 2, cy - bob), bmpPaint)
        } else {
            text.textSize = 15f * scale
            canvas.drawText(w.look, cx, cy - bob, text)
        }
    }

    private fun drawWorkerAt(canvas: Canvas, cx: Float, cy: Float, t: Double, tool: String) {
        val hit = (abs(sin(t * 6)) * 4f * scale).toFloat()
        fill.color = Color.argb(70, 0, 0, 0)
        canvas.drawOval(RectF(cx - 6 * scale, cy - 2.5f * scale, cx + 6 * scale, cy + 2.5f * scale), fill)
        text.textSize = 15f * scale
        canvas.drawText("🧔🏽", cx, cy, text)
        text.textSize = 10f * scale
        canvas.drawText(tool, cx + 9f * scale, cy - 10f * scale - hit, text)
    }

    // ---------------- 표지판 · 구름 ----------------
    private fun drawSigns(canvas: Canvas) {
        if (scale < density * 0.3f) return
        for (tr in Data.islands.first().territories) {
            val a = tr.area ?: continue
            if (game.isUnlocked(a.x0, a.y0)) continue
            val px = (a.x0 + a.x1) / 2f; val py = (a.y0 + a.y1) / 2f
            val cx = sx(px, py); val cy = sy(px, py)
            if (cx < -100 || cx > width + 100 || cy < -60 || cy > height + 60) continue
            stroke.color = Color.rgb(96, 62, 30); stroke.strokeWidth = 4f * scale
            canvas.drawLine(cx, cy, cx, cy - 26f * scale, stroke)
            text.textSize = 9f * scale
            text.typeface = android.graphics.Typeface.DEFAULT_BOLD
            val label = "🪧 ${tr.name}"
            val tw = text.measureText(label)
            fill.color = Color.rgb(196, 150, 92)
            val r = RectF(cx - tw / 2 - 7 * scale, cy - 44f * scale, cx + tw / 2 + 7 * scale, cy - 26f * scale)
            canvas.drawRoundRect(r, 4f * scale, 4f * scale, fill)
            stroke.strokeWidth = 1.5f * scale
            canvas.drawRoundRect(r, 4f * scale, 4f * scale, stroke)
            text.color = Color.rgb(60, 34, 12)
            canvas.drawText(label, cx, cy - 31f * scale, text)
            text.color = Color.BLACK
            text.typeface = android.graphics.Typeface.DEFAULT
        }
    }

    private fun drawClouds(canvas: Canvas, t: Double) {
        fill.color = Color.argb(235, 250, 252, 255)
        for (c in clouds) {
            val drift = (sin(t * 0.15 + c[0]) * 6.0).toFloat() * scale
            val cx = sx(c[0], c[1]) + drift; val cy = sy(c[0], c[1]) - 10f * scale
            val r = 46f * scale * c[2]
            if (cx < -r * 2 || cx > width + r * 2 || cy < -r * 2 || cy > height + r * 2) continue
            canvas.drawCircle(cx, cy, r, fill)
            canvas.drawCircle(cx - r * 0.9f, cy + r * 0.25f, r * 0.7f, fill)
            canvas.drawCircle(cx + r * 0.9f, cy + r * 0.2f, r * 0.75f, fill)
        }
    }

    // ---------------- 진행바 · 말풍선 · 미리보기 ----------------
    private fun drawProgress(canvas: Canvas, cx: Float, cy: Float, start: Double, end: Double) {
        val total = (end - start).coerceAtLeast(0.001)
        val p = ((game.clock - start) / total).toFloat().coerceIn(0f, 1f)
        val bw = 50f * scale
        val bh = 8f * scale
        val r = RectF(cx - bw / 2, cy - bh, cx + bw / 2, cy)
        fill.color = Color.rgb(60, 36, 18)
        canvas.drawRoundRect(RectF(r.left - 2, r.top - 2, r.right + 2, r.bottom + 2), bh, bh, fill)
        fill.color = Color.rgb(30, 22, 14)
        canvas.drawRoundRect(r, bh, bh, fill)
        fill.color = Color.rgb(120, 200, 60)
        canvas.drawRoundRect(RectF(r.left, r.top, r.left + bw * p, r.bottom), bh, bh, fill)
        text.textSize = 8.5f * scale
        text.typeface = android.graphics.Typeface.DEFAULT_BOLD
        val left = (end - game.clock).toLong().coerceAtLeast(0)
        val label = Fmt.time(left)
        text.color = Color.rgb(40, 24, 8)
        canvas.drawText(label, cx + 1, cy - bh - 3f * scale + 1, text)
        text.color = Color.WHITE
        canvas.drawText(label, cx, cy - bh - 3f * scale, text)
        text.color = Color.BLACK
        text.typeface = android.graphics.Typeface.DEFAULT
    }

    /** 원작처럼 흰 네모 말풍선 */
    private fun drawBubble(canvas: Canvas, cx: Float, cy: Float, icon: String, t: Double) {
        val bob = (sin(t * 4.0) * 2.5 * scale).toFloat()
        val s = 24f * scale
        val top = cy - s - 6f * scale + bob
        val r = RectF(cx - s / 2, top, cx + s / 2, top + s)
        fill.color = Color.argb(70, 0, 0, 0)
        canvas.drawRoundRect(RectF(r.left + 2, r.top + 3, r.right + 2, r.bottom + 3), 6f * scale, 6f * scale, fill)
        fill.color = Color.WHITE
        canvas.drawRoundRect(r, 6f * scale, 6f * scale, fill)
        path.reset()
        path.moveTo(cx - 5f * scale, r.bottom - 1); path.lineTo(cx + 5f * scale, r.bottom - 1); path.lineTo(cx, r.bottom + 6f * scale); path.close()
        canvas.drawPath(path, fill)
        stroke.color = Color.rgb(205, 180, 130); stroke.strokeWidth = 1.2f * scale
        canvas.drawRoundRect(r, 6f * scale, 6f * scale, stroke)
        text.textSize = 15f * scale
        canvas.drawText(icon, cx, r.centerY() + text.textSize * 0.36f, text)
    }

    private fun diamond(x: Float, y: Float, w: Float, h: Float, lift: Float = 0f) {
        path.reset()
        path.moveTo(sx(x, y), sy(x, y) - lift)
        path.lineTo(sx(x + w, y), sy(x + w, y) - lift)
        path.lineTo(sx(x + w, y + h), sy(x + w, y + h) - lift)
        path.lineTo(sx(x, y + h), sy(x, y + h) - lift)
        path.close()
    }

    private fun drawGhost(canvas: Canvas, d: BuildingDef) {
        val ok = game.canPlace(d, ghostX, ghostY)
        diamond(ghostX.toFloat(), ghostY.toFloat(), d.w.toFloat(), d.h.toFloat())
        fill.color = if (ok) Color.argb(130, 80, 230, 80) else Color.argb(130, 240, 60, 60)
        canvas.drawPath(path, fill)
        stroke.color = if (ok) Color.rgb(40, 160, 40) else Color.rgb(190, 30, 30); stroke.strokeWidth = 2f * density
        canvas.drawPath(path, stroke)
        val save = canvas.saveLayerAlpha(null, 170)
        drawPlaceholderBuilding(canvas, d, ghostX.toFloat(), ghostY.toFloat(), d.w.toFloat(), d.h.toFloat(), false, null, 0.0)
        canvas.restoreToCount(save)
    }
}
