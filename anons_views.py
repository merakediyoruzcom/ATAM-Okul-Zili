# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.3 — Metin Seslendirme (TTS) ve Özel Günler Arayüzleri
"""

import datetime
import threading
import uuid
from tkinter import messagebox
import customtkinter as ctk

from config_manager import DAYS_TR, DEFAULT_TTS_RATE, DEFAULT_TTS_VOICE
from tts_engine import TTS_RATES, TTS_VOICES

TEMPLATE_CATEGORIES = ["İdare", "Tören", "Öğretmen", "Sınav", "Genel"]
SPECIAL_CATEGORIES = ["Milli Bayram", "Anma Günü", "Belirli Gün / Hafta", "Okul Özel Günü"]

TR_MONTHS_SHORT = [
    "",
    "Ocak",
    "Şubat",
    "Mart",
    "Nisan",
    "Mayıs",
    "Haziran",
    "Temmuz",
    "Ağustos",
    "Eylül",
    "Ekim",
    "Kasım",
    "Aralık",
]


def _validate_hhmm(val: str) -> bool:
    if not val or ":" not in val:
        return False
    parts = val.strip().split(":")
    if len(parts) != 2:
        return False
    try:
        h, m = int(parts[0]), int(parts[1])
        return 0 <= h <= 23 and 0 <= m <= 59
    except ValueError:
        return False


def _format_special_date_badge(item: dict) -> str:
    val = str(item.get("date_mmdd", "")).strip()
    if item.get("recurring", True):
        parts = val.split("-")
        if len(parts) == 2:
            try:
                m, d = int(parts[0]), int(parts[1])
                if 1 <= m <= 12:
                    return f"{d} {TR_MONTHS_SHORT[m]} • Her Yıl"
            except ValueError:
                pass
        return f"{val} • Her Yıl"
    try:
        dt = datetime.date.fromisoformat(val)
        return f"{dt.day} {TR_MONTHS_SHORT[dt.month]} {dt.year}"
    except ValueError:
        return val


class TemplateModal(ctk.CTkToplevel):
    """Hazır anons şablonu oluşturma / düzenleme penceresi."""

    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent)
        self.on_save = on_save
        self.initial = initial or {}
        self.title("Anons Şablonu" if not initial else "Şablonu Düzenle")
        self.geometry("540x480")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            frame,
            text="📋 Hazır Anons Şablonu",
            font=ctk.CTkFont(size=17, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 10))

        row1 = ctk.CTkFrame(frame, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=4)
        row1.grid_columnconfigure(0, weight=2)
        row1.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row1, text="Şablon Başlığı", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row1, text="Kategori", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.e_title = ctk.CTkEntry(row1, height=34, placeholder_text="Örn: Nöbetçi Öğrenci")
        self.e_title.insert(0, self.initial.get("title", ""))
        self.e_title.grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self.c_cat = ctk.CTkOptionMenu(row1, values=TEMPLATE_CATEGORIES, height=34)
        cat = self.initial.get("category", TEMPLATE_CATEGORIES[0])
        self.c_cat.set(cat if cat in TEMPLATE_CATEGORIES else TEMPLATE_CATEGORIES[0])
        self.c_cat.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))

        row2 = ctk.CTkFrame(frame, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=8)
        row2.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row2, text="Ses Seçimi", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row2, text="Okuma Hızı", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.c_voice = ctk.CTkOptionMenu(row2, values=list(TTS_VOICES.keys()), height=32)
        v = self.initial.get("voice", DEFAULT_TTS_VOICE)
        self.c_voice.set(v if v in TTS_VOICES else DEFAULT_TTS_VOICE)
        self.c_voice.grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self.c_rate = ctk.CTkOptionMenu(row2, values=list(TTS_RATES.keys()), height=32)
        r = self.initial.get("rate", DEFAULT_TTS_RATE)
        self.c_rate.set(r if r in TTS_RATES else DEFAULT_TTS_RATE)
        self.c_rate.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))

        ctk.CTkLabel(frame, text="Anons Metni", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=16, pady=(6, 2))
        self.t_text = ctk.CTkTextbox(frame, height=160, font=ctk.CTkFont(size=13))
        self.t_text.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        if self.initial.get("text"):
            self.t_text.insert("1.0", self.initial["text"])

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkButton(
            btn_row,
            text="İptal",
            width=100,
            fg_color=("gray75", "gray30"),
            text_color=("gray15", "gray90"),
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            btn_row,
            text="💾 Kaydet",
            width=140,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=self._submit,
        ).pack(side="right")

    def _submit(self):
        title = self.e_title.get().strip()
        text = self.t_text.get("1.0", "end").strip()
        if not title:
            messagebox.showwarning("Eksik Bilgi", "Lütfen şablon başlığını giriniz.", parent=self)
            return
        if not text:
            messagebox.showwarning("Eksik Bilgi", "Lütfen anons metnini giriniz.", parent=self)
            return
        item = {
            "id": self.initial.get("id") or f"tpl_{uuid.uuid4().hex[:8]}",
            "title": title,
            "category": self.c_cat.get(),
            "voice": self.c_voice.get(),
            "rate": self.c_rate.get(),
            "text": text,
        }
        self.on_save(item)
        self.destroy()


class ScheduledAnonsModal(ctk.CTkToplevel):
    """Tek seferlik veya haftalık zamanlı sesli anons penceresi."""

    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent)
        self.on_save = on_save
        self.initial = initial or {}
        self.title("Zamanlı Sesli Anons" if not initial else "Zamanlı Anonsu Düzenle")
        self.geometry("600x590")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            frame,
            text="⏰ Zamanlı Sesli Anons Planla",
            font=ctk.CTkFont(size=17, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 10))

        # Başlık ve Saat
        row1 = ctk.CTkFrame(frame, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=4)
        row1.grid_columnconfigure(0, weight=3)
        row1.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row1, text="Duyuru Başlığı", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row1, text="Saat (SS:DD)", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.e_title = ctk.CTkEntry(row1, height=34, placeholder_text="Örn: Öğle Yemeği / Kulüp Duyurusu")
        self.e_title.insert(0, self.initial.get("title", ""))
        self.e_title.grid(row=1, column=0, sticky="ew")

        self.e_time = ctk.CTkEntry(row1, height=34, justify="center", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"))
        self.e_time.insert(0, self.initial.get("time", "09:12"))
        self.e_time.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        # Tekrar Modu
        mode_row = ctk.CTkFrame(frame, fg_color="transparent")
        mode_row.pack(fill="x", padx=16, pady=(10, 4))
        ctk.CTkLabel(mode_row, text="Yayın Sıklığı:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 10))

        cur_mode = self.initial.get("mode", "once")
        self.mode_var = ctk.StringVar(value=cur_mode)
        ctk.CTkRadioButton(
            mode_row,
            text="Tek Seferlik (Belirli Tarih)",
            variable=self.mode_var,
            value="once",
            command=self._refresh_mode_ui,
        ).pack(side="left", padx=(0, 14))
        ctk.CTkRadioButton(
            mode_row,
            text="Haftalık Tekrar",
            variable=self.mode_var,
            value="weekly",
            command=self._refresh_mode_ui,
        ).pack(side="left")

        # Tarih veya Gün seçimi alanı
        self.date_box = ctk.CTkFrame(frame, corner_radius=8, fg_color=("#E2E8F0", "#1E293B"))
        self.date_box.pack(fill="x", padx=16, pady=6)

        self.once_inner = ctk.CTkFrame(self.date_box, fg_color="transparent")
        ctk.CTkLabel(self.once_inner, text="Tarih (YYYY-AA-GG):", font=ctk.CTkFont(size=12)).pack(side="left", padx=12, pady=10)
        self.e_date = ctk.CTkEntry(self.once_inner, width=150, justify="center", font=ctk.CTkFont(family="Consolas", size=13, weight="bold"))
        self.e_date.insert(0, self.initial.get("date") or datetime.date.today().strftime("%Y-%m-%d"))
        self.e_date.pack(side="left", padx=6, pady=10)

        self.weekly_inner = ctk.CTkFrame(self.date_box, fg_color="transparent")
        selected_days = set(self.initial.get("days", DAYS_TR[:5]))
        self.day_vars = {}
        for d in DAYS_TR:
            v = ctk.BooleanVar(value=(d in selected_days))
            self.day_vars[d] = v
            ctk.CTkCheckBox(self.weekly_inner, text=d[:3], variable=v, width=62).pack(side="left", padx=4, pady=10)

        self._refresh_mode_ui()

        # Ses ve Hız
        row3 = ctk.CTkFrame(frame, fg_color="transparent")
        row3.pack(fill="x", padx=16, pady=6)
        row3.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row3, text="Ses Seçimi", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row3, text="Okuma Hızı", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.c_voice = ctk.CTkOptionMenu(row3, values=list(TTS_VOICES.keys()), height=32)
        v = self.initial.get("voice", DEFAULT_TTS_VOICE)
        self.c_voice.set(v if v in TTS_VOICES else DEFAULT_TTS_VOICE)
        self.c_voice.grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self.c_rate = ctk.CTkOptionMenu(row3, values=list(TTS_RATES.keys()), height=32)
        r = self.initial.get("rate", DEFAULT_TTS_RATE)
        self.c_rate.set(r if r in TTS_RATES else DEFAULT_TTS_RATE)
        self.c_rate.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))

        self.v_jingle = ctk.BooleanVar(value=bool(self.initial.get("play_jingle", True)))
        ctk.CTkCheckBox(
            frame,
            text="Anons öncesi Ding-Dong giriş melodisi çal",
            variable=self.v_jingle,
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(6, 4))

        ctk.CTkLabel(frame, text="Anons Metni", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=16, pady=(4, 2))
        self.t_text = ctk.CTkTextbox(frame, height=130, font=ctk.CTkFont(size=13))
        self.t_text.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        if self.initial.get("text"):
            self.t_text.insert("1.0", self.initial["text"])

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkButton(
            btn_row,
            text="İptal",
            width=100,
            fg_color=("gray75", "gray30"),
            text_color=("gray15", "gray90"),
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            btn_row,
            text="💾 Zamanlamayı Kaydet",
            width=170,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=self._submit,
        ).pack(side="right")

    def _refresh_mode_ui(self):
        if self.mode_var.get() == "once":
            self.weekly_inner.pack_forget()
            self.once_inner.pack(fill="x")
        else:
            self.once_inner.pack_forget()
            self.weekly_inner.pack(fill="x")

    def _submit(self):
        title = self.e_title.get().strip()
        time_str = self.e_time.get().strip()
        text = self.t_text.get("1.0", "end").strip()
        mode = self.mode_var.get()

        if not title:
            messagebox.showwarning("Eksik Bilgi", "Lütfen duyuru başlığını giriniz.", parent=self)
            return
        if not _validate_hhmm(time_str):
            messagebox.showwarning("Hatalı Saat", "Saat formatı SS:DD olmalıdır (örnek: 09:12).", parent=self)
            return
        if not text:
            messagebox.showwarning("Eksik Bilgi", "Lütfen anons metnini giriniz.", parent=self)
            return

        date_str = self.e_date.get().strip()
        days_list = [d for d, v in self.day_vars.items() if v.get()]
        if mode == "once":
            try:
                datetime.date.fromisoformat(date_str)
            except ValueError:
                messagebox.showwarning("Hatalı Tarih", "Tarih formatı YYYY-AA-GG olmalıdır (örnek: 2026-12-05).", parent=self)
                return
        elif not days_list:
            messagebox.showwarning("Gün Seçilmedi", "Haftalık tekrar için en az bir gün seçiniz.", parent=self)
            return

        item = {
            "id": self.initial.get("id") or f"sch_{uuid.uuid4().hex[:8]}",
            "active": bool(self.initial.get("active", True)),
            "title": title,
            "mode": mode,
            "date": date_str,
            "days": days_list,
            "time": time_str,
            "voice": self.c_voice.get(),
            "rate": self.c_rate.get(),
            "play_jingle": bool(self.v_jingle.get()),
            "text": text,
        }
        self.on_save(item)
        self.destroy()


class SpecialDayModal(ctk.CTkToplevel):
    """Özel gün / belirli gün ve hafta duyurusu ekleme / düzenleme penceresi."""

    def __init__(self, parent, on_save, initial=None):
        super().__init__(parent)
        self.on_save = on_save
        self.initial = initial or {}
        self.title("Özel Gün Duyurusu" if not initial else "Özel Günü Düzenle")
        self.geometry("600x590")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            frame,
            text="🎉 Özel Gün / Belirli Gün Duyurusu",
            font=ctk.CTkFont(size=17, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 10))

        row1 = ctk.CTkFrame(frame, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=4)
        row1.grid_columnconfigure(0, weight=2)
        row1.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row1, text="Özel Gün / Hafta Adı", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row1, text="Kategori", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.e_title = ctk.CTkEntry(row1, height=34, placeholder_text="Örn: Okul Kuruluş Günü veya Kütüphane Haftası")
        self.e_title.insert(0, self.initial.get("title", ""))
        self.e_title.grid(row=1, column=0, sticky="ew")

        self.c_cat = ctk.CTkOptionMenu(row1, values=SPECIAL_CATEGORIES, height=34)
        cat = self.initial.get("category", SPECIAL_CATEGORIES[3])
        self.c_cat.set(cat if cat in SPECIAL_CATEGORIES else SPECIAL_CATEGORIES[3])
        self.c_cat.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        # Tarih, Tekrar ve Saat
        row2 = ctk.CTkFrame(frame, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=(10, 4))
        row2.grid_columnconfigure(0, weight=1)
        row2.grid_columnconfigure(1, weight=1)
        row2.grid_columnconfigure(2, weight=1)

        self.v_rec = ctk.BooleanVar(value=bool(self.initial.get("recurring", True)))
        ctk.CTkSwitch(
            row2,
            text="Her Yıl Tekrarla",
            variable=self.v_rec,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._update_date_hint,
        ).grid(row=1, column=0, sticky="w", pady=(16, 0))

        self.lbl_date = ctk.CTkLabel(row2, text="Tarih (AA-GG):", font=ctk.CTkFont(size=12))
        self.lbl_date.grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.e_date = ctk.CTkEntry(row2, height=34, justify="center", font=ctk.CTkFont(family="Consolas", size=13, weight="bold"))
        default_date = self.initial.get("date_mmdd") or datetime.date.today().strftime("%m-%d")
        self.e_date.insert(0, default_date)
        self.e_date.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        ctk.CTkLabel(row2, text="Otomatik Saat (SS:DD):", font=ctk.CTkFont(size=12)).grid(row=0, column=2, sticky="w", padx=(8, 0))
        self.e_time = ctk.CTkEntry(row2, height=34, justify="center", font=ctk.CTkFont(family="Consolas", size=13, weight="bold"))
        self.e_time.insert(0, self.initial.get("time", "09:12"))
        self.e_time.grid(row=1, column=2, sticky="ew", padx=(8, 0))

        self._update_date_hint()

        # Ses ve Hız
        row3 = ctk.CTkFrame(frame, fg_color="transparent")
        row3.pack(fill="x", padx=16, pady=8)
        row3.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row3, text="Ses Seçimi", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row3, text="Okuma Hızı", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.c_voice = ctk.CTkOptionMenu(row3, values=list(TTS_VOICES.keys()), height=32)
        v = self.initial.get("voice", DEFAULT_TTS_VOICE)
        self.c_voice.set(v if v in TTS_VOICES else DEFAULT_TTS_VOICE)
        self.c_voice.grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self.c_rate = ctk.CTkOptionMenu(row3, values=list(TTS_RATES.keys()), height=32)
        r = self.initial.get("rate", DEFAULT_TTS_RATE)
        self.c_rate.set(r if r in TTS_RATES else DEFAULT_TTS_RATE)
        self.c_rate.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))

        self.v_jingle = ctk.BooleanVar(value=bool(self.initial.get("play_jingle", True)))
        ctk.CTkCheckBox(
            frame,
            text="Duyuru öncesi Ding-Dong giriş melodisi çal",
            variable=self.v_jingle,
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(4, 4))

        ctk.CTkLabel(frame, text="Okunacak Duyuru Metni", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=16, pady=(4, 2))
        self.t_text = ctk.CTkTextbox(frame, height=150, font=ctk.CTkFont(size=13))
        self.t_text.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        if self.initial.get("text"):
            self.t_text.insert("1.0", self.initial["text"])

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkButton(
            btn_row,
            text="İptal",
            width=100,
            fg_color=("gray75", "gray30"),
            text_color=("gray15", "gray90"),
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            btn_row,
            text="💾 Özel Günü Kaydet",
            width=170,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=self._submit,
        ).pack(side="right")

    def _update_date_hint(self):
        if self.v_rec.get():
            self.lbl_date.configure(text="Tarih (AA-GG, örn 11-24):")
        else:
            self.lbl_date.configure(text="Tam Tarih (YYYY-AA-GG):")

    def _submit(self):
        title = self.e_title.get().strip()
        date_val = self.e_date.get().strip()
        time_val = self.e_time.get().strip()
        text = self.t_text.get("1.0", "end").strip()
        rec = bool(self.v_rec.get())

        if not title:
            messagebox.showwarning("Eksik Bilgi", "Lütfen özel gün adını giriniz.", parent=self)
            return
        if not _validate_hhmm(time_val):
            messagebox.showwarning("Hatalı Saat", "Saat formatı SS:DD olmalıdır (örnek: 09:12).", parent=self)
            return
        if not text:
            messagebox.showwarning("Eksik Bilgi", "Lütfen duyuru metnini giriniz.", parent=self)
            return

        if rec:
            parts = date_val.split("-")
            valid = False
            if len(parts) == 2:
                try:
                    m, d = int(parts[0]), int(parts[1])
                    datetime.date(2024, m, d)
                    date_val = f"{m:02d}-{d:02d}"
                    valid = True
                except ValueError:
                    valid = False
            if not valid:
                messagebox.showwarning("Hatalı Tarih", "Her yıl tekrar eden günler için AA-GG formatı kullanın (örnek: 04-23).", parent=self)
                return
        else:
            try:
                datetime.date.fromisoformat(date_val)
            except ValueError:
                messagebox.showwarning("Hatalı Tarih", "Tam tarih formatı YYYY-AA-GG olmalıdır (örnek: 2026-12-18).", parent=self)
                return

        item = {
            "id": self.initial.get("id") or f"spc_{uuid.uuid4().hex[:8]}",
            "active": bool(self.initial.get("active", True)),
            "builtin": bool(self.initial.get("builtin", False)),
            "title": title,
            "date_mmdd": date_val,
            "recurring": rec,
            "category": self.c_cat.get(),
            "time": time_val,
            "voice": self.c_voice.get(),
            "rate": self.c_rate.get(),
            "play_jingle": bool(self.v_jingle.get()),
            "text": text,
        }
        self.on_save(item)
        self.destroy()


class AnonsPageController:
    """Metin Seslendirme (TTS) Anons Merkezi sayfasını yönetir."""

    def __init__(self, parent, cfg, audio, tts):
        self.cfg = cfg
        self.audio = audio
        self.tts = tts
        self.page = ctk.CTkFrame(parent, fg_color="transparent")
        self.page.grid_rowconfigure(0, weight=1)
        self.page.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        self.tabs = ctk.CTkTabview(self.page, corner_radius=10)
        self.tabs.grid(row=0, column=0, sticky="nsew")

        t_live = self.tabs.add("🗣️ Anlık Sesli Anons")
        t_tpl = self.tabs.add("📋 Hazır Şablonlar")
        t_sch = self.tabs.add("⏰ Zamanlı Anonslar")

        self._build_live_tab(t_live)
        self._build_templates_tab(t_tpl)
        self._build_scheduled_tab(t_sch)

    def refresh(self):
        self._render_templates()
        self._render_scheduled()

    # ── Sekme 1: Anlık Anons ──────────────────────────────────────────────────

    def _build_live_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        tts_cfg = self.cfg.data.get("tts_settings", {})

        ctrl = ctk.CTkFrame(tab, corner_radius=10)
        ctrl.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 10))

        ctk.CTkLabel(ctrl, text="Ses:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(12, 4), pady=12)
        self.opt_voice = ctk.CTkOptionMenu(
            ctrl,
            values=list(TTS_VOICES.keys()),
            width=235,
            command=lambda _v: self._save_tts_prefs(),
        )
        v = tts_cfg.get("default_voice", DEFAULT_TTS_VOICE)
        self.opt_voice.set(v if v in TTS_VOICES else DEFAULT_TTS_VOICE)
        self.opt_voice.pack(side="left", padx=(0, 12), pady=12)

        ctk.CTkLabel(ctrl, text="Hız:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4), pady=12)
        self.opt_rate = ctk.CTkOptionMenu(
            ctrl,
            values=list(TTS_RATES.keys()),
            width=140,
            command=lambda _v: self._save_tts_prefs(),
        )
        r = tts_cfg.get("default_rate", DEFAULT_TTS_RATE)
        self.opt_rate.set(r if r in TTS_RATES else DEFAULT_TTS_RATE)
        self.opt_rate.pack(side="left", padx=(0, 12), pady=12)

        self.var_jingle = ctk.BooleanVar(value=bool(tts_cfg.get("play_jingle", True)))
        ctk.CTkCheckBox(
            ctrl,
            text="🔔 Ding-Dong Çal",
            variable=self.var_jingle,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._save_tts_prefs,
        ).pack(side="left", padx=(4, 12), pady=12)

        vol_box = ctk.CTkFrame(ctrl, fg_color="transparent")
        vol_box.pack(side="right", padx=12, pady=8)
        self.lbl_anons_vol = ctk.CTkLabel(
            vol_box,
            text=f"🔊 Anons Sesi: %{self.cfg.data.get('anons_volume', 90)}",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.lbl_anons_vol.pack(anchor="e")
        slider = ctk.CTkSlider(vol_box, from_=0, to=100, width=150, command=self._on_anons_vol_change)
        slider.set(self.cfg.data.get("anons_volume", 90))
        slider.pack(anchor="e", pady=(2, 0))

        # Metin Editörü Kartı
        editor_card = ctk.CTkFrame(tab, corner_radius=10)
        editor_card.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 10))
        editor_card.grid_rowconfigure(1, weight=1)
        editor_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            editor_card,
            text="🎙️ Okunacak Anons Metnini Yazın (Doğal Türkçe Yapay Zeka Seslendirme — Teneffüs Müziğini Otomatik Duraklatır)",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 6))

        self.txt_live = ctk.CTkTextbox(editor_card, font=ctk.CTkFont(size=15), wrap="word")
        self.txt_live.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 12))
        self.txt_live.insert(
            "1.0",
            "Sevgili öğrencilerimiz ve değerli öğretmenlerimiz, lütfen okul bahçesindeki tören alanında sıraya geçelim.",
        )

        # Alt Buton Çubuğu
        actions = ctk.CTkFrame(tab, corner_radius=10)
        actions.grid(row=2, column=0, sticky="ew", padx=6, pady=(0, 6))

        self.btn_speak_now = ctk.CTkButton(
            actions,
            text="📢 Şimdi Anons Yap",
            fg_color="#16A34A",
            hover_color="#15803D",
            height=42,
            width=190,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._speak_live_now,
        )
        self.btn_speak_now.pack(side="left", padx=(12, 8), pady=10)

        ctk.CTkButton(
            actions,
            text="⏹ Durdur",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            height=42,
            width=110,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.audio.stop_all,
        ).pack(side="left", padx=(0, 8), pady=10)

        ctk.CTkButton(
            actions,
            text="💾 Şablon Olarak Kaydet",
            fg_color="#0284C7",
            hover_color="#0369A1",
            height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._save_live_as_template,
        ).pack(side="left", padx=(0, 8), pady=10)

        ctk.CTkButton(
            actions,
            text="🧹 Temizle",
            fg_color=("gray70", "gray30"),
            text_color=("gray15", "gray90"),
            height=42,
            width=100,
            command=lambda: self.txt_live.delete("1.0", "end"),
        ).pack(side="left", pady=10)

        self.lbl_tts_status = ctk.CTkLabel(
            actions,
            text="Hazır — Aynı metin tekrar çalındığında internet olmadan önbellekten okunur.",
            font=ctk.CTkFont(size=12),
            text_color=("gray35", "gray70"),
        )
        self.lbl_tts_status.pack(side="right", padx=14)

    def _save_tts_prefs(self):
        tts_cfg = self.cfg.data.setdefault("tts_settings", {})
        tts_cfg["default_voice"] = self.opt_voice.get()
        tts_cfg["default_rate"] = self.opt_rate.get()
        tts_cfg["play_jingle"] = bool(self.var_jingle.get())
        self.cfg.save()

    def _on_anons_vol_change(self, val):
        iv = int(round(val))
        self.lbl_anons_vol.configure(text=f"🔊 Anons Sesi: %{iv}")
        self.cfg.data["anons_volume"] = iv
        self.cfg.save()

    def _speak_live_now(self):
        text = self.txt_live.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Metin Boş", "Lütfen seslendirilecek anons metnini yazınız.")
            return
        voice = self.opt_voice.get()
        rate = self.opt_rate.get()
        jingle = self.cfg.data.get("tts_settings", {}).get("jingle_path", "") if self.var_jingle.get() else ""
        preview_title = text[:45] + ("..." if len(text) > 45 else "")
        self.speak_text_async(text=text, voice=voice, rate=rate, jingle_path=jingle, label=preview_title, history_prefix="🎙️ Anlık Anons: ")

    def speak_text_async(
        self,
        text: str,
        voice: str,
        rate: str,
        jingle_path: str,
        label: str,
        history_prefix: str = "🎙️ Anons: ",
        on_done=None,
    ):
        self.btn_speak_now.configure(state="disabled")
        self.lbl_tts_status.configure(text=f"⏳ Ses hazırlanıyor: {label}...")
        self.audio.set_status(f"⏳ Anons hazırlanıyor: {label}")

        def _worker():
            try:
                mp3_path = self.tts.synthesize(text, voice=voice, rate=rate)
                now = datetime.datetime.now()
                self.cfg.add_history(f"{history_prefix}{label}", now.strftime("%H:%M"), now.strftime("%d.%m.%Y"))
                self.audio.play_announcement(mp3_path, jingle_path=jingle_path, label=label)
                self.page.after(0, lambda: self._on_tts_ready(f"📢 Yayınlanıyor: {label}", on_done))
            except Exception as e:
                err_msg = str(e)
                self.audio.set_status("Hazır")
                self.page.after(0, lambda: self._on_tts_error(err_msg, on_done))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_tts_ready(self, msg: str, on_done=None):
        self.btn_speak_now.configure(state="normal")
        self.lbl_tts_status.configure(text=msg)
        if on_done:
            on_done()

    def _on_tts_error(self, err_msg: str, on_done=None):
        self.btn_speak_now.configure(state="normal")
        self.lbl_tts_status.configure(text="⚠️ Seslendirme başarısız oldu.")
        messagebox.showerror("Seslendirme Hatası", err_msg)
        if on_done:
            on_done()

    def _save_live_as_template(self):
        text = self.txt_live.get("1.0", "end").strip()
        initial = {
            "title": "",
            "category": "Genel",
            "voice": self.opt_voice.get(),
            "rate": self.opt_rate.get(),
            "text": text,
        }

        def _save(item):
            tpls = self.cfg.data.setdefault("announcement_templates", [])
            tpls.insert(0, item)
            self.cfg.save()
            self._render_templates()
            self.tabs.set("📋 Hazır Şablonlar")

        TemplateModal(self.page.winfo_toplevel(), _save, initial=initial)

    # ── Sekme 2: Hazır Şablonlar ──────────────────────────────────────────────

    def _build_templates_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 8))

        ctk.CTkLabel(
            top,
            text="Sık kullanılan okul duyurularını tek tıkla seslendirin veya düzenleyin.",
            font=ctk.CTkFont(size=13),
            text_color=("gray35", "gray70"),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            top,
            text="➕ Yeni Şablon Ekle",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._add_template,
        ).pack(side="right")

        self.tpl_scroll = ctk.CTkScrollableFrame(tab, corner_radius=10)
        self.tpl_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))
        self._render_templates()

    def _render_templates(self):
        for w in self.tpl_scroll.winfo_children():
            w.destroy()

        tpls = self.cfg.data.get("announcement_templates", [])
        if not tpls:
            ctk.CTkLabel(self.tpl_scroll, text="Henüz şablon eklenmedi.", text_color="gray50").pack(pady=30)
            return

        for idx, item in enumerate(tpls):
            card = ctk.CTkFrame(
                self.tpl_scroll,
                corner_radius=8,
                fg_color=("#F8FAFC", "#1E293B") if idx % 2 == 0 else ("#F1F5F9", "#172033"),
            )
            card.pack(fill="x", padx=6, pady=4)

            top_r = ctk.CTkFrame(card, fg_color="transparent")
            top_r.pack(fill="x", padx=12, pady=(10, 4))

            cat = item.get("category", "Genel")
            ctk.CTkLabel(
                top_r,
                text=f"[{cat}]  {item.get('title', 'Şablon')}",
                font=ctk.CTkFont(size=14, weight="bold"),
            ).pack(side="left")

            ctk.CTkButton(
                top_r,
                text="🗑 Sil",
                width=64,
                height=28,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                command=lambda i=idx: self._delete_template(i),
            ).pack(side="right", padx=(4, 0))

            ctk.CTkButton(
                top_r,
                text="✏️ Düzenle",
                width=84,
                height=28,
                fg_color=("gray70", "gray30"),
                text_color=("gray15", "gray90"),
                command=lambda i=idx: self._edit_template(i),
            ).pack(side="right", padx=4)

            ctk.CTkButton(
                top_r,
                text="📝 Editöre Aktar",
                width=116,
                height=28,
                fg_color="#0284C7",
                hover_color="#0369A1",
                command=lambda it=item: self._load_template_to_editor(it),
            ).pack(side="right", padx=4)

            ctk.CTkButton(
                top_r,
                text="📢 Anons Et",
                width=105,
                height=28,
                fg_color="#16A34A",
                hover_color="#15803D",
                font=ctk.CTkFont(weight="bold"),
                command=lambda it=item: self._play_template(it),
            ).pack(side="right", padx=4)

            ctk.CTkLabel(
                card,
                text=item.get("text", ""),
                font=ctk.CTkFont(size=12),
                text_color=("gray30", "gray75"),
                wraplength=760,
                justify="left",
            ).pack(anchor="w", padx=12, pady=(0, 10))

    def _add_template(self):
        def _save(item):
            self.cfg.data.setdefault("announcement_templates", []).append(item)
            self.cfg.save()
            self._render_templates()

        TemplateModal(self.page.winfo_toplevel(), _save)

    def _edit_template(self, idx: int):
        tpls = self.cfg.data.get("announcement_templates", [])
        if not (0 <= idx < len(tpls)):
            return

        def _save(item):
            tpls[idx] = item
            self.cfg.save()
            self._render_templates()

        TemplateModal(self.page.winfo_toplevel(), _save, initial=tpls[idx])

    def _delete_template(self, idx: int):
        tpls = self.cfg.data.get("announcement_templates", [])
        if 0 <= idx < len(tpls):
            if messagebox.askyesno("Silme Onayı", f"'{tpls[idx].get('title', '')}' şablonunu silmek istiyor musunuz?"):
                tpls.pop(idx)
                self.cfg.save()
                self._render_templates()

    def _load_template_to_editor(self, item: dict):
        self.txt_live.delete("1.0", "end")
        self.txt_live.insert("1.0", item.get("text", ""))
        v = item.get("voice", DEFAULT_TTS_VOICE)
        r = item.get("rate", DEFAULT_TTS_RATE)
        if v in TTS_VOICES:
            self.opt_voice.set(v)
        if r in TTS_RATES:
            self.opt_rate.set(r)
        self.tabs.set("🗣️ Anlık Sesli Anons")

    def _play_template(self, item: dict):
        jingle = self.cfg.data.get("tts_settings", {}).get("jingle_path", "") if self.var_jingle.get() else ""
        self.speak_text_async(
            text=item.get("text", ""),
            voice=item.get("voice", DEFAULT_TTS_VOICE),
            rate=item.get("rate", DEFAULT_TTS_RATE),
            jingle_path=jingle,
            label=item.get("title", "Şablon Anons"),
            history_prefix="📋 Şablon Anons: ",
        )

    # ── Sekme 3: Zamanlı Anonslar ─────────────────────────────────────────────

    def _build_scheduled_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 8))

        ctk.CTkLabel(
            top,
            text="Belirli bir tarihte veya haftanın seçili günlerinde otomatik seslendirilecek duyurular.",
            font=ctk.CTkFont(size=13),
            text_color=("gray35", "gray70"),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            top,
            text="➕ Yeni Zamanlı Anons Ekle",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._add_scheduled,
        ).pack(side="right")

        self.sch_scroll = ctk.CTkScrollableFrame(tab, corner_radius=10)
        self.sch_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))
        self._render_scheduled()

    def _render_scheduled(self):
        for w in self.sch_scroll.winfo_children():
            w.destroy()

        items = self.cfg.data.get("scheduled_announcements", [])
        if not items:
            ctk.CTkLabel(
                self.sch_scroll,
                text="Henüz zamanlı anons tanımlanmadı. Sağ üstten yeni bir zamanlı duyuru ekleyebilirsiniz.",
                text_color="gray50",
            ).pack(pady=30)
            return

        for idx, item in enumerate(items):
            card = ctk.CTkFrame(
                self.sch_scroll,
                corner_radius=8,
                fg_color=("#F8FAFC", "#1E293B") if idx % 2 == 0 else ("#F1F5F9", "#172033"),
            )
            card.pack(fill="x", padx=6, pady=4)

            top_r = ctk.CTkFrame(card, fg_color="transparent")
            top_r.pack(fill="x", padx=12, pady=(10, 4))

            v_act = ctk.BooleanVar(value=bool(item.get("active", True)))
            ctk.CTkCheckBox(
                top_r,
                text="",
                variable=v_act,
                width=28,
                command=lambda i=idx, v=v_act: self._toggle_scheduled_active(i, v.get()),
            ).pack(side="left", padx=(0, 6))

            if item.get("mode") == "weekly":
                days_short = ", ".join(d[:3] for d in item.get("days", []))
                when_txt = f"🔁 {days_short} • {item.get('time', '')}"
            else:
                when_txt = f"📅 {item.get('date', '')} • {item.get('time', '')}"

            cached = self.tts.is_cached(
                item.get("text", ""),
                item.get("voice", DEFAULT_TTS_VOICE),
                item.get("rate", DEFAULT_TTS_RATE),
            )
            cache_txt = "✅ Önbellekte" if cached else "☁️ Çevrimiçi"

            ctk.CTkLabel(
                top_r,
                text=f"{item.get('title', 'Zamanlı Anons')}   [{when_txt}]   {cache_txt}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left")

            ctk.CTkButton(
                top_r,
                text="🗑 Sil",
                width=64,
                height=28,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                command=lambda i=idx: self._delete_scheduled(i),
            ).pack(side="right", padx=(4, 0))

            ctk.CTkButton(
                top_r,
                text="✏️ Düzenle",
                width=84,
                height=28,
                fg_color=("gray70", "gray30"),
                text_color=("gray15", "gray90"),
                command=lambda i=idx: self._edit_scheduled(i),
            ).pack(side="right", padx=4)

            ctk.CTkButton(
                top_r,
                text="▶ Test Et",
                width=88,
                height=28,
                fg_color="#16A34A",
                hover_color="#15803D",
                font=ctk.CTkFont(weight="bold"),
                command=lambda it=item: self._test_scheduled(it),
            ).pack(side="right", padx=4)

            ctk.CTkLabel(
                card,
                text=item.get("text", ""),
                font=ctk.CTkFont(size=12),
                text_color=("gray30", "gray75"),
                wraplength=760,
                justify="left",
            ).pack(anchor="w", padx=44, pady=(0, 10))

    def _toggle_scheduled_active(self, idx: int, state: bool):
        items = self.cfg.data.get("scheduled_announcements", [])
        if 0 <= idx < len(items):
            items[idx]["active"] = bool(state)
            self.cfg.save()

    def _add_scheduled(self):
        def _save(item):
            self.cfg.data.setdefault("scheduled_announcements", []).append(item)
            self.cfg.save()
            self._render_scheduled()
            self._precache_async(item, self._render_scheduled)

        ScheduledAnonsModal(self.page.winfo_toplevel(), _save)

    def _edit_scheduled(self, idx: int):
        items = self.cfg.data.get("scheduled_announcements", [])
        if not (0 <= idx < len(items)):
            return

        def _save(item):
            items[idx] = item
            self.cfg.save()
            self._render_scheduled()
            self._precache_async(item, self._render_scheduled)

        ScheduledAnonsModal(self.page.winfo_toplevel(), _save, initial=items[idx])

    def _delete_scheduled(self, idx: int):
        items = self.cfg.data.get("scheduled_announcements", [])
        if 0 <= idx < len(items):
            if messagebox.askyesno("Silme Onayı", f"'{items[idx].get('title', '')}' zamanlı anonsunu silmek istiyor musunuz?"):
                items.pop(idx)
                self.cfg.save()
                self._render_scheduled()

    def _test_scheduled(self, item: dict):
        jingle = self.cfg.data.get("tts_settings", {}).get("jingle_path", "") if item.get("play_jingle", True) else ""
        self.speak_text_async(
            text=item.get("text", ""),
            voice=item.get("voice", DEFAULT_TTS_VOICE),
            rate=item.get("rate", DEFAULT_TTS_RATE),
            jingle_path=jingle,
            label=item.get("title", "Zamanlı Anons"),
            history_prefix="⏰ Zamanlı Anons Testi: ",
            on_done=self._render_scheduled,
        )

    def _precache_async(self, item: dict, on_done=None):
        def _worker():
            try:
                self.tts.synthesize(
                    item.get("text", ""),
                    voice=item.get("voice", DEFAULT_TTS_VOICE),
                    rate=item.get("rate", DEFAULT_TTS_RATE),
                )
            except Exception:
                pass
            if on_done:
                self.page.after(0, on_done)

        threading.Thread(target=_worker, daemon=True).start()


class SpecialDaysPageController:
    """MEB Belirli Günler ve Haftalar + Özel Gün Duyuru Takvimi sayfasını yönetir."""

    def __init__(self, parent, cfg, audio, tts):
        self.cfg = cfg
        self.audio = audio
        self.tts = tts
        self.page = ctk.CTkFrame(parent, fg_color="transparent")
        self.page.grid_rowconfigure(2, weight=1)
        self.page.grid_columnconfigure(0, weight=1)
        self._caching_running = False

        self._build_ui()

    def _build_ui(self):
        # 1. Üst Kontrol Kartı
        top_card = ctk.CTkFrame(self.page, corner_radius=10)
        top_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.var_enabled = ctk.BooleanVar(value=bool(self.cfg.data.get("special_days_enabled", True)))
        ctk.CTkSwitch(
            top_card,
            text="Özel Günlerde Otomatik Sesli Duyuru Yayınla",
            variable=self.var_enabled,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._save_enabled,
        ).pack(side="left", padx=16, pady=14)

        ctk.CTkButton(
            top_card,
            text="➕ Yeni Özel Gün Ekle",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._add_special_day,
        ).pack(side="right", padx=(6, 14), pady=12)

        self.btn_precache = ctk.CTkButton(
            top_card,
            text="📥 Sesleri Çevrimdışı Hazırla",
            fg_color="#0284C7",
            hover_color="#0369A1",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._precache_all,
        )
        self.btn_precache.pack(side="right", padx=6, pady=12)

        # 2. Bilgi ve Filtre Çubuğu
        info_bar = ctk.CTkFrame(self.page, corner_radius=10)
        info_bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.lbl_upcoming = ctk.CTkLabel(
            info_bar,
            text="📅 Yaklaşan özel gün hesaplanıyor...",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#2563EB", "#38BDF8"),
        )
        self.lbl_upcoming.pack(side="left", padx=16, pady=10)

        self.opt_filter = ctk.CTkOptionMenu(
            info_bar,
            values=["Tümü"] + SPECIAL_CATEGORIES,
            width=180,
            command=lambda _v: self.refresh(),
        )
        self.opt_filter.set("Tümü")
        self.opt_filter.pack(side="right", padx=(6, 14), pady=8)
        ctk.CTkLabel(info_bar, text="Kategori Filtresi:", font=ctk.CTkFont(size=12)).pack(side="right", padx=4)

        # 3. Özel Gün Listesi
        self.list_scroll = ctk.CTkScrollableFrame(self.page, corner_radius=10)
        self.list_scroll.grid(row=2, column=0, sticky="nsew")

        self.refresh()

    def _save_enabled(self):
        self.cfg.data["special_days_enabled"] = bool(self.var_enabled.get())
        self.cfg.save()

    def refresh(self):
        today = datetime.date.today()
        todays = self.cfg.get_todays_special_days(today, only_active=True)
        if todays:
            names = ", ".join(x.get("title", "") for x in todays)
            self.lbl_upcoming.configure(
                text=f"🎉 BUGÜN ÖZEL GÜN: {names}",
                text_color=("#15803D", "#4ADE80"),
            )
        else:
            nxt = self.cfg.get_next_special_day(today)
            if nxt:
                days_left, _, item = nxt
                self.lbl_upcoming.configure(
                    text=f"📅 Sıradaki Özel Gün: {item.get('title', '')} ({days_left} gün kaldı • {_format_special_date_badge(item)})",
                    text_color=("#2563EB", "#38BDF8"),
                )
            else:
                self.lbl_upcoming.configure(
                    text="ℹ️ Yaklaşan aktif özel gün bulunmuyor.",
                    text_color=("gray40", "gray70"),
                )

        for w in self.list_scroll.winfo_children():
            w.destroy()

        selected_cat = self.opt_filter.get()
        all_items = list(enumerate(self.cfg.data.get("special_days", [])))
        if selected_cat != "Tümü":
            all_items = [(i, it) for i, it in all_items if it.get("category") == selected_cat]

        def _sort_key(pair):
            _, it = pair
            occ = self.cfg.resolve_next_occurrence(it, today)
            if occ is None:
                return (1, 99999, it.get("time", "09:00"))
            return (0, (occ - today).days, it.get("time", "09:00"))

        all_items.sort(key=_sort_key)

        if not all_items:
            ctk.CTkLabel(self.list_scroll, text="Bu kategoride özel gün kaydı bulunmuyor.", text_color="gray50").pack(pady=30)
            return

        for orig_idx, item in all_items:
            occ = self.cfg.resolve_next_occurrence(item, today)
            is_today = occ == today and bool(item.get("active", True))

            if is_today:
                fg = ("#DCFCE7", "#14532D")
            else:
                fg = ("#F8FAFC", "#1E293B") if orig_idx % 2 == 0 else ("#F1F5F9", "#172033")

            card = ctk.CTkFrame(self.list_scroll, corner_radius=8, fg_color=fg)
            card.pack(fill="x", padx=6, pady=4)

            top_r = ctk.CTkFrame(card, fg_color="transparent")
            top_r.pack(fill="x", padx=12, pady=(10, 4))

            v_act = ctk.BooleanVar(value=bool(item.get("active", True)))
            ctk.CTkCheckBox(
                top_r,
                text="",
                variable=v_act,
                width=28,
                command=lambda idx=orig_idx, v=v_act: self._toggle_active(idx, v.get()),
            ).pack(side="left", padx=(0, 6))

            date_badge = _format_special_date_badge(item)
            cached = self.tts.is_cached(
                item.get("text", ""),
                item.get("voice", DEFAULT_TTS_VOICE),
                item.get("rate", DEFAULT_TTS_RATE),
            )
            cache_badge = "✅ Çevrimdışı Hazır" if cached else "☁️"
            day_tag = "🎉 BUGÜN • " if is_today else ""

            ctk.CTkLabel(
                top_r,
                text=f"{day_tag}{item.get('title', '')}",
                font=ctk.CTkFont(size=14, weight="bold"),
            ).pack(side="left")

            ctk.CTkButton(
                top_r,
                text="🗑 Sil",
                width=62,
                height=28,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                command=lambda idx=orig_idx: self._delete_special_day(idx),
            ).pack(side="right", padx=(4, 0))

            ctk.CTkButton(
                top_r,
                text="✏️ Düzenle",
                width=84,
                height=28,
                fg_color=("gray70", "gray30"),
                text_color=("gray15", "gray90"),
                command=lambda idx=orig_idx: self._edit_special_day(idx),
            ).pack(side="right", padx=4)

            ctk.CTkButton(
                top_r,
                text="📢 Şimdi Yayınla",
                width=124,
                height=28,
                fg_color="#16A34A",
                hover_color="#15803D",
                font=ctk.CTkFont(weight="bold"),
                command=lambda it=item: self._play_now(it),
            ).pack(side="right", padx=4)

            meta_row = ctk.CTkFrame(card, fg_color="transparent")
            meta_row.pack(fill="x", padx=44, pady=(0, 2))
            ctk.CTkLabel(
                meta_row,
                text=f"📆 {date_badge}   |   ⏰ {item.get('time', '09:12')}   |   🏷️ {item.get('category', '')}   |   {cache_badge}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("#2563EB", "#38BDF8") if not is_today else ("#15803D", "#86EFAC"),
            ).pack(anchor="w")

            ctk.CTkLabel(
                card,
                text=item.get("text", ""),
                font=ctk.CTkFont(size=12),
                text_color=("gray30", "gray80"),
                wraplength=760,
                justify="left",
            ).pack(anchor="w", padx=44, pady=(2, 10))

    def _toggle_active(self, idx: int, state: bool):
        items = self.cfg.data.get("special_days", [])
        if 0 <= idx < len(items):
            items[idx]["active"] = bool(state)
            self.cfg.save()
            self.refresh()

    def _add_special_day(self):
        def _save(item):
            self.cfg.data.setdefault("special_days", []).append(item)
            self.cfg.save()
            self.refresh()
            self._precache_single(item)

        SpecialDayModal(self.page.winfo_toplevel(), _save)

    def _edit_special_day(self, idx: int):
        items = self.cfg.data.get("special_days", [])
        if not (0 <= idx < len(items)):
            return

        def _save(item):
            items[idx] = item
            self.cfg.save()
            self.refresh()
            self._precache_single(item)

        SpecialDayModal(self.page.winfo_toplevel(), _save, initial=items[idx])

    def _delete_special_day(self, idx: int):
        items = self.cfg.data.get("special_days", [])
        if 0 <= idx < len(items):
            if messagebox.askyesno("Silme Onayı", f"'{items[idx].get('title', '')}' özel gününü listeden silmek istiyor musunuz?"):
                items.pop(idx)
                self.cfg.save()
                self.refresh()

    def _play_now(self, item: dict):
        title = item.get("title", "Özel Gün Duyurusu")
        text = (item.get("text") or "").strip()
        if not text:
            return
        voice = item.get("voice", DEFAULT_TTS_VOICE)
        rate = item.get("rate", DEFAULT_TTS_RATE)
        jingle = self.cfg.data.get("tts_settings", {}).get("jingle_path", "") if item.get("play_jingle", True) else ""
        self.audio.set_status(f"⏳ Hazırlanıyor: {title}")

        def _worker():
            try:
                mp3_path = self.tts.synthesize(text, voice=voice, rate=rate)
                now = datetime.datetime.now()
                self.cfg.add_history(f"🎉 Özel Gün (Manuel): {title}", now.strftime("%H:%M"), now.strftime("%d.%m.%Y"))
                self.audio.play_announcement(mp3_path, jingle_path=jingle, label=title)
                self.page.after(0, self.refresh)
            except Exception as e:
                err_msg = str(e)
                self.audio.set_status("Hazır")
                self.page.after(0, lambda: messagebox.showerror("Seslendirme Hatası", err_msg))

        threading.Thread(target=_worker, daemon=True).start()

    def _precache_single(self, item: dict):
        def _worker():
            try:
                self.tts.synthesize(
                    item.get("text", ""),
                    voice=item.get("voice", DEFAULT_TTS_VOICE),
                    rate=item.get("rate", DEFAULT_TTS_RATE),
                )
            except Exception:
                pass
            self.page.after(0, self.refresh)

        threading.Thread(target=_worker, daemon=True).start()

    def _precache_all(self):
        if self._caching_running:
            return
        active_items = [x for x in self.cfg.data.get("special_days", []) if x.get("active", True) and x.get("text")]
        if not active_items:
            messagebox.showinfo("Bilgi", "Önbelleğe alınacak aktif özel gün bulunamadı.")
            return

        self._caching_running = True
        self.btn_precache.configure(state="disabled", text=f"⏳ Hazırlanıyor: 0/{len(active_items)}")

        def _worker():
            ok = 0
            fail = 0
            total = len(active_items)
            for idx, item in enumerate(active_items, 1):
                try:
                    self.tts.synthesize(
                        item.get("text", ""),
                        voice=item.get("voice", DEFAULT_TTS_VOICE),
                        rate=item.get("rate", DEFAULT_TTS_RATE),
                    )
                    ok += 1
                except Exception:
                    fail += 1
                self.page.after(
                    0,
                    lambda i=idx, t=total: self.btn_precache.configure(text=f"⏳ Hazırlanıyor: {i}/{t}"),
                )

            def _done():
                self._caching_running = False
                self.btn_precache.configure(state="normal", text="📥 Sesleri Çevrimdışı Hazırla")
                self.refresh()
                if fail == 0:
                    messagebox.showinfo(
                        "Önbellek Hazır",
                        f"{ok} özel gün duyurusu çevrimdışı ses dosyası olarak hazırlandı. İnternet olmasa bile zamanı gelince çalacaktır.",
                    )
                else:
                    messagebox.showwarning(
                        "Kısmen Tamamlandı",
                        f"{ok} duyuru hazırlandı, {fail} duyuruda ses sunucusuna ulaşılamadı.",
                    )

            self.page.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()
