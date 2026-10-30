package com.kakario.tribevillage

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Shader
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
import android.util.LruCache
import android.view.View
import java.util.concurrent.Executors
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

private class DrawItem(val key: Float, val draw: () -> Unit)

/** 화면에 그려진 물체의 터치 영역 */
private class Hit(val r: RectF, val building: BuildingInst?, val obstacle: ObstacleInst?)

/** 마을 주민 (한가하면 돌아다니고, 일이 생기면 그 자리로 걸어가서 일함) */
private class Walker(var x: Float, var y: Float, val seed: Int) {
    var path: ArrayList<IntArray> = ArrayList()
    var wait = Random.nextFloat() * 2f
    var job = -1                 // 맡은 일 (건물/장애물 uid), -1 = 한가
    var atJob = false
    var faceLeft = false
    var walkPhase = 0f
    val speed = 0.9f + Random.nextFloat() * 0.4f
    val skin = listOf(Color.rgb(196, 140, 96), Color.rgb(176, 120, 80), Color.rgb(214, 160, 116))[seed % 3]
    val cloth = listOf(Color.rgb(214, 120, 40), Color.rgb(96, 150, 60), Color.rgb(180, 70, 60), Color.rgb(60, 120, 170))[seed % 4]
    val hair = listOf(Color.rgb(60, 36, 20), Color.rgb(30, 20, 14), Color.rgb(120, 70, 30))[(seed / 3) % 3]
}

/** 아이소메트릭 섬 화면. 그림(sprites)이 없으면 직접 그린 임시 그래픽을 쓴다. */
@SuppressLint("ViewConstructor")
class IslandView(ctx: Context, private val game: GameState) : View(ctx) {

    // 건설 모드 미리보기
    var ghost: BuildingDef? = null
    var ghostX = 0
    var ghostY = 0
    var onTileTap: (Int, Int) -> Unit = { _, _ -> }
    var onBuildingTap: (BuildingInst) -> Unit = {}
    var onObstacleTap: (ObstacleInst) -> Unit = {}
    var onGhostMoved: () -> Unit = {}

    private val density = resources.displayMetrics.density
    private val TW = 64f
    private val TH = 32f
    private val OY = 70f
    private val TS_LEVELS = floatArrayOf(1f, 2f, 3f, 4.25f)   // 지형 조각 해상도 단계 (화면 배율에 맞춰 골라 씀 → 고해상도 폰에서도 늘어나 흐려지지 않게)
    @Volatile private var wantLevel = 0
    private val n get() = Data.mapSize
    private val OX get() = n * TW / 2f

    private val baseScale = density * 0.55f
    private val zooms = listOf(0.2f, 0.6f, 1.0f, 1.6f)
    var scale = baseScale
        private set
    private var camX = 0f
    private var camY = 0f
    private var centered = false

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = 1f; strokeCap = Paint.Cap.ROUND }
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER }
    private val bmpPaint = Paint(Paint.FILTER_BITMAP_FLAG or Paint.ANTI_ALIAS_FLAG)
    private val path = Path()

    private var terrainSig = "-"
    private val shimmer = ArrayList<IntArray>()
    private val clouds = ArrayList<FloatArray>()
    private val walkers = ArrayList<Walker>()
    private val hits = ArrayList<Hit>()
    private var lastFrame = 0L
    private var nowSec = 0.0

    // =====================================================
    // 좌표
    // =====================================================
    private fun bx(x: Float, y: Float) = (x - y) * TW / 2f + OX
    private fun by(x: Float, y: Float) = (x + y) * TH / 2f + OY
    private fun sx(x: Float, y: Float) = bx(x, y) * scale + camX
    private fun sy(x: Float, y: Float) = by(x, y) * scale + camY
    private fun L(v: Float) = v * scale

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
        val cur = zooms.indexOfFirst { abs(it * baseScale - scale) < 0.05f }
        val next = zooms[(if (cur < 0) 1 else cur + 1) % zooms.size]
        setScaleAround(next * baseScale, width / 2f, height / 2f)
        return (next * 100).toInt()
    }

    private val maxScale get() = minOf(baseScale * 2.4f, 4.25f)   // 그림이 4배 해상도라 그 이상 늘리면 흐려짐

    private fun setScaleAround(s0: Float, fx: Float, fy: Float) {
        val s = s0.coerceAtMost(maxScale)
        val f = s / scale
        scale = s
        camX = fx - (fx - camX) * f
        camY = fy - (fy - camY) * f
        if (staticReady) clampCamera()
        invalidate()
    }

    // =====================================================
    // 입력 (건설 미리보기는 손가락으로 끌어서 옮김)
    // =====================================================
    private var draggingGhost = false
    private var grabDx = 0
    private var grabDy = 0

    private val gesture = GestureDetector(ctx, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(e: MotionEvent): Boolean {
            draggingGhost = false
            ghost?.let { d ->
                val (tx, ty) = screenToTile(e.x, e.y)
                if (tx in ghostX - 1..ghostX + d.w && ty in ghostY - 1..ghostY + d.h) {
                    draggingGhost = true
                    grabDx = tx - ghostX; grabDy = ty - ghostY
                }
            }
            return true
        }
        override fun onScroll(e1: MotionEvent?, e2: MotionEvent, dx: Float, dy: Float): Boolean {
            val g = ghost
            if (draggingGhost && g != null) {
                val (tx, ty) = screenToTile(e2.x, e2.y)
                val nx = tx - grabDx; val ny = ty - grabDy
                if (nx != ghostX || ny != ghostY) { ghostX = nx; ghostY = ny; onGhostMoved() }
            } else {
                camX -= dx; camY -= dy
                clampCamera()
            }
            invalidate()
            return true
        }
        override fun onSingleTapUp(e: MotionEvent): Boolean {
            if (ghost == null) {
                // 그려진 모양 기준으로 먼저 찾기 (나무 윗부분을 눌러도 나무가 선택되게)
                for (h in hits.asReversed()) {
                    if (h.r.contains(e.x, e.y)) {
                        h.building?.let { onBuildingTap(it); return true }
                        h.obstacle?.let { onObstacleTap(it); return true }
                    }
                }
            }
            val (tx, ty) = screenToTile(e.x, e.y)
            onTileTap(tx, ty)
            return true
        }
    })

    private val scaler = ScaleGestureDetector(ctx, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
        override fun onScale(d: ScaleGestureDetector): Boolean {
            setScaleAround((scale * d.scaleFactor).coerceIn(baseScale * 0.12f, baseScale * 2.4f), d.focusX, d.focusY)
            return true
        }
    })

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        scaler.onTouchEvent(event)
        if (!scaler.isInProgress) gesture.onTouchEvent(event)
        if (event.action == MotionEvent.ACTION_UP || event.action == MotionEvent.ACTION_CANCEL) draggingGhost = false
        return true
    }

    private var landBox = RectF(0f, 0f, 1f, 1f)

    /** 땅(직사각형 섬) 밖으로 너무 나가지 않게 */
    private fun clampCamera() {
        val b = landBox
        val lo = width - b.right * scale; val hi = -b.left * scale
        camX = if (lo <= hi) camX.coerceIn(lo, hi) else (lo + hi) / 2
        val loY = height - b.bottom * scale; val hiY = -b.top * scale
        camY = if (loY <= hiY) camY.coerceIn(loY, hiY) else (loY + hiY) / 2
    }

    // =====================================================
    // 색·노이즈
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

    private fun mul(c: Int, f: Float) = Color.argb(Color.alpha(c),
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

    private fun isMeadow(t: Char) = t == Terrain.GRASS || t == Terrain.FLOWER || t == Terrain.FOREST || t == Terrain.ROCK

    /** 원작처럼 넓게 번지는 짙은 풀밭 ↔ 햇살 받은 풀밭 얼룩 (질감 위에 반투명으로 얹음) */
    private fun meadow(x: Int, y: Int, shade: Float): Int {
        val f = (vnoise(x * 0.09f, y * 0.09f, 7) * 0.6f + vnoise(x * 0.27f, y * 0.27f, 8) * 0.3f + vnoise(x * 0.8f, y * 0.8f, 9) * 0.1f)
        val k = ((f - 0.5f) * 1.8f + 0.5f - shade).coerceIn(0f, 1f)
        return mix(Color.rgb(44, 112, 30), Color.rgb(140, 186, 60), k)
    }

    private fun tileColor(t: Char, x: Int, y: Int): Int {
        val v = vnoise(x * 0.3f, y * 0.3f, 1) - 0.5f
        val v2 = vnoise(x * 0.9f, y * 0.9f, 2) - 0.5f
        val f = 1f + v * 0.12f + v2 * 0.05f
        return when (t) {
            Terrain.SEA -> {
                val d = seaDist[y][x].coerceIn(1, 6)
                mix(Color.rgb(110, 212, 222), Color.rgb(40, 150, 190), (d - 1) / 5f)
            }
            Terrain.SAND -> mul(Color.rgb(232, 212, 150), 1f + v * 0.06f)
            Terrain.GRASS, Terrain.FLOWER -> meadow(x, y, 0f)
            Terrain.FOREST -> meadow(x, y, 0.35f)
            Terrain.PATH -> mul(Color.rgb(160, 156, 140), 1f + v * 0.06f)
            Terrain.BRIDGE -> Color.rgb(84, 186, 206)
            Terrain.ROCK -> meadow(x, y, 0.15f)
            Terrain.WATER -> Color.rgb(84, 186, 206)
            else -> Color.rgb(118, 190, 62)
        }
    }

    private fun tdiamond(c: Canvas, x: Float, y: Float, w: Float, h: Float, p: Paint, lift: Float = 0f) {
        val pa = Path()   // 백그라운드 스레드에서도 쓰므로 매번 새로
        pa.moveTo(bx(x, y), by(x, y) - lift)
        pa.lineTo(bx(x + w, y), by(x + w, y) - lift)
        pa.lineTo(bx(x + w, y + h), by(x + w, y + h) - lift)
        pa.lineTo(bx(x, y + h), by(x, y + h) - lift)
        pa.close()
        c.drawPath(pa, p)
    }

    // =====================================================
    // 지형 비트맵 (격자 없이 한 번 그려 둠)
    // =====================================================
    // ---------- 정적 준비 (바다 거리, 물결, 구름) ----------
    private var staticReady = false
    private fun prepareStatic() {
        computeSeaDist()
        shimmer.clear()
        for (y in 0 until n) for (x in 0 until n) {
            val tt = Data.tile(x, y)
            if ((tt == Terrain.SEA && seaDist[y][x] in 1..3) || tt == Terrain.WATER) if (hash(x, y, 11) > 0.55f) shimmer += intArrayOf(x, y)
        }
        // 땅이 있는 범위 (카메라를 이 안에 묶음)
        var x0 = Float.MAX_VALUE; var y0 = Float.MAX_VALUE; var x1 = -Float.MAX_VALUE; var y1 = -Float.MAX_VALUE
        for (y in 0 until n) for (x in 0 until n) if (Data.tile(x, y) != Terrain.SEA) {
            val px = bx(x + 0.5f, y + 0.5f); val py = by(x + 0.5f, y + 0.5f)
            if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py
        }
        landBox = RectF(x0 - 120f, y0 - 160f, x1 + 120f, y1 + 120f)
        // 구름은 섬 바깥 바다 위로만 (시야 안 가리게)
        clouds.clear()
        val cr = Random(5)
        val far = ArrayList<IntArray>()
        for (y in 0 until n) for (x in 0 until n) if (Data.tile(x, y) == Terrain.SEA && seaDist[y][x] in 4..9) far += intArrayOf(x, y)
        repeat(minOf(70, far.size)) {
            val t = far[cr.nextInt(far.size)]
            clouds += floatArrayOf(t[0] + 0.5f, t[1] + 0.5f, 1.2f + cr.nextFloat() * 1.6f)
        }
        staticReady = true
    }

    private fun shaderSet(texScale: Float): (Char) -> BitmapShader? {
        val texMatrix = Matrix().apply { setScale(texScale, texScale) }
        val shaders = HashMap<Char, BitmapShader?>()
        return { tt ->
            shaders.getOrPut(tt) {
                val name = when (tt) {
                    Terrain.GRASS, Terrain.ROCK -> "grass"; Terrain.FLOWER -> "flower"; Terrain.FOREST -> "forest"
                    Terrain.SAND -> "sand"; Terrain.WATER, Terrain.BRIDGE -> "water"; Terrain.SEA -> "sea"; Terrain.PATH -> "path"
                    else -> null
                }
                name?.let { Sprites.get("terrain/$it") }?.let { b ->
                    BitmapShader(b, Shader.TileMode.REPEAT, Shader.TileMode.REPEAT).apply { setLocalMatrix(texMatrix) }
                }
            }
        }
    }

    /**
     * 지형 한 구역 그리기 (캔버스는 기본 좌표 기준으로 맞춰져 있어야 함).
     * 구역 [rx0,rx1)x[ry0,ry1) 에 걸치는 타일만 뒤에서 앞으로 그림. 백그라운드 스레드에서 호출됨.
     */
    private fun renderRegion(c: Canvas, rx0: Float, ry0: Float, rx1: Float, ry1: Float, texScale: Float, detail: Boolean, areasSnap: List<Area>) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL_AND_STROKE; strokeWidth = 2.5f }
        val shaderFor = shaderSet(texScale)
        fun t(x: Int, y: Int) = Data.tile(x, y)
        fun unlocked(x: Int, y: Int) = areasSnap.any { it.contains(x, y) }
        // 구역에 걸치는 타일 (s = x+y, d = x-y)
        val sMin = floor((ry0 - OY - 60) / (TH / 2f)).toInt() - 1
        val sMax = floor((ry1 - OY + 100) / (TH / 2f)).toInt() + 1
        val dMin = floor((rx0 - OX - 70) / (TW / 2f)).toInt() - 1
        val dMax = floor((rx1 - OX + 70) / (TW / 2f)).toInt() + 1
        val tiles = ArrayList<Int>()
        for (sv in sMin..sMax) for (dv in dMin..dMax) {
            if (((sv + dv) and 1) != 0) continue
            val x = (sv + dv) / 2; val y = (sv - dv) / 2
            if (x < -2 || y < -2 || x >= n + 2 || y >= n + 2) continue
            tiles += (y + 2) * (n + 4) + (x + 2)
        }
        val W = n + 4
        fun tx(i: Int) = i % W - 2
        fun ty(i: Int) = i / W - 2
        // 1) 바닥 (질감 + 위치마다 살짝 다른 색조)
        for (i in tiles) {
            val x = tx(i); val y = ty(i)
            val tt = t(x, y)
            val sh = shaderFor(tt)
            val sea = if (x in 0 until n && y in 0 until n) seaDist[y][x] else 6
            val col = if (tt == Terrain.SEA) mix(Color.rgb(110, 212, 222), Color.rgb(40, 150, 190), (sea.coerceIn(1, 6) - 1) / 5f) else tileColorSafe(tt, x, y)
            if (sh != null) {
                p.shader = sh; p.color = Color.WHITE
                tdiamondNew(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
                p.shader = null
                p.color = col; p.alpha = if (tt == Terrain.SEA) 150 else if (isMeadow(tt)) 0 else 60
                tdiamondNew(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
                p.alpha = 255
            } else {
                p.color = col
                tdiamondNew(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
            }
        }
        // 2) 경계 부드럽게
        p.style = Paint.Style.FILL
        for (i in tiles) {
            val x = tx(i); val y = ty(i)
            val tt = t(x, y)
            if (tt == Terrain.PATH || tt == Terrain.BRIDGE) continue
            if (tt == Terrain.SEA && (x !in 0 until n || y !in 0 until n || seaDist[y][x] > 3)) continue
            val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
            val r = 0.55f + hash(x, y, 3) * 0.2f
            val oval = RectF(cx - TW * r, cy - TH * r, cx + TW * r, cy + TH * r)
            val sh = shaderFor(tt)
            val col = if (tt == Terrain.SEA) mix(Color.rgb(110, 212, 222), Color.rgb(40, 150, 190), (seaDist[y][x].coerceIn(1, 6) - 1) / 5f) else tileColorSafe(tt, x, y)
            if (sh != null) {
                p.shader = sh; p.color = Color.WHITE; p.alpha = 130
                c.drawOval(oval, p)
                p.shader = null
                p.color = col; p.alpha = if (tt == Terrain.SEA) 90 else if (isMeadow(tt)) 0 else 50
                c.drawOval(oval, p)
            } else {
                p.color = col; p.alpha = 110
                c.drawOval(oval, p)
            }
        }
        p.alpha = 255
        // 2.3) 큰 풀밭 얼룩: 질감과 다른 크기·각도로 한 겹 더 얹어 반복 무늬(바둑판)를 깨뜨림
        Sprites.get("terrain/grass_macro")?.let { mb ->
            val mm = Matrix().apply { setScale(texScale * 3.7f, texScale * 3.7f); postRotate(23f) }
            val ms = BitmapShader(mb, Shader.TileMode.REPEAT, Shader.TileMode.REPEAT).apply { setLocalMatrix(mm) }
            val mp = Paint(Paint.ANTI_ALIAS_FLAG).apply { shader = ms; style = Paint.Style.FILL_AND_STROKE; strokeWidth = 1.5f }
            for (i in tiles) {
                val x = tx(i); val y = ty(i)
                if (isMeadow(t(x, y))) tdiamondNew(c, x.toFloat(), y.toFloat(), 1f, 1f, mp)
            }
        }
        // 2.5) 바닥 장식 그림 (꽃무더기·자갈·풀포기·버섯·고사리·조개)
        if (detail) {
            val bp = Paint(Paint.FILTER_BITMAP_FLAG)
            for (i in tiles) {
                val x = tx(i); val y = ty(i)
                if (x !in 0 until n || y !in 0 until n) continue
                val tt = t(x, y)
                // 빈 땅은 매끈하게, 사이사이 돌멩이·풀포기·꽃 드문드문 + 군데군데 수북한 풀 무더기
                val lushZone = vnoise(x * 0.17f + 3.3f, y * 0.17f, 21) * 0.7f + vnoise(x * 0.5f, y * 0.5f, 22) * 0.3f
                val dense = lushZone > 0.64f
                for (k in 0 until (if (dense) 4 else 1)) {
                    val roll = hash(x, y, 31 + k * 7)
                    val pick = hash(x, y, 32 + k * 7)
                    val name = when {
                        dense && (tt == Terrain.GRASS || tt == Terrain.FLOWER) ->
                            if (roll < 0.38f + (lushZone - 0.64f) * 3f) "lush_${1 + (pick * 61).toInt() % 6}" else null
                        tt == Terrain.GRASS -> if (k == 0 && roll < 0.075f) when {
                            pick < 0.38f -> "tuft_${1 + (pick * 97).toInt() % 6}"
                            pick < 0.62f -> "stone_${1 + (pick * 53).toInt() % 4}"
                            pick < 0.86f -> "flowers_${1 + (pick * 30).toInt() % 3}"
                            else -> "clover_${1 + (pick * 31).toInt() % 2}"
                        } else null
                        tt == Terrain.FLOWER -> if (roll < 0.3f) (if (pick < 0.7f) "flowers_${1 + (pick * 30).toInt() % 3}" else "tuft_${1 + (pick * 97).toInt() % 6}") else null
                        tt == Terrain.FOREST -> if (roll < 0.3f) (if (pick < 0.35f) "fern_${1 + (pick * 20).toInt() % 2}" else if (pick < 0.45f) "mushroom_1" else if (pick < 0.55f) "stone_${1 + (pick * 53).toInt() % 4}" else "lush_${1 + (pick * 61).toInt() % 6}") else null
                        tt == Terrain.SAND -> if (k == 0 && roll < 0.1f) (if (pick < 0.6f) "pebbles_${1 + (pick * 10).toInt() % 2}" else "shell_1") else null
                        else -> null
                    } ?: continue
                    val sp = Sprites.get("terrain/decal_$name") ?: continue
                    val ox = 0.15f + hash(x, y, 33 + k * 7) * 0.7f; val oy = 0.15f + hash(x, y, 34 + k * 7) * 0.7f
                    val gx = bx(x + ox, y + oy); val gy = by(x + ox, y + oy)
                    val big = name.startsWith("tuft") || name.startsWith("clover") || name.startsWith("fern")
                    val w = when {
                        name.startsWith("lush") -> sp.width / 4f * (0.42f + hash(x, y, 37 + k) * 0.22f)
                        big -> sp.width / 4f * (0.45f + hash(x, y, 35 + k * 7) * 0.25f)
                        name.startsWith("stone") -> 18f + hash(x, y, 36) * 12f
                        else -> 30f
                    }
                    val h = w * sp.height / sp.width
                    c.drawBitmap(sp, null, RectF(gx - w / 2, gy + 3.5f - h, gx + w / 2, gy + 3.5f), bp)
                }
            }
        }
        // 3) 잔무늬 (파도 거품·돌길·다리)
        if (detail) for (i in tiles) {
            val x = tx(i); val y = ty(i)
            if (x !in 0 until n || y !in 0 until n) continue
            val tt = t(x, y)
            val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
            when (tt) {
                Terrain.PATH -> drawCobbles(c, x, y, Random(x * 9973 + y))
                Terrain.SEA -> if (seaDist[y][x] == 1) {
                    p.color = Color.argb(170, 255, 255, 255)
                    p.style = Paint.Style.STROKE; p.strokeWidth = 2.2f
                    c.drawArc(RectF(cx - 20, cy - 6, cx + 20, cy + 6), 200f, 140f, false, p)
                    p.style = Paint.Style.FILL
                }
                Terrain.BRIDGE -> drawBridge(c, x, y)
            }
        }
        // 4) 바위 언덕 · 폭포
        for (i in tiles) {
            val x = tx(i); val y = ty(i)
            val tt = t(x, y)
            if (tt == Terrain.WATER && (t(x - 1, y) == Terrain.ROCK || t(x + 1, y) == Terrain.ROCK || t(x, y - 1) == Terrain.ROCK)) {
                val cx = bx(x + 0.5f, y + 0.5f); val cy = by(x + 0.5f, y + 0.5f)
                p.color = Color.rgb(160, 225, 240)
                c.drawRect(cx - 11, cy - 46, cx + 11, cy + 4, p)
                p.color = Color.WHITE
                c.drawRect(cx - 4, cy - 46, cx, cy + 4, p)
                c.drawRect(cx + 5, cy - 40, cx + 7, cy + 2, p)
                continue
            }
            if (tt != Terrain.ROCK) continue
            val cnt = 2 + (hash(x, y, 4) * 2).toInt()
            for (k in 0 until cnt) {
                val ox = 0.2f + hash(x, y, 20 + k) * 0.6f
                val oy = 0.2f + hash(x, y, 40 + k) * 0.6f
                val size = 15f + hash(x, y, 60 + k) * 13f
                drawBoulder(c, bx(x + ox, y + oy), by(x + ox, y + oy), size, hash(x, y, 80 + k))
            }
        }
        // 5) 잠긴 땅은 아주 살짝 어둡게, 열린 영토 경계는 점선
        p.color = Color.argb(30, 0, 30, 0)
        for (i in tiles) {
            val x = tx(i); val y = ty(i)
            if (x !in 0 until n || y !in 0 until n) continue
            if (t(x, y) != Terrain.SEA && !unlocked(x, y)) tdiamondNew(c, x.toFloat(), y.toFloat(), 1f, 1f, p)
        }
        val dash = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE; strokeWidth = 3f; color = Color.argb(170, 255, 250, 210)
            pathEffect = DashPathEffect(floatArrayOf(14f, 9f), 0f)
        }
        for (a in areasSnap) tdiamondNew(c, a.x0.toFloat(), a.y0.toFloat(), (a.x1 - a.x0).toFloat(), (a.y1 - a.y0).toFloat(), dash)
    }

    private fun tileColorSafe(tt: Char, x: Int, y: Int): Int =
        if (tt == Terrain.SEA) Color.rgb(40, 150, 190) else tileColor(tt, x, y)

    private fun tdiamondNew(c: Canvas, x: Float, y: Float, w: Float, h: Float, p: Paint) {
        val pa = Path()
        pa.moveTo(bx(x, y), by(x, y))
        pa.lineTo(bx(x + w, y), by(x + w, y))
        pa.lineTo(bx(x + w, y + h), by(x + w, y + h))
        pa.lineTo(bx(x, y + h), by(x, y + h))
        pa.close()
        c.drawPath(pa, p)
    }

    // ---------- 지형 조각 캐시 (가까이 볼 때) + 섬 전체 미니 그림 (멀리 볼 때) ----------
    private val CH = 320f                         // 조각 하나의 크기 (기본 px)
    private val OVS = 0.125f                      // 멀리보기 그림 배율
    private val worker = Executors.newFixedThreadPool(2)
    private val ovWorker = Executors.newSingleThreadExecutor()
    private val requested = HashSet<Long>()
    private var genId = 0
    private var overview: Bitmap? = null
    private var overviewObstacles = -1
    private var overviewAt = 0L
    private val chunkCache = object : LruCache<Long, Bitmap>(
        (Runtime.getRuntime().maxMemory() / 1024 / 3).toInt().coerceIn(32 * 1024, 220 * 1024)
    ) {
        override fun sizeOf(key: Long, value: Bitmap) = value.byteCount / 1024
    }

    private fun key(cx: Int, cy: Int, lv: Int) = (lv.toLong() shl 60) or ((cx.toLong() and 0x3fffffffL) shl 30) or (cy.toLong() and 0x3fffffffL)

    private fun requestChunk(cx: Int, cy: Int, lv: Int) {
        val k = key(cx, cy, lv)
        if (k in requested) return
        requested += k
        val gen = genId
        val areasSnap = ArrayList(game.areas)
        worker.execute {
            if (lv != wantLevel || gen != genId) { post { requested.remove(k) }; return@execute }   // 그새 확대 단계가 바뀌면 건너뜀
            val ts = TS_LEVELS[lv]
            val bmp = Bitmap.createBitmap((CH * ts).toInt(), (CH * ts).toInt(), Bitmap.Config.ARGB_8888)
            val c = Canvas(bmp)
            c.drawColor(Color.rgb(40, 150, 190))
            c.scale(ts, ts)
            c.translate(-cx * CH, -cy * CH)
            renderRegion(c, cx * CH, cy * CH, (cx + 1) * CH, (cy + 1) * CH, 1f / 2f, true, areasSnap)
            post {
                requested.remove(k)
                if (gen == genId) { chunkCache.put(k, bmp); invalidate() }
            }
        }
    }

    private fun requestOverview() {
        val gen = genId
        val areasSnap = ArrayList(game.areas)
        val obs = game.obstacles.map { Triple(it.type, it.x + it.def.w / 2f, it.y + it.def.h / 2f) to it.uid }
        overviewObstacles = game.obstacles.size
        overviewAt = System.currentTimeMillis()
        ovWorker.execute {
            val W = n * TW; val H = n * TH + OY + 30
            val bmp = Bitmap.createBitmap((W * OVS).toInt(), (H * OVS).toInt(), Bitmap.Config.ARGB_8888)
            val c = Canvas(bmp)
            c.drawColor(Color.rgb(40, 150, 190))
            c.scale(OVS, OVS)
            renderRegion(c, 0f, 0f, W, H, 1f / OVS * 0.5f, false, areasSnap)
            // 숲도 미리 찍어 둠 (멀리 볼 때 나무 수천 그루를 매번 그리지 않게)
            val bp = Paint(Paint.FILTER_BITMAP_FLAG)
            for ((tr, uid) in obs.sortedBy { it.first.second + it.first.third }) {
                val (type, x, y) = tr
                val sp = Sprites.obstacle(type, uid) ?: continue
                val w = (if (type == "big_tree" || type == "big_stone") 141f else 70f)
                val h = w * sp.height / sp.width
                val gx = bx(x, y); val gy = by(x, y)
                c.drawBitmap(sp, null, RectF(gx - w / 2, gy + 4 - h, gx + w / 2, gy + 4), bp)
            }
            post {
                if (gen == genId) { overview?.recycle(); overview = bmp; invalidate() }
            }
        }
    }

    private fun resetTerrain() {
        genId++
        chunkCache.evictAll()
        requested.clear()
        requestOverview()
    }

    private fun drawTerrain(canvas: Canvas, overviewMode: Boolean) {
        canvas.drawColor(Color.rgb(40, 150, 190))
        overview?.let {
            val m = Matrix()
            m.setScale(scale / OVS, scale / OVS)
            m.postTranslate(camX, camY)
            canvas.drawBitmap(it, m, bmpPaint)
        }
        if (overviewMode) return
        val bx0 = (0 - camX) / scale; val by0 = (0 - camY) / scale
        val bx1 = (width - camX) / scale; val by1 = (height - camY) / scale
        val maxC = ((n * TW) / CH).toInt() + 1
        val maxR = ((n * TH + OY + 30) / CH).toInt() + 1
        val m = Matrix()
        // 화면 배율보다 같거나 높은 해상도 단계를 고름 (없으면 최고 단계)
        val lv = TS_LEVELS.indexOfFirst { it >= scale * 0.98f }.let { if (it < 0) TS_LEVELS.size - 1 else it }
        wantLevel = lv
        for (cy in floor(by0 / CH).toInt().coerceAtLeast(0)..floor(by1 / CH).toInt().coerceAtMost(maxR)) {
            for (cx in floor(bx0 / CH).toInt().coerceAtLeast(0)..floor(bx1 / CH).toInt().coerceAtMost(maxC)) {
                var b = chunkCache.get(key(cx, cy, lv))
                var ts = TS_LEVELS[lv]
                if (b == null) {
                    requestChunk(cx, cy, lv)
                    // 새 단계가 그려지기 전엔 다른 단계 그림을 임시로 늘려 씀
                    for (o in TS_LEVELS.indices.sortedByDescending { it }) {
                        val alt = chunkCache.get(key(cx, cy, o)) ?: continue
                        b = alt; ts = TS_LEVELS[o]; break
                    }
                    if (b == null) continue
                }
                m.setScale(scale / ts, scale / ts)
                m.postTranslate(cx * CH * scale + camX, cy * CH * scale + camY)
                canvas.drawBitmap(b, m, bmpPaint)
            }
        }
    }

    /** 원작의 회색 돌길 */
    private fun drawCobbles(c: Canvas, x: Int, y: Int, rnd: Random) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        for (i in 0 until 3) for (j in 0 until 3) {
            val px = x + (i + 0.5f) / 3f; val py = y + (j + 0.5f) / 3f
            val cx = bx(px, py); val cy = by(px, py)
            val shade = 0.86f + rnd.nextFloat() * 0.22f
            p.color = mul(Color.rgb(176, 172, 156), shade)
            c.drawRoundRect(RectF(cx - 8.5f, cy - 4f, cx + 8.5f, cy + 4f), 3f, 3f, p)
        }
        // 길가 테두리 (풀과 닿는 쪽)
        p.style = Paint.Style.STROKE; p.strokeWidth = 2.2f; p.color = Color.rgb(116, 110, 96)
        fun side(nx: Int, ny: Int) = Data.tile(nx, ny).let { it != Terrain.PATH && it != Terrain.BRIDGE }
        val xf = x.toFloat(); val yf = y.toFloat()
        if (side(x, y - 1)) c.drawLine(bx(xf, yf), by(xf, yf), bx(xf + 1, yf), by(xf + 1, yf), p)
        if (side(x, y + 1)) c.drawLine(bx(xf, yf + 1), by(xf, yf + 1), bx(xf + 1, yf + 1), by(xf + 1, yf + 1), p)
        if (side(x - 1, y)) c.drawLine(bx(xf, yf), by(xf, yf), bx(xf, yf + 1), by(xf, yf + 1), p)
        if (side(x + 1, y)) c.drawLine(bx(xf + 1, yf), by(xf + 1, yf), bx(xf + 1, yf + 1), by(xf + 1, yf + 1), p)
    }

    private fun drawBridge(c: Canvas, x: Int, y: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val horizontal = Data.tile(x - 1, y) == Terrain.PATH || Data.tile(x + 1, y) == Terrain.PATH ||
                Data.tile(x - 1, y) == Terrain.BRIDGE || Data.tile(x + 1, y) == Terrain.BRIDGE
        val lift = 5f
        p.color = Color.rgb(150, 100, 56)
        if (horizontal) tdiamond(c, x.toFloat(), y + 0.15f, 1f, 0.7f, p, lift) else tdiamond(c, x + 0.15f, y.toFloat(), 0.7f, 1f, p, lift)
        p.style = Paint.Style.STROKE; p.strokeWidth = 1.4f; p.color = Color.rgb(100, 64, 32)
        for (k in 1..5) {
            val f = k / 6f
            if (horizontal) c.drawLine(bx(x + f, y + 0.15f), by(x + f, y + 0.15f) - lift, bx(x + f, y + 0.85f), by(x + f, y + 0.85f) - lift, p)
            else c.drawLine(bx(x + 0.15f, y + f), by(x + 0.15f, y + f) - lift, bx(x + 0.85f, y + f), by(x + 0.85f, y + f) - lift, p)
        }
        // 난간
        p.strokeWidth = 2.6f; p.color = Color.rgb(110, 70, 36)
        if (horizontal) {
            c.drawLine(bx(x.toFloat(), y + 0.15f), by(x.toFloat(), y + 0.15f) - lift - 9, bx(x + 1f, y + 0.15f), by(x + 1f, y + 0.15f) - lift - 9, p)
            c.drawLine(bx(x.toFloat(), y + 0.85f), by(x.toFloat(), y + 0.85f) - lift - 9, bx(x + 1f, y + 0.85f), by(x + 1f, y + 0.85f) - lift - 9, p)
        } else {
            c.drawLine(bx(x + 0.15f, y.toFloat()), by(x + 0.15f, y.toFloat()) - lift - 9, bx(x + 0.15f, y + 1f), by(x + 0.15f, y + 1f) - lift - 9, p)
            c.drawLine(bx(x + 0.85f, y.toFloat()), by(x + 0.85f, y.toFloat()) - lift - 9, bx(x + 0.85f, y + 1f), by(x + 0.85f, y + 1f) - lift - 9, p)
        }
    }

    /** 원작의 갈색 바위 덩어리 */
    private fun drawBoulder(c: Canvas, cx: Float, cy: Float, size: Float, h: Float) {
        val variant = 1 + (h * 5.99f).toInt()
        Sprites.get("terrain/rock_$variant")?.let { sp ->
            val w = size * 2.6f
            val hh = w * sp.height / sp.width
            c.drawBitmap(sp, null, RectF(cx - w / 2, cy + size * 0.35f - hh, cx + w / 2, cy + size * 0.35f), Paint(Paint.FILTER_BITMAP_FLAG))
            return
        }
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val base = mix(Color.rgb(176, 138, 92), Color.rgb(150, 140, 120), h)
        p.color = Color.argb(70, 0, 0, 0)
        c.drawOval(RectF(cx - size, cy - size * 0.3f, cx + size, cy + size * 0.35f), p)
        val r = RectF(cx - size * 0.95f, cy - size * 1.35f, cx + size * 0.95f, cy + size * 0.15f)
        p.color = mul(base, 0.72f)
        c.drawOval(r, p)
        p.color = base
        c.drawOval(RectF(r.left + size * 0.08f, r.top, r.right - size * 0.18f, r.bottom - size * 0.25f), p)
        p.color = mul(base, 1.18f)
        c.drawOval(RectF(r.left + size * 0.3f, r.top + size * 0.12f, r.centerX() + size * 0.2f, r.centerY() - size * 0.1f), p)
        p.style = Paint.Style.STROKE; p.strokeWidth = 1.3f; p.color = mul(base, 0.5f)
        c.drawOval(r, p)
        c.drawLine(cx - size * 0.2f, cy - size * 0.7f, cx + size * 0.1f, cy - size * 0.35f, p)
    }

    // =====================================================
    // 그리기
    // =====================================================
    override fun onDraw(canvas: Canvas) {
        if (!staticReady) prepareStatic()
        val sig = game.areas.joinToString { "${it.x0},${it.y0},${it.x1},${it.y1}" }
        if (sig != terrainSig) { terrainSig = sig; resetTerrain() }
        // 멀리보기 숲 그림은 나무가 베이면 가끔 다시 그림
        if (game.obstacles.size != overviewObstacles && System.currentTimeMillis() - overviewAt > 8000) requestOverview()
        val overviewMode = scale < baseScale * 0.42f
        if (!centered && width > 0) {
            game.buildings.firstOrNull { it.type == "main" }?.let { centerOn(it.x + 2f, it.y + 2f) }
            centered = true
        }
        val now = System.currentTimeMillis()
        val dt = if (lastFrame == 0L) 0f else ((now - lastFrame) / 1000f).coerceAtMost(0.2f)
        lastFrame = now
        nowSec = now / 1000.0

        drawTerrain(canvas, overviewMode)

        // 물 반짝임
        stroke.color = Color.argb(150, 255, 255, 255); stroke.strokeWidth = 1.6f * density
        if (!overviewMode) for (s in shimmer) {
            val ph = sin(nowSec * 1.6 + s[0] * 0.7 + s[1] * 1.3).toFloat()
            if (ph < 0.55f) continue
            val cx = sx(s[0] + 0.5f, s[1] + 0.5f); val cy = sy(s[0] + 0.5f, s[1] + 0.5f)
            if (cx < -20 || cx > width + 20 || cy < -20 || cy > height + 20) continue
            val l = L(8f) * (ph - 0.5f) * 2f
            canvas.drawLine(cx - l, cy, cx + l, cy, stroke)
        }

        updateWalkers(dt)

        hits.clear()
        val items = ArrayList<DrawItem>()
        val mL = -L(160f); val mR = width + L(160f); val mT = -L(60f); val mB = height + L(260f)
        if (!overviewMode) for (o in game.obstacles) {
            val gx = sx(o.x + o.def.w / 2f, o.y + o.def.h / 2f); val gy = sy(o.x + o.def.w / 2f, o.y + o.def.h / 2f)
            if (gx < mL || gx > mR || gy < mT || gy > mB) continue
            items += DrawItem((o.x + o.def.w + o.y + o.def.h).toFloat() - 0.02f) { drawObstacle(canvas, o) }
        }
        for (b in game.buildings) items += DrawItem((b.x + b.def.w + b.y + b.def.h).toFloat()) { drawBuilding(canvas, b) }
        if (!overviewMode) for (w in walkers) items += DrawItem(w.x + w.y + 0.6f) { drawWalker(canvas, w) }
        items.sortBy { it.key }
        items.forEach { it.draw() }

        ghost?.let { drawGhost(canvas, it) }
        drawClouds(canvas)
    }

    // =====================================================
    // 건물
    // =====================================================
    private fun drawBuilding(canvas: Canvas, b: BuildingInst) {
        val d = b.def
        val x = b.x.toFloat(); val y = b.y.toFloat()
        val w = d.w.toFloat(); val h = d.h.toFloat()
        val constructing = b.state == "construct"

        val sprite = if (d.id == "patch" && !constructing) patchSprite(b) else Sprites.building(d.id, b.level, constructing)
        val fw = sx(x + w, y) - sx(x, y + h)
        if (sprite != null) {
            val shp = fw * sprite.height / sprite.width
            val cxp = (sx(x, y + h) + sx(x + w, y)) / 2f
            canvas.drawBitmap(sprite, null, RectF(cxp - fw / 2f, sy(x + w, y + h) - shp, cxp + fw / 2f, sy(x + w, y + h)), bmpPaint)
        } else {
            val prog = if (constructing) ((game.clock - b.jobStart) / (b.jobEnd - b.jobStart).coerceAtLeast(0.001)).toFloat().coerceIn(0f, 1f) else 1f
            drawBuildingArt(canvas, d, x, y, max(1, b.level), constructing, prog, b)
        }
        // 터치 영역
        val top = sy(x, y) - L(30f + 18f * min(w, h))
        hits += Hit(RectF(sx(x, y + h), top, sx(x + w, y), sy(x + w, y + h)), b, null)

        val cx = sx(x + w / 2f, y + h / 2f)
        val topY = sy(x + w / 2f, y + h / 2f) - L(30f + 18f * min(w, h))
        when (b.state) {
            "construct", "upgrade", "deal" -> drawProgress(canvas, cx, topY, b.jobStart, b.jobEnd)
            "ready" -> drawBubble(canvas, cx, topY, game.currentDeal(b)?.emoji ?: "✅")
            else -> if (game.taxReady(b)) drawBubble(canvas, cx, topY, "🪙")
        }
    }

    // ---------- 아이소 도형 도우미 ----------
    private fun quad(c: Canvas, x1: Float, y1: Float, x2: Float, y2: Float, x3: Float, y3: Float, x4: Float, y4: Float, col: Int) {
        path.reset(); path.moveTo(x1, y1); path.lineTo(x2, y2); path.lineTo(x3, y3); path.lineTo(x4, y4); path.close()
        fill.color = col; c.drawPath(path, fill)
    }

    private fun tri(c: Canvas, x1: Float, y1: Float, x2: Float, y2: Float, x3: Float, y3: Float, col: Int) {
        path.reset(); path.moveTo(x1, y1); path.lineTo(x2, y2); path.lineTo(x3, y3); path.close()
        fill.color = col; c.drawPath(path, fill)
    }

    /** 바닥 (x0,y0)-(x1,y1), 높이 h 픽셀(이미 scale 적용), base 만큼 떠 있음 */
    private fun box(c: Canvas, x0: Float, y0: Float, x1: Float, y1: Float, h: Float, col: Int, base: Float = 0f, topCol: Int? = null) {
        quad(c, sx(x0, y1), sy(x0, y1) - base, sx(x1, y1), sy(x1, y1) - base, sx(x1, y1), sy(x1, y1) - base - h, sx(x0, y1), sy(x0, y1) - base - h, mul(col, 0.8f))
        quad(c, sx(x1, y0), sy(x1, y0) - base, sx(x1, y1), sy(x1, y1) - base, sx(x1, y1), sy(x1, y1) - base - h, sx(x1, y0), sy(x1, y0) - base - h, col)
        quad(c, sx(x0, y0), sy(x0, y0) - base - h, sx(x1, y0), sy(x1, y0) - base - h, sx(x1, y1), sy(x1, y1) - base - h, sx(x0, y1), sy(x0, y1) - base - h, topCol ?: mul(col, 1.12f))
    }

    private fun pyramidRoof(c: Canvas, x0: Float, y0: Float, x1: Float, y1: Float, base: Float, h: Float, col: Int, stripes: Int? = null) {
        val o = 0.12f
        val ax = (x0 + x1) / 2f; val ay = (y0 + y1) / 2f
        val apx = sx(ax, ay); val apy = sy(ax, ay) - base - h
        val lX = sx(x0 - o, y1 + o); val lY = sy(x0 - o, y1 + o) - base
        val bX = sx(x1 + o, y1 + o); val bY = sy(x1 + o, y1 + o) - base
        val rX = sx(x1 + o, y0 - o); val rY = sy(x1 + o, y0 - o) - base
        tri(c, lX, lY, bX, bY, apx, apy, mul(col, 0.84f))
        tri(c, bX, bY, rX, rY, apx, apy, mul(col, 1.06f))
        if (stripes != null) {
            for (k in 0 until 6 step 2) {
                val f0 = k / 6f; val f1 = (k + 1) / 6f
                tri(c, lX + (bX - lX) * f0, lY + (bY - lY) * f0, lX + (bX - lX) * f1, lY + (bY - lY) * f1, apx, apy, mul(stripes, 0.88f))
                tri(c, bX + (rX - bX) * f0, bY + (rY - bY) * f0, bX + (rX - bX) * f1, bY + (rY - bY) * f1, apx, apy, stripes)
            }
        } else {
            stroke.color = mul(col, 0.66f); stroke.strokeWidth = L(1f)
            for (i in 1..3) {
                val f = i / 4f
                c.drawLine(lX + (apx - lX) * f, lY + (apy - lY) * f, bX + (apx - bX) * f, bY + (apy - bY) * f, stroke)
                c.drawLine(bX + (apx - bX) * f, bY + (apy - bY) * f, rX + (apx - rX) * f, rY + (apy - rY) * f, stroke)
            }
        }
        stroke.color = mul(col, 0.55f); stroke.strokeWidth = L(1.4f)
        c.drawLine(bX, bY, apx, apy, stroke)
    }

    /** 맞배지붕 (용마루가 x 방향) */
    private fun gableRoof(c: Canvas, x0: Float, y0: Float, x1: Float, y1: Float, base: Float, h: Float, col: Int, lines: Boolean = true) {
        val o = 0.12f
        val ym = (y0 + y1) / 2f
        val fx0 = x0 - o; val fx1 = x1 + o
        // 앞쪽 경사면
        quad(c, sx(fx0, y1 + o), sy(fx0, y1 + o) - base, sx(fx1, y1 + o), sy(fx1, y1 + o) - base,
            sx(fx1, ym), sy(fx1, ym) - base - h, sx(fx0, ym), sy(fx0, ym) - base - h, mul(col, 0.9f))
        // 박공 (오른쪽 삼각형 벽)
        tri(c, sx(x1, y0), sy(x1, y0) - base, sx(x1, y1), sy(x1, y1) - base, sx(x1, ym), sy(x1, ym) - base - h, mul(Color.rgb(176, 128, 76), 1f))
        // 오른쪽 처마 (뒷 경사면 끝)
        quad(c, sx(fx1, ym), sy(fx1, ym) - base - h, sx(fx1, y0 - o), sy(fx1, y0 - o) - base,
            sx(x1, y0 - o), sy(x1, y0 - o) - base, sx(x1, ym), sy(x1, ym) - base - h, mul(col, 1.1f))
        if (lines) {
            stroke.color = mul(col, 0.66f); stroke.strokeWidth = L(1f)
            for (i in 1..4) {
                val f = i / 5f
                val px0 = fx0; val px1 = fx1
                val yy = y1 + o + (ym - y1 - o) * f
                val lift = base + h * f
                c.drawLine(sx(px0, yy), sy(px0, yy) - lift, sx(px1, yy), sy(px1, yy) - lift, stroke)
            }
        }
        stroke.color = mul(col, 0.5f); stroke.strokeWidth = L(1.8f)
        c.drawLine(sx(fx0, ym), sy(fx0, ym) - base - h, sx(fx1, ym), sy(fx1, ym) - base - h, stroke)
    }

    /** 원기둥 (둥근 오두막 벽) */
    private fun cylinder(c: Canvas, cx: Float, cy: Float, rx: Float, ry: Float, h: Float, col: Int) {
        fill.color = mul(col, 0.82f)
        c.drawRect(cx - rx, cy - h, cx + rx, cy, fill)
        c.drawOval(RectF(cx - rx, cy - ry, cx + rx, cy + ry), fill)
        fill.color = col
        c.drawRect(cx - rx * 0.1f, cy - h, cx + rx, cy, fill)
        c.drawOval(RectF(cx - rx * 0.1f, cy - ry * 0.95f, cx + rx, cy + ry), fill)
        fill.color = mul(col, 1.1f)
        c.drawOval(RectF(cx - rx, cy - h - ry, cx + rx, cy - h + ry), fill)
    }

    private fun cone(c: Canvas, cx: Float, cy: Float, rx: Float, ry: Float, h: Float, col: Int) {
        fill.color = mul(col, 0.8f)
        c.drawOval(RectF(cx - rx, cy - ry, cx + rx, cy + ry), fill)
        tri(c, cx - rx, cy, cx, cy - h, cx, cy + ry, mul(col, 0.86f))
        tri(c, cx, cy + ry, cx, cy - h, cx + rx, cy, mul(col, 1.08f))
        stroke.color = mul(col, 0.62f); stroke.strokeWidth = L(1f)
        for (i in 1..3) {
            val f = i / 4f
            val yy = cy + (cy - h - cy) * f
            val rr = rx * (1 - f)
            c.drawArc(RectF(cx - rr, yy - ry * (1 - f), cx + rr, yy + ry * (1 - f)), 0f, 180f, false, stroke)
        }
    }

    private fun door(c: Canvas, x: Float, y: Float, w: Float, h: Float, alongX: Boolean = true) {
        fill.color = Color.rgb(70, 44, 24)
        if (alongX) quad(c, sx(x - w, y), sy(x - w, y), sx(x + w, y), sy(x + w, y), sx(x + w, y), sy(x + w, y) - h, sx(x - w, y), sy(x - w, y) - h, Color.rgb(70, 44, 24))
        else quad(c, sx(x, y - w), sy(x, y - w), sx(x, y + w), sy(x, y + w), sx(x, y + w), sy(x, y + w) - h, sx(x, y - w), sy(x, y - w) - h, Color.rgb(70, 44, 24))
    }

    private fun groundShadow(c: Canvas, x: Float, y: Float, w: Float, h: Float) {
        fill.color = Color.argb(60, 0, 0, 0)
        path.reset()
        path.moveTo(sx(x + 0.1f, y + 0.1f) + L(6f), sy(x + 0.1f, y + 0.1f) + L(3f))
        path.lineTo(sx(x + w, y + 0.1f) + L(6f), sy(x + w, y + 0.1f) + L(3f))
        path.lineTo(sx(x + w, y + h) + L(6f), sy(x + w, y + h) + L(3f))
        path.lineTo(sx(x + 0.1f, y + h) + L(6f), sy(x + 0.1f, y + h) + L(3f))
        path.close()
        c.drawPath(path, fill)
    }

    /** 건물마다 특징 있는 임시 그림 */
    private fun drawBuildingArt(c: Canvas, d: BuildingDef, x: Float, y: Float, level: Int, constructing: Boolean, prog: Float, b: BuildingInst?) {
        val w = d.w.toFloat(); val h = d.h.toFloat()
        groundShadow(c, x, y, w, h)
        // 흙 마당
        fill.color = Color.rgb(186, 152, 102)
        path.reset()
        path.moveTo(sx(x + 0.05f, y + 0.05f), sy(x + 0.05f, y + 0.05f)); path.lineTo(sx(x + w - 0.05f, y + 0.05f), sy(x + w - 0.05f, y + 0.05f))
        path.lineTo(sx(x + w - 0.05f, y + h - 0.05f), sy(x + w - 0.05f, y + h - 0.05f)); path.lineTo(sx(x + 0.05f, y + h - 0.05f), sy(x + 0.05f, y + h - 0.05f)); path.close()
        c.drawPath(path, fill)

        if (constructing) { drawConstruction(c, x, y, w, h, prog); return }

        val cx = sx(x + w / 2f, y + h / 2f); val cy = sy(x + w / 2f, y + h / 2f)
        when (d.id) {
            "hut" -> {
                // 둥근 흙벽 + 원뿔 초가지붕
                val r = L(22f + level * 1.5f)
                val wallH = L(15f + level)
                cylinder(c, cx, cy + L(4f), r, r * 0.5f, wallH, Color.rgb(196, 150, 96))
                fill.color = Color.rgb(70, 44, 24)
                c.drawRoundRect(RectF(cx + r * 0.15f, cy + L(4f) - wallH * 0.75f, cx + r * 0.45f, cy + L(4f) + r * 0.3f), L(3f), L(3f), fill)
                cone(c, cx, cy + L(4f) - wallH, r * 1.25f, r * 0.62f, L(26f + level * 2f), Color.rgb(222, 182, 88))
                if (level >= 2) for (k in 0 until 6) { // 울타리 말뚝
                    val a = Math.PI * (0.1 + k * 0.16)
                    val px = cx + (cos(a) * r * 1.5f).toFloat(); val py = cy + (sin(a) * r * 0.75f).toFloat() + L(6f)
                    stroke.color = Color.rgb(120, 80, 40); stroke.strokeWidth = L(2.2f)
                    c.drawLine(px, py, px, py - L(8f), stroke)
                }
                if (level >= 3) { // 그릇과 장작
                    fill.color = Color.rgb(150, 90, 50)
                    c.drawOval(RectF(cx - r * 1.3f, cy + L(6f), cx - r * 0.9f, cy + L(10f)), fill)
                }
                if (level >= 4) { // 꼭대기 깃털
                    stroke.color = Color.rgb(200, 50, 40); stroke.strokeWidth = L(2.5f)
                    val ty = cy + L(4f) - wallH - L(26f + level * 2f)
                    c.drawLine(cx, ty, cx + L(6f), ty - L(9f), stroke)
                }
            }
            "nice_hut" -> {
                val i = 0.25f
                val wallH = L(22f)
                box(c, x + i, y + i, x + w - i, y + h - i, wallH, Color.rgb(184, 128, 76))
                stroke.color = Color.rgb(140, 92, 50); stroke.strokeWidth = L(1f)
                for (k in 1..5) { // 판자 줄
                    val px = x + i + (w - 2 * i) * k / 6f
                    c.drawLine(sx(px, y + h - i), sy(px, y + h - i), sx(px, y + h - i), sy(px, y + h - i) - wallH, stroke)
                }
                door(c, x + w / 2f, y + h - i, 0.18f, wallH * 0.7f)
                // 창문
                fill.color = Color.rgb(250, 220, 120)
                val wx = x + w - i; val wy = y + h / 2f
                quad(c, sx(wx, wy - 0.15f), sy(wx, wy - 0.15f) - wallH * 0.45f, sx(wx, wy + 0.15f), sy(wx, wy + 0.15f) - wallH * 0.45f,
                    sx(wx, wy + 0.15f), sy(wx, wy + 0.15f) - wallH * 0.8f, sx(wx, wy - 0.15f), sy(wx, wy - 0.15f) - wallH * 0.8f, Color.rgb(250, 220, 120))
                pyramidRoof(c, x + i, y + i, x + w - i, y + h - i, wallH, L(30f), Color.rgb(206, 156, 64))
                // 굴뚝
                box(c, x + i + 0.2f, y + i + 0.2f, x + i + 0.45f, y + i + 0.45f, L(14f), Color.rgb(140, 130, 120), wallH + L(14f))
                if (level >= 2) { // 화분
                    fill.color = Color.rgb(230, 80, 120)
                    c.drawCircle(sx(x + w - 0.15f, y + h - 0.6f), sy(x + w - 0.15f, y + h - 0.6f) - L(3f), L(3.5f), fill)
                }
            }
            "main" -> {
                // 돌 기단 + 큰 목조 회관 + 맞배 초가 + 토템
                box(c, x + 0.3f, y + 0.3f, x + w - 0.3f, y + h - 0.3f, L(8f), Color.rgb(150, 144, 130))
                box(c, x + 0.6f, y + 0.6f, x + w - 0.6f, y + h - 0.6f, L(30f), Color.rgb(176, 120, 70), L(8f))
                door(c, x + w / 2f, y + h - 0.6f, 0.35f, L(8f) + L(24f))
                gableRoof(c, x + 0.6f, y + 0.6f, x + w - 0.6f, y + h - 0.6f, L(38f), L(40f), Color.rgb(214, 170, 70))
                // 토템 기둥
                val tx = sx(x + 0.45f, y + h - 0.45f); val ty = sy(x + 0.45f, y + h - 0.45f)
                val cols = listOf(Color.rgb(200, 70, 50), Color.rgb(60, 140, 160), Color.rgb(230, 180, 60), Color.rgb(120, 80, 160))
                for (k in 0 until 4) {
                    fill.color = cols[k]
                    c.drawRoundRect(RectF(tx - L(6f), ty - L(12f) * (k + 1), tx + L(6f), ty - L(12f) * k), L(2f), L(2f), fill)
                    fill.color = Color.WHITE
                    c.drawCircle(tx - L(2.5f), ty - L(12f) * k - L(8f), L(1.5f), fill)
                    c.drawCircle(tx + L(2.5f), ty - L(12f) * k - L(8f), L(1.5f), fill)
                }
                // 횃불
                for (px in listOf(x + w - 0.4f)) {
                    val fx = sx(px, y + h - 0.4f); val fy = sy(px, y + h - 0.4f)
                    stroke.color = Color.rgb(90, 60, 30); stroke.strokeWidth = L(2.5f)
                    c.drawLine(fx, fy, fx, fy - L(20f), stroke)
                    fill.color = Color.rgb(255, 160, 40)
                    val fl = (sin(nowSec * 9) * 1.5).toFloat()
                    c.drawOval(RectF(fx - L(4f), fy - L(28f) + fl, fx + L(4f), fy - L(19f)), fill)
                }
            }
            "patch" -> drawPatch(c, x, y, w, h, b)
            "forester" -> {
                val i = 0.3f
                val wallH = L(20f)
                box(c, x + i, y + i, x + w - i, y + h - i, wallH, Color.rgb(140, 92, 50))
                stroke.color = Color.rgb(96, 60, 30); stroke.strokeWidth = L(1.6f)
                for (k in 1..4) { // 통나무 결
                    val lift = wallH * k / 5f
                    c.drawLine(sx(x + i, y + h - i), sy(x + i, y + h - i) - lift, sx(x + w - i, y + h - i), sy(x + w - i, y + h - i) - lift, stroke)
                    c.drawLine(sx(x + w - i, y + i), sy(x + w - i, y + i) - lift, sx(x + w - i, y + h - i), sy(x + w - i, y + h - i) - lift, stroke)
                }
                door(c, x + w / 2f, y + h - i, 0.16f, wallH * 0.75f)
                gableRoof(c, x + i, y + i, x + w - i, y + h - i, wallH, L(22f), Color.rgb(110, 140, 64))
                // 장작더미
                val lx = sx(x + w - 0.15f, y + h - 0.35f); val ly = sy(x + w - 0.15f, y + h - 0.35f)
                for (k in 0 until 3) for (j in 0..(2 - k)) {
                    fill.color = Color.rgb(150, 100, 56)
                    val px = lx - L(10f) + j * L(7f) + k * L(3.5f); val py = ly - k * L(6f)
                    c.drawCircle(px, py, L(3.6f), fill)
                    fill.color = Color.rgb(222, 184, 130)
                    c.drawCircle(px, py, L(2.2f), fill)
                }
            }
            "ancient_bar" -> {
                val i = 0.3f
                val wallH = L(18f)
                box(c, x + i, y + i, x + w - i, y + h - i, wallH * 0.45f, Color.rgb(150, 100, 56)) // 계산대
                stroke.color = Color.rgb(110, 70, 36); stroke.strokeWidth = L(2.4f)
                for ((px, py) in listOf(x + i to y + h - i, x + w - i to y + h - i, x + w - i to y + i)) {
                    c.drawLine(sx(px, py), sy(px, py), sx(px, py), sy(px, py) - wallH - L(6f), stroke)
                }
                pyramidRoof(c, x + i, y + i, x + w - i, y + h - i, wallH + L(6f), L(22f), Color.rgb(220, 70, 60), Color.rgb(250, 240, 220))
                // 술통
                for (k in 0 until 2) {
                    val bxp = sx(x + 0.25f + k * 0.35f, y + h - 0.1f); val byp = sy(x + 0.25f + k * 0.35f, y + h - 0.1f)
                    cylinder(c, bxp, byp, L(5f), L(2.5f), L(9f), Color.rgb(150, 96, 50))
                }
                fill.color = Color.rgb(255, 210, 80)
                c.drawCircle(cx, cy - wallH * 0.5f, L(3f), fill)
            }
            "warehouse" -> {
                val i = 0.3f
                val wallH = L(34f)
                box(c, x + i, y + i, x + w - i, y + h - i, wallH, Color.rgb(150, 100, 56))
                stroke.color = Color.rgb(110, 70, 36); stroke.strokeWidth = L(1.2f)
                for (k in 1..7) {
                    val px = x + i + (w - 2 * i) * k / 8f
                    c.drawLine(sx(px, y + h - i), sy(px, y + h - i), sx(px, y + h - i), sy(px, y + h - i) - wallH, stroke)
                }
                door(c, x + w / 2f, y + h - i, 0.45f, wallH * 0.7f)
                stroke.color = Color.rgb(230, 210, 170); stroke.strokeWidth = L(1.6f)
                c.drawLine(sx(x + w / 2f - 0.45f, y + h - i), sy(x + w / 2f - 0.45f, y + h - i) - wallH * 0.7f, sx(x + w / 2f + 0.45f, y + h - i), sy(x + w / 2f + 0.45f, y + h - i), stroke)
                gableRoof(c, x + i, y + i, x + w - i, y + h - i, wallH, L(30f), Color.rgb(120, 76, 40))
                // 상자·자루
                box(c, x + w - 0.55f, y + h - 0.6f, x + w - 0.1f, y + h - 0.15f, L(10f), Color.rgb(196, 150, 90))
                fill.color = Color.rgb(220, 200, 150)
                c.drawOval(RectF(sx(x + 0.3f, y + h - 0.1f) - L(6f), sy(x + 0.3f, y + h - 0.1f) - L(10f), sx(x + 0.3f, y + h - 0.1f) + L(6f), sy(x + 0.3f, y + h - 0.1f)), fill)
            }
            "cauldron" -> {
                // 돌 화덕 + 검은 솥 + 불 + 김
                fill.color = Color.rgb(130, 126, 120)
                for (k in 0 until 3) {
                    val a = Math.PI * 2 * k / 3
                    c.drawCircle(cx + (cos(a) * L(9f)).toFloat(), cy + (sin(a) * L(4f)).toFloat(), L(4f), fill)
                }
                val fl = (sin(nowSec * 10) * 1.5).toFloat()
                fill.color = Color.rgb(255, 140, 30)
                c.drawOval(RectF(cx - L(6f), cy - L(10f) + fl, cx + L(6f), cy + L(2f)), fill)
                fill.color = Color.rgb(50, 46, 44)
                c.drawOval(RectF(cx - L(12f), cy - L(20f), cx + L(12f), cy - L(4f)), fill)
                fill.color = Color.rgb(90, 140, 60)
                c.drawOval(RectF(cx - L(10f), cy - L(21f), cx + L(10f), cy - L(15f)), fill)
                fill.color = Color.argb(110, 255, 255, 255)
                val st = ((nowSec * 0.8) % 1.0).toFloat()
                c.drawCircle(cx + L(3f) * st, cy - L(26f) - L(14f) * st, L(4f) + L(3f) * st, fill)
            }
            "cafeteria" -> {
                val i = 0.25f
                stroke.color = Color.rgb(110, 70, 36); stroke.strokeWidth = L(2.4f)
                for ((px, py) in listOf(x + i to y + h - i, x + w - i to y + h - i, x + w - i to y + i, x + i to y + i)) {
                    c.drawLine(sx(px, py), sy(px, py), sx(px, py), sy(px, py) - L(24f), stroke)
                }
                // 탁자와 의자
                box(c, x + 0.7f, y + 0.7f, x + w - 0.7f, y + h - 0.7f, L(7f), Color.rgb(170, 116, 64))
                fill.color = Color.rgb(230, 230, 220)
                c.drawCircle(cx, cy - L(9f), L(3f), fill)
                pyramidRoof(c, x + i, y + i, x + w - i, y + h - i, L(24f), L(20f), Color.rgb(240, 196, 60), Color.rgb(250, 240, 200))
            }
            else -> {
                val i = 0.25f
                val wallH = L(18f)
                box(c, x + i, y + i, x + w - i, y + h - i, wallH, Color.rgb(176, 130, 80))
                door(c, x + w / 2f, y + h - i, 0.15f, wallH * 0.7f)
                pyramidRoof(c, x + i, y + i, x + w - i, y + h - i, wallH, L(22f), d.color)
            }
        }
    }

    /** 텃밭: 심은 작물과 자란 정도에 맞는 그림 (buildings/patch_<작물>_<1~3>) */
    private fun patchSprite(b: BuildingInst): Bitmap? {
        val crop = b.dealId
        if (crop == null || (b.state != "deal" && b.state != "ready")) return Sprites.get("buildings/patch_empty")
        val p = if (b.state == "ready") 1f else ((game.clock - b.jobStart) / (b.jobEnd - b.jobStart).coerceAtLeast(0.001)).toFloat()
        val stage = when { p < 0.34f -> 1; p < 0.67f -> 2; else -> 3 }
        return Sprites.get("buildings/patch_${crop}_$stage") ?: Sprites.get("buildings/patch_empty")
    }

    private fun drawPatch(c: Canvas, x: Float, y: Float, w: Float, h: Float, b: BuildingInst?) {
        fill.color = Color.rgb(140, 96, 56)
        path.reset()
        path.moveTo(sx(x + 0.12f, y + 0.12f), sy(x + 0.12f, y + 0.12f)); path.lineTo(sx(x + w - 0.12f, y + 0.12f), sy(x + w - 0.12f, y + 0.12f))
        path.lineTo(sx(x + w - 0.12f, y + h - 0.12f), sy(x + w - 0.12f, y + h - 0.12f)); path.lineTo(sx(x + 0.12f, y + h - 0.12f), sy(x + 0.12f, y + h - 0.12f)); path.close()
        c.drawPath(path, fill)
        stroke.color = Color.rgb(104, 68, 38); stroke.strokeWidth = L(2.2f)
        for (k in 1..5) {
            val yy = y + h * k / 6f
            c.drawLine(sx(x + 0.18f, yy), sy(x + 0.18f, yy), sx(x + w - 0.18f, yy), sy(x + w - 0.18f, yy), stroke)
        }
        // 나무 울타리
        stroke.color = Color.rgb(150, 104, 60); stroke.strokeWidth = L(1.6f)
        c.drawLine(sx(x + 0.05f, y + h - 0.05f), sy(x + 0.05f, y + h - 0.05f) - L(5f), sx(x + w - 0.05f, y + h - 0.05f), sy(x + w - 0.05f, y + h - 0.05f) - L(5f), stroke)
        c.drawLine(sx(x + w - 0.05f, y + 0.05f), sy(x + w - 0.05f, y + 0.05f) - L(5f), sx(x + w - 0.05f, y + h - 0.05f), sy(x + w - 0.05f, y + h - 0.05f) - L(5f), stroke)

        val growing = b != null && (b.state == "deal" || b.state == "ready")
        if (!growing || b == null) return
        val p = if (b.state == "ready") 1f else ((game.clock - b.jobStart) / (b.jobEnd - b.jobStart).coerceAtLeast(0.001)).toFloat().coerceIn(0f, 1f)
        val crop = b.dealId ?: "watermelon"
        for (i in 0 until 3) for (j in 0 until 3) {
            val px = x + w * (i + 0.5f) / 3f; val py = y + h * (j + 0.5f) / 3f
            val gx = sx(px, py); val gy = sy(px, py)
            val s = L(2f + 6f * p)
            // 잎
            fill.color = Color.rgb(70, 150, 50)
            c.drawOval(RectF(gx - s, gy - s * 0.9f, gx + s, gy + s * 0.2f), fill)
            if (p > 0.5f) {
                val col = when (crop) {
                    "pumpkin" -> Color.rgb(240, 140, 30)
                    "corn" -> Color.rgb(250, 210, 60)
                    "wheat" -> Color.rgb(226, 190, 100)
                    else -> Color.rgb(60, 140, 60)
                }
                fill.color = col
                val fr = s * 0.75f * (p - 0.3f)
                c.drawOval(RectF(gx - fr, gy - fr * 1.1f, gx + fr, gy + fr * 0.3f), fill)
                if (crop == "watermelon") {
                    stroke.color = Color.rgb(30, 90, 30); stroke.strokeWidth = L(0.8f)
                    c.drawLine(gx - fr * 0.6f, gy - fr * 0.4f, gx + fr * 0.6f, gy - fr * 0.4f, stroke)
                }
            }
        }
    }

    private fun drawConstruction(c: Canvas, x: Float, y: Float, w: Float, h: Float, prog: Float) {
        val i = 0.25f
        val wallH = L(22f) * (0.2f + 0.8f * prog)
        box(c, x + i, y + i, x + w - i, y + h - i, wallH, Color.rgb(200, 170, 120))
        stroke.color = Color.rgb(120, 82, 44); stroke.strokeWidth = L(2.4f)
        val top = L(34f)
        for ((px, py) in listOf(x + i to y + h - i, x + w - i to y + h - i, x + w - i to y + i, x + i to y + i)) {
            c.drawLine(sx(px, py), sy(px, py), sx(px, py), sy(px, py) - top, stroke)
        }
        c.drawLine(sx(x + i, y + h - i), sy(x + i, y + h - i) - top * 0.6f, sx(x + w - i, y + h - i), sy(x + w - i, y + h - i) - top * 0.6f, stroke)
        c.drawLine(sx(x + w - i, y + i), sy(x + w - i, y + i) - top * 0.6f, sx(x + w - i, y + h - i), sy(x + w - i, y + h - i) - top * 0.6f, stroke)
        c.drawLine(sx(x + i, y + h - i), sy(x + i, y + h - i), sx(x + w - i, y + h - i), sy(x + w - i, y + h - i) - top, stroke)
        // 목재 더미
        box(c, x + 0.05f, y + h - 0.45f, x + 0.5f, y + h - 0.05f, L(5f), Color.rgb(196, 150, 90))
    }

    // =====================================================
    // 나무·덤불 등 (바닥에 붙여 그림)
    // =====================================================
    private fun drawObstacle(canvas: Canvas, o: ObstacleInst) {
        val d = o.def
        val x = o.x.toFloat(); val y = o.y.toFloat()
        val gx = sx(x + d.w / 2f, y + d.h / 2f)
        val gy = sy(x + d.w / 2f, y + d.h / 2f)
        if (gx < -120 || gx > width + 120 || gy < -40 || gy > height + 160) return

        val sprite = Sprites.obstacle(d.id, o.uid, o.state == "regrow")
        var topY = gy - L(40f)
        if (sprite != null) {
            val fw = (sx(x + d.w, y) - sx(x, y + d.h)) * 1.1f
            val shp = fw * sprite.height / sprite.width
            canvas.drawBitmap(sprite, null, RectF(gx - fw / 2, gy + L(4f) - shp, gx + fw / 2, gy + L(4f)), bmpPaint)
            topY = gy - shp
        } else {
            val sway = (sin(nowSec * 1.2 + o.uid) * 0.6).toFloat()
            when (d.id) {
                "tree" -> topY = if (o.uid % 3 == 0) drawPine(canvas, gx, gy, 1f + (o.uid % 5) * 0.06f, sway)
                              else drawRoundTree(canvas, gx, gy, 1f + (o.uid % 4) * 0.07f, sway, null)
                "apple_tree" -> topY = drawRoundTree(canvas, gx, gy, 0.95f, sway, Color.rgb(220, 40, 40))
                "big_tree" -> topY = drawRoundTree(canvas, gx, gy, 1.9f, sway * 0.5f, null)
                "stump" -> { drawStump(canvas, gx, gy); topY = gy - L(14f) }
                "bush" -> { drawBush(canvas, gx, gy, null); topY = gy - L(18f) }
                "berry_bush" -> { drawBush(canvas, gx, gy, if (o.state == "regrow") null else Color.rgb(90, 70, 200)); topY = gy - L(18f) }
                "grass" -> { drawGrassTuft(canvas, gx, gy); topY = gy - L(14f) }
                "stone" -> { drawBoulderObj(canvas, gx, gy, L(11f)); topY = gy - L(18f) }
                "big_stone" -> {
                    drawBoulderObj(canvas, gx - L(10f), gy - L(4f), L(14f)); drawBoulderObj(canvas, gx + L(9f), gy, L(12f))
                    topY = gy - L(26f)
                }
                else -> { text.textSize = L(18f); canvas.drawText(d.emoji, gx, gy, text) }
            }
        }
        if (game.isUnlocked(o.x, o.y)) hits += Hit(RectF(gx - L(20f) * d.w, topY, gx + L(20f) * d.w, gy + L(6f)), null, o)
        if (o.state == "work") drawProgress(canvas, gx, topY - L(4f), o.jobStart, o.jobEnd)
    }

    private fun shadowAt(c: Canvas, gx: Float, gy: Float, r: Float) {
        fill.color = Color.argb(70, 0, 30, 0)
        c.drawOval(RectF(gx - r, gy - r * 0.38f, gx + r, gy + r * 0.38f), fill)
    }

    /** 원작의 연두색 둥근 나무. 반환값: 꼭대기 y */
    private fun drawRoundTree(c: Canvas, gx: Float, gy: Float, s: Float, sway: Float, fruit: Int?): Float {
        val k = L(s)
        shadowAt(c, gx + k * 4f, gy, k * 14f)
        fill.color = Color.rgb(120, 80, 44)
        c.drawRoundRect(RectF(gx - k * 2.6f, gy - k * 16f, gx + k * 2.6f, gy + k * 1f), k * 2f, k * 2f, fill)
        val cy = gy - k * 26f
        val sx2 = sway * k
        fill.color = Color.rgb(78, 140, 30)
        c.drawCircle(gx + sx2, cy + k * 3f, k * 14f, fill)
        fill.color = Color.rgb(132, 196, 42)
        c.drawCircle(gx + sx2 - k * 2f, cy, k * 12.5f, fill)
        fill.color = Color.rgb(190, 228, 80)
        c.drawCircle(gx + sx2 - k * 5f, cy - k * 4f, k * 6f, fill)
        if (fruit != null) {
            fill.color = fruit
            for ((ox, oy) in listOf(-6f to 2f, 5f to -3f, 2f to 7f, -2f to -8f, 8f to 5f)) c.drawCircle(gx + sx2 + ox * k, cy + oy * k, k * 2.2f, fill)
        }
        return cy - k * 14f
    }

    /** 짙은 침엽수 */
    private fun drawPine(c: Canvas, gx: Float, gy: Float, s: Float, sway: Float): Float {
        val k = L(s)
        shadowAt(c, gx + k * 3f, gy, k * 11f)
        fill.color = Color.rgb(110, 70, 40)
        c.drawRect(gx - k * 2f, gy - k * 8f, gx + k * 2f, gy + k * 1f, fill)
        val layers = listOf(Triple(30f, 12f, Color.rgb(34, 110, 70)), Triple(20f, 10f, Color.rgb(44, 130, 80)), Triple(11f, 7.5f, Color.rgb(60, 150, 92)))
        var base = gy - k * 6f
        for ((hgt, half, col) in layers) {
            val top = base - k * hgt * 0.75f
            tri(c, gx - k * half, base, gx + sway * k, top - k * 6f, gx, base + k * 2f, mul(col, 0.85f))
            tri(c, gx, base + k * 2f, gx + sway * k, top - k * 6f, gx + k * half, base, col)
            base -= k * 9f
        }
        return base - k * 10f
    }

    private fun drawStump(c: Canvas, gx: Float, gy: Float) {
        val k = L(1f)
        shadowAt(c, gx + k * 2, gy, k * 9f)
        cylinder(c, gx, gy, k * 7f, k * 3.2f, k * 7f, Color.rgb(130, 86, 46))
        fill.color = Color.rgb(222, 186, 132)
        c.drawOval(RectF(gx - k * 6f, gy - k * 10f, gx + k * 6f, gy - k * 4.2f), fill)
        stroke.color = Color.rgb(170, 120, 70); stroke.strokeWidth = k * 0.8f
        c.drawOval(RectF(gx - k * 3.5f, gy - k * 8.5f, gx + k * 3.5f, gy - k * 5.6f), stroke)
    }

    private fun drawBush(c: Canvas, gx: Float, gy: Float, berries: Int?) {
        val k = L(1f)
        shadowAt(c, gx + k * 2, gy, k * 11f)
        fill.color = Color.rgb(54, 120, 36)
        c.drawCircle(gx - k * 5f, gy - k * 6f, k * 7f, fill)
        c.drawCircle(gx + k * 5f, gy - k * 6f, k * 7f, fill)
        fill.color = Color.rgb(86, 158, 48)
        c.drawCircle(gx, gy - k * 10f, k * 8f, fill)
        fill.color = Color.rgb(130, 196, 70)
        c.drawCircle(gx - k * 3f, gy - k * 13f, k * 3.5f, fill)
        if (berries != null) {
            fill.color = berries
            for ((ox, oy) in listOf(-6f to -7f, 4f to -12f, 6f to -5f, -1f to -4f, -3f to -14f)) c.drawCircle(gx + ox * k, gy + oy * k, k * 2f, fill)
        }
    }

    private fun drawGrassTuft(c: Canvas, gx: Float, gy: Float) {
        val k = L(1f)
        stroke.strokeWidth = k * 2f
        for (i in -3..3) {
            stroke.color = if (i % 2 == 0) Color.rgb(70, 140, 40) else Color.rgb(110, 180, 60)
            c.drawLine(gx + i * k * 2f, gy, gx + i * k * 3.4f, gy - k * (10f + abs(i) * -1f + 4f), stroke)
        }
    }

    private fun drawBoulderObj(c: Canvas, gx: Float, gy: Float, size: Float) {
        fill.color = Color.argb(70, 0, 0, 0)
        c.drawOval(RectF(gx - size, gy - size * 0.3f, gx + size, gy + size * 0.3f), fill)
        val r = RectF(gx - size * 0.9f, gy - size * 1.3f, gx + size * 0.9f, gy + size * 0.1f)
        fill.color = Color.rgb(120, 118, 112); c.drawOval(r, fill)
        fill.color = Color.rgb(160, 158, 150); c.drawOval(RectF(r.left + size * 0.1f, r.top, r.right - size * 0.2f, r.bottom - size * 0.25f), fill)
        fill.color = Color.rgb(196, 194, 186); c.drawOval(RectF(r.left + size * 0.3f, r.top + size * 0.12f, r.centerX() + size * 0.15f, r.centerY() - size * 0.15f), fill)
    }

    // =====================================================
    // 주민 (길찾기로 걸어다님)
    // =====================================================
    private fun blockedBuilding(x: Int, y: Int, except: Int): Boolean {
        val b = game.buildingAt(x, y) ?: return false
        return b.uid != except
    }

    /** BFS 길찾기: 목표 타일들 중 가장 가까운 곳까지 */
    private fun findPath(sx0: Int, sy0: Int, goal: (Int, Int) -> Boolean, except: Int): ArrayList<IntArray>? {
        val nn = n
        val prev = IntArray(nn * nn) { -2 }
        val q = ArrayDeque<Int>()
        if (sx0 !in 0 until nn || sy0 !in 0 until nn) return null
        prev[sy0 * nn + sx0] = -1
        q.add(sy0 * nn + sx0)
        var found = -1
        var steps = 0
        while (q.isNotEmpty() && steps < 4000) {
            steps++
            val v = q.removeFirst()
            val x = v % nn; val y = v / nn
            if (goal(x, y)) { found = v; break }
            for ((dx, dy) in DIRS) {
                val nx = x + dx; val ny = y + dy
                if (nx !in 0 until nn || ny !in 0 until nn) continue
                val id = ny * nn + nx
                if (prev[id] != -2) continue
                if (!Terrain.walkable(Data.tile(nx, ny))) continue
                if (!goal(nx, ny)) {
                    if (blockedBuilding(nx, ny, except)) continue
                    val o = game.obstacleAt(nx, ny)
                    if (o != null && o.uid != except) continue
                }
                prev[id] = v
                q.add(id)
            }
        }
        if (found < 0) return null
        val out = ArrayList<IntArray>()
        var cur = found
        while (cur >= 0) { out.add(intArrayOf(cur % nn, cur / nn)); cur = prev[cur] }
        out.reverse()
        return out
    }

    private data class JobSite(val uid: Int, val need: Int, val x: Int, val y: Int, val w: Int, val h: Int)

    private fun activeJobs(): List<JobSite> {
        val out = ArrayList<JobSite>()
        for (b in game.buildings) if (b.state in listOf("construct", "upgrade", "deal") && b.jobWorkers > 0)
            out += JobSite(b.uid, b.jobWorkers, b.x, b.y, b.def.w, b.def.h)
        for (o in game.obstacles) if (o.state == "work" && o.jobWorkers > 0)
            out += JobSite(o.uid, o.jobWorkers, o.x, o.y, o.def.w, o.def.h)
        return out
    }

    private fun near(job: JobSite, x: Int, y: Int) =
        x in job.x - 1..job.x + job.w && y in job.y - 1..job.y + job.h &&
                !(x in job.x until job.x + job.w && y in job.y until job.y + job.h)

    private fun updateWalkers(dt: Float) {
        val area = game.areas.firstOrNull() ?: return
        val want = game.population.coerceIn(0, 60)
        val main = game.buildings.firstOrNull { it.type == "main" }
        while (walkers.size < want) {
            walkers += Walker((main?.x ?: area.x0) + 2.5f, (main?.y ?: area.y0) + 4.5f, walkers.size * 7 + 3)
        }
        while (walkers.size > want) walkers.removeAt(walkers.size - 1)

        // 일 배정
        val jobs = activeJobs()
        val jobIds = jobs.map { it.uid }.toSet()
        for (w in walkers) if (w.job >= 0 && w.job !in jobIds) { w.job = -1; w.atJob = false; w.path.clear(); w.wait = 0.5f }
        for (j in jobs) {
            var have = walkers.count { it.job == j.uid }
            while (have < j.need) {
                val free = walkers.filter { it.job < 0 }.minByOrNull { abs(it.x - j.x) + abs(it.y - j.y) } ?: break
                free.job = j.uid; free.atJob = false
                free.path = findPath(free.x.toInt(), free.y.toInt(), { gx, gy -> near(j, gx, gy) }, j.uid) ?: ArrayList()
                if (free.path.isEmpty()) { free.x = j.x + j.w + 0.5f; free.y = j.y + j.h * 0.5f; free.atJob = true }
                have++
            }
        }

        for (w in walkers) {
            if (w.path.isNotEmpty()) {
                val nx = w.path[0][0] + 0.5f; val ny = w.path[0][1] + 0.5f
                val dx = nx - w.x; val dy = ny - w.y
                val dist = hypot(dx, dy)
                val spd = w.speed * (if (w.job >= 0) 1.6f else 1f)
                if (dist < 0.04f) {
                    w.path.removeAt(0)
                    if (w.path.isEmpty() && w.job >= 0) w.atJob = true
                } else {
                    val step = min(dist, spd * dt)
                    w.x += dx / dist * step; w.y += dy / dist * step
                    // 화면 기준 왼쪽으로 가는지
                    w.faceLeft = (dx - dy) < 0
                    w.walkPhase = (w.walkPhase + dt * 9f) % (Math.PI.toFloat() * 2f)
                }
                continue
            }
            if (w.job >= 0) continue
            if (w.wait > 0) { w.wait -= dt; continue }
            // 한가: 열린 영토 안에서 산책
            for (k in 0 until 25) {
                val tx = Random.nextInt(area.x0, area.x1); val ty = Random.nextInt(area.y0, area.y1)
                val tile = Data.tile(tx, ty)
                if (!Terrain.walkable(tile)) continue
                if (game.buildingAt(tx, ty) != null || game.obstacleAt(tx, ty) != null) continue
                val p = findPath(w.x.toInt(), w.y.toInt(), { gx, gy -> gx == tx && gy == ty }, -1)
                if (p != null && p.size <= 40) { w.path = p; break }
            }
            w.wait = 1.5f + Random.nextFloat() * 4f
        }
    }

    private fun drawWalker(c: Canvas, w: Walker) {
        val gx = sx(w.x, w.y); val gy = sy(w.x, w.y)
        if (gx < -30 || gx > width + 30 || gy < -40 || gy > height + 30) return
        val k = L(1f)
        val moving = w.path.isNotEmpty()
        // 그림 프레임 (people/villager_<모습>_walk0~3 / idle / work0~1)
        val look = w.seed % 4
        val frame = when {
            w.atJob -> "work${((nowSec * 3.0).toLong() % 2)}"
            moving -> "walk${(floor(w.walkPhase / (Math.PI.toFloat() / 2f)).toInt() and 3)}"
            else -> "idle"
        }
        val sp = Sprites.get("people/villager_${look}_$frame") ?: Sprites.get("villager")
        if (sp != null) {
            val hh = k * 36f; val ww = hh * sp.width / sp.height
            val save = c.save()
            if (w.faceLeft) c.scale(-1f, 1f, gx, gy)
            c.drawBitmap(sp, null, RectF(gx - ww / 2, gy + k * 3f - hh, gx + ww / 2, gy + k * 3f), bmpPaint)
            c.restoreToCount(save)
            return
        }
        shadowAt(c, gx, gy, k * 5.5f)
        val leg = if (moving) (sin(w.walkPhase.toDouble()) * 2.6).toFloat() * k else 0f
        val bob = if (moving) (abs(sin(w.walkPhase.toDouble())) * 1.2).toFloat() * k else 0f
        val dir = if (w.faceLeft) -1f else 1f
        // 다리
        stroke.color = mul(w.skin, 0.85f); stroke.strokeWidth = k * 2.2f
        c.drawLine(gx - k * 1.5f, gy - k * 7f - bob, gx - k * 1.5f + leg, gy - k * 0.5f, stroke)
        c.drawLine(gx + k * 1.5f, gy - k * 7f - bob, gx + k * 1.5f - leg, gy - k * 0.5f, stroke)
        // 몸통과 허리옷
        fill.color = w.skin
        c.drawRoundRect(RectF(gx - k * 3.6f, gy - k * 15.5f - bob, gx + k * 3.6f, gy - k * 7f - bob), k * 2.5f, k * 2.5f, fill)
        fill.color = w.cloth
        c.drawRoundRect(RectF(gx - k * 3.9f, gy - k * 9.5f - bob, gx + k * 3.9f, gy - k * 6f - bob), k * 1.5f, k * 1.5f, fill)
        // 팔
        stroke.color = w.skin; stroke.strokeWidth = k * 2f
        if (w.atJob) {
            val swing = (sin(nowSec * 9 + w.seed) * 0.9).toFloat()
            val ax = gx + dir * k * 4f; val ay = gy - k * 13f - bob
            val hx = ax + dir * k * 5f * cos(swing); val hy = ay - k * 5f * sin(swing + 0.6f)
            c.drawLine(ax, ay, hx, hy, stroke)
            stroke.color = Color.rgb(110, 70, 36); stroke.strokeWidth = k * 1.6f
            c.drawLine(hx, hy, hx + dir * k * 3f, hy - k * 5f, stroke)
            fill.color = Color.rgb(170, 170, 176)
            c.drawRect(hx + dir * k * 1.5f, hy - k * 7f, hx + dir * k * 5f, hy - k * 4f, fill)
        } else {
            c.drawLine(gx - k * 3.8f, gy - k * 14f - bob, gx - k * 4.6f - leg * 0.5f, gy - k * 9f - bob, stroke)
            c.drawLine(gx + k * 3.8f, gy - k * 14f - bob, gx + k * 4.6f + leg * 0.5f, gy - k * 9f - bob, stroke)
        }
        // 머리
        fill.color = w.skin
        c.drawCircle(gx, gy - k * 19f - bob, k * 4.3f, fill)
        fill.color = w.hair
        c.drawArc(RectF(gx - k * 4.6f, gy - k * 24f - bob, gx + k * 4.6f, gy - k * 15f - bob), 180f, 180f, true, fill)
        fill.color = Color.rgb(40, 24, 10)
        c.drawCircle(gx + dir * k * 1.7f, gy - k * 19f - bob, k * 0.8f, fill)
    }

    // =====================================================
    // 표지판 · 구름 · 진행바 · 말풍선 · 미리보기
    // =====================================================
    private fun drawSigns(canvas: Canvas) {
        if (scale < baseScale * 0.55f) return
        for (tr in Data.islands.first().territories) {
            val a = tr.area ?: continue
            if (game.isUnlocked(a.x0, a.y0)) continue
            val px = (a.x0 + a.x1) / 2f; val py = (a.y0 + a.y1) / 2f
            val cx = sx(px, py); val cy = sy(px, py)
            if (cx < -100 || cx > width + 100 || cy < -60 || cy > height + 60) continue
            stroke.color = Color.rgb(96, 62, 30); stroke.strokeWidth = L(4f)
            canvas.drawLine(cx, cy, cx, cy - L(26f), stroke)
            text.textSize = L(10f)
            text.typeface = android.graphics.Typeface.DEFAULT_BOLD
            val tw = text.measureText(tr.name)
            fill.color = Color.rgb(196, 150, 92)
            val r = RectF(cx - tw / 2 - L(8f), cy - L(46f), cx + tw / 2 + L(8f), cy - L(26f))
            canvas.drawRoundRect(r, L(4f), L(4f), fill)
            stroke.strokeWidth = L(1.5f)
            canvas.drawRoundRect(r, L(4f), L(4f), stroke)
            text.color = Color.rgb(60, 34, 12)
            canvas.drawText(tr.name, cx, cy - L(32f), text)
            text.color = Color.BLACK
            text.typeface = android.graphics.Typeface.DEFAULT
        }
    }

    /** 섬 바깥쪽 바다 위의 흐릿한 구름 */
    private fun drawClouds(canvas: Canvas) {
        for (c in clouds) {
            val drift = (sin(nowSec * 0.12 + c[0] * 0.3) * 0.6).toFloat()
            val cx = sx(c[0] + drift, c[1]); val cy = sy(c[0] + drift, c[1]) - L(20f)
            val r = L(60f) * c[2]
            if (cx < -r * 2 || cx > width + r * 2 || cy < -r * 2 || cy > height + r * 2) continue
            val cs = Sprites.get("cloud_${1 + (c[0].toInt() + c[1].toInt()) % 3}")
            if (cs != null) {
                val w = r * 3.6f; val h = w * cs.height / cs.width
                cloudPaint.alpha = 150
                canvas.drawBitmap(cs, null, RectF(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), cloudPaint)
                continue
            }
            for ((ox, oy, rr, a) in listOf(Quad(0f, 0f, 1f, 70), Quad(-0.9f, 0.25f, 0.75f, 60), Quad(0.95f, 0.2f, 0.8f, 60), Quad(0.1f, -0.35f, 0.7f, 50))) {
                fill.color = Color.argb(a, 255, 255, 255)
                canvas.drawCircle(cx + ox * r, cy + oy * r, r * rr, fill)
            }
        }
    }

    private data class Quad(val a: Float, val b: Float, val c: Float, val d: Int)
    private val cloudPaint = Paint(Paint.FILTER_BITMAP_FLAG)

    private fun drawProgress(canvas: Canvas, cx: Float, cy: Float, start: Double, end: Double) {
        val total = (end - start).coerceAtLeast(0.001)
        val p = ((game.clock - start) / total).toFloat().coerceIn(0f, 1f)
        val bw = L(50f)
        val bh = L(8f)
        val r = RectF(cx - bw / 2, cy - bh, cx + bw / 2, cy)
        fill.color = Color.rgb(60, 36, 18)
        canvas.drawRoundRect(RectF(r.left - 2, r.top - 2, r.right + 2, r.bottom + 2), bh, bh, fill)
        fill.color = Color.rgb(30, 22, 14)
        canvas.drawRoundRect(r, bh, bh, fill)
        fill.color = Color.rgb(120, 200, 60)
        canvas.drawRoundRect(RectF(r.left, r.top, r.left + bw * p, r.bottom), bh, bh, fill)
        text.textSize = L(8.5f)
        text.typeface = android.graphics.Typeface.DEFAULT_BOLD
        val label = Fmt.time((end - game.clock).toLong().coerceAtLeast(0))
        text.color = Color.rgb(40, 24, 8)
        canvas.drawText(label, cx + 1, cy - bh - L(3f) + 1, text)
        text.color = Color.WHITE
        canvas.drawText(label, cx, cy - bh - L(3f), text)
        text.color = Color.BLACK
        text.typeface = android.graphics.Typeface.DEFAULT
    }

    /** 원작처럼 흰 네모 말풍선 */
    private fun drawBubble(canvas: Canvas, cx: Float, cy: Float, icon: String) {
        val bob = (sin(nowSec * 4.0) * 2.5).toFloat() * scale
        val s = L(24f)
        val top = cy - s - L(6f) + bob
        val r = RectF(cx - s / 2, top, cx + s / 2, top + s)
        fill.color = Color.argb(70, 0, 0, 0)
        canvas.drawRoundRect(RectF(r.left + 2, r.top + 3, r.right + 2, r.bottom + 3), L(6f), L(6f), fill)
        fill.color = Color.WHITE
        canvas.drawRoundRect(r, L(6f), L(6f), fill)
        path.reset()
        path.moveTo(cx - L(5f), r.bottom - 1); path.lineTo(cx + L(5f), r.bottom - 1); path.lineTo(cx, r.bottom + L(6f)); path.close()
        canvas.drawPath(path, fill)
        stroke.color = Color.rgb(205, 180, 130); stroke.strokeWidth = L(1.2f)
        canvas.drawRoundRect(r, L(6f), L(6f), stroke)
        text.textSize = L(15f)
        canvas.drawText(icon, cx, r.centerY() + text.textSize * 0.36f, text)
    }

    private fun drawGhost(canvas: Canvas, d: BuildingDef) {
        val ok = game.canPlace(d, ghostX, ghostY)
        path.reset()
        val x = ghostX.toFloat(); val y = ghostY.toFloat()
        path.moveTo(sx(x, y), sy(x, y)); path.lineTo(sx(x + d.w, y), sy(x + d.w, y))
        path.lineTo(sx(x + d.w, y + d.h), sy(x + d.w, y + d.h)); path.lineTo(sx(x, y + d.h), sy(x, y + d.h)); path.close()
        fill.color = if (ok) Color.argb(120, 80, 230, 80) else Color.argb(120, 240, 60, 60)
        canvas.drawPath(path, fill)
        stroke.color = if (ok) Color.rgb(40, 160, 40) else Color.rgb(190, 30, 30); stroke.strokeWidth = 2f * density
        canvas.drawPath(path, stroke)
        val save = canvas.saveLayerAlpha(null, 175)
        val sp = Sprites.building(d.id, 1, false)
        if (sp != null) {
            val fw = sx(x + d.w, y) - sx(x, y + d.h)
            val shp = fw * sp.height / sp.width
            val cxp = (sx(x, y + d.h) + sx(x + d.w, y)) / 2f
            canvas.drawBitmap(sp, null, RectF(cxp - fw / 2f, sy(x + d.w, y + d.h) - shp, cxp + fw / 2f, sy(x + d.w, y + d.h)), bmpPaint)
        } else drawBuildingArt(canvas, d, x, y, 1, false, 1f, null)
        canvas.restoreToCount(save)
        // 끌어서 옮길 수 있다는 표시
        text.textSize = L(14f)
        canvas.drawText("✥", sx(x + d.w / 2f, y + d.h / 2f), sy(x + d.w, y + d.h) + L(16f), text)
    }

    companion object {
        private val DIRS = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)
    }
}
