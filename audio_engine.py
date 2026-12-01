# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.2 — Ses, Anons ve Teneffüs Müziği Motoru
"""

import os
import random
import threading
import time
import pygame


class AudioEngine:
    def __init__(self, config_manager):
        self.cfg = config_manager
        self._lock = threading.RLock()
        self._seq_id = 0
        self._music_active = False
        self._music_paused = False
        self._current_track_idx = -1
        self._current_track_path = ""
        self._current_status = "Hazır"

        self._init_mixer()
        self._monitor_thread = threading.Thread(target=self._music_monitor_loop, daemon=True)
        self._monitor_thread.start()

    def _init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            pygame.mixer.set_num_channels(4)
        except Exception as e:
            print(f"[AudioEngine] Mixer başlatma hatası: {e}")

    @property
    def current_status(self) -> str:
        return self._current_status

    def set_status(self, text: str):
        self._current_status = text

    @property
    def current_track_name(self) -> str:
        if self._music_active and self._current_track_path:
            return os.path.basename(self._current_track_path)
        return ""

    @property
    def is_music_playing(self) -> bool:
        return self._music_active and not self._music_paused

    @property
    def is_music_paused(self) -> bool:
        return self._music_active and self._music_paused

    def set_music_volume(self, vol_0_100: int):
        try:
            v = max(0.0, min(1.0, float(vol_0_100) / 100.0))
            if self._music_active and pygame.mixer.get_init():
                pygame.mixer.music.set_volume(v)
        except Exception:
            pass

    def play_bell_sequence(
        self,
        melody_path: str,
        anons_path: str = "",
        bell_kind: str = "break",
        label: str = "Zil",
    ):
        melody_path = self.cfg.resolve_path(melody_path)
        anons_path = self.cfg.resolve_path(anons_path)
        self._init_mixer()
        with self._lock:
            self._seq_id += 1
            my_seq = self._seq_id

        threading.Thread(
            target=self._run_bell_sequence,
            args=(my_seq, melody_path, anons_path, bell_kind, label),
            daemon=True,
        ).start()

    def _run_bell_sequence(
        self,
        my_seq: int,
        melody_path: str,
        anons_path: str,
        bell_kind: str,
        label: str,
    ):
        try:
            ch = pygame.mixer.Channel(0)
            ch.stop()

            was_music_playing = False
            if bell_kind == "student":
                if self._music_active and not self._music_paused:
                    was_music_playing = True
                    self.pause_break_music()
            elif bell_kind in ("teacher", "paydos", "break"):
                self.stop_break_music()

            vol = max(0.0, min(1.0, float(self.cfg.data.get("bell_volume", 85)) / 100.0))

            # 1. Melodiyi çal
            if melody_path and os.path.isfile(melody_path):
                self._current_status = f"🔔 Çalıyor: {label}"
                snd = pygame.mixer.Sound(melody_path)
                snd.set_volume(vol)
                ch.play(snd)
                while ch.get_busy():
                    if self._seq_id != my_seq:
                        return
                    time.sleep(0.1)

            # 2. Anons varsa 0.5 sn bekle ve anonsu çal
            if self._seq_id != my_seq:
                return
            if anons_path and os.path.isfile(anons_path):
                time.sleep(0.5)
                if self._seq_id != my_seq:
                    return
                self._current_status = f"🗣️ Anons: {label}"
                snd_a = pygame.mixer.Sound(anons_path)
                snd_a.set_volume(vol)
                ch.play(snd_a)
                while ch.get_busy():
                    if self._seq_id != my_seq:
                        return
                    time.sleep(0.1)

            if self._seq_id != my_seq:
                return

            # 3. Zil sonrası müzik davranışı
            if bell_kind == "break":
                if self.cfg.data.get("break_music_enabled", True):
                    time.sleep(0.4)
                    if self._seq_id == my_seq:
                        self.start_break_music()
                else:
                    self._current_status = "Hazır"
            elif bell_kind == "student":
                if was_music_playing and self.cfg.data.get("break_music_enabled", True):
                    time.sleep(0.3)
                    if self._seq_id == my_seq:
                        self.resume_break_music()
                else:
                    self._current_status = "Hazır"
            else:
                self._current_status = "Hazır"

        except Exception as e:
            print(f"[AudioEngine] Zil çalma hatası: {e}")
            self._current_status = "Hazır"

    def play_ceremony(self, path: str, title: str = "Tören", loop: bool = False):
        """Tören veya siren sesini çalar; çalan zil/müzikleri durdurur."""
        path = self.cfg.resolve_path(path)
        self._init_mixer()
        with self._lock:
            self._seq_id += 1
            my_seq = self._seq_id
        self.stop_break_music()

        def _worker():
            try:
                ch = pygame.mixer.Channel(0)
                ch.stop()
                if not path or not os.path.isfile(path):
                    return
                vol = max(0.0, min(1.0, float(self.cfg.data.get("ceremony_volume", 95)) / 100.0))
                snd = pygame.mixer.Sound(path)
                snd.set_volume(vol)
                self._current_status = f"🇹🇷 {title}"
                ch.play(snd, loops=-1 if loop else 0)
                while ch.get_busy():
                    if self._seq_id != my_seq:
                        return
                    time.sleep(0.15)
                if self._seq_id == my_seq:
                    self._current_status = "Hazır"
            except Exception as e:
                print(f"[AudioEngine] Tören sesi hatası: {e}")
                self._current_status = "Hazır"

        threading.Thread(target=_worker, daemon=True).start()

    def play_announcement(
        self,
        audio_path: str,
        jingle_path: str = "",
        label: str = "Anons",
        on_finished=None,
    ):
        """Metin seslendirme (TTS) veya hazır anons dosyasını isteğe bağlı ding-dong ile çalar."""
        audio_path = self.cfg.resolve_path(audio_path)
        jingle_path = self.cfg.resolve_path(jingle_path)
        self._init_mixer()
        with self._lock:
            self._seq_id += 1
            my_seq = self._seq_id

        def _worker():
            was_music_playing = False
            try:
                ch = pygame.mixer.Channel(0)
                ch.stop()

                if self._music_active and not self._music_paused:
                    was_music_playing = True
                    self.pause_break_music()

                vol = max(0.0, min(1.0, float(self.cfg.data.get("anons_volume", 90)) / 100.0))

                if jingle_path and os.path.isfile(jingle_path):
                    self._current_status = f"🔔 Anons Girişi: {label}"
                    snd_j = pygame.mixer.Sound(jingle_path)
                    snd_j.set_volume(vol)
                    ch.play(snd_j)
                    while ch.get_busy():
                        if self._seq_id != my_seq:
                            return
                        time.sleep(0.08)
                    time.sleep(0.35)

                if self._seq_id != my_seq:
                    return

                if audio_path and os.path.isfile(audio_path):
                    self._current_status = f"🎙️ Anons: {label}"
                    snd_a = pygame.mixer.Sound(audio_path)
                    snd_a.set_volume(vol)
                    ch.play(snd_a)
                    while ch.get_busy():
                        if self._seq_id != my_seq:
                            return
                        time.sleep(0.1)

                if self._seq_id != my_seq:
                    return

                if was_music_playing and self.cfg.data.get("break_music_enabled", True):
                    time.sleep(0.3)
                    if self._seq_id == my_seq:
                        self.resume_break_music()
                else:
                    self._current_status = "Hazır"
            except Exception as e:
                print(f"[AudioEngine] Anons çalma hatası: {e}")
                self._current_status = "Hazır"
            finally:
                if on_finished:
                    try:
                        on_finished()
                    except Exception:
                        pass

        threading.Thread(target=_worker, daemon=True).start()

    def start_break_music(self, specific_path: str = None):
        """Teneffüs müziği yayınını başlatır veya sıradaki parçaya geçer."""
        self._init_mixer()
        tracks = [
            self.cfg.resolve_path(p)
            for p in self.cfg.data.get("break_music_tracks", [])
            if p and os.path.isfile(self.cfg.resolve_path(p))
        ]
        if specific_path:
            specific_path = self.cfg.resolve_path(specific_path)
        if specific_path and os.path.isfile(specific_path):
            chosen = specific_path
            if chosen in tracks:
                self._current_track_idx = tracks.index(chosen)
        else:
            if not tracks:
                self._music_active = False
                self._current_status = "Hazır (Müzik listesi boş)"
                return
            if self.cfg.data.get("break_music_shuffle", True) and len(tracks) > 1:
                candidates = [i for i in range(len(tracks)) if i != self._current_track_idx]
                self._current_track_idx = random.choice(candidates)
            else:
                self._current_track_idx = (self._current_track_idx + 1) % len(tracks)
            chosen = tracks[self._current_track_idx]

        try:
            vol = max(0.0, min(1.0, float(self.cfg.data.get("music_volume", 55)) / 100.0))
            pygame.mixer.music.load(chosen)
            pygame.mixer.music.set_volume(vol)
            pygame.mixer.music.play()
            self._current_track_path = chosen
            self._music_active = True
            self._music_paused = False
            self._current_status = f"🎵 Müzik: {os.path.basename(chosen)}"
        except Exception as e:
            print(f"[AudioEngine] Müzik başlatma hatası ({chosen}): {e}")
            self._music_active = False

    def pause_break_music(self):
        try:
            if self._music_active and not self._music_paused:
                pygame.mixer.music.pause()
                self._music_paused = True
                self._current_status = "⏸ Müzik Duraklatıldı"
        except Exception:
            pass

    def resume_break_music(self):
        try:
            if self._music_active and self._music_paused:
                pygame.mixer.music.unpause()
                self._music_paused = False
                self._current_status = f"🎵 Müzik: {os.path.basename(self._current_track_path)}"
        except Exception:
            pass

    def stop_break_music(self, fade_ms: int = 0):
        try:
            self._music_active = False
            self._music_paused = False
            self._current_track_path = ""
            if pygame.mixer.get_init():
                if fade_ms > 0:
                    pygame.mixer.music.fadeout(fade_ms)
                else:
                    pygame.mixer.music.stop()
        except Exception:
            pass

    def stop_all(self):
        with self._lock:
            self._seq_id += 1
        self.stop_break_music()
        try:
            if pygame.mixer.get_init():
                pygame.mixer.stop()
        except Exception:
            pass
        self._current_status = "Hazır"

    def _music_monitor_loop(self):
        while True:
            time.sleep(1.0)
            try:
                if self._music_active and not self._music_paused:
                    if pygame.mixer.get_init() and not pygame.mixer.music.get_busy():
                        self.start_break_music()
            except Exception:
                pass
