package com.kakario.tribevillage

import android.app.Activity
import android.app.AlertDialog
import android.app.Dialog
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.Window
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import com.kakario.tribevillage.Skin.Btn

class MainActivity : Activity() {

    private lateinit var game: GameState
    private lateinit var island: IslandView
    private lateinit var questColumn: LinearLayout
    private lateinit var buildBar: LinearLayout
    private lateinit var msgView: TextView
    private lateinit var star: StarBadge
    private lateinit var xpBar: BarView
    private lateinit var happyBar: BarView
    private lateinit var workersPill: TextView
    private lateinit var zoomBtn: TextView
    private lateinit var speedBtn: TextView
    private lateinit var advisor: LinearLayout
    private lateinit var advisorFace: TextView
    private lateinit var advisorName: TextView
    private lateinit var advisorText: TextView
    private val pills = HashMap<String, TextView>()

    private val handler = Handler(Looper.getMainLooper())
    private var lastTick = 0L
    private var lastSave = 0L
    private var hideMsgAt = 0L
    private var openDialog: TribeDialog? = null
    private var storeDialog: Dialog? = null
    private var questSig = ""
    private val seenQuests = HashSet<String>()
    private val advisorQueue = ArrayDeque<QuestDef>()

    private fun px(v: Int) = Skin.px(this, v)

    // =====================================================
    // 생명주기
    // =====================================================
    /** 폴드 커버 화면처럼 세로가 아주 짧은 화면에서는 UI 전체를 살짝 줄여 겹치지 않게 (큰 화면은 그대로) */
    override fun attachBaseContext(base: android.content.Context) {
        val cfg = android.content.res.Configuration(base.resources.configuration)
        val shortDp = minOf(cfg.screenWidthDp, cfg.screenHeightDp)
        val k = (shortDp / 380f).coerceIn(0.72f, 1f)
        if (k < 0.995f && shortDp > 0) {
            cfg.densityDpi = (cfg.densityDpi * k).toInt()
            super.attachBaseContext(base.createConfigurationContext(cfg))
        } else super.attachBaseContext(base)
    }

    /** 화면 최고 주사율(120Hz 등)로 부드럽게 + 카메라 구멍 영역까지 화면 꽉 채움 */
    private fun setupDisplay() {
        val lp = window.attributes
        if (android.os.Build.VERSION.SDK_INT >= 28)
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        try {
            @Suppress("DEPRECATION")
            val d = windowManager.defaultDisplay
            val cur = d.mode
            d.supportedModes.filter { it.physicalWidth == cur.physicalWidth && it.physicalHeight == cur.physicalHeight }
                .maxByOrNull { it.refreshRate }?.let { lp.preferredDisplayModeId = it.modeId }
        } catch (e: Exception) { }
        window.attributes = lp
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setupDisplay()
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = (View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or View.SYSTEM_UI_FLAG_LAYOUT_STABLE)
        Data.load(this)
        Sprites.init(this)

        val prefs = getSharedPreferences("save", MODE_PRIVATE)
        game = GameState()
        val saved = prefs.getString("game", null)
        if (saved == null || !game.fromJson(saved)) game.newGame()
        seenQuests += prefs.getStringSet("seenQuests", emptySet()) ?: emptySet()

        game.onMessage = { showMsg(it) }
        game.onQuestDone = { q -> handler.post { questDoneDialog(q) } }
        game.onLevelUp = { lv -> handler.post { levelUpDialog(lv) } }

        val root = FrameLayout(this)
        island = IslandView(this, game)
        island.onTileTap = { x, y -> onTileTap(x, y) }
        island.onBuildingTap = { b -> if (advisor.visibility == View.VISIBLE) nextAdvisor() else onBuildingTap(b) }
        island.onObstacleTap = { o -> if (advisor.visibility == View.VISIBLE) nextAdvisor() else onObstacleTap(o) }
        root.addView(island, FrameLayout.LayoutParams(-1, -1))
        // UI 층: 섬 그림은 화면 끝까지, 버튼·글자는 카메라 구멍·둥근 모서리를 피해서
        val hud = FrameLayout(this)
        root.addView(hud, FrameLayout.LayoutParams(-1, -1))
        hud.setOnApplyWindowInsetsListener { v, ins ->
            if (android.os.Build.VERSION.SDK_INT >= 28) {
                val c = ins.displayCutout
                v.setPadding(c?.safeInsetLeft ?: 0, c?.safeInsetTop ?: 0, c?.safeInsetRight ?: 0, c?.safeInsetBottom ?: 0)
            }
            ins
        }

        buildTopLeft(hud)
        buildTopRight(hud)
        buildQuestColumn(hud)
        buildBottomLeft(hud)
        buildBottomRight(hud)
        buildBuildBar(hud)
        buildAdvisor(hud)

        msgView = TextView(this).apply {
            setTextColor(Color.WHITE)
            textSize = 14f
            typeface = Typeface.DEFAULT_BOLD
            setShadowLayer(3f, 0f, 1f, Color.BLACK)
            background = Skin.panel(this@MainActivity, Color.argb(215, 70, 44, 22), Color.argb(215, 50, 30, 14), Skin.GOLD, 14f, 2f)
            setPadding(px(16), px(7), px(16), px(7))
            visibility = View.GONE
        }
        hud.addView(msgView, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply { topMargin = px(70) })

        setContentView(root)
        lastTick = System.currentTimeMillis()
        lastSave = lastTick
        updateHud()
    }

    private val loop = object : Runnable {
        override fun run() {
            val now = System.currentTimeMillis()
            val dt = (now - lastTick) / 1000.0
            lastTick = now
            game.advance(dt)
            updateHud()
            island.invalidate()
            if (msgView.visibility == View.VISIBLE && now > hideMsgAt) msgView.visibility = View.GONE
            if (now - lastSave > 10_000) { save(); lastSave = now }
            handler.postDelayed(this, 50)
        }
    }

    override fun onResume() {
        super.onResume()
        lastTick = System.currentTimeMillis()
        handler.post(loop)
    }

    override fun onPause() {
        super.onPause()
        handler.removeCallbacks(loop)
        save()
    }

    private fun save() {
        getSharedPreferences("save", MODE_PRIVATE).edit()
            .putString("game", game.toJson())
            .putStringSet("seenQuests", HashSet(seenQuests))
            .apply()
    }

    // =====================================================
    // HUD 만들기
    // =====================================================
    private fun buildTopLeft(root: FrameLayout) {
        val box = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        star = StarBadge(this)
        box.addView(star, LinearLayout.LayoutParams(px(58), px(58)))
        val bars = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        xpBar = BarView(this, Color.rgb(150, 226, 70), Color.rgb(60, 150, 30), "")
        happyBar = BarView(this, Color.rgb(255, 222, 90), Color.rgb(226, 150, 20), "😊")
        bars.addView(xpBar, LinearLayout.LayoutParams(px(150), px(20)))
        bars.addView(happyBar, LinearLayout.LayoutParams(px(170), px(22)).apply { topMargin = px(2); leftMargin = px(-20) })
        workersPill = pill("👷", "", null)
        bars.addView(workersPill, LinearLayout.LayoutParams(-2, px(26)).apply { topMargin = px(3) })
        box.addView(bars, LinearLayout.LayoutParams(-2, -2).apply { leftMargin = px(-6) })
        star.setOnClickListener { showMsg("레벨 ${game.level} · 경험치 ${game.xp}") }
        happyBar.setOnClickListener { showMsg("행복도 ${game.happiness} · 새 집은 (주민 + 늘어날 주민) 이상 필요") }
        workersPill.setOnClickListener { showMsg("주민 ${game.population}명 중 ${game.busyWorkers}명 작업 중") }
        root.addView(box, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.START).apply { leftMargin = px(6); topMargin = px(4) })
    }

    private fun buildTopRight(root: FrameLayout) {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val defs = listOf(
            "gems" to "💎", "gold" to "🪙", "food" to "🍉", "wood" to "🪵"
        )
        for ((k, icon) in defs) {
            val p = pill(icon, "") {
                when (k) {
                    "gems", "gold" -> notImpl("보석 상점")
                    else -> showMsg("창고 용량 ${game.capacity} · 창고를 짓거나 올리면 늘어나요")
                }
            }
            pills[k] = p
            row.addView(p, LinearLayout.LayoutParams(-2, px(30)).apply { leftMargin = px(5) })
        }
        root.addView(row, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.END).apply { rightMargin = px(8); topMargin = px(8) })
    }

    /** 원작의 갈색 자원 알약 + 초록 더하기 */
    private fun pill(icon: String, value: String, plus: (() -> Unit)?): TextView = TextView(this).apply {
        text = "$icon $value"
        textSize = 14f
        setTextColor(Color.WHITE)
        typeface = Typeface.DEFAULT_BOLD
        gravity = Gravity.CENTER_VERTICAL
        setShadowLayer(2f, 0f, 1f, Color.BLACK)
        background = Skin.panel(this@MainActivity, Color.rgb(98, 62, 34), Skin.PILL, Skin.PILL_EDGE, 15f, 2f)
        setPadding(px(10), 0, px(10), 0)
        if (plus != null) {
            setCompoundDrawablesRelative(null, null, plusDrawable(), null)
            compoundDrawablePadding = px(8)
            setPadding(px(10), 0, px(4), 0)
            Skin.pressable(this)
            setOnClickListener { plus() }
        }
    }

    private fun plusDrawable() = object : android.graphics.drawable.Drawable() {
        val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
        override fun draw(c: android.graphics.Canvas) {
            val b = bounds
            p.color = Color.rgb(46, 120, 22)
            c.drawRoundRect(android.graphics.RectF(b), b.width() * 0.25f, b.width() * 0.25f, p)
            p.color = Color.rgb(120, 206, 60)
            val i = b.width() * 0.08f
            c.drawRoundRect(android.graphics.RectF(b.left + i, b.top + i, b.right - i, b.bottom - i * 2), b.width() * 0.2f, b.width() * 0.2f, p)
            p.color = Color.WHITE
            val t = b.width() * 0.14f; val cx = b.exactCenterX(); val cy = b.exactCenterY() - i / 2
            val l = b.width() * 0.28f
            c.drawRect(cx - l, cy - t / 2, cx + l, cy + t / 2, p)
            c.drawRect(cx - t / 2, cy - l, cx + t / 2, cy + l, p)
        }
        override fun setAlpha(alpha: Int) {}
        override fun setColorFilter(cf: android.graphics.ColorFilter?) {}
        @Deprecated("Deprecated in Java")
        override fun getOpacity() = android.graphics.PixelFormat.TRANSLUCENT
    }.apply { setBounds(0, 0, px(22), px(22)) }

    private fun buildQuestColumn(root: FrameLayout) {
        questColumn = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val scroll = ScrollView(this).apply { addView(questColumn); isVerticalScrollBarEnabled = false }
        root.addView(scroll, FrameLayout.LayoutParams(px(66), -1, Gravity.START).apply {
            topMargin = px(96); bottomMargin = px(76); leftMargin = px(8)
        })
    }

    private fun buildBottomLeft(root: FrameLayout) {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        listOf(
            "📜" to { questBook() },
            "🗺️" to { islandDialog() },
            "👥" to { notImpl("이웃") },
            "🎒" to { notImpl("가방(보관함)") },
            "🏆" to { notImpl("업적") }
        ).forEach { (icon, act) ->
            row.addView(Skin.squareIcon(this, icon, 52) { act() }.apply {
                (layoutParams as LinearLayout.LayoutParams).rightMargin = px(6)
            })
        }
        root.addView(row, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.START).apply { leftMargin = px(8); bottomMargin = px(8) })
    }

    private fun buildBottomRight(root: FrameLayout) {
        val col = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.BOTTOM }
        val small = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        zoomBtn = smallSquare("100%") { zoomBtn.text = "${island.cycleZoom()}%" }
        speedBtn = smallSquare("x${game.speed}") { settingsDialog() }
        small.addView(zoomBtn)
        small.addView(speedBtn)
        small.addView(smallSquare("🛠️") { progressDialog() })
        small.addView(smallSquare("⚙️") { settingsDialog() })
        col.addView(small, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(8); bottomMargin = px(2) })
        // 큰 망치(건설) 버튼
        val hammer = TextView(this).apply {
            text = "🔨"
            textSize = 34f
            gravity = Gravity.CENTER
            background = Skin.panel(this@MainActivity, Color.rgb(255, 214, 110), Color.rgb(214, 132, 30), Color.rgb(120, 60, 10), 18f, 3.5f)
            Skin.pressable(this)
            setOnClickListener { openStore("house") }
        }
        col.addView(hammer, LinearLayout.LayoutParams(px(72), px(72)))
        root.addView(col, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END).apply { rightMargin = px(10); bottomMargin = px(8) })
    }

    private fun smallSquare(t: String, onClick: () -> Unit) = TextView(this).apply {
        text = t
        textSize = 13f
        gravity = Gravity.CENTER
        setTextColor(Color.WHITE)
        typeface = Typeface.DEFAULT_BOLD
        setShadowLayer(2f, 0f, 1f, Color.BLACK)
        background = Skin.panel(this@MainActivity, Color.rgb(92, 150, 156), Color.rgb(38, 84, 92), Color.rgb(214, 178, 96), 10f, 2.5f)
        layoutParams = LinearLayout.LayoutParams(px(46), px(40)).apply { leftMargin = px(5) }
        Skin.pressable(this)
        setOnClickListener { onClick() }
    }

    private fun buildBuildBar(root: FrameLayout) {
        buildBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            visibility = View.GONE
            gravity = Gravity.CENTER_VERTICAL
            background = Skin.parchment(this@MainActivity, 18f)
            setPadding(px(12), px(8), px(12), px(8))
        }
        buildBar.addView(Skin.label(this, "끌거나 탭해서 옮기세요", 13f), LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(10) })
        buildBar.addView(Skin.button(this, "✔ 짓기", Btn.GREEN) { confirmBuild() }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(8) })
        buildBar.addView(Skin.button(this, "✖", Btn.ORANGE) { cancelBuild() })
        root.addView(buildBar, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { bottomMargin = px(84) })
    }

    /** 원작 왼쪽 아래 오로라 안내 말풍선 */
    private fun buildAdvisor(root: FrameLayout) {
        advisor = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.BOTTOM
            visibility = View.GONE
            setOnClickListener { nextAdvisor() }
        }
        val faceBox = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL }
        advisorFace = TextView(this).apply {
            textSize = 44f
            gravity = Gravity.CENTER
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                colors = intArrayOf(Color.rgb(120, 190, 210), Color.rgb(40, 100, 120))
                setStroke(px(4), Skin.GOLD)
            }
        }
        faceBox.addView(advisorFace, LinearLayout.LayoutParams(px(84), px(84)))
        advisorName = TextView(this).apply {
            textSize = 13f
            gravity = Gravity.CENTER
            setTextColor(Skin.INK)
            typeface = Typeface.create(Typeface.SERIF, Typeface.BOLD)
            background = Skin.parchment(this@MainActivity, 8f)
            setPadding(px(10), px(1), px(10), px(1))
        }
        faceBox.addView(advisorName, LinearLayout.LayoutParams(-2, -2).apply { topMargin = px(-10) })
        advisor.addView(faceBox)
        val bubble = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = Skin.parchment(this@MainActivity, 14f)
            setPadding(px(14), px(10), px(14), px(8))
        }
        advisorText = Skin.label(this, "", 14f)
        bubble.addView(advisorText, LinearLayout.LayoutParams(px(300), -2))
        bubble.addView(Skin.label(this, "탭해서 계속", 11f, Color.rgb(30, 110, 130), true).apply { gravity = Gravity.END },
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = px(4) })
        advisor.addView(bubble, LinearLayout.LayoutParams(-2, -2).apply { leftMargin = px(4); bottomMargin = px(14) })
        root.addView(advisor, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.START).apply { leftMargin = px(8); bottomMargin = px(70) })
    }

    private fun nextAdvisor() {
        val q = advisorQueue.removeFirstOrNull()
        if (q == null) { advisor.visibility = View.GONE; return }
        val g = Data.givers[q.giver]
        advisorFace.text = g?.emoji ?: "👧"
        advisorName.text = g?.name ?: "오로라"
        advisorText.text = "${q.desc}\n\n📜 ${q.title}"
        advisor.visibility = View.VISIBLE
    }

    // =====================================================
    // HUD 갱신
    // =====================================================
    private fun updateHud() {
        star.level = game.level
        val cur = game.xpForCur()
        val next = game.xpForNext()
        if (next != null) {
            xpBar.fraction = (game.xp - cur).toFloat() / (next - cur).coerceAtLeast(1)
            xpBar.label = "${game.xp} / $next"
        } else { xpBar.fraction = 1f; xpBar.label = "${game.xp}" }
        val need = game.population + 1
        happyBar.fraction = game.happiness.toFloat() / need.coerceAtLeast(1)
        happyBar.label = "${game.happiness} / $need"
        workersPill.text = "👷 ${game.freeWorkers} / ${game.population}"
        pills["gems"]?.text = "💎 ${game.gems}"
        pills["gold"]?.text = "🪙 ${Fmt.num(game.gold)}"
        pills["food"]?.text = "🍉 ${game.food}/${game.capacity}"
        pills["wood"]?.text = "🪵 ${game.wood}/${game.capacity}"
        speedBtn.text = "x${game.speed}"

        val sig = game.activeQuests.keys.joinToString(",")
        if (sig != questSig) {
            questSig = sig
            rebuildQuestColumn()
            for (qid in game.activeQuests.keys) if (seenQuests.add(qid)) advisorQueue.addLast(Data.quest(qid))
            if (advisor.visibility != View.VISIBLE && advisorQueue.isNotEmpty() && openDialog?.isShowing != true) nextAdvisor()
        }
    }

    private fun questIcon(q: QuestDef): String {
        val s = q.steps.first()
        return Data.buildingOrNull(s.target)?.emoji
            ?: Data.obstacles.firstOrNull { it.id == s.target.split("|").first() }?.emoji
            ?: if (q.implemented) "📜" else "🚧"
    }

    private fun rebuildQuestColumn() {
        questColumn.removeAllViews()
        for (qid in game.activeQuests.keys) {
            val q = Data.quest(qid)
            val frame = FrameLayout(this)
            val icon = Skin.squareIcon(this, questIcon(q), 56) { questDialog(q) }
            frame.addView(icon, FrameLayout.LayoutParams(px(56), px(56)))
            if (!q.implemented) {
                frame.addView(TextView(this).apply { text = "🚧"; textSize = 11f },
                    FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END))
            }
            questColumn.addView(frame, LinearLayout.LayoutParams(px(60), px(60)).apply { bottomMargin = px(6) })
        }
    }

    private fun showMsg(s: String) {
        msgView.text = s
        msgView.visibility = View.VISIBLE
        hideMsgAt = System.currentTimeMillis() + 2200
    }

    // =====================================================
    // 탭 처리
    // =====================================================
    private fun onTileTap(x: Int, y: Int) {
        if (advisor.visibility == View.VISIBLE) { nextAdvisor(); return }
        island.ghost?.let { d ->
            island.ghostX = x - d.w / 2
            island.ghostY = y - d.h / 2
            island.invalidate()
            return
        }
        val b = game.buildingAt(x, y)
        if (b != null) { onBuildingTap(b); return }
        val o = game.obstacleAt(x, y)
        if (o != null) { onObstacleTap(o); return }
        if (x in 0 until GameState.MAP && y in 0 until GameState.MAP && !game.isUnlocked(x, y) && Data.tile(x, y) != Terrain.SEA) {
            expansionDialog(game.territoryAt(x, y))
        }
    }

    private fun onBuildingTap(b: BuildingInst) {
        when {
            b.state == "ready" -> game.collect(b)
            game.taxReady(b) -> game.collectTax(b)
            else -> buildingDialog(b)
        }
    }

    private fun onObstacleTap(o: ObstacleInst) {
        val d = o.def
        if (!game.isUnlocked(o.x, o.y)) { expansionDialog(game.territoryAt(o.x, o.y)); return }
        if (!d.implemented) { notImpl("${d.name} 치우기 (돌 자원과 함께 구현 예정)"); return }
        if (d.cost.isEmpty() && d.workers <= 1) { game.workObstacle(o); return }
        val dlg = dialog("${d.emoji} ${d.name}")
        dlg.add(Skin.label(this, "⏱️ ${Fmt.time(d.time)}   👷 ${d.workers}   비용 ${Fmt.res(d.cost)}"))
        dlg.add(Skin.label(this, "얻는 것: ${Fmt.res(d.reward)}", 14f, Skin.INK, true))
        if (d.est) dlg.add(Skin.label(this, "※ 추정 수치", 11f, Color.GRAY))
        dlg.add(actionButton(d.action, game.obstacleBlock(o), Btn.TEAL) { game.workObstacle(o); dismiss() }, 12)
        dlg.show()
    }

    // =====================================================
    // 건설 모드
    // =====================================================
    private fun startBuild(d: BuildingDef) {
        dismiss()
        storeDialog?.dismiss()
        island.ghost = d
        val (cx, cy) = island.screenToTile(island.width / 2f, island.height / 2f)
        var found = false
        search@ for (r in 0..16) for (dy in -r..r) for (dx in -r..r) {
            if (game.canPlace(d, cx + dx, cy + dy)) {
                island.ghostX = cx + dx; island.ghostY = cy + dy
                found = true
                break@search
            }
        }
        if (!found) { island.ghostX = cx; island.ghostY = cy }
        buildBar.visibility = View.VISIBLE
        island.invalidate()
    }

    private fun confirmBuild() {
        val d = island.ghost ?: return
        if (game.build(d, island.ghostX, island.ghostY)) cancelBuild()
    }

    private fun cancelBuild() {
        island.ghost = null
        buildBar.visibility = View.GONE
        island.invalidate()
    }

    // =====================================================
    // 건물 창
    // =====================================================
    private fun buildingDialog(b: BuildingInst) {
        val d = b.def
        val dlg = dialog("${d.emoji} ${d.name}" + if (b.level > 0) " · ${b.level}레벨" else "", 0.72f)
        if (d.note.isNotEmpty()) dlg.add(Skin.label(this, d.note, 12f, Color.rgb(120, 90, 60)), 0)

        when (b.state) {
            "construct", "upgrade", "deal" -> {
                val what = when (b.state) {
                    "construct" -> "건설 중"
                    "upgrade" -> "업그레이드 중"
                    else -> "${game.currentDeal(b)?.name ?: "작업"} 진행 중"
                }
                val row = hrow()
                row.addView(Skin.label(this, "⏱️ $what · ${Fmt.time((b.jobEnd - game.clock).toLong())} 남음", 15f, Color.rgb(150, 80, 10), true),
                    LinearLayout.LayoutParams(0, -2, 1f))
                val c = game.speedUpCost(b)
                row.addView(Skin.button(this, "즉시 완료 💎$c", Btn.ORANGE, 14f) { game.speedUp(b); dismiss() })
                dlg.add(row, 10)
            }
        }

        val info = mutableListOf<String>()
        if (b.level >= 1) {
            val l = d.levels[b.level - 1]
            if (d.levels[0].villagers > 0) info += "👷 주민 +${d.levels[0].villagers}"
            if (l.capacity > 0) info += "📦 저장 용량 ${l.capacity}"
            if (l.happiness > 0) info += "😊 행복도 +${l.happiness}"
            if (d.tax.isNotEmpty()) {
                val t = d.tax[b.level - 1]
                info += "🪙 세금 ${Fmt.res(t.reward)} / ${Fmt.time(t.time)}"
                if (b.state == "idle") info += "다음 세금 ${Fmt.time((b.taxAt - game.clock).toLong())}"
            }
        }
        if (info.isNotEmpty()) dlg.add(Skin.label(this, info.joinToString("    "), 13f), 8)

        // 딜 카드 (원작처럼 가로로 4장)
        if (d.deals.isNotEmpty() && b.level >= 1) {
            dlg.add(sectionTitle(if (d.category == "trade") "거래 주문" else "생산 주문"), 10)
            val cards = hrow()
            for (deal in d.deals) cards.addView(dealCard(b, deal), LinearLayout.LayoutParams(px(132), -2).apply { rightMargin = px(8) })
            dlg.add(HorizontalScrollView(this).apply { addView(cards); isHorizontalScrollBarEnabled = false })
        }

        // 업그레이드
        if (b.level >= 1 && b.level < d.maxLevel) {
            val l = d.levels[b.level]
            dlg.add(sectionTitle("업그레이드 → ${b.level + 1}레벨"), 12)
            val row = hrow()
            val desc = "⏱️ ${Fmt.time(l.time)}  👷${l.workers}\n비용 ${Fmt.res(l.cost)}\n보상 ${Fmt.res(l.reward)}" +
                    (if (l.capacity > 0) "  📦${l.capacity}" else "")
            row.addView(Skin.label(this, desc, 13f), LinearLayout.LayoutParams(0, -2, 1f))
            row.addView(actionButton("업그레이드", game.upgradeBlock(b), Btn.TEAL) { game.upgrade(b); dismiss() })
            dlg.add(row)
        } else if (b.level >= d.maxLevel) {
            dlg.add(Skin.label(this, "최대 레벨이에요", 12f, Color.GRAY), 8)
        }

        val foot = hrow()
        foot.addView(Skin.button(this, "↔️ 이동", Btn.GRAY, 12f) { notImpl("건물 이동") }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(6) })
        foot.addView(Skin.button(this, "👑 엘리트", Btn.GRAY, 12f) { notImpl("엘리트·익스클루시브") })
        dlg.add(foot, 12)
        dlg.show()
    }

    private fun dealCard(b: BuildingInst, deal: DealDef): View {
        val block = game.dealBlock(b, deal)
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            background = Skin.panel(this@MainActivity, Color.rgb(255, 246, 220), Color.rgb(236, 214, 168), Skin.PARCH_EDGE, 12f, 2f)
            setPadding(px(8), px(8), px(8), px(8))
            alpha = if (block == null) 1f else 0.75f
        }
        card.addView(Skin.label(this, deal.emoji, 26f).apply { gravity = Gravity.CENTER })
        card.addView(Skin.label(this, deal.name, 14f, Skin.INK, true).apply { gravity = Gravity.CENTER })
        card.addView(Skin.label(this, "⏱️ ${Fmt.time(deal.time)}", 12f).apply { gravity = Gravity.CENTER })
        card.addView(Skin.label(this, "${Fmt.res(deal.cost)} 👷${deal.workers}", 12f).apply { gravity = Gravity.CENTER })
        card.addView(Skin.label(this, "→ ${Fmt.res(deal.reward)}", 12f, Color.rgb(40, 110, 30), true).apply { gravity = Gravity.CENTER })
        card.addView(actionButton("시작", block, Btn.TEAL, 13f) { game.startDeal(b, deal); dismiss() },
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = px(6) })
        return card
    }

    // =====================================================
    // 상점 (원작처럼 아래쪽 카드 패널)
    // =====================================================
    private val storeTabs = listOf(
        "house" to "🏠 집", "production" to "🌱 생산", "trade" to "🍹 교역",
        "social" to "😊 사회", "storage" to "📦 창고", "decor" to "🌷 장식", "special" to "✨ 특별"
    )

    private fun openStore(tab: String) {
        storeDialog?.dismiss()
        val dlg = Dialog(this)
        dlg.requestWindowFeature(Window.FEATURE_NO_TITLE)
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = Skin.panel(this@MainActivity, Skin.PARCH, Skin.PARCH_DARK, Skin.PARCH_EDGE, 18f, 3.5f)
            setPadding(px(10), px(8), px(10), px(10))
        }
        val top = hrow().apply { gravity = Gravity.CENTER_VERTICAL }
        val tabs = hrow()
        for ((id, name) in storeTabs) {
            tabs.addView(Skin.button(this, name, if (id == tab) Btn.ORANGE else Btn.BROWN, 13f) { openStore(id) },
                LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(5) })
        }
        top.addView(HorizontalScrollView(this).apply { addView(tabs); isHorizontalScrollBarEnabled = false },
            LinearLayout.LayoutParams(0, -2, 1f))
        top.addView(Skin.button(this, "✕", Btn.TEAL, 15f) { dlg.dismiss() })
        box.addView(top)

        val cards = hrow()
        val list = Data.buildings.filter { it.category == tab && it.buildable }
        if (tab == "special" || list.isEmpty()) {
            cards.addView(Skin.label(this, "🚧 구현 안됨", 16f, Color.rgb(170, 80, 30), true).apply { setPadding(px(20), px(40), px(20), px(40)) })
        }
        for (d in list) cards.addView(storeCard(d), LinearLayout.LayoutParams(px(138), -2).apply { rightMargin = px(8) })
        box.addView(HorizontalScrollView(this).apply { addView(cards); isHorizontalScrollBarEnabled = false },
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = px(8) })

        dlg.setContentView(box)
        dlg.window?.let { w ->
            w.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            w.setGravity(Gravity.BOTTOM)
            w.setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            w.setDimAmount(0.25f)
        }
        storeDialog = dlg
        dlg.show()
    }

    private fun storeCard(d: BuildingDef): View {
        val block = game.buildBlock(d)
        val l = d.levels[0]
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            background = Skin.panel(this@MainActivity, Color.rgb(255, 248, 226), Color.rgb(238, 218, 172), Skin.PARCH_EDGE, 12f, 2f)
            setPadding(px(8), px(8), px(8), px(8))
        }
        val limit = game.maxCount(d)?.let { "${game.count(d.id)}/$it" } ?: ""
        card.addView(Skin.label(this, d.name, 14f, Skin.INK, true).apply { gravity = Gravity.CENTER; maxLines = 1 })
        val pic = FrameLayout(this)
        val sp = Sprites.building(d.id, 1, false)
        if (sp != null) {
            pic.addView(android.widget.ImageView(this).apply { setImageBitmap(sp) }, FrameLayout.LayoutParams(px(80), px(70), Gravity.CENTER))
        } else {
            pic.addView(Skin.label(this, d.emoji, 40f).apply { gravity = Gravity.CENTER }, FrameLayout.LayoutParams(-1, px(70)))
        }
        if (limit.isNotEmpty()) pic.addView(Skin.label(this, limit, 11f, Color.WHITE, true).apply {
            background = Skin.panel(this@MainActivity, Skin.PILL, Skin.PILL, Skin.PILL_EDGE, 8f, 1f)
            setPadding(px(5), 0, px(5), 0)
        }, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.END))
        card.addView(pic, LinearLayout.LayoutParams(-1, px(74)))
        if (!d.implemented) {
            card.addView(Skin.label(this, "🚧 구현 안됨", 12f, Color.rgb(170, 80, 30), true).apply { gravity = Gravity.CENTER })
        } else {
            card.addView(Skin.label(this, "${Fmt.res(l.cost)}", 12f).apply { gravity = Gravity.CENTER })
            val extra = buildString {
                append("⏱️${Fmt.time(l.time)} 👷${l.workers}")
                if (l.villagers > 0) append(" 주민+${l.villagers}")
                if (l.happiness > 0) append(" 😊+${l.happiness}")
            }
            card.addView(Skin.label(this, extra, 11f, Color.rgb(110, 80, 50)).apply { gravity = Gravity.CENTER })
        }
        card.addView(actionButton("짓기", block, Btn.GREEN, 13f) { startBuild(d) },
            LinearLayout.LayoutParams(-1, -2).apply { topMargin = px(6) })
        return card
    }

    // =====================================================
    // 퀘스트 창 (원작의 파란 패널)
    // =====================================================
    private fun questDialog(q: QuestDef) {
        val dlg = dialog(q.title, 0.7f, blue = true)
        val g = Data.givers[q.giver]
        val head = hrow().apply { gravity = Gravity.CENTER_VERTICAL }
        val faceCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL }
        faceCol.addView(TextView(this).apply {
            text = g?.emoji ?: "👧"
            textSize = 40f
            gravity = Gravity.CENTER
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                colors = intArrayOf(Color.rgb(120, 190, 210), Color.rgb(40, 100, 120))
                setStroke(px(3), Skin.GOLD)
            }
        }, LinearLayout.LayoutParams(px(76), px(76)))
        faceCol.addView(Skin.label(this, g?.name ?: "", 13f, Skin.INK, true).apply {
            background = Skin.parchment(this@MainActivity, 8f); setPadding(px(10), 0, px(10), 0)
        }, LinearLayout.LayoutParams(-2, -2).apply { topMargin = px(-8) })
        head.addView(faceCol)
        head.addView(Skin.label(this, q.desc, 14f).apply {
            background = Skin.parchment(this@MainActivity, 14f)
            setPadding(px(14), px(10), px(14), px(10))
        }, LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = px(10) })
        dlg.add(head, 0)

        q.steps.forEachIndexed { i, s ->
            val p = game.stepProgress(q, i)
            val ok = p >= s.count
            val row = hrow().apply {
                gravity = Gravity.CENTER_VERTICAL
                background = Skin.panel(this@MainActivity, Skin.BLUE_ROW, Skin.BLUE_DARK, Color.rgb(70, 120, 160), 10f, 1.5f)
                setPadding(px(10), px(8), px(10), px(8))
            }
            row.addView(Skin.label(this, s.text, 14f, if (ok) Color.rgb(150, 230, 110) else Color.WHITE),
                LinearLayout.LayoutParams(0, -2, 1f))
            if (ok) {
                row.addView(Skin.label(this, "✔", 24f, Color.rgb(140, 230, 90), true))
            } else {
                row.addView(Skin.label(this, "$p/${s.count}", 15f, Color.WHITE, true), LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(10) })
                val btns = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
                if (q.implemented && s.type != "upgrade") {
                    btns.addView(Skin.button(this, "구매 💎${game.stepGemCost(q, i)}", Btn.ORANGE, 12f) {
                        if (game.buyStep(q, i)) dismiss()
                    }, LinearLayout.LayoutParams(px(104), -2))
                }
                if (q.implemented) {
                    btns.addView(Skin.button(this, "찾기", Btn.GREEN, 12f) { find(s) },
                        LinearLayout.LayoutParams(px(104), -2).apply { topMargin = px(4) })
                }
                row.addView(btns)
            }
            dlg.add(row, 8)
        }
        val reward = hrow().apply { gravity = Gravity.CENTER_VERTICAL }
        reward.addView(Skin.label(this, "보상:", 14f, Skin.GOLD, true), LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(10) })
        reward.addView(Skin.label(this, Fmt.res(q.reward), 15f, Color.WHITE, true))
        dlg.add(reward, 10)
        if (!q.implemented) {
            dlg.add(Skin.label(this, "🚧 필요한 기능이 아직 구현 안됨", 13f, Color.rgb(255, 200, 120)), 6)
            dlg.add(Skin.button(this, "건너뛰기 (보상 없음)", Btn.ORANGE) { game.completeQuest(q, false); dismiss() }, 6)
        }
        dlg.add(LinearLayout(this).apply {
            gravity = Gravity.CENTER
            addView(Skin.button(this@MainActivity, "닫기", Btn.TEAL) { dismiss() }, LinearLayout.LayoutParams(px(140), -2))
        }, 10)
        dlg.show()
    }

    /** 퀘스트 '찾기': 관련 건물·장애물로 카메라 이동, 짓기 걸음이면 상점 열기 */
    private fun find(s: QuestStep) {
        dismiss()
        val targets = s.target.split("|")
        when (s.type) {
            "build" -> Data.buildingOrNull(s.target)?.let { openStore(it.category) }
            "clear", "gather" -> {
                val o = game.obstacles.filter { it.type in targets && game.isUnlocked(it.x, it.y) }
                    .minByOrNull { Math.abs(it.x - 20) + Math.abs(it.y - 20) }
                if (o != null) { island.centerOn(o.x + 0.5f, o.y + 0.5f); showMsg("${o.def.emoji} 여기를 탭하세요") }
                else showMsg("근처에 대상이 없어요")
            }
            else -> {
                val b = game.buildings.firstOrNull { it.type == s.target }
                if (b != null) { island.centerOn(b.x + b.def.w / 2f, b.y + b.def.h / 2f); buildingDialog(b) }
                else Data.buildingOrNull(s.target)?.let { openStore(it.category) }
            }
        }
    }

    private fun questBook() {
        val dlg = dialog("📜 퀘스트")
        for (qid in game.activeQuests.keys) {
            val q = Data.quest(qid)
            dlg.add(Skin.button(this, "${questIcon(q)}  ${q.title}", if (q.implemented) Btn.TEAL else Btn.GRAY, 14f) { questDialog(q) })
        }
        dlg.add(Skin.label(this, "완료한 퀘스트 ${game.doneQuests.size}개", 12f, Color.GRAY), 10)
        dlg.show()
    }

    private fun questDoneDialog(q: QuestDef) {
        val dlg = dialog("퀘스트 완료!", 0.5f, blue = true)
        dlg.add(Skin.label(this, "🎉 ${q.title}", 17f, Color.WHITE, true).apply { gravity = Gravity.CENTER }, 0)
        dlg.add(Skin.label(this, "보상  ${Fmt.res(q.reward)}", 16f, Skin.GOLD, true).apply { gravity = Gravity.CENTER }, 10)
        dlg.add(LinearLayout(this).apply {
            gravity = Gravity.CENTER
            addView(Skin.button(this@MainActivity, "받기", Btn.GREEN) { dismiss() }, LinearLayout.LayoutParams(px(140), -2))
        }, 12)
        dlg.onClose = { if (advisorQueue.isNotEmpty() && advisor.visibility != View.VISIBLE) nextAdvisor() }
        dlg.show()
    }

    private fun levelUpDialog(lv: Int) {
        val dlg = dialog("새 레벨!", 0.5f, blue = true)
        val starView = StarBadge(this).apply { level = lv }
        dlg.add(LinearLayout(this).apply {
            gravity = Gravity.CENTER
            addView(starView, LinearLayout.LayoutParams(px(96), px(96)))
        }, 0)
        val unlocked = Data.buildings.filter { it.reqLevel == lv && it.buildable }
        if (unlocked.isNotEmpty()) {
            dlg.add(Skin.label(this, "새로 열린 건물", 13f, Skin.GOLD, true).apply { gravity = Gravity.CENTER }, 8)
            dlg.add(Skin.label(this, unlocked.joinToString("   ") { "${it.emoji} ${it.name}" + if (!it.implemented) "🚧" else "" }, 15f, Color.WHITE)
                .apply { gravity = Gravity.CENTER })
        }
        val deals = Data.buildings.flatMap { b -> b.deals.filter { it.reqLevel == lv }.map { "${it.emoji} ${b.name}: ${it.name}" } }
        if (deals.isNotEmpty()) dlg.add(Skin.label(this, deals.joinToString("\n"), 14f, Color.WHITE).apply { gravity = Gravity.CENTER }, 6)
        dlg.add(LinearLayout(this).apply {
            gravity = Gravity.CENTER
            addView(Skin.button(this@MainActivity, "좋아요", Btn.GREEN) { dismiss() }, LinearLayout.LayoutParams(px(140), -2))
        }, 12)
        dlg.show()
    }

    // =====================================================
    // 기타 창
    // =====================================================
    private fun islandDialog() {
        val dlg = dialog("🗺️ 섬 지도")
        for (isl in Data.islands) {
            val here = isl.id == "ancients"
            dlg.add(actionButton("${if (here) "📍" else "🏝️"} ${isl.name}" + if (here) "  (지금 섬)" else "",
                if (isl.implemented) null else "구현 안됨", if (here) Btn.TEAL else Btn.BROWN) { dismiss() })
        }
        dlg.show()
    }

    private fun expansionDialog(t: Territory?) {
        val dlg = dialog("🗺️ 영토 확장")
        if (t != null) {
            dlg.add(Skin.label(this, "🪧 ${t.name}  (${t.size})", 17f, Skin.INK, true), 0)
            dlg.add(Skin.label(this, "🪙 ${Fmt.num(t.gold)}   👷 ${t.workers}   ⏱️ ${Fmt.time(t.time)}\n또는 💎 ${t.gems}", 14f), 6)
        } else {
            dlg.add(Skin.label(this, "☁️ 아직 구름에 가려진 땅이에요", 15f, Skin.INK, true), 0)
        }
        dlg.add(actionButton("탐험하기", "영토 확장은 아직 구현 안됨", Btn.GREEN) {}, 10)
        dlg.show()
    }

    private fun progressDialog() {
        val dlg = dialog("🛠️ 개발 현황")
        for (f in Data.features) {
            dlg.add(Skin.label(this, "${if (f.implemented) "✅" else "🚧"} ${f.emoji} ${f.name}", 14f,
                if (f.implemented) Color.rgb(50, 110, 30) else Color.rgb(140, 120, 100)), 2)
        }
        dlg.add(sectionTitle("자원"), 10)
        dlg.add(Skin.label(this, Data.resources.joinToString("  ") { "${it.emoji}${it.name}${if (it.implemented) "" else "🚧"}" }, 13f))
        dlg.show()
    }

    private fun settingsDialog() {
        val dlg = dialog("⚙️ 설정")
        dlg.add(sectionTitle("시간 배속 (테스트용)"), 0)
        val row = hrow()
        for (s in GameState.SPEEDS) {
            row.addView(Skin.button(this, "x$s", if (game.speed == s) Btn.ORANGE else Btn.BROWN, 14f) {
                game.speed = s; dismiss(); settingsDialog()
            }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(6) })
        }
        dlg.add(row)
        dlg.add(sectionTitle("테스트 도구"), 12)
        dlg.add(Skin.button(this, "🪙+500  🍉+100  🪵+100", Btn.TEAL, 14f) {
            game.give(mapOf("gold" to 500, "food" to 100, "wood" to 100)); dismiss()
        })
        dlg.add(Skin.button(this, "💎 +20", Btn.TEAL, 14f) { game.gems += 20; dismiss() })
        dlg.add(Skin.button(this, "⭐ 다음 레벨까지 경험치", Btn.TEAL, 14f) {
            game.xpForNext()?.let { game.give(mapOf("xp" to (it - game.xp))) }; dismiss()
        })
        dlg.add(sectionTitle("저장"), 12)
        dlg.add(Skin.button(this, "🗑️ 새 게임 (진행 삭제)", Btn.ORANGE, 14f) {
            dismiss()
            AlertDialog.Builder(this).setTitle("정말 처음부터 시작할까요?")
                .setPositiveButton("새 게임") { _, _ ->
                    cancelBuild(); game.newGame(); questSig = "-"; seenQuests.clear(); advisorQueue.clear(); save()
                }
                .setNegativeButton("취소", null).show()
        })
        dlg.show()
    }

    private fun notImpl(name: String) {
        val dlg = dialog("🚧 구현 안됨", 0.5f)
        dlg.add(Skin.label(this, "$name 기능은 아직 구현 안됨\n원작 데이터를 쌓아가며 차례로 추가할 예정이에요.", 14f), 0)
        dlg.show()
    }

    // =====================================================
    // 헬퍼
    // =====================================================
    private fun dialog(title: String, width: Float = 0.6f, blue: Boolean = false): TribeDialog {
        dismiss()
        val d = TribeDialog(this, title, blue, width)
        openDialog = d
        return d
    }

    private fun dismiss() {
        openDialog?.dismiss()
        openDialog = null
    }

    private fun hrow() = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }

    private fun sectionTitle(t: String) = Skin.label(this, t, 15f, Color.rgb(150, 92, 30), true).apply {
        typeface = Typeface.create(Typeface.SERIF, Typeface.BOLD)
    }

    /** block 이 null 이면 누를 수 있는 버튼, 아니면 회색 + 사유 */
    private fun actionButton(t: String, block: String?, kind: Btn, sp: Float = 14f, onClick: () -> Unit): View {
        if (block == null) return Skin.button(this, t, kind, sp, onClick)
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        col.addView(Skin.button(this, t, Btn.GRAY, sp) { showMsg(block) })
        col.addView(Skin.label(this, "⛔ $block", 11f, Color.rgb(170, 60, 40)).apply { gravity = Gravity.CENTER })
        return col
    }
}
