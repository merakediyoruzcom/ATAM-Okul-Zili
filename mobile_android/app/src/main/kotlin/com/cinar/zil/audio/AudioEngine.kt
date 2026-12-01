package com.cinar.zil.audio

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.net.Uri
import android.provider.OpenableColumns
import com.cinar.zil.data.ConfigRepository
import java.io.File
import java.util.concurrent.atomic.AtomicInteger
import kotlin.random.Random
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

class AudioEngine(
    private val context: Context,
    private val repo: ConfigRepository,
    private val ttsEngine: TtsAnnouncementEngine,
) {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val lock = Any()
    private val seqId = AtomicInteger(0)

    private var fxPlayer: MediaPlayer? = null
    private var musicPlayer: MediaPlayer? = null

    @Volatile
    var musicActive: Boolean = false
        private set

    @Volatile
    var musicPaused: Boolean = false
        private set

    @Volatile
    var currentTrackPath: String = ""
        private set

    @Volatile
    var currentStatus: String = "Hazır"
        private set

    private var currentTrackIdx = -1

    val isMusicPlaying: Boolean
        get() = musicActive && !musicPaused

    val currentTrackName: String
        get() = if (musicActive && currentTrackPath.isNotEmpty()) displayNameForSource(currentTrackPath) else ""

    fun setStatus(text: String) {
        currentStatus = text
    }

    fun displayNameForSource(source: String): String {
        if (source.isBlank()) return "Yok"
        if (source.startsWith("asset:")) {
            return source.substringAfterLast("/")
        }
        if (source.startsWith("content://")) {
            try {
                context.contentResolver.query(Uri.parse(source), arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
                    ?.use { c ->
                        if (c.moveToFirst()) {
                            val idx = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                            if (idx >= 0) return c.getString(idx)
                        }
                    }
            } catch (_: Exception) {
            }
            return source.substringAfterLast("/")
        }
        return File(source).name
    }

    private fun createPlayer(source: String, volume01: Float, loop: Boolean = false): MediaPlayer? {
        if (source.isBlank()) return null
        return try {
            val mp = MediaPlayer().apply {
                setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                        .build()
                )
            }
            when {
                source.startsWith("asset:") -> {
                    val assetPath = source.removePrefix("asset:")
                    val afd = context.assets.openFd(assetPath)
                    afd.use {
                        mp.setDataSource(it.fileDescriptor, it.startOffset, it.length)
                    }
                }
                source.startsWith("content://") -> {
                    mp.setDataSource(context, Uri.parse(source))
                }
                else -> {
                    mp.setDataSource(source)
                }
            }
            mp.isLooping = loop
            mp.prepare()
            mp.setVolume(volume01, volume01)
            mp
        } catch (_: Exception) {
            null
        }
    }

    private suspend fun playAndWait(mySeq: Int, source: String, volume01: Float, loop: Boolean = false): Boolean {
        val mp = createPlayer(source, volume01, loop) ?: return false
        synchronized(lock) {
            try {
                fxPlayer?.stop()
                fxPlayer?.release()
            } catch (_: Exception) {
            }
            fxPlayer = mp
        }

        if (seqId.get() != mySeq) {
            releaseFxPlayer()
            return false
        }

        try {
            mp.start()
            while (seqId.get() == mySeq) {
                val playing = try {
                    mp.isPlaying
                } catch (_: Exception) {
                    false
                }
                if (!playing) break
                delay(100)
            }
        } catch (_: Exception) {
        } finally {
            if (seqId.get() != mySeq) {
                releaseFxPlayer()
            }
        }
        return seqId.get() == mySeq
    }

    private fun releaseFxPlayer() {
        synchronized(lock) {
            try {
                fxPlayer?.stop()
            } catch (_: Exception) {
            }
            try {
                fxPlayer?.release()
            } catch (_: Exception) {
            }
            fxPlayer = null
        }
    }

    fun playBellSequence(
        melodySource: String,
        anonsSource: String,
        bellKind: String,
        label: String,
    ) {
        val mySeq = seqId.incrementAndGet()
        scope.launch {
            var wasMusicPlaying = false
            try {
                releaseFxPlayer()
                ttsEngine.stopSpeaking()

                when (bellKind) {
                    "student" -> {
                        if (musicActive && !musicPaused) {
                            wasMusicPlaying = true
                            pauseBreakMusic()
                        }
                    }
                    "teacher", "paydos", "break" -> {
                        stopBreakMusic(fadeMs = 0)
                    }
                }

                val cfg = repo.current
                val vol = (cfg.bellVolume.coerceIn(0, 100)) / 100f

                if (melodySource.isNotBlank()) {
                    currentStatus = "🔔 Çalıyor: $label"
                    playAndWait(mySeq, melodySource, vol, loop = false)
                }
                if (seqId.get() != mySeq) return@launch

                if (anonsSource.isNotBlank()) {
                    delay(450)
                    if (seqId.get() != mySeq) return@launch
                    currentStatus = "🗣️ Anons: $label"
                    playAndWait(mySeq, anonsSource, vol, loop = false)
                }
                if (seqId.get() != mySeq) return@launch

                when (bellKind) {
                    "break" -> {
                        if (repo.current.breakMusicEnabled) {
                            delay(350)
                            if (seqId.get() == mySeq) startBreakMusic()
                        } else {
                            currentStatus = "Hazır"
                        }
                    }
                    "student" -> {
                        if (wasMusicPlaying && repo.current.breakMusicEnabled) {
                            delay(300)
                            if (seqId.get() == mySeq) resumeBreakMusic()
                        } else {
                            currentStatus = "Hazır"
                        }
                    }
                    else -> {
                        currentStatus = "Hazır"
                    }
                }
            } catch (_: Exception) {
                currentStatus = "Hazır"
            }
        }
    }

    fun playCeremony(source: String, title: String, loop: Boolean = false) {
        val mySeq = seqId.incrementAndGet()
        stopBreakMusic(fadeMs = 0)
        scope.launch {
            try {
                releaseFxPlayer()
                ttsEngine.stopSpeaking()
                val vol = (repo.current.ceremonyVolume.coerceIn(0, 100)) / 100f
                currentStatus = "🇹🇷 $title"
                playAndWait(mySeq, source, vol, loop = loop)
                if (seqId.get() == mySeq) {
                    currentStatus = "Hazır"
                }
            } catch (_: Exception) {
                currentStatus = "Hazır"
            }
        }
    }

    fun playTtsAnnouncement(
        text: String,
        voiceStyle: String,
        rateLabel: String,
        playJingle: Boolean,
        label: String,
        onError: ((String) -> Unit)? = null,
    ) {
        val mySeq = seqId.incrementAndGet()
        scope.launch {
            var wasMusicPlaying = false
            try {
                releaseFxPlayer()
                ttsEngine.stopSpeaking()

                if (musicActive && !musicPaused) {
                    wasMusicPlaying = true
                    pauseBreakMusic()
                }

                val cfg = repo.current
                val vol = (cfg.anonsVolume.coerceIn(0, 100)) / 100f

                currentStatus = "⏳ Ses hazırlanıyor: $label"
                val wavFile = ttsEngine.synthesizeToWav(text, voiceStyle, rateLabel)
                if (seqId.get() != mySeq) return@launch

                if (playJingle && cfg.jinglePath.isNotBlank()) {
                    currentStatus = "🔔 Anons Girişi: $label"
                    playAndWait(mySeq, cfg.jinglePath, vol, loop = false)
                    delay(300)
                }
                if (seqId.get() != mySeq) return@launch

                currentStatus = "🎙️ Anons: $label"
                if (wavFile != null && wavFile.exists()) {
                    playAndWait(mySeq, wavFile.absolutePath, vol, loop = false)
                } else {
                    val ok = ttsEngine.speakDirectFallback(text, voiceStyle, rateLabel)
                    if (!ok) {
                        onError?.invoke("Cihazda Türkçe seslendirme motoru hazır değil.")
                    }
                }
                if (seqId.get() != mySeq) return@launch

                if (wasMusicPlaying && repo.current.breakMusicEnabled) {
                    delay(300)
                    if (seqId.get() == mySeq) resumeBreakMusic()
                } else {
                    currentStatus = "Hazır"
                }
            } catch (e: Exception) {
                currentStatus = "Hazır"
                onError?.invoke(e.message ?: "Seslendirme hatası")
            }
        }
    }

    fun startBreakMusic(specificSource: String? = null) {
        val tracks = repo.current.musicTracks
        if (specificSource == null && tracks.isEmpty()) {
            musicActive = false
            musicPaused = false
            currentTrackPath = ""
            currentStatus = "Hazır (Müzik listesi boş)"
            return
        }

        val chosen = if (!specificSource.isNullOrBlank()) {
            val idx = tracks.indexOf(specificSource)
            if (idx >= 0) currentTrackIdx = idx
            specificSource
        } else {
            if (repo.current.breakMusicShuffle && tracks.size > 1) {
                val candidates = tracks.indices.filter { it != currentTrackIdx }
                currentTrackIdx = candidates[Random.nextInt(candidates.size)]
            } else {
                currentTrackIdx = (currentTrackIdx + 1) % tracks.size
            }
            tracks[currentTrackIdx]
        }

        val vol = (repo.current.musicVolume.coerceIn(0, 100)) / 100f
        synchronized(lock) {
            try {
                musicPlayer?.stop()
                musicPlayer?.release()
            } catch (_: Exception) {
            }
            musicPlayer = createPlayer(chosen, vol, loop = false)
            val mp = musicPlayer
            if (mp != null) {
                mp.setOnCompletionListener {
                    if (musicActive && !musicPaused) {
                        scope.launch { startBreakMusic() }
                    }
                }
                mp.start()
                currentTrackPath = chosen
                musicActive = true
                musicPaused = false
                currentStatus = "🎵 Müzik: ${displayNameForSource(chosen)}"
            } else {
                musicActive = false
                musicPaused = false
                currentTrackPath = ""
            }
        }
    }

    fun pauseBreakMusic() {
        synchronized(lock) {
            try {
                val mp = musicPlayer
                if (mp != null && musicActive && !musicPaused && mp.isPlaying) {
                    mp.pause()
                    musicPaused = true
                    currentStatus = "⏸ Müzik Duraklatıldı"
                }
            } catch (_: Exception) {
            }
        }
    }

    fun resumeBreakMusic() {
        synchronized(lock) {
            try {
                val mp = musicPlayer
                if (mp != null && musicActive && musicPaused) {
                    val vol = (repo.current.musicVolume.coerceIn(0, 100)) / 100f
                    mp.setVolume(vol, vol)
                    mp.start()
                    musicPaused = false
                    currentStatus = "🎵 Müzik: ${displayNameForSource(currentTrackPath)}"
                }
            } catch (_: Exception) {
            }
        }
    }

    fun setMusicVolume(vol0to100: Int) {
        val vol = (vol0to100.coerceIn(0, 100)) / 100f
        synchronized(lock) {
            try {
                if (musicActive) {
                    musicPlayer?.setVolume(vol, vol)
                }
            } catch (_: Exception) {
            }
        }
    }

    fun stopBreakMusic(fadeMs: Int = 0) {
        if (fadeMs > 0 && musicActive && !musicPaused) {
            scope.launch {
                val steps = 8
                val baseVol = (repo.current.musicVolume.coerceIn(0, 100)) / 100f
                for (i in steps downTo 1) {
                    synchronized(lock) {
                        try {
                            val v = baseVol * (i.toFloat() / steps)
                            musicPlayer?.setVolume(v, v)
                        } catch (_: Exception) {
                        }
                    }
                    delay((fadeMs / steps).toLong().coerceAtLeast(30L))
                }
                releaseMusicImmediate()
            }
        } else {
            releaseMusicImmediate()
        }
    }

    private fun releaseMusicImmediate() {
        synchronized(lock) {
            musicActive = false
            musicPaused = false
            currentTrackPath = ""
            try {
                musicPlayer?.stop()
            } catch (_: Exception) {
            }
            try {
                musicPlayer?.release()
            } catch (_: Exception) {
            }
            musicPlayer = null
        }
    }

    fun stopAll() {
        seqId.incrementAndGet()
        releaseMusicImmediate()
        releaseFxPlayer()
        ttsEngine.stopSpeaking()
        currentStatus = "Hazır"
    }
}
