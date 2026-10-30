package com.kakario.tribevillage

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/** 원작 위키 기반 정적 데이터 (assets/data 폴더의 json) */

typealias Res = Map<String, Int>

data class ResourceDef(
    val id: String, val name: String, val emoji: String,
    val storable: Boolean, val implemented: Boolean
)

data class HouseReq(val type: String, val count: Int, val level: Int)

data class LevelDef(
    val time: Long, val cost: Res, val workers: Int, val reward: Res,
    val villagers: Int, val capacity: Int, val happiness: Int,
    val reqLevel: Int, val reqHouse: HouseReq?, val speedUp: Int
)

data class TaxDef(val time: Long, val reward: Res)

data class DealDef(
    val id: String, val name: String, val emoji: String, val minLevel: Int, val reqLevel: Int,
    val time: Long, val cost: Res, val workers: Int, val reward: Res, val speedUp: Int
)

data class BuildingDef(
    val id: String, val name: String, val nameEn: String, val emoji: String,
    val category: String, val w: Int, val h: Int, val max: Int?, val maxByMain: List<Int>?,
    val reqLevel: Int, val reqMain: Int, val implemented: Boolean, val buildable: Boolean,
    val happinessExempt: Boolean, val color: Int, val note: String,
    val levels: List<LevelDef>, val tax: List<TaxDef>, val deals: List<DealDef>
) {
    val maxLevel get() = levels.size
    val isHouse get() = category == "house"
}

data class ObstacleDef(
    val id: String, val name: String, val emoji: String, val w: Int, val h: Int,
    val action: String, val time: Long, val cost: Res, val workers: Int, val reward: Res,
    val regrow: Long, val persistent: Boolean, val est: Boolean, val implemented: Boolean
)

data class QuestStep(
    val type: String, val target: String, val deal: String?, val count: Int,
    val level: Int, val text: String
)

data class QuestDef(
    val id: String, val title: String, val after: List<String>,
    val steps: List<QuestStep>, val reward: Res, val implemented: Boolean,
    val giver: String, val desc: String
)

data class Giver(val name: String, val emoji: String)

data class Territory(
    val name: String, val size: String, val gold: Int, val workers: Int,
    val time: Long, val gems: Int, val area: Area?, val est: Boolean = false, val id: String = name
)

data class IslandDef(
    val id: String, val name: String, val nameEn: String,
    val implemented: Boolean, val territories: List<Territory>,
    val mapFile: String?, val startArea: Area?
)

/** 지형 타일 */
object Terrain {
    const val SEA = '~'; const val SAND = '.'; const val GRASS = ','; const val FLOWER = '*'
    const val FOREST = 'f'; const val PATH = '='; const val ROCK = '^'; const val WATER = 'w'
    const val BRIDGE = 'b'
    fun buildable(c: Char) = c == GRASS || c == FLOWER || c == FOREST
    fun walkable(c: Char) = c == GRASS || c == FLOWER || c == FOREST || c == PATH || c == SAND || c == BRIDGE
}

data class FeatureDef(val id: String, val name: String, val emoji: String, val implemented: Boolean)

object Data {
    lateinit var resources: List<ResourceDef>
    lateinit var buildings: List<BuildingDef>
    lateinit var obstacles: List<ObstacleDef>
    lateinit var quests: List<QuestDef>
    lateinit var islands: List<IslandDef>
    lateinit var features: List<FeatureDef>
    lateinit var xpStart: List<Int>
    lateinit var start: Res
    lateinit var givers: Map<String, Giver>
    /** 첫 섬 지형 [y][x] */
    lateinit var map: List<String>
    val mapSize get() = map.size

    fun tile(x: Int, y: Int): Char =
        if (y < 0 || y >= map.size || x < 0 || x >= map[y].length) Terrain.SEA else map[y][x]

    private var loaded = false

    fun building(id: String) = buildings.first { it.id == id }
    fun buildingOrNull(id: String) = buildings.firstOrNull { it.id == id }
    fun obstacle(id: String) = obstacles.first { it.id == id }
    fun quest(id: String) = quests.first { it.id == id }
    fun res(id: String) = resources.firstOrNull { it.id == id }

    fun load(ctx: Context) {
        if (loaded) return
        fun read(name: String) = ctx.assets.open("data/$name").bufferedReader(Charsets.UTF_8).use { it.readText() }

        resources = JSONArray(read("resources.json")).objects().map {
            ResourceDef(it.getString("id"), it.getString("name"), it.getString("emoji"),
                it.optBoolean("storable"), it.optBoolean("implemented", true))
        }

        buildings = JSONArray(read("buildings.json")).objects().map { b ->
            val size = b.getJSONArray("size")
            BuildingDef(
                id = b.getString("id"), name = b.getString("name"), nameEn = b.optString("nameEn"),
                emoji = b.getString("emoji"), category = b.getString("category"),
                w = size.getInt(0), h = size.getInt(1),
                max = if (b.isNull("max") || !b.has("max")) null else b.getInt("max"),
                maxByMain = b.optJSONArray("maxByMain")?.ints(),
                reqLevel = b.optInt("reqLevel", 1), reqMain = b.optInt("reqMain", 1),
                implemented = b.optBoolean("implemented", true), buildable = b.optBoolean("buildable", true),
                happinessExempt = b.optBoolean("happinessExempt", false),
                color = parseColor(b.optString("color", "#999999")),
                note = b.optString("note", ""),
                levels = b.optJSONArray("levels")?.objects()?.map { l ->
                    val hr = l.optJSONObject("reqHouse")
                    LevelDef(
                        time = parseTime(l.optString("time", "0:00")), cost = res(l.optJSONObject("cost")),
                        workers = l.optInt("workers", 0), reward = res(l.optJSONObject("reward")),
                        villagers = l.optInt("villagers", 0), capacity = l.optInt("capacity", 0),
                        happiness = l.optInt("happiness", 0), reqLevel = l.optInt("reqLevel", 0),
                        reqHouse = hr?.let { HouseReq(it.getString("type"), it.getInt("count"), it.getInt("level")) },
                        speedUp = l.optInt("speedUp", 1)
                    )
                } ?: emptyList(),
                tax = b.optJSONArray("tax")?.objects()?.map {
                    TaxDef(parseTime(it.getString("time")), res(it.optJSONObject("reward")))
                } ?: emptyList(),
                deals = b.optJSONArray("deals")?.objects()?.map { d ->
                    DealDef(
                        id = d.getString("id"), name = d.getString("name"), emoji = d.optString("emoji", ""),
                        minLevel = d.optInt("minLevel", 1), reqLevel = d.optInt("reqLevel", 0),
                        time = parseTime(d.getString("time")), cost = res(d.optJSONObject("cost")),
                        workers = d.optInt("workers", 1), reward = res(d.optJSONObject("reward")),
                        speedUp = d.optInt("speedUp", 1)
                    )
                } ?: emptyList()
            )
        }

        obstacles = JSONObject(read("obstacles.json")).getJSONArray("list").objects().map { o ->
            val size = o.getJSONArray("size")
            ObstacleDef(
                id = o.getString("id"), name = o.getString("name"), emoji = o.getString("emoji"),
                w = size.getInt(0), h = size.getInt(1), action = o.optString("action", "치우기"),
                time = parseTime(o.optString("time", "0:10")), cost = res(o.optJSONObject("cost")),
                workers = o.optInt("workers", 1), reward = res(o.optJSONObject("reward")),
                regrow = if (o.has("regrow")) parseTime(o.getString("regrow")) else 0L,
                persistent = o.optBoolean("persistent", false), est = o.optBoolean("est", false),
                implemented = o.optBoolean("implemented", true)
            )
        }

        quests = JSONObject(read("quests.json")).getJSONArray("list").objects().map { q ->
            QuestDef(
                id = q.getString("id"), title = q.getString("title"),
                after = q.optJSONArray("after")?.strings() ?: emptyList(),
                steps = q.getJSONArray("steps").objects().map { s ->
                    QuestStep(
                        type = s.getString("type"), target = s.optString("target", ""),
                        deal = if (s.has("deal")) s.getString("deal") else null,
                        count = s.optInt("count", 1), level = s.optInt("level", 1),
                        text = s.optString("text", "")
                    )
                },
                reward = res(q.optJSONObject("reward")),
                implemented = q.optBoolean("implemented", true),
                giver = q.optString("giver", "aurora"), desc = q.optString("desc", "")
            )
        }
        val gv = JSONObject(read("quests.json")).optJSONObject("givers")
        val gm = HashMap<String, Giver>()
        if (gv != null) {
            val ks = gv.keys()
            while (ks.hasNext()) {
                val k = ks.next()
                val o = gv.getJSONObject(k)
                gm[k] = Giver(o.getString("name"), o.getString("emoji"))
            }
        }
        givers = gm

        val isl = JSONObject(read("islands.json"))
        start = res(isl.optJSONObject("start"))
        islands = isl.getJSONArray("islands").objects().map { i ->
            // 영토가 별도 파일이면 거기서 읽음 (큰 지도용, make_map.py 생성)
            val tf = if (i.has("territoriesFile")) JSONObject(read(i.getString("territoriesFile"))) else i
            IslandDef(
                id = i.getString("id"), name = i.getString("name"), nameEn = i.optString("nameEn"),
                implemented = i.optBoolean("implemented", false),
                territories = tf.optJSONArray("territories")?.objects()?.map { t ->
                    Territory(t.getString("name"), t.optString("size"), t.optInt("gold"), t.optInt("workers"),
                        parseTime(t.optString("time", "0:00")), t.optInt("gems"), area(t.optJSONArray("area")),
                        t.optBoolean("est", false), t.optString("id", t.getString("name")))
                } ?: emptyList(),
                mapFile = if (i.has("map")) i.getString("map") else null,
                startArea = area(tf.optJSONArray("startArea"))
            )
        }
        map = read(islands.first().mapFile ?: "map_ancients.txt").lines().filter { it.isNotBlank() }

        features = JSONArray(read("features.json")).objects().map {
            FeatureDef(it.getString("id"), it.getString("name"), it.getString("emoji"), it.optBoolean("implemented"))
        }

        xpStart = JSONObject(read("levels.json")).getJSONArray("xpStart").ints()
        loaded = true
    }

    // ---------- helpers ----------
    private fun JSONArray.objects(): List<JSONObject> = (0 until length()).map { getJSONObject(it) }
    private fun JSONArray.ints(): List<Int> = (0 until length()).map { getInt(it) }
    private fun JSONArray.strings(): List<String> = (0 until length()).map { getString(it) }

    private fun res(o: JSONObject?): Res {
        if (o == null) return emptyMap()
        val m = LinkedHashMap<String, Int>()
        val keys = o.keys()
        while (keys.hasNext()) {
            val k = keys.next()
            if (!k.startsWith("_")) m[k] = o.optInt(k, 0)
        }
        return m
    }

    private fun area(a: JSONArray?): Area? =
        if (a == null || a.length() < 4) null else Area(a.getInt(0), a.getInt(1), a.getInt(2), a.getInt(3))

    private fun parseColor(s: String): Int = try {
        android.graphics.Color.parseColor(s)
    } catch (e: Exception) {
        0xFF999999.toInt()
    }

    /** "m:ss" 또는 "h:mm:ss" → 초 */
    fun parseTime(s: String): Long {
        val parts = s.trim().split(":").map { it.toLongOrNull() ?: 0L }
        return when (parts.size) {
            3 -> parts[0] * 3600 + parts[1] * 60 + parts[2]
            2 -> parts[0] * 60 + parts[1]
            1 -> parts[0]
            else -> 0L
        }
    }
}

object Fmt {
    fun time(sec: Long): String {
        val s = if (sec < 0) 0 else sec
        val h = s / 3600
        val m = (s % 3600) / 60
        val ss = s % 60
        return if (h > 0) String.format("%d:%02d:%02d", h, m, ss) else String.format("%d:%02d", m, ss)
    }

    fun res(r: Res): String {
        if (r.isEmpty()) return "무료"
        return r.entries.joinToString("  ") { (k, v) ->
            val d = Data.res(k)
            "${d?.emoji ?: k}${num(v)}"
        }
    }

    fun num(v: Int): String = when {
        v >= 1_000_000 -> String.format("%.1fM", v / 1_000_000.0)
        v >= 10_000 -> String.format("%.1fK", v / 1000.0)
        else -> v.toString()
    }
}
