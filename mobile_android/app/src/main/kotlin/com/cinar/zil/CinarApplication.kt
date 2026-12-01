package com.cinar.zil

import android.app.Application
import com.cinar.zil.audio.AudioEngine
import com.cinar.zil.audio.TtsAnnouncementEngine
import com.cinar.zil.data.ConfigRepository
import com.cinar.zil.scheduler.SchedulerState
import java.io.File
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import kotlinx.coroutines.flow.MutableStateFlow

class CinarApplication : Application() {
    lateinit var repo: ConfigRepository
        private set
    lateinit var tts: TtsAnnouncementEngine
        private set
    lateinit var audio: AudioEngine
        private set

    val schedulerState = MutableStateFlow(SchedulerState())

    override fun onCreate() {
        super.onCreate()
        repo = ConfigRepository(File(filesDir, "cinar_config.json"))
        tts = TtsAnnouncementEngine(this)
        audio = AudioEngine(this, repo, tts)
    }

    fun triggerBellNow(bellKind: String, title: String, hhmm: String? = null) {
        val now = Calendar.getInstance()
        val timeStr = hhmm ?: SimpleDateFormat("HH:mm", Locale.US).format(now.time)
        val dateStr = SimpleDateFormat("dd.MM.yyyy", Locale.US).format(now.time)
        val bs = repo.current.bellSounds
        val (melody, anons) = when (bellKind) {
            "student" -> bs.studentMelody to (if (bs.studentAnonsEnabled) bs.studentAnonsAsset else "")
            "teacher" -> bs.teacherMelody to (if (bs.teacherAnonsEnabled) bs.teacherAnonsAsset else "")
            "break" -> bs.breakMelody to (if (bs.breakAnonsEnabled) bs.breakAnonsAsset else "")
            "paydos" -> bs.paydosMelody to (if (bs.paydosAnonsEnabled) bs.paydosAnonsAsset else "")
            else -> bs.breakMelody to ""
        }
        repo.addHistory(title, timeStr, dateStr)
        audio.playBellSequence(
            melodySource = melody,
            anonsSource = anons,
            bellKind = bellKind,
            label = title,
        )
    }
}
