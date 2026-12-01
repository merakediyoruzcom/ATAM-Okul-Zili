package com.cinar.zil

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.cinar.zil.data.DAYS_TR
import com.cinar.zil.service.CinarBellService
import com.cinar.zil.ui.components.TopStatusHeader
import com.cinar.zil.ui.screens.AnonsScreen
import com.cinar.zil.ui.screens.CeremonyAndSoundsScreen
import com.cinar.zil.ui.screens.MusicScreen
import com.cinar.zil.ui.screens.ScheduleScreen
import com.cinar.zil.ui.screens.SettingsScreen
import com.cinar.zil.ui.screens.SpecialDaysScreen
import com.cinar.zil.ui.theme.CinarZilTheme
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

class MainActivity : ComponentActivity() {
    private var pendingBellPickKind: String? = null

    private val notifPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { }

    private val pickMusicLauncher = registerForActivityResult(
        ActivityResultContracts.OpenMultipleDocuments()
    ) { uris ->
        if (uris.isNullOrEmpty()) return@registerForActivityResult
        val app = application as CinarApplication
        val added = mutableListOf<String>()
        uris.forEach { uri ->
            try {
                contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
            } catch (_: Exception) {
            }
            added.add(uri.toString())
        }
        app.repo.update { cfg ->
            val merged = (cfg.musicTracks + added).distinct()
            cfg.copy(musicTracks = merged)
        }
        Toast.makeText(this, "${added.size} parça müzik listesine eklendi", Toast.LENGTH_SHORT).show()
    }

    private val pickBellMelodyLauncher = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri ->
        val kind = pendingBellPickKind ?: return@registerForActivityResult
        pendingBellPickKind = null
        if (uri == null) return@registerForActivityResult
        try {
            contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
        } catch (_: Exception) {
        }
        val app = application as CinarApplication
        val u = uri.toString()
        app.repo.update { cfg ->
            val bs = cfg.bellSounds
            val nextBs = when (kind) {
                "student" -> bs.copy(studentMelody = u)
                "teacher" -> bs.copy(teacherMelody = u)
                "break" -> bs.copy(breakMelody = u)
                "paydos" -> bs.copy(paydosMelody = u)
                else -> bs
            }
            cfg.copy(bellSounds = nextBs)
        }
        Toast.makeText(this, "Zil melodisi güncellendi", Toast.LENGTH_SHORT).show()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED
            ) {
                notifPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
            }
        }
        CinarBellService.start(this)

        val app = application as CinarApplication
        setContent {
            val cfg by app.repo.configFlow.collectAsState()
            val schedState by app.schedulerState.collectAsState()

            CinarZilTheme(darkTheme = cfg.darkTheme) {
                CinarMobileRoot(
                    app = app,
                    cfg = cfg,
                    schedState = schedState,
                    onPickMusicTracks = { pickMusicLauncher.launch(arrayOf("audio/*")) },
                    onPickMelodyFile = { kind ->
                        pendingBellPickKind = kind
                        pickBellMelodyLauncher.launch(arrayOf("audio/*"))
                    },
                    onShowToast = { msg ->
                        runOnUiThread { Toast.makeText(this, msg, Toast.LENGTH_SHORT).show() }
                    },
                )
            }
        }
    }
}

@Composable
private fun CinarMobileRoot(
    app: CinarApplication,
    cfg: com.cinar.zil.data.AppConfig,
    schedState: com.cinar.zil.scheduler.SchedulerState,
    onPickMusicTracks: () -> Unit,
    onPickMelodyFile: (String) -> Unit,
    onShowToast: (String) -> Unit,
) {
    var selectedTab by remember { mutableIntStateOf(0) }
    val navTabs = listOf(
        "📅" to "Saatler",
        "🎙️" to "Anons",
        "🎉" to "Özel",
        "🎵" to "Müzik",
        "🇹🇷" to "Tören",
        "⚙️" to "Ayar",
    )

    Scaffold(
        topBar = {
            Column {
                TopStatusHeader(
                    schoolName = cfg.schoolName,
                    systemPaused = cfg.systemPaused,
                    state = schedState,
                    onTogglePause = {
                        val nextPaused = !cfg.systemPaused
                        app.repo.update { it.copy(systemPaused = nextPaused) }
                        if (nextPaused) app.audio.stopAll()
                    },
                    onStopAll = { app.audio.stopAll() },
                )
            }
        },
        bottomBar = {
            NavigationBar {
                navTabs.forEachIndexed { idx, (icon, label) ->
                    NavigationBarItem(
                        selected = selectedTab == idx,
                        onClick = { selectedTab = idx },
                        icon = { Text(icon, fontSize = 18.sp) },
                        label = { Text(label, fontSize = 10.sp, fontWeight = FontWeight.SemiBold, maxLines = 1) },
                    )
                }
            }
        },
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding),
        ) {
            when (selectedTab) {
                0 -> ScheduleScreen(
                    cfg = cfg,
                    onUpdateSchedule = { day, rows ->
                        app.repo.update { cur ->
                            val next = cur.schedules.toMutableMap()
                            next[day] = rows
                            cur.copy(schedules = next)
                        }
                    },
                    onCopyDayToWeekdays = { sourceDay ->
                        app.repo.update { cur ->
                            val src = cur.schedules[sourceDay].orEmpty()
                            val next = cur.schedules.toMutableMap()
                            DAYS_TR.take(5).forEach { d -> next[d] = src }
                            cur.copy(schedules = next)
                        }
                        onShowToast("$sourceDay programı hafta içine kopyalandı")
                    },
                    onApplyWizard = { targetDay, rows, applyWeekdays ->
                        app.repo.update { cur ->
                            val next = cur.schedules.toMutableMap()
                            if (applyWeekdays) {
                                DAYS_TR.take(5).forEach { d -> next[d] = rows }
                            } else {
                                next[targetDay] = rows
                            }
                            cur.copy(schedules = next)
                        }
                        onShowToast("Ders programı oluşturuldu")
                    },
                )

                1 -> AnonsScreen(
                    cfg = cfg,
                    onSpeakNow = { text, voice, rate, jingle, label ->
                        val now = Calendar.getInstance()
                        val tStr = SimpleDateFormat("HH:mm", Locale.US).format(now.time)
                        val dStr = SimpleDateFormat("dd.MM.yyyy", Locale.US).format(now.time)
                        app.repo.addHistory("🎙️ Anons: $label", tStr, dStr)
                        app.audio.playTtsAnnouncement(
                            text = text,
                            voiceStyle = voice,
                            rateLabel = rate,
                            playJingle = jingle,
                            label = label,
                            onError = onShowToast,
                        )
                    },
                    onStopAll = { app.audio.stopAll() },
                    onSaveTtsPrefs = { voice, rate, jingle, vol ->
                        app.repo.update {
                            it.copy(
                                defaultVoiceStyle = voice,
                                defaultRateLabel = rate,
                                playJingle = jingle,
                                anonsVolume = vol,
                            )
                        }
                    },
                    onSaveTemplates = { list -> app.repo.update { it.copy(templates = list) } },
                    onSaveScheduled = { list -> app.repo.update { it.copy(scheduledAnnouncements = list) } },
                )

                2 -> SpecialDaysScreen(
                    cfg = cfg,
                    onToggleEnabled = { en -> app.repo.update { it.copy(specialDaysEnabled = en) } },
                    onSaveSpecialDays = { list -> app.repo.update { it.copy(specialDays = list) } },
                    onPlayNow = { item ->
                        val now = Calendar.getInstance()
                        val tStr = SimpleDateFormat("HH:mm", Locale.US).format(now.time)
                        val dStr = SimpleDateFormat("dd.MM.yyyy", Locale.US).format(now.time)
                        app.repo.addHistory("🎉 Özel Gün (Manuel): ${item.title}", tStr, dStr)
                        app.audio.playTtsAnnouncement(
                            text = item.text,
                            voiceStyle = item.voiceStyle,
                            rateLabel = item.rateLabel,
                            playJingle = item.playJingle,
                            label = item.title,
                            onError = onShowToast,
                        )
                    },
                )

                3 -> MusicScreen(
                    cfg = cfg,
                    isMusicPlaying = schedState.isMusicPlaying,
                    isMusicPaused = schedState.isMusicPaused,
                    displayNameOf = { app.audio.displayNameForSource(it) },
                    onToggleBreakMusic = { en -> app.repo.update { it.copy(breakMusicEnabled = en) } },
                    onToggleShuffle = { sh -> app.repo.update { it.copy(breakMusicShuffle = sh) } },
                    onChangeMusicVol = { v ->
                        app.repo.update { it.copy(musicVolume = v) }
                        app.audio.setMusicVolume(v)
                    },
                    onStartMusic = { src -> app.audio.startBreakMusic(src) },
                    onPauseOrResume = {
                        if (app.audio.musicPaused) app.audio.resumeBreakMusic()
                        else if (app.audio.isMusicPlaying) app.audio.pauseBreakMusic()
                    },
                    onStopMusic = { app.audio.stopBreakMusic(0) },
                    onPickMusicTracks = onPickMusicTracks,
                    onRemoveTrack = { idx ->
                        app.repo.update { cur ->
                            val next = cur.musicTracks.toMutableList()
                            if (idx in next.indices) next.removeAt(idx)
                            cur.copy(musicTracks = next)
                        }
                    },
                )

                4 -> CeremonyAndSoundsScreen(
                    cfg = cfg,
                    displayNameOf = { app.audio.displayNameForSource(it) },
                    onTriggerBell = { kind, title -> app.triggerBellNow(kind, title) },
                    onPlayCeremony = { src, title, loop -> app.audio.playCeremony(src, title, loop) },
                    onStopAll = { app.audio.stopAll() },
                    onChangeBellVolume = { v -> app.repo.update { it.copy(bellVolume = v) } },
                    onChangeCeremonyVolume = { v -> app.repo.update { it.copy(ceremonyVolume = v) } },
                    onUpdateBellSounds = { bs -> app.repo.update { it.copy(bellSounds = bs) } },
                    onPickMelodyFile = onPickMelodyFile,
                )

                else -> SettingsScreen(
                    cfg = cfg,
                    onSaveGeneral = { name, weekend, dark ->
                        app.repo.update {
                            it.copy(schoolName = name, weekendDisabled = weekend, darkTheme = dark)
                        }
                    },
                    onClearHistory = { app.repo.update { it.copy(history = emptyList()) } },
                )
            }
        }
    }
}
