# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.3 — Hassas Zamanlayıcı, Zamanlı Anons ve Özel Gün Motoru
"""

import datetime
import threading
import time
from config_manager import DAYS_TR


def _parse_hhmm(val: str):
    if not val or ":" not in val:
        return None
    try:
        p = val.strip().split(":")
        h, m = int(p[0]), int(p[1])
        if 0 <= h <= 23 and 0 <= m <= 59:
            return h, m
    except Exception:
        pass
    return None


class BellScheduler:
    def __init__(self, config_manager, audio_engine, tts_engine=None, on_bell_callback=None):
        self.cfg = config_manager
        self.audio = audio_engine
        self.tts = tts_engine
        self.on_bell_callback = on_bell_callback
        self._running = False
        self._triggered_keys = set()
        self._last_day_str = ""
        self.next_bell_text = "Hesaplanıyor..."
        self.countdown_text = "--:--"
        self.period_badge = "🟢 Sistem Aktif"
        self.today_special_day_text = ""

    def start(self):
        if self._running:
            return
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            try:
                self._tick()
            except Exception as e:
                print(f"[Scheduler] Döngü hatası: {e}")
            time.sleep(0.5)

    def _tick(self):
        now = datetime.datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        if today_str != self._last_day_str:
            self._triggered_keys.clear()
            self._last_day_str = today_str

        todays_special = self.cfg.get_todays_special_days(now.date(), only_active=True)
        if todays_special:
            titles = " • ".join(x.get("title", "") for x in todays_special if x.get("title"))
            self.today_special_day_text = f"🎉 Bugün: {titles}" if titles else ""
        else:
            self.today_special_day_text = ""

        if self.cfg.data.get("system_paused", False):
            self.period_badge = "⏸ Sınav / Tatil Modu (Ziller Duraklatıldı)"
            self.next_bell_text = "Sınav / Tatil Modu Aktif"
            self.countdown_text = "DURAKLATILDI"
            return

        weekday_idx = now.weekday()  # 0=Pazartesi .. 6=Pazar
        if weekday_idx >= 5 and self.cfg.data.get("weekend_disabled", True):
            self.period_badge = "🌴 Hafta Sonu Tatili"
            self.next_bell_text = "Hafta sonu zilleri kapalı"
            self.countdown_text = "TATİL"
            return

        day_name = DAYS_TR[weekday_idx]
        rows = self.cfg.data.get("schedules", {}).get(day_name, [])
        active_rows = [r for r in rows if r.get("active", True)]

        now_sec = now.hour * 3600 + now.minute * 60 + now.second
        stop_before = int(self.cfg.data.get("stop_music_before_sec", 5))

        # (ev_sec, ev_kind, ev_title, ev_hhmm, payload)
        events = []
        for r in active_rows:
            lno = r.get("lesson", 1)
            is_paydos = bool(r.get("is_paydos", False))

            st = _parse_hhmm(r.get("student", ""))
            if st:
                events.append((st[0] * 3600 + st[1] * 60, "student", f"{lno}. Ders Öğrenci Zili", r.get("student"), None))

            tc = _parse_hhmm(r.get("teacher", ""))
            if tc:
                events.append((tc[0] * 3600 + tc[1] * 60, "teacher", f"{lno}. Ders Öğretmen Zili", r.get("teacher"), None))

            en = _parse_hhmm(r.get("end", ""))
            if en:
                if is_paydos:
                    events.append((en[0] * 3600 + en[1] * 60, "paydos", f"{lno}. Ders Okul Çıkış (Paydos)", r.get("end"), None))
                else:
                    events.append((en[0] * 3600 + en[1] * 60, "break", f"{lno}. Ders Teneffüs Zili", r.get("end"), None))

        # Zamanlı Anonslar
        for item in self.cfg.data.get("scheduled_announcements", []):
            if not item.get("active", True):
                continue
            mode = item.get("mode", "once")
            if mode == "once":
                if str(item.get("date", "")).strip() != today_str:
                    continue
            elif mode == "weekly":
                if day_name not in item.get("days", []):
                    continue
            else:
                continue
            tm = _parse_hhmm(item.get("time", ""))
            if tm:
                title = item.get("title", "Zamanlı Anons")
                events.append((tm[0] * 3600 + tm[1] * 60, "scheduled_anons", f"🎙️ {title}", item.get("time"), item))

        # Özel Gün Duyuruları
        if self.cfg.data.get("special_days_enabled", True):
            for item in todays_special:
                tm = _parse_hhmm(item.get("time", ""))
                if tm:
                    title = item.get("title", "Özel Gün Duyurusu")
                    events.append((tm[0] * 3600 + tm[1] * 60, "special_day", f"🎉 {title}", item.get("time"), item))

        if not events:
            self.period_badge = "ℹ️ Bugün İçin Aktif Ders veya Duyuru Yok"
            self.next_bell_text = "Tanımlı zil bulunmuyor"
            self.countdown_text = "--:--"
            return

        events.sort(key=lambda x: x[0])

        # 1. Öğretmen zilinden birkaç saniye önce teneffüs müziğini yumuşakça sustur
        if self.audio.is_music_playing and stop_before > 0:
            for ev_sec, ev_kind, _, _, _ in events:
                if ev_kind == "teacher":
                    diff = ev_sec - now_sec
                    if 1 <= diff <= stop_before:
                        self.audio.stop_break_music(fade_ms=1200)
                        break

        # 2. Zamanı gelen zili / anonsu tetikle (saniye 0..2 penceresinde bir kez)
        for ev_sec, ev_kind, ev_title, ev_hhmm, payload in events:
            if 0 <= (now_sec - ev_sec) <= 2:
                pid = payload.get("id", "") if isinstance(payload, dict) else ""
                trig_key = f"{today_str}_{ev_hhmm}_{ev_kind}_{pid}"
                if trig_key not in self._triggered_keys:
                    self._triggered_keys.add(trig_key)
                    if ev_kind in ("scheduled_anons", "special_day") and isinstance(payload, dict):
                        self.trigger_tts_event(ev_kind, payload, ev_hhmm)
                    else:
                        self.trigger_bell(ev_kind, ev_title, ev_hhmm)

        # 3. Sıradaki olayı ve geri sayımı hesapla
        upcoming = [ev for ev in events if ev[0] > now_sec]
        if upcoming:
            next_sec, next_kind, next_title, next_hhmm, _ = upcoming[0]
            rem = next_sec - now_sec
            rem_h = rem // 3600
            rem_m = (rem % 3600) // 60
            rem_s = rem % 60
            if rem_h > 0:
                self.countdown_text = f"{rem_h:02d}:{rem_m:02d}:{rem_s:02d}"
            else:
                self.countdown_text = f"{rem_m:02d}:{rem_s:02d}"
            self.next_bell_text = f"{next_title} ({next_hhmm})"
        else:
            self.next_bell_text = "Bugünkü tüm ders zilleri tamamlandı"
            self.countdown_text = "BİTTİ"

        # 4. Güncel durum rozeti
        if self.audio.is_music_playing:
            self.period_badge = f"🎵 Teneffüs Müziği: {self.audio.current_track_name}"
        elif self.audio.current_status != "Hazır":
            self.period_badge = self.audio.current_status
        else:
            self.period_badge = "🟢 Sistem Aktif — Zamanlayıcı Çalışıyor"

    def trigger_bell(self, bell_kind: str, title: str, hhmm: str = None):
        now = datetime.datetime.now()
        time_str = hhmm or now.strftime("%H:%M")
        date_str = now.strftime("%d.%m.%Y")

        mel_path = self.cfg.data.get("melodies", {}).get(bell_kind, "")
        anons_path = self.cfg.resolve_anons_path(bell_kind)

        self.cfg.add_history(title, time_str, date_str)
        self.audio.play_bell_sequence(
            melody_path=mel_path,
            anons_path=anons_path,
            bell_kind=bell_kind,
            label=title,
        )
        if self.on_bell_callback:
            try:
                self.on_bell_callback(title, time_str, date_str)
            except Exception:
                pass

    def trigger_tts_event(self, ev_kind: str, item: dict, hhmm: str = None):
        """Zamanlı anons veya özel gün duyurusunu arka planda seslendirip yayınlar."""
        if not self.tts:
            return

        now = datetime.datetime.now()
        time_str = hhmm or now.strftime("%H:%M")
        date_str = now.strftime("%d.%m.%Y")
        title = item.get("title", "Sesli Anons")
        text = (item.get("text") or "").strip()
        if not text:
            return

        tts_cfg = self.cfg.data.get("tts_settings", {})
        voice = item.get("voice") or tts_cfg.get("default_voice", "Kadın Ses (Emel — Doğal Türkçe)")
        rate = item.get("rate") or tts_cfg.get("default_rate", "Normal (0%)")
        play_jingle = bool(item.get("play_jingle", tts_cfg.get("play_jingle", True)))
        jingle_path = tts_cfg.get("jingle_path", "") if play_jingle else ""
        prefix = "🎉 Özel Gün: " if ev_kind == "special_day" else "🎙️ Zamanlı Anons: "

        def _worker():
            try:
                self.audio.set_status(f"⏳ Anons hazırlanıyor: {title}")
                mp3_path = self.tts.synthesize(text, voice=voice, rate=rate)
                self.cfg.add_history(f"{prefix}{title}", time_str, date_str)
                self.audio.play_announcement(mp3_path, jingle_path=jingle_path, label=title)
                if self.on_bell_callback:
                    try:
                        self.on_bell_callback(f"{prefix}{title}", time_str, date_str)
                    except Exception:
                        pass
            except Exception as e:
                print(f"[Scheduler] TTS anons hatası ({title}): {e}")
                self.audio.set_status("Hazır")
                self.cfg.add_history(f"⚠️ Anons Hatası ({title}): {e}", time_str, date_str)

        threading.Thread(target=_worker, daemon=True).start()
