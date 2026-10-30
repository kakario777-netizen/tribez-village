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
 *   obstacles/<장애물id>.png         예) obstacles/tree.png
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

    fun get(name: String): Bitmap? {
        val key = "$name.png"
        if (key !in files) return null
        return cache.getOrPut(key) {
            try { ctx.assets.open("sprites/$key").use { BitmapFactory.decodeStream(it) } } catch (e: Exception) { null }
        }
    }

    fun building(id: String, level: Int, constructing: Boolean): Bitmap? =
        if (constructing) get("buildings/${id}_build") else (get("buildings/${id}_$level") ?: get("buildings/$id"))

    fun obstacle(id: String): Bitmap? = get("obstacles/$id")
}
