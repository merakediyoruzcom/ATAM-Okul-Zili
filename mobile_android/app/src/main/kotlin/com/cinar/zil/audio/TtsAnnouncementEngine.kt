package com.cinar.zil.audio

import android.content.Context
import android.os.Bundle
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.speech.tts.Voice
import com.cinar.zil.data.VOICE_STYLES
import com.cinar.zil.data.rateFloatFromLabel
import java.io.File
import java.util.Locale
import java.util.UUID
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.coroutines.resume
import kotlinx.coroutines.suspendCancellableCoroutine

class TtsAnnouncementEngine(private val context: Context) {
    private val cacheDir = File(context.filesDir, "tts_cache").apply { mkdirs() }
    private val initLatch = CountDownLatch(1)

    @Volatile
    private var ready = false

    @Volatile
    private var tts: TextToSpeech? = null

    init {
        try {
            tts = TextToSpeech(context.applicationContext) { status ->
                if (status == TextToSpeech.SUCCESS) {
                    val trLocale = Locale.forLanguageTag("tr-TR")
                    val res = tts?.setLanguage(trLocale)
                    ready = (res != TextToSpeech.LANG_MISSING_DATA && res != TextToSpeech.LANG_NOT_SUPPORTED)
                    if (!ready) {
                        // Cihaz dili Türkçe ise yine de konuşmayı dene
                        tts?.language = Locale.getDefault()
                        ready = true
                    }
                }
                initLatch.countDown()
            }
        } catch (_: Exception) {
            initLatch.countDown()
        }
    }

    fun isAvailable(): Boolean {
        initLatch.await(3, TimeUnit.SECONDS)
        return ready && tts != null
    }

    private fun configureVoiceAndRate(voiceStyle: String, rateLabel: String) {
        val engine = tts ?: return
        val rate = rateFloatFromLabel(rateLabel)
        engine.setSpeechRate(rate)

        val trVoices = try {
            engine.voices?.filter { it.locale?.language.equals("tr", ignoreCase = true) }.orEmpty()
        } catch (_: Exception) {
            emptyList<Voice>()
        }

        when (voiceStyle) {
            VOICE_STYLES[0] -> { // Kadın Tonu
                val femaleVoice = trVoices.firstOrNull {
                    it.name.contains("female", true) ||
                        it.name.contains("emel", true) ||
                        it.name.contains("tr-tr-x-t", true) ||
                        it.name.contains("f00", true)
                }
                if (femaleVoice != null) {
                    engine.voice = femaleVoice
                    engine.setPitch(1.02f)
                } else {
                    engine.setPitch(1.12f)
                }
            }
            VOICE_STYLES[1] -> { // Erkek Tonu
                val maleVoice = trVoices.firstOrNull {
                    it.name.contains("male", true) && !it.name.contains("female", true) ||
                        it.name.contains("ahmet", true) ||
                        it.name.contains("m00", true)
                }
                if (maleVoice != null) {
                    engine.voice = maleVoice
                    engine.setPitch(0.96f)
                } else {
                    engine.setPitch(0.84f)
                }
            }
            else -> {
                engine.setPitch(1.0f)
            }
        }
    }

    suspend fun synthesizeToWav(
        text: String,
        voiceStyle: String,
        rateLabel: String,
    ): File? {
        val clean = text.trim()
        if (clean.isEmpty()) return null
        if (!isAvailable()) return null
        val engine = tts ?: return null

        val hash = "${voiceStyle}|${rateLabel}|${clean}".hashCode().toUInt().toString(16)
        val outFile = File(cacheDir, "tts_$hash.wav")
        if (outFile.exists() && outFile.length() > 1024) {
            return outFile
        }

        val tmpFile = File(cacheDir, "tts_${hash}_${UUID.randomUUID()}.tmp.wav")
        configureVoiceAndRate(voiceStyle, rateLabel)

        val ok = suspendCancellableCoroutine { cont ->
            val uttId = "utt_${UUID.randomUUID()}"
            engine.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                override fun onStart(utteranceId: String?) {}
                override fun onDone(utteranceId: String?) {
                    if (utteranceId == uttId && cont.isActive) {
                        cont.resume(true)
                    }
                }

                @Deprecated("Deprecated in Java")
                override fun onError(utteranceId: String?) {
                    if (utteranceId == uttId && cont.isActive) {
                        cont.resume(false)
                    }
                }

                override fun onError(utteranceId: String?, errorCode: Int) {
                    if (utteranceId == uttId && cont.isActive) {
                        cont.resume(false)
                    }
                }
            })

            val params = Bundle()
            val status = engine.synthesizeToFile(clean, params, tmpFile, uttId)
            if (status != TextToSpeech.SUCCESS && cont.isActive) {
                cont.resume(false)
            }
        }

        return if (ok && tmpFile.exists() && tmpFile.length() > 1024) {
            if (outFile.exists()) outFile.delete()
            tmpFile.renameTo(outFile)
            outFile
        } else {
            tmpFile.delete()
            null
        }
    }

    suspend fun speakDirectFallback(
        text: String,
        voiceStyle: String,
        rateLabel: String,
    ): Boolean {
        val clean = text.trim()
        if (clean.isEmpty() || !isAvailable()) return false
        val engine = tts ?: return false
        configureVoiceAndRate(voiceStyle, rateLabel)

        return suspendCancellableCoroutine { cont ->
            val uttId = "spk_${UUID.randomUUID()}"
            engine.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                override fun onStart(utteranceId: String?) {}
                override fun onDone(utteranceId: String?) {
                    if (utteranceId == uttId && cont.isActive) cont.resume(true)
                }

                @Deprecated("Deprecated in Java")
                override fun onError(utteranceId: String?) {
                    if (utteranceId == uttId && cont.isActive) cont.resume(false)
                }

                override fun onError(utteranceId: String?, errorCode: Int) {
                    if (utteranceId == uttId && cont.isActive) cont.resume(false)
                }
            })
            val status = engine.speak(clean, TextToSpeech.QUEUE_FLUSH, null, uttId)
            if (status != TextToSpeech.SUCCESS && cont.isActive) {
                cont.resume(false)
            }
        }
    }

    fun stopSpeaking() {
        try {
            tts?.stop()
        } catch (_: Exception) {
        }
    }

    fun shutdown() {
        try {
            tts?.stop()
            tts?.shutdown()
        } catch (_: Exception) {
        }
    }
}
