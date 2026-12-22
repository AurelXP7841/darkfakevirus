package com.prankmaster

import android.content.Context
import android.graphics.*
import android.os.SystemClock
import android.view.View
import kotlin.math.*
import kotlin.random.Random

class BloodView(c: Context, private val done: () -> Unit) : View(c) {
    private class Drip(val x: Float, val w: Float, val max: Float, val born: Float, val speed: Float)

    private val duration = 300f // secondes pour passer de 10 km à 0
    private val start = SystemClock.elapsedRealtime()
    private var ended = 0L
    private val drips = List(70) { i ->
        Drip(Random.nextFloat(), 6f + Random.nextFloat() * 22f,
            0.2f + Random.nextFloat() * 0.8f,
            if (i < 20) Random.nextFloat() * 8f else Random.nextFloat() * 240f,
            0.015f + Random.nextFloat() * 0.035f)
    }
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val txt = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        textAlign = Paint.Align.CENTER
        typeface = Typeface.DEFAULT_BOLD
        setShadowLayer(12f, 0f, 0f, Color.BLACK)
    }
    private val dark = Color.rgb(85, 0, 0)
    private val red = Color.rgb(150, 3, 5)

    override fun onDraw(cv: Canvas) {
        val t = (SystemClock.elapsedRealtime() - start) / 1000f
        if (t >= duration) reveal(cv) else {
            blood(cv, t)
            if (t > 6f) texts(cv, t)
        }
        postInvalidateDelayed(33)
    }

    private fun blood(cv: Canvas, t: Float) {
        val w = width.toFloat()
        val h = height.toFloat()
        val d = resources.displayMetrics.density
        paint.shader = LinearGradient(0f, 0f, 0f, h, dark, red, Shader.TileMode.CLAMP)
        // nappe du haut, au bord irrégulier
        val top = h * min(0.16f, t * 0.012f)
        val path = Path().apply {
            moveTo(0f, 0f)
            var x = 0f
            while (x <= w + 20f) {
                lineTo(x, top * (1f + 0.25f * sin(x / 47f) + 0.15f * sin(x / 19f)))
                x += 12f
            }
            lineTo(w, 0f)
            close()
        }
        cv.drawPath(path, paint)
        for (p in drips) {
            val age = t - p.born
            if (age <= 0f) continue
            val len = h * p.max * (1f - exp(-age * p.speed * 3f))
            val x = p.x * w
            val r = p.w * d / 4f
            path.reset()
            path.moveTo(x - r * 1.8f, 0f)
            path.quadTo(x - r * 0.6f, top + r * 3f, x - r * 0.55f, len)
            path.lineTo(x + r * 0.55f, len)
            path.quadTo(x + r * 0.6f, top + r * 3f, x + r * 1.8f, 0f)
            path.close()
            cv.drawPath(path, paint)
            cv.drawOval(x - r, len - r, x + r, len + r * 1.7f, paint)
        }
        // reflets brillants sur les gouttes
        paint.shader = null
        paint.color = Color.argb(90, 255, 190, 190)
        for (p in drips) {
            val age = t - p.born
            if (age <= 0f) continue
            val len = h * p.max * (1f - exp(-age * p.speed * 3f))
            val r = p.w * d / 4f
            cv.drawCircle(p.x * w - r * 0.35f, len + r * 0.2f, r * 0.2f, paint)
        }
    }

    private fun line(cv: Canvas, s: String, y: Float, size: Float, color: Int = Color.WHITE) {
        txt.textSize = size * width
        txt.color = color
        cv.drawText(s, width / 2f, y * height, txt)
    }

    private fun texts(cv: Canvas, t: Float) {
        line(cv, "NOUS VOUS LOCALISONS", 0.40f, 0.072f)
        if (t < 14f) return
        val km = 10f * (1f - (t - 14f) / (duration - 14f))
        line(cv, "Nous sommes à", 0.48f, 0.055f)
        line(cv, "%.2f km".format(km), 0.58f, 0.15f, Color.rgb(255, 40, 40))
        line(cv, "La chasse commence, courez.", 0.66f, 0.055f)
    }

    private fun reveal(cv: Canvas) {
        if (ended == 0L) ended = SystemClock.elapsedRealtime()
        val e = (SystemClock.elapsedRealtime() - ended) / 1000f
        cv.drawColor(Color.rgb(30, 110, 220))
        val colors = intArrayOf(Color.RED, Color.YELLOW, Color.GREEN, Color.MAGENTA, Color.CYAN)
        val r = width * 0.08f
        for (i in 0 until 15) {
            val x = width * ((i * 0.37f) % 1f)
            val y = height * (1.1f + (i % 5) * 0.12f) - e * height * 0.13f
            paint.color = Color.WHITE
            paint.strokeWidth = 3f
            cv.drawLine(x, y, x, y + r * 3f, paint)
            paint.color = colors[i % colors.size]
            cv.drawOval(x - r, y - r * 1.25f, x + r, y + r * 1.25f, paint)
        }
        line(cv, "Ceci était un prank !", 0.42f, 0.09f)
        line(cv, "😄", 0.60f, 0.3f)
        if (e > 15f) post(done)
    }
}
