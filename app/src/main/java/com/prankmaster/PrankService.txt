package com.prankmaster

import android.app.*
import android.content.*
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.view.*

class PrankService : Service() {
    private var blood: BloodView? = null
    private val wm by lazy { getSystemService(WindowManager::class.java) }

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            val locked = getSystemService(KeyguardManager::class.java).isKeyguardLocked
            if (i.action == Intent.ACTION_USER_PRESENT || !locked) show()
        }
    }

    override fun onBind(i: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel("jeu", "Prank", NotificationManager.IMPORTANCE_LOW))
        val off = PendingIntent.getService(this, 0,
            Intent(this, PrankService::class.java).setAction("STOP"),
            PendingIntent.FLAG_IMMUTABLE)
        val n = Notification.Builder(this, "jeu")
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle("Prank Master armé")
            .setContentText("Touche ici pour arrêter le prank")
            .setContentIntent(off)
            .build()
        if (Build.VERSION.SDK_INT >= 34)
            startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        else startForeground(1, n)
        registerReceiver(receiver, IntentFilter().apply {
            addAction(Intent.ACTION_SCREEN_ON)
            addAction(Intent.ACTION_USER_PRESENT)
        })
    }

    override fun onStartCommand(i: Intent?, flags: Int, id: Int): Int {
        if (i?.action == "STOP") stopSelf()
        return START_NOT_STICKY
    }

    private fun params(w: Int, h: Int, extra: Int) = WindowManager.LayoutParams(
        w, h, WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
        WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or extra, PixelFormat.TRANSLUCENT)

    private fun show() {
        if (blood != null) return
        val view = BloodView(this) { stopSelf() }
        val full = params(-1, -1, WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        // Android 12+ : au-delà de 0.8, les touches ne passent plus à travers
        full.alpha = 0.8f
        wm.addView(view, full)
        blood = view
    }

    override fun onDestroy() {
        unregisterReceiver(receiver)
        blood?.let { wm.removeView(it) }
        super.onDestroy()
    }
}
