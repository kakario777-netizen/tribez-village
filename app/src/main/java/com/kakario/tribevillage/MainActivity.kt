package com.kakario.tribevillage

import android.app.Activity
import android.app.AlertDialog
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.Button
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {

    private lateinit var game: GameState
    private lateinit var island: IslandView
    private lateinit var hud: LinearLayout
    private lateinit var questPanel: LinearLayout
    private lateinit var buildBar: LinearLayout
    private lateinit var msgView: TextView
    private val hudChips = HashMap<String, TextView>()

    private val handler = Handler(Looper.getMainLooper())
    private var lastTick = 0L
    private var lastSave = 0L
    private var hideMsgAt = 0L
    private var openDialog: AlertDialog? = null
    private var questSig = ""

    private val dp get() = resources.displayMetrics.density
    private fun px(v: Int) = (v * dp).toInt()

    // =====================================================
    // 생명주기
    // =====================================================
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        Data.load(this)

        game = GameState()
        val saved = getSharedPreferences("save", MODE_PRIVATE).getString("game", null)
        if (saved == null || !game.fromJson(saved)) game.newGame()

        game.onMessage = { showMsg(it) }
        game.onQuestDone = { q -> handler.post { questDoneDialog(q) } }
        game.onLevelUp = { lv -> handler.post { levelUpDialog(lv) } }

        val root = FrameLayout(this)
        island = IslandView(this, game)
        island.onTileTap = { x, y -> onTileTap(x, y) }
        root.addView(island, FrameLayout.LayoutParams(-1, -1))

        // 상단 HUD
        hud = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(px(6), px(4), px(6), px(4))
        }
        val hudScroll = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            addView(hud)
        }
        root.addView(hudScroll, FrameLayout.LayoutParams(-1, -2, Gravity.TOP))
        for (k in listOf("level", "gold", "gems", "food", "wood", "workers", "happy", "speed")) {
            val c = chip("")
            hudChips[k] = c
            hud.addView(c)
            c.setOnClickListener { hudTap(k) }
        }

        // 왼쪽 퀘스트 패널
        questPanel = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val qScroll = ScrollView(this).apply { addView(questPanel); isVerticalScrollBarEnabled = false }
        root.addView(qScroll, FrameLayout.LayoutParams(px(150), -1, Gravity.START).apply {
            topMargin = px(48); bottomMargin = px(8); leftMargin = px(6)
        })

        // 오른쪽 아래 메뉴
        val menu = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        listOf(
            "🏗️" to { storeDialog("house") },
            "🏝️" to { islandDialog() },
            "🦕" to { notImpl("공룡") },
            "🏆" to { notImpl("업적") },
            "🛒" to { notImpl("보석 상점") },
            "🛠️" to { progressDialog() },
            "⚙️" to { settingsDialog() }
        ).forEach { (icon, act) ->
            menu.addView(roundButton(icon, 46) { act() })
        }
        root.addView(menu, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END).apply {
            rightMargin = px(8); bottomMargin = px(8)
        })

        // 건설 모드 바
        buildBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            visibility = View.GONE
            gravity = Gravity.CENTER
            background = rounded(Color.argb(220, 255, 250, 235), 18)
            setPadding(px(8), px(6), px(8), px(6))
        }
        buildBar.addView(label("위치를 탭해서 옮기세요  ", 13, Color.DKGRAY))
        buildBar.addView(textButton("✔ 짓기", Color.rgb(90, 170, 80)) { confirmBuild() })
        buildBar.addView(textButton("✖ 취소", Color.rgb(200, 90, 80)) { cancelBuild() })
        root.addView(buildBar, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply {
            bottomMargin = px(64)
        })

        // 알림 메시지
        msgView = TextView(this).apply {
            setTextColor(Color.WHITE)
            textSize = 14f
            background = rounded(Color.argb(190, 30, 30, 30), 14)
            setPadding(px(14), px(6), px(14), px(6))
            visibility = View.GONE
        }
        root.addView(msgView, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply {
            topMargin = px(54)
        })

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
            handler.postDelayed(this, 100)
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
        getSharedPreferences("save", MODE_PRIVATE).edit().putString("game", game.toJson()).apply()
    }

    // =====================================================
    // HUD
    // =====================================================
    private fun updateHud() {
        val next = game.xpForNext()
        hudChips["level"]?.text = if (next != null) "Lv${game.level}  ⭐${game.xp}/$next" else "Lv${game.level}  ⭐${game.xp}"
        hudChips["gold"]?.text = "🪙 ${Fmt.num(game.gold)}"
        hudChips["gems"]?.text = "💎 ${game.gems}"
        hudChips["food"]?.text = "🍉 ${game.food}/${game.capacity}"
        hudChips["wood"]?.text = "🪵 ${game.wood}/${game.capacity}"
        hudChips["workers"]?.text = "👷 ${game.freeWorkers}/${game.population}"
        hudChips["happy"]?.text = "😊 ${game.happiness}"
        hudChips["speed"]?.text = "⏩ x${game.speed}"

        val sig = game.activeQuests.keys.joinToString(",")
        if (sig != questSig) {
            questSig = sig
            rebuildQuestPanel()
        }
    }

    private fun hudTap(k: String) {
        when (k) {
            "workers" -> showMsg("주민 ${game.population}명 중 ${game.busyWorkers}명 작업 중")
            "happy" -> showMsg("행복도 ${game.happiness} · 새 집을 지으려면 (주민 수 + 늘어날 주민) 이상 필요")
            "food", "wood" -> showMsg("창고 용량 ${game.capacity} (창고를 짓거나 올리면 늘어나요)")
            "speed" -> settingsDialog()
            "gems" -> notImpl("보석 상점")
            else -> {}
        }
    }

    private fun rebuildQuestPanel() {
        questPanel.removeAllViews()
        for (qid in game.activeQuests.keys) {
            val q = Data.quest(qid)
            val b = TextView(this).apply {
                text = (if (q.implemented) "📜 " else "🚧 ") + q.title
                textSize = 12f
                setTextColor(Color.rgb(60, 40, 20))
                background = rounded(Color.argb(225, 255, 240, 200), 12)
                setPadding(px(8), px(6), px(8), px(6))
                setOnClickListener { questDialog(q) }
            }
            questPanel.addView(b, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = px(4) })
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
        if (x in 0 until GameState.MAP && y in 0 until GameState.MAP && !game.isUnlocked(x, y)) {
            expansionDialog()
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
        if (!game.isUnlocked(o.x, o.y)) { expansionDialog(); return }
        if (!d.implemented) { notImpl("${d.name} 치우기 (돌 자원과 함께 구현 예정)"); return }
        if (d.cost.isEmpty() && d.workers <= 1) {
            game.workObstacle(o)
            return
        }
        val box = column()
        box.addView(label("${d.action}: ${Fmt.time(d.time)} · 👷${d.workers}", 14, Color.DKGRAY))
        box.addView(label("비용 ${Fmt.res(d.cost)}  →  보상 ${Fmt.res(d.reward)}", 14, Color.DKGRAY))
        if (d.est) box.addView(label("※ 추정 수치", 11, Color.GRAY))
        val block = game.obstacleBlock(o)
        box.addView(actionButton("${d.action}", block) { game.workObstacle(o); dismiss() })
        show("${d.emoji} ${d.name}", box)
    }

    // =====================================================
    // 건설 모드
    // =====================================================
    private fun startBuild(d: BuildingDef) {
        dismiss()
        island.ghost = d
        val (cx, cy) = island.screenToTile(island.width / 2f, island.height / 2f)
        var found = false
        loop@ for (r in 0..12) for (dy in -r..r) for (dx in -r..r) {
            if (game.canPlace(d, cx + dx, cy + dy)) {
                island.ghostX = cx + dx; island.ghostY = cy + dy
                found = true
                break@loop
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
    // 대화상자들
    // =====================================================
    private fun buildingDialog(b: BuildingInst) {
        val d = b.def
        val box = column()
        if (d.note.isNotEmpty()) box.addView(label(d.note, 12, Color.GRAY))

        // 상태
        when (b.state) {
            "construct", "upgrade", "deal" -> {
                val what = when (b.state) {
                    "construct" -> "건설 중"
                    "upgrade" -> "업그레이드 중"
                    else -> "${game.currentDeal(b)?.name ?: "작업"} 진행 중"
                }
                box.addView(label("⏱️ $what · 남은 시간 ${Fmt.time((b.jobEnd - game.clock).toLong())}", 15, Color.rgb(160, 90, 20)))
                val c = game.speedUpCost(b)
                box.addView(actionButton("💎$c 즉시 완료", if (game.gems < c) "보석 부족" else null) { game.speedUp(b); dismiss() })
            }
        }

        // 정보
        val info = mutableListOf<String>()
        if (b.level >= 1) {
            val l = d.levels[b.level - 1]
            if (d.levels[0].villagers > 0) info += "👷 주민 +${d.levels[0].villagers}"
            if (l.capacity > 0) info += "📦 용량 ${l.capacity}"
            if (l.happiness > 0) info += "😊 행복도 +${l.happiness}"
            if (d.tax.isNotEmpty()) {
                val t = d.tax[b.level - 1]
                info += "💰 세금 ${Fmt.res(t.reward)} / ${Fmt.time(t.time)}"
                if (b.state == "idle") info += "다음 세금까지 ${Fmt.time((b.taxAt - game.clock).toLong())}"
            }
        }
        if (info.isNotEmpty()) box.addView(label(info.joinToString("\n"), 13, Color.DKGRAY))

        // 딜
        if (d.deals.isNotEmpty() && b.level >= 1) {
            box.addView(section(if (d.category == "trade") "거래" else "생산"))
            for (deal in d.deals) {
                val t = "${deal.emoji} ${deal.name}  ${Fmt.time(deal.time)}\n${Fmt.res(deal.cost)} 👷${deal.workers}  →  ${Fmt.res(deal.reward)}"
                box.addView(actionButton(t, game.dealBlock(b, deal)) { game.startDeal(b, deal); dismiss() })
            }
        }

        // 업그레이드
        if (b.level >= 1 && b.level < d.maxLevel) {
            val l = d.levels[b.level]
            box.addView(section("업그레이드 → Lv${b.level + 1}"))
            val t = "⬆️ ${Fmt.time(l.time)}  ${Fmt.res(l.cost)} 👷${l.workers}\n보상 ${Fmt.res(l.reward)}" +
                    (if (l.capacity > 0) "  📦${l.capacity}" else "")
            box.addView(actionButton(t, game.upgradeBlock(b)) { game.upgrade(b); dismiss() })
        } else if (b.level >= d.maxLevel) {
            box.addView(label("최대 레벨", 12, Color.GRAY))
        }

        // 프레임만 있는 기능
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        row.addView(textButton("↔️ 이동", Color.GRAY) { notImpl("건물 이동") })
        row.addView(textButton("👑 엘리트", Color.GRAY) { notImpl("엘리트·익스클루시브") })
        box.addView(row)

        val title = "${d.emoji} ${d.name}" + if (b.level > 0) "  Lv${b.level}" else ""
        show(title, box)
    }

    private val storeTabs = listOf(
        "house" to "🏠 집", "production" to "🌱 생산", "trade" to "🍹 상업",
        "social" to "😊 사회", "storage" to "📦 창고", "decor" to "🌷 장식", "special" to "✨ 특별"
    )

    private fun storeDialog(tab: String) {
        val box = column()
        val tabs = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for ((id, name) in storeTabs) {
            tabs.addView(textButton(name, if (id == tab) Color.rgb(200, 140, 60) else Color.rgb(170, 160, 140)) {
                dismiss(); storeDialog(id)
            })
        }
        box.addView(HorizontalScrollView(this).apply { addView(tabs) })

        val list = Data.buildings.filter { it.category == tab && it.buildable }
        if (tab == "special" || list.isEmpty()) {
            box.addView(label("🚧 구현 안됨", 16, Color.rgb(180, 90, 40)))
        }
        for (d in list) {
            val block = game.buildBlock(d)
            val l = d.levels[0]
            val limit = game.maxCount(d)?.let { " (${game.count(d.id)}/$it)" } ?: ""
            val t = if (!d.implemented) "${d.emoji} ${d.name}  🚧 구현 안됨"
            else "${d.emoji} ${d.name}$limit  ${d.w}x${d.h}\n${Fmt.time(l.time)}  ${Fmt.res(l.cost)} 👷${l.workers}" +
                    (if (l.villagers > 0) "  주민+${l.villagers}" else "") +
                    (if (l.happiness > 0) "  😊+${l.happiness}" else "")
            box.addView(actionButton(t, block) { startBuild(d) })
        }
        show("🏗️ 상점", box)
    }

    private fun questDialog(q: QuestDef) {
        val box = column()
        q.steps.forEachIndexed { i, s ->
            val p = game.stepProgress(q, i)
            val ok = p >= s.count
            box.addView(label("${if (ok) "✅" else "⬜"} ${s.text}  ($p/${s.count})", 14, if (ok) Color.rgb(60, 140, 60) else Color.DKGRAY))
        }
        box.addView(section("보상"))
        box.addView(label(Fmt.res(q.reward), 14, Color.DKGRAY))
        if (!q.implemented) {
            box.addView(label("🚧 이 퀘스트에 필요한 기능은 아직 구현 안됨", 13, Color.rgb(180, 90, 40)))
            box.addView(actionButton("건너뛰기 (보상 없음)", null) { game.completeQuest(q, false); dismiss() })
        }
        show("📜 ${q.title}", box)
    }

    private fun questDoneDialog(q: QuestDef) {
        val box = column()
        box.addView(label("보상: ${Fmt.res(q.reward)}", 15, Color.DKGRAY))
        show("🎉 퀘스트 완료 · ${q.title}", box)
    }

    private fun levelUpDialog(lv: Int) {
        val box = column()
        val unlocked = Data.buildings.filter { it.reqLevel == lv && it.buildable }
        if (unlocked.isNotEmpty()) {
            box.addView(label("새로 열린 건물", 13, Color.GRAY))
            box.addView(label(unlocked.joinToString("\n") { "${it.emoji} ${it.name}" + if (!it.implemented) " (구현 안됨)" else "" }, 15, Color.DKGRAY))
        }
        val deals = Data.buildings.flatMap { b -> b.deals.filter { it.reqLevel == lv }.map { "${it.emoji} ${b.name}: ${it.name}" } }
        if (deals.isNotEmpty()) box.addView(label(deals.joinToString("\n"), 15, Color.DKGRAY))
        show("⭐ 레벨 $lv!", box)
    }

    private fun islandDialog() {
        val box = column()
        for (isl in Data.islands) {
            val t = "${if (isl.id == "ancients") "📍" else "🏝️"} ${isl.name}" + if (!isl.implemented) "  🚧 구현 안됨" else "  (현재 섬)"
            box.addView(actionButton(t, if (isl.implemented) null else "구현 안됨") { dismiss() })
        }
        show("🏝️ 섬 지도", box)
    }

    private fun expansionDialog() {
        val box = column()
        box.addView(label("🚧 영토 확장은 아직 구현 안됨 · 원작 데이터 미리보기", 13, Color.rgb(180, 90, 40)))
        val isl = Data.islands.first()
        for (t in isl.territories) {
            box.addView(label("🗺️ ${t.name} ${t.size}\n🪙${Fmt.num(t.gold)} 👷${t.workers} ⏱️${Fmt.time(t.time)}  또는 💎${t.gems}", 13, Color.DKGRAY))
        }
        show("🗺️ 영토 확장", box)
    }

    private fun progressDialog() {
        val box = column()
        for (f in Data.features) {
            box.addView(label("${if (f.implemented) "✅" else "🚧"} ${f.emoji} ${f.name}", 14, if (f.implemented) Color.rgb(50, 120, 50) else Color.GRAY))
        }
        box.addView(section("자원"))
        box.addView(label(Data.resources.joinToString("  ") { "${it.emoji}${it.name}${if (it.implemented) "" else "🚧"}" }, 13, Color.DKGRAY))
        show("🛠️ 개발 현황", box)
    }

    private fun settingsDialog() {
        val box = column()
        box.addView(section("시간 배속 (테스트용)"))
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (s in GameState.SPEEDS) {
            row.addView(textButton("x$s", if (game.speed == s) Color.rgb(200, 140, 60) else Color.rgb(170, 160, 140)) {
                game.speed = s; dismiss(); settingsDialog()
            })
        }
        box.addView(row)
        box.addView(section("테스트 도구"))
        box.addView(actionButton("🪙+500 🍉+100 🪵+100", null) {
            game.give(mapOf("gold" to 500, "food" to 100, "wood" to 100)); dismiss()
        })
        box.addView(actionButton("💎 +20", null) { game.gems += 20; dismiss() })
        box.addView(actionButton("⭐ 다음 레벨까지 경험치", null) {
            game.xpForNext()?.let { game.give(mapOf("xp" to (it - game.xp))) }; dismiss()
        })
        box.addView(section("저장"))
        box.addView(actionButton("🗑️ 새 게임 (진행 삭제)", null) {
            dismiss()
            AlertDialog.Builder(this).setTitle("정말 처음부터 시작할까요?")
                .setPositiveButton("새 게임") { _, _ -> cancelBuild(); game.newGame(); questSig = "-"; save(); island.requestLayout() }
                .setNegativeButton("취소", null).show()
        })
        show("⚙️ 설정", box)
    }

    private fun notImpl(name: String) {
        val box = column()
        box.addView(label("$name 기능은 아직 구현 안됨\n원작 데이터를 쌓아가며 순서대로 추가할 예정이에요.", 14, Color.DKGRAY))
        show("🚧 구현 안됨", box)
    }

    // =====================================================
    // UI 헬퍼
    // =====================================================
    private fun show(title: String, content: View) {
        dismiss()
        val scroll = ScrollView(this).apply { addView(content) }
        openDialog = AlertDialog.Builder(this)
            .setTitle(title)
            .setView(scroll)
            .setNegativeButton("닫기", null)
            .show()
    }

    private fun dismiss() {
        openDialog?.dismiss()
        openDialog = null
    }

    private fun column() = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(px(18), px(6), px(18), px(6))
    }

    private fun rounded(color: Int, radiusDp: Int) = GradientDrawable().apply {
        setColor(color); cornerRadius = radiusDp * dp
    }

    private fun chip(t: String) = TextView(this).apply {
        text = t
        textSize = 13f
        setTextColor(Color.rgb(60, 40, 20))
        typeface = Typeface.DEFAULT_BOLD
        background = rounded(Color.argb(230, 255, 245, 215), 14)
        setPadding(px(10), px(4), px(10), px(4))
        layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(5) }
    }

    private fun label(t: String, size: Int, color: Int) = TextView(this).apply {
        text = t
        textSize = size.toFloat()
        setTextColor(color)
        setPadding(0, px(4), 0, px(4))
    }

    private fun section(t: String) = TextView(this).apply {
        text = t
        textSize = 13f
        typeface = Typeface.DEFAULT_BOLD
        setTextColor(Color.rgb(140, 90, 40))
        setPadding(0, px(10), 0, px(2))
    }

    private fun textButton(t: String, color: Int, onClick: () -> Unit) = Button(this).apply {
        text = t
        isAllCaps = false
        textSize = 13f
        setTextColor(Color.WHITE)
        background = rounded(color, 12)
        setPadding(px(10), 0, px(10), 0)
        minHeight = px(38); minimumHeight = px(38)
        layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = px(6); topMargin = px(4) }
        setOnClickListener { onClick() }
    }

    private fun roundButton(icon: String, sizeDp: Int, onClick: () -> Unit) = TextView(this).apply {
        text = icon
        textSize = 22f
        gravity = Gravity.CENTER
        background = GradientDrawable().apply {
            shape = GradientDrawable.OVAL
            setColor(Color.argb(235, 255, 245, 215))
            setStroke(px(2), Color.rgb(200, 150, 80))
        }
        layoutParams = LinearLayout.LayoutParams(px(sizeDp), px(sizeDp)).apply { leftMargin = px(6) }
        setOnClickListener { onClick() }
    }

    /** block 이 null 이면 활성, 아니면 사유를 보여주고 비활성 */
    private fun actionButton(t: String, block: String?, onClick: () -> Unit): View {
        val v = TextView(this).apply {
            text = if (block == null) t else "$t\n⛔ $block"
            textSize = 13f
            setTextColor(if (block == null) Color.rgb(50, 35, 15) else Color.GRAY)
            background = rounded(if (block == null) Color.rgb(255, 228, 160) else Color.rgb(235, 232, 225), 12)
            setPadding(px(12), px(8), px(12), px(8))
            layoutParams = LinearLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = px(6) }
            setOnClickListener { if (block == null) onClick() else showMsg(block) }
        }
        return v
    }
}
