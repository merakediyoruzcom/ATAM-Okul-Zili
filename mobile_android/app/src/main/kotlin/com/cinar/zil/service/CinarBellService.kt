package com.cinar.zil.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import com.cinar.zil.CinarApplication
import com.cinar.zil.MainActivity
import com.cinar.zil.R
import com.cinar.zil.scheduler.BellSchedulerEngine
import com.cinar.zil.scheduler.ScheduledTrigger
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

class CinarBellService : Service() {
    private val serviceScope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private val schedulerEngine = BellSchedulerEngine()
    private var wakeLock: PowerManager.WakeLock? = null
    private var lastNotifText = ""

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
        acquireWakeLock()
        val notif = buildNotification("Sistem aktif — Zamanlayıcı başlatılıyor...")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK)
        } else {
            startForeground(NOTIF_ID, notif)
        }
        startLoop()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP_ALL) {
            (application as CinarApplication).audio.stopAll()
        }
        return START_STICKY
    }

    private fun startLoop() {
        val app = application as CinarApplication
        serviceScope.launch {
            while (isActive) {
                try {
                    val cal = Calendar.getInstance()
                    val cfg = app.repo.current
                    val st = schedulerEngine.evaluate(
                        nowCal = cal,
                        cfg = cfg,
                        isMusicPlaying = app.audio.isMusicPlaying,
                        isMusicPaused = app.audio.musicPaused,
                        currentTrackName = app.audio.currentTrackName,
                        audioStatus = app.audio.currentStatus,
                        onFadeOutMusic = { app.audio.stopBreakMusic(fadeMs = 1200) },
                        onTrigger = { trig -> handleTrigger(app, trig) },
                    )
                    app.schedulerState.value = st

                    val summary = "${st.nextBellText} | ${st.countdownText}"
                    if (summary != lastNotifText) {
                        lastNotifText = summary
                        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
                        nm.notify(NOTIF_ID, buildNotification(summary))
                    }
                } catch (_: Exception) {
                }
                delay(500)
            }
        }
    }

    private fun handleTrigger(app: CinarApplication, trig: ScheduledTrigger) {
        val dateStr = SimpleDateFormat("dd.MM.yyyy", Locale.US).format(Calendar.getInstance().time)
        when (trig) {
            is ScheduledTrigger.Bell -> {
                app.triggerBellNow(trig.bellKind, trig.title, trig.hhmm)
            }
            is ScheduledTrigger.ScheduledAnons -> {
                val it = trig.item
                app.repo.addHistory("🎙️ Zamanlı Anons: ${it.title}", trig.hhmm, dateStr)
                app.audio.playTtsAnnouncement(
                    text = it.text,
                    voiceStyle = it.voiceStyle,
                    rateLabel = it.rateLabel,
                    playJingle = it.playJingle,
                    label = it.title,
                )
            }
            is ScheduledTrigger.SpecialDayAnons -> {
                val it = trig.item
                app.repo.addHistory("🎉 Özel Gün: ${it.title}", trig.hhmm, dateStr)
                app.audio.playTtsAnnouncement(
                    text = it.text,
                    voiceStyle = it.voiceStyle,
                    rateLabel = it.rateLabel,
                    playJingle = it.playJingle,
                    label = it.title,
                )
            }
        }
    }

    private fun acquireWakeLock() {
        try {
            val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
            wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "CinarZil::SchedulerWakeLock").apply {
                acquire(24 * 60 * 60 * 1000L)
            }
        } catch (_: Exception) {
        }
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val ch = NotificationChannel(
                CHANNEL_ID,
                "Çınar Akıllı Zil Zamanlayıcı",
                NotificationManager.IMPORTANCE_LOW,
            ).apply {
                description = "Okul zil saatleri, teneffüs müziği ve sesli anons servisi"
            }
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            nm.createNotificationChannel(ch)
        }
    }

    private fun buildNotification(text: String): Notification {
        val openIntent = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val stopIntent = PendingIntent.getService(
            this,
            1,
            Intent(this, CinarBellService::class.java).apply { action = ACTION_STOP_ALL },
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle("Çınar Akıllı Zil v1.3")
            .setContentText(text)
            .setOngoing(true)
            .setContentIntent(openIntent)
            .addAction(0, "Sesleri Sustur", stopIntent)
            .build()
    }

    override fun onDestroy() {
        serviceScope.cancel()
        try {
            wakeLock?.let { if (it.isHeld) it.release() }
        } catch (_: Exception) {
        }
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val CHANNEL_ID = "cinar_zil_service_channel"
        const val NOTIF_ID = 1001
        const val ACTION_STOP_ALL = "com.cinar.zil.ACTION_STOP_ALL"

        fun start(context: Context) {
            val intent = Intent(context, CinarBellService::class.java)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(intent)
            } else {
                context.startService(intent)
            }
        }
    }
}
