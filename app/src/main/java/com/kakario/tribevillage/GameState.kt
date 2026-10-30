package com.kakario.tribevillage

import org.json.JSONArray
import org.json.JSONObject
import kotlin.random.Random

/** 맵 위 건물 1채 */
class BuildingInst(val uid: Int, val type: String, var x: Int, var y: Int) {
    var level = 0              // 0 = 최초 건설 중
    var state = "idle"         // construct, upgrade, deal, ready, idle
    var jobStart = 0.0
    var jobEnd = 0.0
    var jobWorkers = 0
    var dealId: String? = null
    var taxAt = 0.0            // 집: 세금이 차는 시각
    val def get() = Data.building(type)
}

/** 맵 위 장애물(나무·덤불 등) */
class ObstacleInst(val uid: Int, val type: String, val x: Int, val y: Int) {
    var state = "idle"         // idle, work, regrow
    var jobStart = 0.0
    var jobEnd = 0.0
    var jobWorkers = 0
    val def get() = Data.obstacle(type)
}

data class Area(val x0: Int, val y0: Int, val x1: Int, val y1: Int) {
    fun contains(x: Int, y: Int) = x in x0 until x1 && y in y0 until y1
}

class GameState {
    companion object {
        val MAP get() = Data.mapSize
        val SPEEDS = listOf(1, 10, 60, 600)
        const val SAVE_VERSION = 6
    }

    // ---- 자원 ----
    var gold = 0
    var gems = 0
    var food = 0
    var wood = 0
    var xp = 0
    var level = 1

    // ---- 시간 ----
    var clock = 0.0            // 게임 내부 시계(초)
    var speed = 10             // 테스트용 배속

    val buildings = mutableListOf<BuildingInst>()
    val obstacles = mutableListOf<ObstacleInst>()
    val areas = mutableListOf<Area>()
    private var nextUid = 1

    // ---- 퀘스트 ----
    val activeQuests = LinkedHashMap<String, IntArray>()
    val doneQuests = LinkedHashSet<String>()

    // ---- 콜백 ----
    var onMessage: (String) -> Unit = {}
    var onQuestDone: (QuestDef) -> Unit = {}
    var onLevelUp: (Int) -> Unit = {}

    // =====================================================
    // 계산 값
    // =====================================================
    val mainLevel get() = buildings.firstOrNull { it.type == "main" }?.level ?: 1

    val population: Int
        get() = buildings.sumOf { b ->
            if (b.level >= 1) b.def.levels[0].villagers else 0
        }

    val busyWorkers: Int
        get() = buildings.sumOf { if (it.state in listOf("construct", "upgrade", "deal")) it.jobWorkers else 0 } +
                obstacles.sumOf { if (it.state == "work") it.jobWorkers else 0 }

    val freeWorkers get() = population - busyWorkers

    val happiness: Int
        get() = buildings.sumOf { b ->
            if (b.level >= 1) b.def.levels.getOrNull(b.level - 1)?.happiness ?: 0 else 0
        }

    val capacity: Int
        get() = buildings.filter { it.type == "warehouse" && it.level >= 1 }
            .sumOf { it.def.levels[it.level - 1].capacity }

    fun amount(id: String) = when (id) {
        "gold" -> gold; "gems" -> gems; "food" -> food; "wood" -> wood; "xp" -> xp
        else -> 0
    }

    fun xpForNext(): Int? = Data.xpStart.getOrNull(level)   // level L → 다음 레벨 시작 경험치
    fun xpForCur(): Int = Data.xpStart.getOrNull(level - 1) ?: 0

    fun count(type: String) = buildings.count { it.type == type }

    fun maxCount(def: BuildingDef): Int? {
        val byMain = def.maxByMain
        if (byMain != null && byMain.isNotEmpty()) return byMain.getOrElse(mainLevel - 1) { byMain.last() }
        return def.max
    }

    // =====================================================
    // 새 게임
    // =====================================================
    fun newGame() {
        buildings.clear(); obstacles.clear(); areas.clear()
        activeQuests.clear(); doneQuests.clear()
        nextUid = 1
        clock = 0.0
        gold = Data.start["gold"] ?: 800
        food = Data.start["food"] ?: 80
        wood = Data.start["wood"] ?: 0
        gems = Data.start["gems"] ?: 10
        xp = 0; level = 1

        val start = Data.islands.first().startArea ?: Area(8, 8, 24, 24)
        areas += start
        // 본관·창고는 시작 영토 가운데쯤 (make_map.py 가 그 자리를 풀밭으로 비워 둠)
        val mx = start.x0 + 10; val my = start.y0 + 10
        buildings += BuildingInst(nextUid++, "main", mx, my).apply { level = 1 }
        buildings += BuildingInst(nextUid++, "warehouse", mx - 4, my + 1).apply { level = 1 }
        touch()

        val n = MAP
        val used = BooleanArray(n * n)
        for (b in buildings) for (j in b.y - 1 until b.y + b.def.h + 1) for (i in b.x - 1 until b.x + b.def.w + 1)
            if (i in 0 until n && j in 0 until n) used[j * n + i] = true
        val rnd = Random(20121)
        fun tryPlace(type: String, x: Int, y: Int, inside: Boolean): Boolean {
            val d = Data.obstacle(type)
            if (x < 0 || y < 0 || x + d.w > n || y + d.h > n) return false
            for (j in y until y + d.h) for (i in x until x + d.w) {
                if (used[j * n + i] || !Terrain.buildable(Data.tile(i, j))) return false
                if (start.contains(i, j) != inside) return false
            }
            for (j in y until y + d.h) for (i in x until x + d.w) used[j * n + i] = true
            obstacles += ObstacleInst(nextUid++, type, x, y)
            return true
        }
        fun placeObs(type: String, count: Int) {
            var placed = 0; var tries = 0
            while (placed < count && tries < 3000) {
                tries++
                if (tryPlace(type, rnd.nextInt(start.x0, start.x1), rnd.nextInt(start.y0, start.y1), true)) placed++
            }
        }
        // 시작 영토 (24x24): 원작 초반처럼 정리할 거리들
        placeObs("big_tree", 2); placeObs("tree", 34); placeObs("apple_tree", 5); placeObs("stump", 7)
        placeObs("berry_bush", 5); placeObs("bush", 9); placeObs("grass", 10)
        placeObs("stone", 6); placeObs("big_stone", 2)
        touch()
        addScenery()

        refreshQuests()
    }

    /**
     * 잠긴 땅의 숲·바위 (배경). 항상 같은 씨앗으로 다시 만들 수 있어서 저장하지 않음.
     * 열린 땅에는 만들지 않음 (그쪽은 저장된 것을 씀). uid 는 1,000,000 부터.
     */
    fun addScenery() {
        val n = MAP
        val used = BooleanArray(n * n)
        for (b in buildings) for (j in b.y - 1 until b.y + b.def.h + 1) for (i in b.x - 1 until b.x + b.def.w + 1)
            if (i in 0 until n && j in 0 until n) used[j * n + i] = true
        for (o in obstacles) for (j in o.y until o.y + o.def.h) for (i in o.x until o.x + o.def.w)
            if (i in 0 until n && j in 0 until n) used[j * n + i] = true
        val rnd = Random(777)
        var k = 0
        for (y in 0 until n) for (x in 0 until n) {
            val t = Data.tile(x, y)
            val p = when (t) { Terrain.FOREST -> 0.55f; Terrain.GRASS -> 0.13f; Terrain.FLOWER -> 0.05f; else -> 0f }
            if (p <= 0f) continue
            val roll = rnd.nextFloat(); val r = rnd.nextFloat()
            val uid = 1_000_000 + k++
            if (roll >= p) continue
            val type = when {
                r < 0.03f -> "big_tree"
                r < 0.06f -> "stone"
                r < 0.12f -> "bush"
                r < 0.14f -> "berry_bush"
                r < 0.17f -> "apple_tree"
                else -> "tree"
            }
            val d = Data.obstacle(type)
            if (x + d.w > n || y + d.h > n) continue
            var ok = true
            for (j in y until y + d.h) for (i in x until x + d.w)
                if (used[j * n + i] || !Terrain.buildable(Data.tile(i, j)) || isUnlocked(i, j)) ok = false
            if (!ok) continue
            for (j in y until y + d.h) for (i in x until x + d.w) used[j * n + i] = true
            obstacles += ObstacleInst(uid, type, x, y)
        }
        touch()
    }

    // =====================================================
    // 타일·배치
    // =====================================================
    fun isUnlocked(x: Int, y: Int) = areas.any { it.contains(x, y) }

    fun isUnlockedRect(x: Int, y: Int, w: Int, h: Int): Boolean {
        for (i in x until x + w) for (j in y until y + h) if (!isUnlocked(i, j)) return false
        return true
    }

    private fun overlaps(ax: Int, ay: Int, aw: Int, ah: Int, bx: Int, by: Int, bw: Int, bh: Int) =
        ax < bx + bw && bx < ax + aw && ay < by + bh && by < ay + ah

    fun isFree(x: Int, y: Int, w: Int, h: Int, ignoreUid: Int = -1, margin: Boolean = false): Boolean {
        if (x < 0 || y < 0 || x + w > MAP || y + h > MAP) return false
        val m = if (margin) 1 else 0
        for (j in y - m until y + h + m) for (i in x - m until x + w + m) {
            val b = buildingAt(i, j)
            if (b != null && b.uid != ignoreUid) return false
        }
        for (j in y until y + h) for (i in x until x + w) {
            val o = obstacleAt(i, j)
            if (o != null && o.uid != ignoreUid) return false
        }
        return true
    }

    // ---- 위치 색인 (큰 지도에서 빠르게 찾기) ----
    private var bGrid: Array<BuildingInst?> = arrayOfNulls(0)
    private var oGrid: Array<ObstacleInst?> = arrayOfNulls(0)
    private var gridDirty = true
    fun touch() { gridDirty = true }

    private fun ensureGrid() {
        if (!gridDirty) return
        val n = MAP
        bGrid = arrayOfNulls(n * n); oGrid = arrayOfNulls(n * n)
        for (b in buildings) for (j in b.y until b.y + b.def.h) for (i in b.x until b.x + b.def.w)
            if (i in 0 until n && j in 0 until n) bGrid[j * n + i] = b
        for (o in obstacles) for (j in o.y until o.y + o.def.h) for (i in o.x until o.x + o.def.w)
            if (i in 0 until n && j in 0 until n) oGrid[j * n + i] = o
        gridDirty = false
    }

    fun terrainOk(x: Int, y: Int, w: Int, h: Int): Boolean {
        for (i in x until x + w) for (j in y until y + h) if (!Terrain.buildable(Data.tile(i, j))) return false
        return true
    }

    fun canPlace(def: BuildingDef, x: Int, y: Int) =
        isUnlockedRect(x, y, def.w, def.h) && terrainOk(x, y, def.w, def.h) && isFree(x, y, def.w, def.h)

    /** 탭한 타일이 속한 잠긴 영토 */
    fun territoryAt(x: Int, y: Int): Territory? =
        Data.islands.first().territories.firstOrNull { it.area?.contains(x, y) == true }

    /** 퀘스트 걸음 보석 구매 비용 (추정: 남은 개수당 3) */
    fun stepGemCost(q: QuestDef, i: Int): Int = (q.steps[i].count - stepProgress(q, i)).coerceAtLeast(0) * 3

    fun buyStep(q: QuestDef, i: Int): Boolean {
        val s = q.steps[i]
        if (s.type == "upgrade") { onMessage("업그레이드 걸음은 구매할 수 없어요"); return false }
        val c = stepGemCost(q, i)
        if (gems < c) { onMessage("💎 보석이 부족해요"); return false }
        gems -= c
        activeQuests[q.id]?.let { it[i] = s.count }
        checkQuests()
        return true
    }

    fun buildingAt(x: Int, y: Int): BuildingInst? {
        if (x < 0 || y < 0 || x >= MAP || y >= MAP) return null
        ensureGrid(); return bGrid[y * MAP + x]
    }
    fun obstacleAt(x: Int, y: Int): ObstacleInst? {
        if (x < 0 || y < 0 || x >= MAP || y >= MAP) return null
        ensureGrid(); return oGrid[y * MAP + x]
    }

    // =====================================================
    // 자원
    // =====================================================
    fun canAfford(cost: Res) = cost.all { (k, v) -> amount(k) >= v }

    fun missing(cost: Res): Res = cost.filter { (k, v) -> amount(k) < v }.mapValues { (k, v) -> v - amount(k) }

    fun pay(cost: Res) {
        for ((k, v) in cost) when (k) {
            "gold" -> gold -= v; "gems" -> gems -= v; "food" -> food -= v; "wood" -> wood -= v
        }
    }

    /** 보상 지급. 창고 초과분은 버려지고 메시지 */
    fun give(r: Res) {
        var lost = false
        for ((k, v) in r) when (k) {
            "gold" -> gold += v
            "gems" -> gems += v
            "xp" -> addXp(v)
            "food" -> { val n = minOf(capacity, food + v); if (n < food + v) lost = true; food = maxOf(food, n) }
            "wood" -> { val n = minOf(capacity, wood + v); if (n < wood + v) lost = true; wood = maxOf(wood, n) }
        }
        if (lost) onMessage("📦 창고가 가득 차서 일부 자원을 받지 못했어요")
    }

    private fun addXp(v: Int) {
        xp += v
        while (true) {
            val next = xpForNext() ?: break
            if (xp >= next) {
                level++
                onLevelUp(level)
            } else break
        }
    }

    // =====================================================
    // 건설
    // =====================================================
    /** 건설 불가 사유 (null이면 가능) */
    fun buildBlock(def: BuildingDef): String? {
        if (!def.implemented) return "구현 안됨"
        if (!def.buildable) return "건설 불가"
        if (level < def.reqLevel) return "레벨 ${def.reqLevel} 필요"
        if (mainLevel < def.reqMain) return "본관 ${def.reqMain}레벨 필요"
        maxCount(def)?.let { if (count(def.id) >= it) return "최대 ${it}개" }
        val l = def.levels[0]
        if (def.isHouse && !def.happinessExempt) {
            val need = population + l.villagers
            if (happiness < need) return "행복도 ${need} 필요 (현재 $happiness)"
        }
        if (freeWorkers < l.workers) return "쉬는 일꾼 ${l.workers}명 필요"
        if (!canAfford(l.cost)) return "부족: " + Fmt.res(missing(l.cost))
        return null
    }

    fun build(def: BuildingDef, x: Int, y: Int): Boolean {
        val block = buildBlock(def)
        if (block != null) { onMessage(block); return false }
        if (!canPlace(def, x, y)) { onMessage("그 자리에는 지을 수 없어요"); return false }
        val l = def.levels[0]
        pay(l.cost)
        val b = BuildingInst(nextUid++, def.id, x, y)
        buildings += b
        touch()
        if (l.time <= 0) {
            finishConstruct(b)
        } else {
            b.state = "construct"
            b.jobStart = clock; b.jobEnd = clock + l.time; b.jobWorkers = l.workers
        }
        event("build", def.id)
        return true
    }

    fun upgradeBlock(b: BuildingInst): String? {
        val def = b.def
        if (b.state != "idle") return "작업 중"
        if (b.level >= def.maxLevel) return "최대 레벨"
        val l = def.levels[b.level]
        if (l.reqLevel > 0 && level < l.reqLevel) return "레벨 ${l.reqLevel} 필요"
        l.reqHouse?.let { hr ->
            val hd = Data.buildingOrNull(hr.type)
            val n = buildings.count { it.type == hr.type && it.level >= hr.level }
            if (n < hr.count) return "${hd?.name ?: hr.type} ${hr.count}채를 ${hr.level}레벨까지 ($n/${hr.count})"
        }
        val unimpl = l.cost.keys.filter { Data.res(it)?.implemented == false }
        if (unimpl.isNotEmpty()) return "${unimpl.joinToString { Data.res(it)?.name ?: it }} 자원 구현 안됨"
        if (freeWorkers < l.workers) return "쉬는 일꾼 ${l.workers}명 필요"
        if (!canAfford(l.cost)) return "부족: " + Fmt.res(missing(l.cost))
        return null
    }

    fun upgrade(b: BuildingInst): Boolean {
        val block = upgradeBlock(b)
        if (block != null) { onMessage(block); return false }
        val l = b.def.levels[b.level]
        pay(l.cost)
        if (l.time <= 0) {
            b.level++
            give(l.reward)
            event("upgrade", b.type)
        } else {
            b.state = "upgrade"
            b.jobStart = clock; b.jobEnd = clock + l.time; b.jobWorkers = l.workers
        }
        return true
    }

    private fun finishConstruct(b: BuildingInst) {
        val def = b.def
        b.level = 1
        b.state = "idle"
        b.jobWorkers = 0
        if (def.tax.isNotEmpty()) b.taxAt = clock + def.tax[0].time
        give(def.levels[0].reward)
        onMessage("${def.emoji} ${def.name} 완성!")
    }

    // =====================================================
    // 딜(생산·거래)
    // =====================================================
    fun dealBlock(b: BuildingInst, d: DealDef): String? {
        if (b.state != "idle") return "작업 중"
        if (b.level < d.minLevel) return "건물 ${d.minLevel}레벨 필요"
        if (d.reqLevel > 0 && level < d.reqLevel) return "레벨 ${d.reqLevel} 필요"
        if (freeWorkers < d.workers) return "쉬는 일꾼 ${d.workers}명 필요"
        if (!canAfford(d.cost)) return "부족: " + Fmt.res(missing(d.cost))
        return null
    }

    fun startDeal(b: BuildingInst, d: DealDef): Boolean {
        val block = dealBlock(b, d)
        if (block != null) { onMessage(block); return false }
        pay(d.cost)
        b.state = "deal"
        b.dealId = d.id
        b.jobStart = clock; b.jobEnd = clock + d.time; b.jobWorkers = d.workers
        event("deal", b.type, d.id)
        return true
    }

    fun currentDeal(b: BuildingInst) = b.dealId?.let { id -> b.def.deals.firstOrNull { it.id == id } }

    fun collect(b: BuildingInst) {
        if (b.state == "ready") {
            currentDeal(b)?.let { give(it.reward); onMessage("${it.emoji} ${Fmt.res(it.reward)}") }
            b.state = "idle"; b.dealId = null
        }
    }

    // =====================================================
    // 세금
    // =====================================================
    fun taxReady(b: BuildingInst) = b.def.tax.isNotEmpty() && b.level >= 1 && b.state == "idle" && clock >= b.taxAt

    fun collectTax(b: BuildingInst) {
        if (!taxReady(b)) return
        val t = b.def.tax[b.level - 1]
        give(t.reward)
        b.taxAt = clock + t.time
        onMessage("💰 ${Fmt.res(t.reward)}")
        event("tax", b.type)
    }

    // =====================================================
    // 즉시 완료(보석)
    // =====================================================
    fun speedUpCost(b: BuildingInst): Int = when (b.state) {
        "construct" -> b.def.levels[0].speedUp
        "upgrade" -> b.def.levels.getOrNull(b.level)?.speedUp ?: 1
        "deal" -> currentDeal(b)?.speedUp ?: 1
        else -> 0
    }.coerceAtLeast(1)

    fun speedUp(b: BuildingInst) {
        val c = speedUpCost(b)
        if (gems < c) { onMessage("💎 보석이 부족해요"); return }
        gems -= c
        b.jobEnd = clock
        tick(0.0)
    }

    // =====================================================
    // 장애물
    // =====================================================
    fun obstacleBlock(o: ObstacleInst): String? {
        val d = o.def
        if (!d.implemented) return "구현 안됨"
        if (!isUnlocked(o.x, o.y)) return "아직 잠긴 영토예요 (영토 확장 구현 안됨)"
        if (o.state == "work") return "작업 중"
        if (o.state == "regrow") return "열매가 다시 열리는 중 (${Fmt.time((o.jobEnd - clock).toLong())})"
        if (freeWorkers < d.workers) return "쉬는 일꾼 ${d.workers}명 필요"
        if (!canAfford(d.cost)) return "부족: " + Fmt.res(missing(d.cost))
        return null
    }

    fun workObstacle(o: ObstacleInst): Boolean {
        val block = obstacleBlock(o)
        if (block != null) { onMessage(block); return false }
        val d = o.def
        pay(d.cost)
        o.state = "work"
        o.jobStart = clock; o.jobEnd = clock + d.time; o.jobWorkers = d.workers
        return true
    }

    // =====================================================
    // 진행
    // =====================================================
    fun advance(realSeconds: Double) {
        tick(realSeconds * speed)
    }

    fun tick(gameSeconds: Double) {
        clock += gameSeconds
        for (b in buildings.toList()) {
            if (b.state in listOf("construct", "upgrade", "deal") && clock >= b.jobEnd) {
                when (b.state) {
                    "construct" -> finishConstruct(b)
                    "upgrade" -> {
                        val l = b.def.levels[b.level]
                        b.level++
                        b.state = "idle"; b.jobWorkers = 0
                        give(l.reward)
                        if (b.def.tax.isNotEmpty()) b.taxAt = minOf(b.taxAt, clock + b.def.tax[b.level - 1].time)
                        onMessage("${b.def.emoji} ${b.def.name} ${b.level}레벨!")
                        event("upgrade", b.type)
                    }
                    "deal" -> { b.state = "ready"; b.jobWorkers = 0 }
                }
            }
        }
        for (o in obstacles.toList()) {
            if (o.state == "work" && clock >= o.jobEnd) {
                val d = o.def
                give(d.reward)
                onMessage("${d.emoji} ${Fmt.res(d.reward)}")
                if (d.persistent) {
                    o.state = "regrow"; o.jobWorkers = 0
                    o.jobStart = clock; o.jobEnd = clock + d.regrow
                    event("gather", d.id)
                } else {
                    obstacles.remove(o)
                    touch()
                    event("clear", d.id)
                }
            } else if (o.state == "regrow" && clock >= o.jobEnd) {
                o.state = "idle"
            }
        }
    }

    // =====================================================
    // 퀘스트
    // =====================================================
    private fun event(type: String, target: String, deal: String? = null) {
        for ((qid, prog) in activeQuests) {
            val q = Data.quest(qid)
            q.steps.forEachIndexed { i, s ->
                if (s.type != type) return@forEachIndexed
                if (target !in s.target.split("|")) return@forEachIndexed
                if (s.deal != null && s.deal != deal) return@forEachIndexed
                if (prog[i] < s.count) prog[i]++
            }
        }
        checkQuests()
    }

    fun stepProgress(q: QuestDef, i: Int): Int {
        val s = q.steps[i]
        return if (s.type == "upgrade") {
            buildings.count { it.type == s.target && it.level >= s.level }.coerceAtMost(s.count)
        } else activeQuests[q.id]?.getOrNull(i) ?: 0
    }

    fun questComplete(q: QuestDef) = q.implemented && q.steps.indices.all { stepProgress(q, it) >= q.steps[it].count }

    fun checkQuests() {
        val done = activeQuests.keys.map { Data.quest(it) }.filter { questComplete(it) }
        for (q in done) completeQuest(q, true)
    }

    fun completeQuest(q: QuestDef, withReward: Boolean) {
        if (q.id !in activeQuests) return
        activeQuests.remove(q.id)
        doneQuests += q.id
        if (withReward) {
            give(q.reward)
            onQuestDone(q)
        }
        refreshQuests()
    }

    fun refreshQuests() {
        for (q in Data.quests) {
            if (q.id in doneQuests || q.id in activeQuests) continue
            if (q.after.all { it in doneQuests }) activeQuests[q.id] = IntArray(q.steps.size)
        }
        // 상태 기준 걸음이 이미 충족된 경우
        val done = activeQuests.keys.map { Data.quest(it) }.filter { questComplete(it) }
        for (q in done) completeQuest(q, true)
    }

    // =====================================================
    // 저장/불러오기
    // =====================================================
    fun toJson(): String {
        val o = JSONObject()
        o.put("v", SAVE_VERSION)
        o.put("gold", gold); o.put("gems", gems); o.put("food", food); o.put("wood", wood)
        o.put("xp", xp); o.put("level", level)
        o.put("clock", clock); o.put("speed", speed); o.put("nextUid", nextUid)
        o.put("areas", JSONArray().apply { areas.forEach { put(JSONArray(listOf(it.x0, it.y0, it.x1, it.y1))) } })
        o.put("buildings", JSONArray().apply {
            buildings.forEach { b ->
                put(JSONObject().apply {
                    put("uid", b.uid); put("type", b.type); put("x", b.x); put("y", b.y)
                    put("level", b.level); put("state", b.state)
                    put("jobStart", b.jobStart); put("jobEnd", b.jobEnd); put("jobWorkers", b.jobWorkers)
                    put("dealId", b.dealId ?: ""); put("taxAt", b.taxAt)
                })
            }
        })
        o.put("obstacles", JSONArray().apply {
            obstacles.filter { isUnlocked(it.x, it.y) }.forEach { ob ->
                put(JSONObject().apply {
                    put("uid", ob.uid); put("type", ob.type); put("x", ob.x); put("y", ob.y)
                    put("state", ob.state); put("jobStart", ob.jobStart); put("jobEnd", ob.jobEnd)
                    put("jobWorkers", ob.jobWorkers)
                })
            }
        })
        o.put("active", JSONObject().apply {
            activeQuests.forEach { (k, v) -> put(k, JSONArray(v.toList())) }
        })
        o.put("done", JSONArray(doneQuests.toList()))
        return o.toString()
    }

    fun fromJson(s: String): Boolean = try {
        val o = JSONObject(s)
        if (o.optInt("v", 1) != SAVE_VERSION) throw IllegalStateException("old save")
        gold = o.getInt("gold"); gems = o.getInt("gems"); food = o.getInt("food"); wood = o.getInt("wood")
        xp = o.getInt("xp"); level = o.getInt("level")
        clock = o.getDouble("clock"); speed = o.optInt("speed", 10); nextUid = o.getInt("nextUid")
        areas.clear()
        o.getJSONArray("areas").let { a ->
            for (i in 0 until a.length()) {
                val r = a.getJSONArray(i)
                areas += Area(r.getInt(0), r.getInt(1), r.getInt(2), r.getInt(3))
            }
        }
        buildings.clear()
        o.getJSONArray("buildings").let { a ->
            for (i in 0 until a.length()) {
                val j = a.getJSONObject(i)
                if (Data.buildingOrNull(j.getString("type")) == null) continue
                buildings += BuildingInst(j.getInt("uid"), j.getString("type"), j.getInt("x"), j.getInt("y")).apply {
                    level = j.getInt("level"); state = j.getString("state")
                    jobStart = j.getDouble("jobStart"); jobEnd = j.getDouble("jobEnd"); jobWorkers = j.getInt("jobWorkers")
                    dealId = j.optString("dealId", "").ifEmpty { null }; taxAt = j.getDouble("taxAt")
                }
            }
        }
        obstacles.clear()
        o.getJSONArray("obstacles").let { a ->
            for (i in 0 until a.length()) {
                val j = a.getJSONObject(i)
                if (Data.obstacles.none { it.id == j.getString("type") }) continue
                obstacles += ObstacleInst(j.getInt("uid"), j.getString("type"), j.getInt("x"), j.getInt("y")).apply {
                    state = j.getString("state"); jobStart = j.getDouble("jobStart"); jobEnd = j.getDouble("jobEnd")
                    jobWorkers = j.getInt("jobWorkers")
                }
            }
        }
        touch()
        addScenery()
        activeQuests.clear()
        o.getJSONObject("active").let { a ->
            val keys = a.keys()
            while (keys.hasNext()) {
                val k = keys.next()
                if (Data.quests.none { it.id == k }) continue
                val arr = a.getJSONArray(k)
                val q = Data.quest(k)
                activeQuests[k] = IntArray(q.steps.size) { if (it < arr.length()) arr.getInt(it) else 0 }
            }
        }
        doneQuests.clear()
        o.getJSONArray("done").let { a -> for (i in 0 until a.length()) doneQuests += a.getString(i) }
        touch()
        refreshQuests()
        true
    } catch (e: Exception) {
        false
    }
}
