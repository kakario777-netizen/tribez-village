package com.kakario.tribevillage

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory

/**
 * 나중에 디자인 그림을 넣으면 자동으로 임시 도형 대신 쓰이게 하는 창구.
 *
 * assets/sprites/ 아래에 PNG를 넣으면 된다 (없으면 임시 그래픽):
 *   buildings/<건물id>_<레벨>.png   예) buildings/hut_2.png  (없으면 buildings/<건물id>.png)
 *   buildings/<건물id>_build.png    건설 중 모습
 *   obstacles/<장애물id>.png         예) obstacles/tree.png  (여러 장이면 tree_1, tree_2 … 섞어 씀)
 *   obstacles/<장애물id>_empty.png   열매가 다시 열리는 중 (산딸기)
 *   villager.png                     걸어다니는 주민
 * 그림은 바닥 가운데를 기준으로, 가로 폭이 건물 바닥 마름모 폭에 맞춰 그려진다.
 */
object Sprites {
    private val cache = HashMap<String, Bitmap?>()
    private var files: Set<String> = emptySet()
    private lateinit var ctx: Context

    fun init(c: Context) {
        ctx = c.applicationContext
        val found = HashSet<String>()
        fun walk(dir: String) {
            val list = try { ctx.assets.list(dir) } catch (e: Exception) { null } ?: return
            for (name in list) {
                val path = if (dir.isEmpty()) name else "$dir/$name"
                if (name.endsWith(".png")) found += path.removePrefix("sprites/") else walk(path)
            }
        }
        walk("sprites")
        files = found
    }

    @Synchronized
    fun get(name: String): Bitmap? {
        val key = "$name.png"
        if (key !in files) return null
        return cache.getOrPut(key) {
            try {
                ctx.assets.open("sprites/$key").use {
                    BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inPreferredConfig = Bitmap.Config.ARGB_8888; inScaled = false })
                }?.also { b -> b.setHasMipMap(true) }   // 멀리 볼 때 줄여도 계단·자글거림 없이
            } catch (e: Exception) { null }
        }
    }

    fun building(id: String, level: Int, constructing: Boolean): Bitmap? =
        if (constructing) get("buildings/${id}_build") else (get("buildings/${id}_$level") ?: get("buildings/$id") ?: get("buildings/${id}_empty"))

    private val variantCache = HashMap<String, List<String>>()

    /** 같은 종류 여러 장(<id>_1, <id>_2 ...)이 있으면 uid 로 골라 섞어 씀. regrow=true 면 <id>_empty 우선 */
    @Synchronized
    fun obstacle(id: String, uid: Int = 0, regrow: Boolean = false): Bitmap? {
        if (regrow) get("obstacles/${id}_empty")?.let { return it }
        val vars = variantCache.getOrPut(id) {
            (1..20).map { "obstacles/${id}_$it" }.filter { "$it.png" in files }
        }
        if (vars.isNotEmpty()) return get(vars[Math.floorMod(uid * 7 + 3, vars.size)])
        return get("obstacles/$id")
    }
}
