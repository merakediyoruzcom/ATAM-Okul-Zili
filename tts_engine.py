# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.3 — Türkçe Metin Seslendirme (TTS) Motoru
Doğal Türkçe Neural sesler (edge-tts), yerel MP3 önbellek ve ding-dong jingle üretici.
"""

import asyncio
import hashlib
import math
import os
import ssl
import struct
import threading
import uuid
import wave

TTS_VOICES = {
    "Kadın Ses (Emel — Doğal Türkçe)": "tr-TR-EmelNeural",
    "Erkek Ses (Ahmet — Doğal Türkçe)": "tr-TR-AhmetNeural",
}

TTS_RATES = {
    "Yavaş (-%15)": "-15%",
    "Normal (0%)": "+0%",
    "Hızlı (+%12)": "+12%",
}

DEFAULT_VOICE = "Kadın Ses (Emel — Doğal Türkçe)"
DEFAULT_RATE = "Normal (0%)"


def ensure_ding_dong_wav(base_dir: str) -> str:
    """Anons öncesi çalacak iki tonlu sıcak ding-dong WAV dosyasını yoksa üretir."""
    target = os.path.join(base_dir, "sounds", "melodiler", "anons_ding_dong.wav")
    if os.path.isfile(target) and os.path.getsize(target) > 1024:
        return target

    os.makedirs(os.path.dirname(target), exist_ok=True)
    tmp_path = f"{target}.{uuid.uuid4().hex}.tmp"

    sample_rate = 44100
    notes = [
        # (frekans_Hz, başlangıç_sn, süre_sn, sönüm_hızı)
        (783.99, 0.02, 0.55, 5.2),   # G5
        (659.25, 0.42, 0.85, 3.8),   # E5
    ]
    total_sec = 1.32
    total_frames = int(sample_rate * total_sec)
    fade_samples = int(sample_rate * 0.01)  # 10 ms yumuşak giriş/çıkış

    buf = bytearray()
    for i in range(total_frames):
        t = i / sample_rate
        val = 0.0
        for freq, start_t, dur, decay in notes:
            dt = t - start_t
            if 0.0 <= dt < dur:
                env = math.exp(-decay * dt)
                if dt < 0.01:
                    env *= dt / 0.01
                rem = dur - dt
                if rem < 0.02:
                    env *= rem / 0.02
                tone = (
                    0.72 * math.sin(2.0 * math.pi * freq * dt)
                    + 0.20 * math.sin(2.0 * math.pi * (freq * 2.0) * dt)
                    + 0.08 * math.sin(2.0 * math.pi * (freq * 3.0) * dt)
                )
                val += env * tone

        if i < fade_samples:
            val *= i / fade_samples
        elif i > total_frames - fade_samples:
            val *= (total_frames - i) / fade_samples

        sample = max(-1.0, min(1.0, val * 0.65))
        pcm = int(sample * 32767)
        buf.extend(struct.pack("<hh", pcm, pcm))

    with wave.open(tmp_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))

    os.replace(tmp_path, target)
    return target


class TTSEngine:
    """Türkçe metni doğal konuşma MP3'üne çevirir ve yerel önbellekte saklar."""

    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.cache_dir = os.path.join(base_dir, "sounds", "tts_cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self._lock = threading.Lock()
        self.ding_dong_path = ensure_ding_dong_wav(base_dir)

    @staticmethod
    def _resolve_voice(voice_label: str) -> str:
        if voice_label in TTS_VOICES:
            return TTS_VOICES[voice_label]
        if voice_label in TTS_VOICES.values():
            return voice_label
        return TTS_VOICES[DEFAULT_VOICE]

    @staticmethod
    def _resolve_rate(rate_label: str) -> str:
        if rate_label in TTS_RATES:
            return TTS_RATES[rate_label]
        if rate_label in TTS_RATES.values():
            return rate_label
        return TTS_RATES[DEFAULT_RATE]

    def get_cache_path(
        self,
        text: str,
        voice: str = DEFAULT_VOICE,
        rate: str = DEFAULT_RATE,
    ) -> str:
        clean = (text or "").strip()
        v_code = self._resolve_voice(voice)
        r_code = self._resolve_rate(rate)
        digest = hashlib.sha1(f"{v_code}|{r_code}|{clean}".encode("utf-8")).hexdigest()[:16]
        return os.path.join(self.cache_dir, f"tts_{digest}.mp3")

    def is_cached(
        self,
        text: str,
        voice: str = DEFAULT_VOICE,
        rate: str = DEFAULT_RATE,
    ) -> bool:
        clean = (text or "").strip()
        if not clean:
            return False
        path = self.get_cache_path(clean, voice, rate)
        return os.path.isfile(path) and os.path.getsize(path) > 512

    def synthesize(
        self,
        text: str,
        voice: str = DEFAULT_VOICE,
        rate: str = DEFAULT_RATE,
        force: bool = False,
    ) -> str:
        clean = (text or "").strip()
        if not clean:
            raise ValueError("Anons metni boş olamaz.")

        target = self.get_cache_path(clean, voice, rate)
        if not force and os.path.isfile(target) and os.path.getsize(target) > 512:
            return target

        v_code = self._resolve_voice(voice)
        r_code = self._resolve_rate(rate)

        with self._lock:
            if not force and os.path.isfile(target) and os.path.getsize(target) > 512:
                return target

            tmp_path = f"{target}.{uuid.uuid4().hex}.tmp.mp3"
            try:
                import edge_tts
                import edge_tts.communicate as ec

                # MEB / kurumsal ağlarda Windows sistem kök sertifika deposunu kullan
                ec._SSL_CTX = ssl.create_default_context()

                async def _run():
                    comm = edge_tts.Communicate(clean, voice=v_code, rate=r_code)
                    await comm.save(tmp_path)

                asyncio.run(_run())

                if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) <= 512:
                    raise RuntimeError("Üretilen ses dosyası boş veya geçersiz.")

                os.replace(tmp_path, target)
                return target
            except Exception as exc:
                if os.path.isfile(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                raise RuntimeError(
                    "Seslendirme oluşturulamadı (internet/sunucu erişimi kontrol edilmeli). "
                    "Daha önce önbelleğe alınan anonslar çevrimdışı çalabilir. "
                    f"Detay: {exc}"
                ) from exc
