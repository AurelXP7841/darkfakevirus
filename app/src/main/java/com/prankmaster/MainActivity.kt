package com.prankmaster

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.widget.*

class MainActivity : Activity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val title = TextView(this).apply {
            text = "PRANK MASTER\nfor Friends"
            textSize = 30f
            gravity = Gravity.CENTER
        }
        val consent = CheckBox(this).apply {
            text = "La personne a accepté de participer à un jeu surprise, " +
                "n'a pas de problème cardiaque et ne sera pas au volant."
        }
        val arm = Button(this).apply {
            text = "PRÊT À ARMER"
            isEnabled = false
            setOnClickListener { arm() }
        }
        val disarm = Button(this).apply {
            text = "Désarmer"
            setOnClickListener { stopService(Intent(context, PrankService::class.java)) }
        }
        consent.setOnCheckedChangeListener { _, ok -> arm.isEnabled = ok }
        setContentView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(60, 60, 60, 60)
            listOf(title, consent, arm, disarm).forEach { addView(it) }
        })
        if (Build.VERSION.SDK_INT >= 33)
            requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 1)
    }

    private fun arm() {
        if (!Settings.canDrawOverlays(this)) {
            Toast.makeText(this, "Autorise la superposition puis reviens", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:$packageName")))
            return
        }
        if (!getSystemService(android.app.NotificationManager::class.java).areNotificationsEnabled()) {
            Toast.makeText(this, "Active les notifications (pour pouvoir stopper)", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
            return
        }
        startForegroundService(Intent(this, PrankService::class.java))
        Toast.makeText(this, "Armé ! Verrouille le téléphone.", Toast.LENGTH_LONG).show()
        finish()
    }
}
