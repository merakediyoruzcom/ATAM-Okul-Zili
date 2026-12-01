# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.2 — Modern Masaüstü Arayüzü (CustomTkinter)
Sade, hızlı, uzaktan erişim karmaşası içermeyen okul zil ve teneffüs müziği sistemi.
"""

import ctypes
import datetime
import os
import sys
import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk

from config_manager import ConfigManager, DAYS_TR, generate_day_schedule, get_base_dir
from audio_engine import AudioEngine
from scheduler import BellScheduler
from tts_engine import TTSEngine
from anons_views import AnonsPageController, SpecialDaysPageController

TR_MONTHS = [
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


class AutoScheduleModal(ctk.CTkToplevel):
    """Saatleri tek tıkla oluşturan sade sihirbaz penceresi."""

    def __init__(self, parent, on_apply):
        super().__init__(parent)
        self.on_apply = on_apply
        self.title("Otomatik Ders Programı Oluşturucu")
        self.geometry("460x470")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            frame,
            text="🪄 Hızlı Ders Çizelgesi Sihirbazı",
            font=ctk.CTkFont(size=17, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 4))

        ctk.CTkLabel(
            frame,
            text="Parametreleri girin; son ders otomatik olarak 'Okul Çıkışı (Paydos)' işaretlenir.",
            font=ctk.CTkFont(size=12),
            text_color=("gray35", "gray70"),
            wraplength=410,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 12))

        grid = ctk.CTkFrame(frame, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=4)
        grid.grid_columnconfigure((0, 1), weight=1)

        self.e_first = self._field(grid, 0, 0, "İlk Öğrenci Zili (SS:DD)", "08:28")
        self.e_count = self._field(grid, 0, 1, "Günlük Ders Sayısı", "8")
        self.e_lesson = self._field(grid, 1, 0, "Ders Süresi (Dakika)", "40")
        self.e_break = self._field(grid, 1, 1, "Teneffüs Süresi (Dakika)", "10")
        self.e_prep = self._field(grid, 2, 0, "Öğrenci–Öğretmen Arası (Dk)", "2")

        self.lunch_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            frame,
            text="Öğle Arası (Uzun Teneffüs) Ekle",
            variable=self.lunch_var,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(12, 6))

        lgrid = ctk.CTkFrame(frame, fg_color="transparent")
        lgrid.pack(fill="x", padx=16, pady=2)
        lgrid.grid_columnconfigure((0, 1), weight=1)
        self.e_lunch_after = self._field(lgrid, 0, 0, "Kaçıncı Dersten Sonra?", "4")
        self.e_lunch_min = self._field(lgrid, 0, 1, "Öğle Arası Süresi (Dk)", "45")

        self.all_weekdays_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            frame,
            text="Hafta içi tüm günlere (Pazartesi–Cuma) uygula",
            variable=self.all_weekdays_var,
            font=ctk.CTkFont(size=13),
        ).pack(anchor="w", padx=16, pady=(12, 10))

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(8, 12))
        ctk.CTkButton(
            btn_row,
            text="İptal",
            fg_color=("gray75", "gray30"),
            text_color=("gray15", "gray90"),
            width=110,
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            btn_row,
            text="✨ Oluştur ve Uygula",
            fg_color="#16A34A",
            hover_color="#15803D",
            width=170,
            font=ctk.CTkFont(weight="bold"),
            command=self._submit,
        ).pack(side="right")

    def _field(self, parent, r, c, label, default):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        box.grid(row=r, column=c, sticky="ew", padx=4, pady=4)
        ctk.CTkLabel(box, text=label, font=ctk.CTkFont(size=12)).pack(anchor="w")
        ent = ctk.CTkEntry(box, height=32)
        ent.insert(0, default)
        ent.pack(fill="x", pady=(2, 0))
        return ent

    def _submit(self):
        try:
            first_t = self.e_first.get().strip()
            cnt = max(1, min(16, int(self.e_count.get().strip())))
            les = max(5, min(180, int(self.e_lesson.get().strip())))
            brk = max(2, min(120, int(self.e_break.get().strip())))
            prp = max(0, min(15, int(self.e_prep.get().strip())))
            l_after = max(1, min(cnt - 1, int(self.e_lunch_after.get().strip())))
            l_min = max(10, min(180, int(self.e_lunch_min.get().strip())))
        except Exception:
            messagebox.showwarning("Uyarı", "Lütfen tüm sayısal alanları doğru biçimde giriniz.")
            return

        rows = generate_day_schedule(
            first_student_str=first_t,
            lesson_count=cnt,
            lesson_min=les,
            break_min=brk,
            prep_min=prp,
            lunch_enabled=self.lunch_var.get(),
            lunch_after_lesson=l_after,
            lunch_min=l_min,
        )
        self.on_apply(rows, self.all_weekdays_var.get())
        self.destroy()


class CinarZilApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.base_dir = get_base_dir()
        self.cfg = ConfigManager(self.base_dir)

        ctk.set_appearance_mode(self.cfg.data.get("theme", "Dark"))
        ctk.set_default_color_theme("blue")

        self.title("Çınar Zil & Müzik Otomasyonu v1.3")
        self.geometry("1120x740")
        self.minsize(980, 660)

        icon_path = os.path.join(self.base_dir, "zill.ico")
        if os.path.isfile(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

        self.audio = AudioEngine(self.cfg)
        self.tts = TTSEngine(self.base_dir)
        self.scheduler = BellScheduler(
            self.cfg,
            self.audio,
            tts_engine=self.tts,
            on_bell_callback=self._on_bell_event,
        )

        self.selected_day = DAYS_TR[min(datetime.datetime.now().weekday(), 4)]
        self.schedule_row_widgets = []
        self._tray_icon = None

        self._build_layout()
        self._select_page("schedule")
        self.scheduler.start()
        self._start_tray_icon()
        self._tick_ui()

        self.protocol("WM_DELETE_WINDOW", self._on_close_window)

    # ── Ana İskelet (Üst Canlı Panel + Sol Menü + Sağ İçerik) ────────────────

    def _build_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # 1. ÜST CANLI GÖSTERGE PANELİ
        top = ctk.CTkFrame(self, height=96, corner_radius=0, fg_color=("#E2E8F0", "#0F172A"))
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.grid_columnconfigure(1, weight=1)

        # Sol: Okul Adı ve Durum Rozeti
        left_info = ctk.CTkFrame(top, fg_color="transparent")
        left_info.grid(row=0, column=0, padx=20, pady=12, sticky="w")

        self.lbl_school = ctk.CTkLabel(
            left_info,
            text=self.cfg.data.get("school_name", "Çınar Okul Zil Otomasyonu"),
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.lbl_school.pack(anchor="w")

        self.lbl_badge = ctk.CTkLabel(
            left_info,
            text="🟢 Sistem Aktif — Zamanlayıcı Çalışıyor",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#15803D", "#4ADE80"),
        )
        self.lbl_badge.pack(anchor="w", pady=(3, 0))

        self.lbl_special_banner = ctk.CTkLabel(
            left_info,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#B45309", "#FBBF24"),
        )
        self.lbl_special_banner.pack(anchor="w", pady=(2, 0))

        # Orta: Sıradaki Zil ve Geri Sayım Kartı
        center_card = ctk.CTkFrame(top, corner_radius=12, fg_color=("#FFFFFF", "#1E293B"))
        center_card.grid(row=0, column=1, padx=16, pady=10)

        self.lbl_next_bell = ctk.CTkLabel(
            center_card,
            text="Sıradaki Zil Hesaplanıyor...",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#475569", "#94A3B8"),
        )
        self.lbl_next_bell.pack(padx=24, pady=(8, 0))

        self.lbl_countdown = ctk.CTkLabel(
            center_card,
            text="--:--",
            font=ctk.CTkFont(family="Consolas", size=28, weight="bold"),
            text_color=("#2563EB", "#38BDF8"),
        )
        self.lbl_countdown.pack(padx=24, pady=(0, 8))

        # Sağ: Canlı Dijital Saat ve Tarih
        right_clock = ctk.CTkFrame(top, fg_color="transparent")
        right_clock.grid(row=0, column=2, padx=20, pady=12, sticky="e")

        self.lbl_clock = ctk.CTkLabel(
            right_clock,
            text="00:00:00",
            font=ctk.CTkFont(family="Consolas", size=30, weight="bold"),
        )
        self.lbl_clock.pack(anchor="e")

        self.lbl_date = ctk.CTkLabel(
            right_clock,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=("#475569", "#94A3B8"),
        )
        self.lbl_date.pack(anchor="e")

        # 2. SOL NAVİGASYON MENÜSÜ
        sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=("#F1F5F9", "#111827"))
        sidebar.grid(row=1, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="KONTROL MENÜSÜ",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray45", "gray60"),
        ).pack(anchor="w", padx=18, pady=(18, 6))

        self.nav_buttons = {}
        nav_items = [
            ("schedule", "📅  Ders Saatleri"),
            ("music", "🎵  Teneffüs Müzikleri"),
            ("anons", "🎙️  Metin Anons (TTS)"),
            ("special_days", "🎉  Özel Günler & Duyuru"),
            ("sounds", "🔔  Zil Sesleri & Anons"),
            ("ceremony", "🇹🇷  Tören & Hızlı Çal"),
            ("settings", "⚙️  Ayarlar & Geçmiş"),
        ]
        for key, title in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=title,
                anchor="w",
                height=42,
                corner_radius=8,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="transparent",
                text_color=("gray15", "gray90"),
                hover_color=("#CBD5E1", "#1F2937"),
                command=lambda k=key: self._select_page(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn

        # Sol alt acil kontrol butonları
        bottom_box = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom_box.pack(side="bottom", fill="x", padx=12, pady=14)

        self.btn_pause_mode = ctk.CTkButton(
            bottom_box,
            text="⏸ Sınav / Tatil Modu: Kapalı",
            height=38,
            corner_radius=8,
            fg_color="#D97706",
            hover_color="#B45309",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._toggle_pause_mode,
        )
        self.btn_pause_mode.pack(fill="x", pady=(0, 8))
        self._refresh_pause_btn()

        ctk.CTkButton(
            bottom_box,
            text="🛑 TÜM SESLERİ SUSTUR",
            height=42,
            corner_radius=8,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.audio.stop_all,
        ).pack(fill="x")

        # 3. SAĞ ANA İÇERİK ALANI
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.grid(row=1, column=1, sticky="nsew", padx=16, pady=14)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        self.pages = {}
        self._build_page_schedule()
        self._build_page_music()
        self.anons_ctrl = AnonsPageController(self.main_container, self.cfg, self.audio, self.tts)
        self.pages["anons"] = self.anons_ctrl.page
        self.special_days_ctrl = SpecialDaysPageController(self.main_container, self.cfg, self.audio, self.tts)
        self.pages["special_days"] = self.special_days_ctrl.page
        self._build_page_sounds()
        self._build_page_ceremony()
        self._build_page_settings()

    def _select_page(self, key: str):
        for k, p in self.pages.items():
            if k == key:
                p.grid(row=0, column=0, sticky="nsew")
            else:
                p.grid_forget()
        for k, b in self.nav_buttons.items():
            if k == key:
                b.configure(fg_color=("#2563EB", "#2563EB"), text_color="#FFFFFF")
            else:
                b.configure(fg_color="transparent", text_color=("gray15", "gray90"))
        if key == "settings":
            self._refresh_history_box()
        elif key == "anons":
            self.anons_ctrl.refresh()
        elif key == "special_days":
            self.special_days_ctrl.refresh()

    # ── SAYFA 1: HAFTALIK DERS SAATLERİ ──────────────────────────────────────

    def _build_page_schedule(self):
        page = ctk.CTkFrame(self.main_container, fg_color="transparent")
        page.grid_rowconfigure(2, weight=1)
        page.grid_columnconfigure(0, weight=1)
        self.pages["schedule"] = page

        # Gün Seçici Çubuk
        day_bar = ctk.CTkFrame(page, corner_radius=10)
        day_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.day_buttons = {}
        for d in DAYS_TR:
            b = ctk.CTkButton(
                day_bar,
                text=d,
                width=110,
                height=34,
                corner_radius=6,
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda day=d: self._switch_day(day),
            )
            b.pack(side="left", padx=5, pady=8, expand=True, fill="x")
            self.day_buttons[d] = b

        # Araç Çubuğu
        tools = ctk.CTkFrame(page, fg_color="transparent")
        tools.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        ctk.CTkButton(
            tools,
            text="🪄 Otomatik Program Oluştur",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._open_auto_schedule_modal,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            tools,
            text="➕ Yeni Ders Ekle",
            height=34,
            command=self._add_schedule_row,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            tools,
            text="📋 Bu Günü Hafta İçine Kopyala",
            fg_color="#0284C7",
            hover_color="#0369A1",
            height=34,
            command=self._copy_day_to_weekdays,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            tools,
            text="💾 Programı Kaydet",
            fg_color="#16A34A",
            hover_color="#15803D",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._save_current_schedule,
        ).pack(side="right")

        # Ders Tablosu Alanı
        table_card = ctk.CTkFrame(page, corner_radius=10)
        table_card.grid(row=2, column=0, sticky="nsew")
        table_card.grid_rowconfigure(1, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(table_card, height=38, corner_radius=6, fg_color=("#CBD5E1", "#1E293B"))
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        cols = [
            ("Aktif", 60),
            ("Ders", 80),
            ("Öğrenci Giriş Zili", 150),
            ("Öğretmen Ders Zili", 150),
            ("Teneffüs / Çıkış Zili", 150),
            ("🏁 Son Ders (Paydos)", 160),
            ("İşlem", 70),
        ]
        for idx, (text, w) in enumerate(cols):
            lbl = ctk.CTkLabel(header, text=text, width=w, font=ctk.CTkFont(size=12, weight="bold"))
            lbl.grid(row=0, column=idx, padx=6, pady=6)

        self.sched_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.sched_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 8))

        self._switch_day(self.selected_day)

    def _switch_day(self, day_name: str):
        self._sync_ui_rows_to_memory()
        self.selected_day = day_name
        for d, b in self.day_buttons.items():
            if d == day_name:
                b.configure(fg_color="#2563EB", text_color="#FFFFFF")
            else:
                b.configure(fg_color=("gray80", "gray25"), text_color=("gray15", "gray85"))
        self._render_schedule_rows()

    def _render_schedule_rows(self):
        for w in self.sched_scroll.winfo_children():
            w.destroy()
        self.schedule_row_widgets.clear()

        rows = self.cfg.data.get("schedules", {}).get(self.selected_day, [])
        for idx, r in enumerate(rows):
            row_frame = ctk.CTkFrame(
                self.sched_scroll,
                corner_radius=6,
                fg_color=("#F8FAFC", "#1E293B") if idx % 2 == 0 else ("#F1F5F9", "#172033"),
            )
            row_frame.pack(fill="x", padx=4, pady=3)

            v_active = ctk.BooleanVar(value=bool(r.get("active", True)))
            cb_active = ctk.CTkCheckBox(row_frame, text="", variable=v_active, width=60)
            cb_active.grid(row=0, column=0, padx=6, pady=6)

            lbl_les = ctk.CTkLabel(
                row_frame,
                text=f"{idx + 1}. Ders",
                width=80,
                font=ctk.CTkFont(size=13, weight="bold"),
            )
            lbl_les.grid(row=0, column=1, padx=6, pady=6)

            e_stu = ctk.CTkEntry(row_frame, width=140, justify="center", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"))
            e_stu.insert(0, r.get("student", "08:28"))
            e_stu.grid(row=0, column=2, padx=8, pady=6)

            e_tea = ctk.CTkEntry(row_frame, width=140, justify="center", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"))
            e_tea.insert(0, r.get("teacher", "08:30"))
            e_tea.grid(row=0, column=3, padx=8, pady=6)

            e_end = ctk.CTkEntry(row_frame, width=140, justify="center", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"))
            e_end.insert(0, r.get("end", "09:10"))
            e_end.grid(row=0, column=4, padx=8, pady=6)

            v_paydos = ctk.BooleanVar(value=bool(r.get("is_paydos", False)))
            cb_paydos = ctk.CTkCheckBox(
                row_frame,
                text="Okul Çıkışı",
                variable=v_paydos,
                width=155,
                font=ctk.CTkFont(size=12),
            )
            cb_paydos.grid(row=0, column=5, padx=8, pady=6)

            btn_del = ctk.CTkButton(
                row_frame,
                text="✕ Sil",
                width=64,
                height=28,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                command=lambda i=idx: self._delete_schedule_row(i),
            )
            btn_del.grid(row=0, column=6, padx=6, pady=6)

            self.schedule_row_widgets.append(
                {
                    "active": v_active,
                    "student": e_stu,
                    "teacher": e_tea,
                    "end": e_end,
                    "is_paydos": v_paydos,
                }
            )

    def _sync_ui_rows_to_memory(self):
        if not self.schedule_row_widgets:
            return
        new_rows = []
        for idx, w in enumerate(self.schedule_row_widgets):
            new_rows.append(
                {
                    "lesson": idx + 1,
                    "active": bool(w["active"].get()),
                    "student": w["student"].get().strip(),
                    "teacher": w["teacher"].get().strip(),
                    "end": w["end"].get().strip(),
                    "is_paydos": bool(w["is_paydos"].get()),
                }
            )
        self.cfg.data["schedules"][self.selected_day] = new_rows

    def _add_schedule_row(self):
        self._sync_ui_rows_to_memory()
        rows = self.cfg.data["schedules"].get(self.selected_day, [])
        for r in rows:
            r["is_paydos"] = False
        rows.append(
            {
                "lesson": len(rows) + 1,
                "active": True,
                "student": "15:28",
                "teacher": "15:30",
                "end": "16:10",
                "is_paydos": True,
            }
        )
        self.cfg.data["schedules"][self.selected_day] = rows
        self._render_schedule_rows()

    def _delete_schedule_row(self, index: int):
        self._sync_ui_rows_to_memory()
        rows = self.cfg.data["schedules"].get(self.selected_day, [])
        if 0 <= index < len(rows):
            rows.pop(index)
            for i, r in enumerate(rows):
                r["lesson"] = i + 1
            self.cfg.data["schedules"][self.selected_day] = rows
            self._render_schedule_rows()

    def _save_current_schedule(self):
        self._sync_ui_rows_to_memory()
        self.cfg.save()
        messagebox.showinfo("Kaydedildi", f"{self.selected_day} ders programı başarıyla kaydedildi.")

    def _copy_day_to_weekdays(self):
        self._sync_ui_rows_to_memory()
        source = self.cfg.data["schedules"].get(self.selected_day, [])
        for d in DAYS_TR[:5]:
            self.cfg.data["schedules"][d] = [dict(r) for r in source]
        self.cfg.save()
        messagebox.showinfo(
            "Kopyalandı",
            f"{self.selected_day} programı Pazartesi, Salı, Çarşamba, Perşembe ve Cuma günlerine kopyalandı.",
        )

    def _open_auto_schedule_modal(self):
        def _apply(rows, apply_weekdays):
            if apply_weekdays:
                for d in DAYS_TR[:5]:
                    self.cfg.data["schedules"][d] = [dict(r) for r in rows]
            else:
                self.cfg.data["schedules"][self.selected_day] = [dict(r) for r in rows]
            self.cfg.save()
            self.schedule_row_widgets.clear()
            self._render_schedule_rows()

        AutoScheduleModal(self, _apply)

    # ── SAYFA 2: TENEFFÜS MÜZİKLERİ YAYIN MERKEZİ ────────────────────────────

    def _build_page_music(self):
        page = ctk.CTkFrame(self.main_container, fg_color="transparent")
        page.grid_rowconfigure(2, weight=1)
        page.grid_columnconfigure(0, weight=1)
        self.pages["music"] = page

        # Üst Kontrol Kartı
        top_card = ctk.CTkFrame(page, corner_radius=10)
        top_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top_card.grid_columnconfigure(1, weight=1)

        left_toggles = ctk.CTkFrame(top_card, fg_color="transparent")
        left_toggles.grid(row=0, column=0, padx=16, pady=14, sticky="w")

        self.var_music_enabled = ctk.BooleanVar(value=bool(self.cfg.data.get("break_music_enabled", True)))
        ctk.CTkSwitch(
            left_toggles,
            text="Teneffüslerde Otomatik Müzik Yayını Yap",
            variable=self.var_music_enabled,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._save_music_prefs,
        ).pack(anchor="w", pady=(0, 8))

        self.var_music_shuffle = ctk.BooleanVar(value=bool(self.cfg.data.get("break_music_shuffle", True)))
        ctk.CTkSwitch(
            left_toggles,
            text="Müzikleri Karışık (Shuffle) Sırayla Çal",
            variable=self.var_music_shuffle,
            font=ctk.CTkFont(size=13),
            command=self._save_music_prefs,
        ).pack(anchor="w")

        # Sağ: Müzik Ses Seviyesi ve Canlı Kontroller
        right_vol = ctk.CTkFrame(top_card, fg_color="transparent")
        right_vol.grid(row=0, column=1, padx=16, pady=14, sticky="e")

        self.lbl_music_vol = ctk.CTkLabel(
            right_vol,
            text=f"🎵 Müzik Ses Seviyesi: %{self.cfg.data.get('music_volume', 55)}",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.lbl_music_vol.pack(anchor="e")

        self.slider_music_vol = ctk.CTkSlider(
            right_vol,
            from_=0,
            to=100,
            width=240,
            command=self._on_music_vol_change,
        )
        self.slider_music_vol.set(self.cfg.data.get("music_volume", 55))
        self.slider_music_vol.pack(anchor="e", pady=(6, 0))

        # Oynatıcı Araç Çubuğu
        player_bar = ctk.CTkFrame(page, corner_radius=10)
        player_bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        ctk.CTkButton(
            player_bar,
            text="▶ Müzik Yayınını Başlat / Sıradaki",
            fg_color="#16A34A",
            hover_color="#15803D",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self.audio.start_break_music,
        ).pack(side="left", padx=(12, 6), pady=10)

        ctk.CTkButton(
            player_bar,
            text="⏸ Duraklat / Devam",
            height=34,
            command=self._toggle_music_pause,
        ).pack(side="left", padx=6, pady=10)

        ctk.CTkButton(
            player_bar,
            text="⏹ Müziği Durdur",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            height=34,
            command=self.audio.stop_break_music,
        ).pack(side="left", padx=6, pady=10)

        ctk.CTkButton(
            player_bar,
            text="🗑 Listeyi Temizle",
            fg_color=("gray70", "gray30"),
            text_color=("gray15", "gray90"),
            height=34,
            command=self._clear_music_tracks,
        ).pack(side="right", padx=(6, 12), pady=10)

        ctk.CTkButton(
            player_bar,
            text="📁 Klasörden Toplu Ekle",
            fg_color="#0284C7",
            hover_color="#0369A1",
            height=34,
            command=self._add_music_folder,
        ).pack(side="right", padx=6, pady=10)

        ctk.CTkButton(
            player_bar,
            text="➕ Müzik Dosyası Ekle",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            height=34,
            font=ctk.CTkFont(weight="bold"),
            command=self._add_music_files,
        ).pack(side="right", padx=6, pady=10)

        # Şarkı Listesi
        list_card = ctk.CTkFrame(page, corner_radius=10)
        list_card.grid(row=2, column=0, sticky="nsew")
        list_card.grid_rowconfigure(1, weight=1)
        list_card.grid_columnconfigure(0, weight=1)

        self.lbl_track_count = ctk.CTkLabel(
            list_card,
            text="Teneffüs Çalma Listesi",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.lbl_track_count.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))

        self.music_scroll = ctk.CTkScrollableFrame(list_card, fg_color="transparent")
        self.music_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

        self._render_music_tracks()

    def _save_music_prefs(self):
        self.cfg.data["break_music_enabled"] = bool(self.var_music_enabled.get())
        self.cfg.data["break_music_shuffle"] = bool(self.var_music_shuffle.get())
        self.cfg.save()

    def _on_music_vol_change(self, val):
        iv = int(round(val))
        self.lbl_music_vol.configure(text=f"🎵 Müzik Ses Seviyesi: %{iv}")
        self.cfg.data["music_volume"] = iv
        self.audio.set_music_volume(iv)
        self.cfg.save()

    def _toggle_music_pause(self):
        if self.audio.is_music_paused:
            self.audio.resume_break_music()
        elif self.audio.is_music_playing:
            self.audio.pause_break_music()

    def _add_music_files(self):
        files = filedialog.askopenfilenames(
            title="Teneffüs Müzikleri Seçin",
            filetypes=[("Ses Dosyaları", "*.mp3 *.wav *.ogg"), ("Tüm Dosyalar", "*.*")],
        )
        if not files:
            return
        tracks = self.cfg.data.get("break_music_tracks", [])
        for p in files:
            if p not in tracks:
                tracks.append(p)
        self.cfg.data["break_music_tracks"] = tracks
        self.cfg.save()
        self._render_music_tracks()

    def _add_music_folder(self):
        folder = filedialog.askdirectory(title="Müzik Klasörü Seçin")
        if not folder:
            return
        tracks = self.cfg.data.get("break_music_tracks", [])
        added = 0
        for fn in sorted(os.listdir(folder)):
            if fn.lower().endswith((".mp3", ".wav", ".ogg")):
                full = os.path.join(folder, fn)
                if full not in tracks:
                    tracks.append(full)
                    added += 1
        self.cfg.data["break_music_tracks"] = tracks
        self.cfg.save()
        self._render_music_tracks()
        messagebox.showinfo("Klasör Eklendi", f"Klasörden {added} adet müzik parçası çalma listesine eklendi.")

    def _clear_music_tracks(self):
        if messagebox.askyesno("Onay", "Teneffüs müzik listesindeki tüm parçaları kaldırmak istiyor musunuz?"):
            self.audio.stop_break_music()
            self.cfg.data["break_music_tracks"] = []
            self.cfg.save()
            self._render_music_tracks()

    def _remove_single_track(self, idx: int):
        tracks = self.cfg.data.get("break_music_tracks", [])
        if 0 <= idx < len(tracks):
            tracks.pop(idx)
            self.cfg.data["break_music_tracks"] = tracks
            self.cfg.save()
            self._render_music_tracks()

    def _render_music_tracks(self):
        for w in self.music_scroll.winfo_children():
            w.destroy()
        tracks = self.cfg.data.get("break_music_tracks", [])
        self.lbl_track_count.configure(
            text=f"🎶 Teneffüs Çalma Listesi ({len(tracks)} Parça) — Öğretmen zilinden 5 sn önce otomatik susar"
        )
        if not tracks:
            ctk.CTkLabel(
                self.music_scroll,
                text="Henüz müzik eklenmedi. 'Müzik Dosyası Ekle' veya 'Klasörden Toplu Ekle' butonunu kullanın.",
                text_color="gray50",
            ).pack(pady=30)
            return

        for idx, path in enumerate(tracks):
            row = ctk.CTkFrame(
                self.music_scroll,
                corner_radius=6,
                fg_color=("#F8FAFC", "#1E293B") if idx % 2 == 0 else ("#F1F5F9", "#172033"),
            )
            row.pack(fill="x", padx=4, pady=3)

            fname = os.path.basename(path)
            exists = os.path.isfile(self.cfg.resolve_path(path))
            ctk.CTkLabel(
                row,
                text=f"{idx + 1:02d}.  {fname}" + ("" if exists else "  (Dosya Bulunamadı)"),
                font=ctk.CTkFont(size=13, weight="bold" if exists else "normal"),
                text_color=("gray15", "gray90") if exists else "#EF4444",
            ).pack(side="left", padx=12, pady=8)

            ctk.CTkButton(
                row,
                text="✕ Kaldır",
                width=74,
                height=28,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                command=lambda i=idx: self._remove_single_track(i),
            ).pack(side="right", padx=8, pady=6)

            ctk.CTkButton(
                row,
                text="▶ Çal",
                width=74,
                height=28,
                fg_color="#16A34A",
                hover_color="#15803D",
                command=lambda p=path: self.audio.start_break_music(specific_path=p),
            ).pack(side="right", padx=4, pady=6)

    # ── SAYFA 3: ZİL MELODİLERİ VE TÜRKÇE ANONSLAR ───────────────────────────

    def _build_page_sounds(self):
        page = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        self.pages["sounds"] = page

        vol_card = ctk.CTkFrame(page, corner_radius=10)
        vol_card.pack(fill="x", pady=(0, 12))

        self.lbl_bell_vol = ctk.CTkLabel(
            vol_card,
            text=f"🔔 Zil ve Anons Ses Seviyesi: %{self.cfg.data.get('bell_volume', 85)}",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.lbl_bell_vol.pack(side="left", padx=16, pady=14)

        self.slider_bell_vol = ctk.CTkSlider(
            vol_card,
            from_=0,
            to=100,
            width=260,
            command=self._on_bell_vol_change,
        )
        self.slider_bell_vol.set(self.cfg.data.get("bell_volume", 85))
        self.slider_bell_vol.pack(side="right", padx=16, pady=14)

        self.melody_labels = {}
        self.anons_vars = {}
        self.anons_combos = {}

        bell_defs = [
            (
                "student",
                "🎒 Öğrenci Giriş Zili",
                "Öğrencileri derse çağıran ilk zil (Çalarken teneffüs müziği duraklatılır, bitince devam eder).",
                ["Varsayılan Öğrenci Anonsu", "Özel Ses Dosyası"],
            ),
            (
                "teacher",
                "👨‍🏫 Öğretmen Ders Zili",
                "Dersin başladığını belirten zil (Teneffüs müziğini tamamen sonlandırır).",
                ["Varsayılan Öğretmen Anonsu", "Özel Ses Dosyası"],
            ),
            (
                "break",
                "☕ Teneffüs Çıkış Zili",
                "Normal ders bitiş zili (Zil ve varsa anons bittikten sonra teneffüs müziğini başlatır).",
                ["Erkek Ses (İyi Teneffüsler)", "Kadın Ses (İyi Teneffüsler)", "Özel Ses Dosyası"],
            ),
            (
                "paydos",
                "🏁 Okul Çıkış (Paydos) Zili",
                "Son ders çıkış zili (Teneffüs müziği başlatılmaz, okul kapanış anonsu okunabilir).",
                ["Erkek Ses (İyi Akşamlar)", "Kadın Ses (İyi Akşamlar)", "Özel Ses Dosyası"],
            ),
        ]

        for bkey, btitle, bdesc, voice_opts in bell_defs:
            card = ctk.CTkFrame(page, corner_radius=10)
            card.pack(fill="x", pady=6)

            top_r = ctk.CTkFrame(card, fg_color="transparent")
            top_r.pack(fill="x", padx=16, pady=(12, 4))

            ctk.CTkLabel(top_r, text=btitle, font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")

            ctk.CTkButton(
                top_r,
                text="▶ Zili + Anonsu Test Et",
                width=160,
                height=30,
                fg_color="#16A34A",
                hover_color="#15803D",
                command=lambda k=bkey, t=btitle: self._test_bell_and_anons(k, t),
            ).pack(side="right", padx=(6, 0))

            ctk.CTkButton(
                top_r,
                text="📂 Melodi Seç (.mp3/.wav)",
                width=170,
                height=30,
                command=lambda k=bkey: self._choose_melody_file(k),
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=bdesc,
                font=ctk.CTkFont(size=12),
                text_color=("gray35", "gray65"),
            ).pack(anchor="w", padx=16, pady=(0, 6))

            mel_path = self.cfg.data.get("melodies", {}).get(bkey, "")
            lbl_m = ctk.CTkLabel(
                card,
                text=f"🎵 Seçili Melodi: {os.path.basename(mel_path) if mel_path else 'Yok'}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("#2563EB", "#38BDF8"),
            )
            lbl_m.pack(anchor="w", padx=16, pady=(0, 8))
            self.melody_labels[bkey] = lbl_m

            # Anons Satırı
            anons_row = ctk.CTkFrame(card, corner_radius=6, fg_color=("#F1F5F9", "#1E293B"))
            anons_row.pack(fill="x", padx=16, pady=(0, 12))

            anons_cfg = self.cfg.data.get("anons", {})
            v_en = ctk.BooleanVar(value=bool(anons_cfg.get(f"{bkey}_enabled", False)))
            self.anons_vars[bkey] = v_en

            ctk.CTkCheckBox(
                anons_row,
                text="Zilden Sonra Türkçe Sesli Anons Çalsın",
                variable=v_en,
                font=ctk.CTkFont(size=12, weight="bold"),
                command=self._save_anons_settings,
            ).pack(side="left", padx=12, pady=8)

            ctk.CTkButton(
                anons_row,
                text="📂 Özel Anons Dosyası",
                width=150,
                height=28,
                fg_color=("gray70", "gray30"),
                text_color=("gray15", "gray90"),
                command=lambda k=bkey: self._choose_custom_anons(k),
            ).pack(side="right", padx=10, pady=8)

            cur_voice = anons_cfg.get(f"{bkey}_voice", voice_opts[0])
            combo = ctk.CTkOptionMenu(
                anons_row,
                values=voice_opts,
                width=230,
                height=28,
                command=lambda _v, k=bkey: self._save_anons_settings(),
            )
            if cur_voice in voice_opts:
                combo.set(cur_voice)
            combo.pack(side="right", padx=6, pady=8)
            self.anons_combos[bkey] = combo

    def _on_bell_vol_change(self, val):
        iv = int(round(val))
        self.lbl_bell_vol.configure(text=f"🔔 Zil ve Anons Ses Seviyesi: %{iv}")
        self.cfg.data["bell_volume"] = iv
        self.cfg.save()

    def _choose_melody_file(self, bkey: str):
        path = filedialog.askopenfilename(
            title="Zil Melodisi Seçin",
            filetypes=[("Ses Dosyaları", "*.mp3 *.wav *.ogg"), ("Tüm Dosyalar", "*.*")],
        )
        if not path:
            return
        self.cfg.data["melodies"][bkey] = path
        self.cfg.save()
        self.melody_labels[bkey].configure(text=f"🎵 Seçili Melodi: {os.path.basename(path)}")

    def _choose_custom_anons(self, bkey: str):
        path = filedialog.askopenfilename(
            title="Özel Anons Ses Dosyası Seçin",
            filetypes=[("Ses Dosyaları", "*.mp3 *.wav *.ogg"), ("Tüm Dosyalar", "*.*")],
        )
        if not path:
            return
        self.cfg.data["anons"][f"{bkey}_custom"] = path
        self.cfg.data["anons"][f"{bkey}_voice"] = "Özel Ses Dosyası"
        self.cfg.data["anons"][f"{bkey}_enabled"] = True
        self.anons_vars[bkey].set(True)
        self.anons_combos[bkey].set("Özel Ses Dosyası")
        self.cfg.save()

    def _save_anons_settings(self):
        for bkey in ("student", "teacher", "break", "paydos"):
            self.cfg.data["anons"][f"{bkey}_enabled"] = bool(self.anons_vars[bkey].get())
            self.cfg.data["anons"][f"{bkey}_voice"] = self.anons_combos[bkey].get()
        self.cfg.save()

    def _test_bell_and_anons(self, bkey: str, title: str):
        self._save_anons_settings()
        mel = self.cfg.data.get("melodies", {}).get(bkey, "")
        anons = self.cfg.resolve_anons_path(bkey)
        self.audio.play_bell_sequence(melody_path=mel, anons_path=anons, bell_kind="preview", label=title)

    # ── SAYFA 4: TÖREN, MARŞ VE MANUEL HIZLI ÇALMA ───────────────────────────

    def _build_page_ceremony(self):
        page = ctk.CTkFrame(self.main_container, fg_color="transparent")
        page.grid_columnconfigure((0, 1), weight=1)
        self.pages["ceremony"] = page

        # Hızlı Zil Çalma Kartı
        quick_card = ctk.CTkFrame(page, corner_radius=10)
        quick_card.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        ctk.CTkLabel(
            quick_card,
            text="🔔 Manuel Hemen Zil Çal (Program Dışı Anlık Tetikleme)",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(12, 8))

        qrow = ctk.CTkFrame(quick_card, fg_color="transparent")
        qrow.pack(fill="x", padx=12, pady=(0, 14))

        for kind, text, color in [
            ("student", "🎒 Öğrenci Zili Çal", "#2563EB"),
            ("teacher", "👨‍🏫 Öğretmen Zili Çal", "#0284C7"),
            ("break", "☕ Teneffüs Zili + Müzik", "#16A34A"),
            ("paydos", "🏁 Okul Çıkış (Paydos) Zili", "#7C3AED"),
        ]:
            ctk.CTkButton(
                qrow,
                text=text,
                fg_color=color,
                height=42,
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda k=kind, t=text: self.scheduler.trigger_bell(k, t),
            ).pack(side="left", padx=6, expand=True, fill="x")

        # Tören Ses Seviyesi
        cer_vol_card = ctk.CTkFrame(page, corner_radius=10)
        cer_vol_card.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        self.lbl_cer_vol = ctk.CTkLabel(
            cer_vol_card,
            text=f"🎖️ Tören ve Siren Ses Seviyesi: %{self.cfg.data.get('ceremony_volume', 95)}",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.lbl_cer_vol.pack(side="left", padx=16, pady=12)

        slider_cer = ctk.CTkSlider(
            cer_vol_card,
            from_=0,
            to=100,
            width=260,
            command=self._on_cer_vol_change,
        )
        slider_cer.set(self.cfg.data.get("ceremony_volume", 95))
        slider_cer.pack(side="right", padx=16, pady=12)

        # 4 Tören Kartı
        cer_items = [
            ("istiklal", "🇹🇷 İstiklal Marşı", "Törenlerde doğrudan İstiklal Marşı kaydını başlatır.", False, "#DC2626"),
            ("saygi_istiklal", "🕯️ 1 Dk Saygı Duruşu + İstiklal Marşı", "1 dakikalık Ti borusu saygı duruşu ve ardından İstiklal Marşı.", False, "#0F172A"),
            ("saygi", "🎺 Yalnızca Saygı Duruşu (Ti Sesi)", "Anma törenleri için yalnızca saygı duruşu kaydını çalar.", False, "#475569"),
            ("siren", "🚨 Acil Durum / Tatbikat Sireni", "Deprem ve tahliye tatbikatları için kesintisiz acil siren sesi.", True, "#B91C1C"),
        ]

        self.cer_file_labels = {}
        for idx, (ckey, ctitle, cdesc, loop_flag, btn_col) in enumerate(cer_items):
            r = 2 + idx // 2
            c = idx % 2
            card = ctk.CTkFrame(page, corner_radius=10)
            card.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)

            ctk.CTkLabel(card, text=ctitle, font=ctk.CTkFont(size=16, weight="bold")).pack(
                anchor="w", padx=16, pady=(14, 4)
            )
            ctk.CTkLabel(
                card,
                text=cdesc,
                font=ctk.CTkFont(size=12),
                text_color=("gray35", "gray65"),
                wraplength=360,
                justify="left",
            ).pack(anchor="w", padx=16, pady=(0, 8))

            cpath = self.cfg.data.get("ceremonies", {}).get(ckey, "")
            lbl_f = ctk.CTkLabel(
                card,
                text=f"Dosya: {os.path.basename(cpath)}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("#2563EB", "#38BDF8"),
            )
            lbl_f.pack(anchor="w", padx=16, pady=(0, 10))
            self.cer_file_labels[ckey] = lbl_f

            brow = ctk.CTkFrame(card, fg_color="transparent")
            brow.pack(fill="x", padx=16, pady=(0, 14))

            ctk.CTkButton(
                brow,
                text="▶ Başlat",
                fg_color=btn_col,
                height=36,
                font=ctk.CTkFont(weight="bold"),
                command=lambda k=ckey, t=ctitle, lp=loop_flag: self.audio.play_ceremony(
                    self.cfg.data["ceremonies"].get(k, ""), title=t, loop=lp
                ),
            ).pack(side="left", expand=True, fill="x", padx=(0, 6))

            ctk.CTkButton(
                brow,
                text="⏹ Durdur",
                fg_color=("gray70", "gray30"),
                text_color=("gray15", "gray90"),
                width=90,
                height=36,
                command=self.audio.stop_all,
            ).pack(side="left", padx=4)

            ctk.CTkButton(
                brow,
                text="📂 Değiştir",
                width=95,
                height=36,
                command=lambda k=ckey: self._choose_ceremony_file(k),
            ).pack(side="left", padx=(4, 0))

    def _on_cer_vol_change(self, val):
        iv = int(round(val))
        self.lbl_cer_vol.configure(text=f"🎖️ Tören ve Siren Ses Seviyesi: %{iv}")
        self.cfg.data["ceremony_volume"] = iv
        self.cfg.save()

    def _choose_ceremony_file(self, ckey: str):
        path = filedialog.askopenfilename(
            title="Tören Ses Dosyası Seçin",
            filetypes=[("Ses Dosyaları", "*.mp3 *.wav *.ogg"), ("Tüm Dosyalar", "*.*")],
        )
        if not path:
            return
        self.cfg.data["ceremonies"][ckey] = path
        self.cfg.save()
        self.cer_file_labels[ckey].configure(text=f"Dosya: {os.path.basename(path)}")

    # ── SAYFA 5: GENEL AYARLAR, ZİL GEÇMİŞİ VE SÜRÜM NOTLARI ─────────────────

    def _build_page_settings(self):
        page = ctk.CTkFrame(self.main_container, fg_color="transparent")
        page.grid_rowconfigure(1, weight=1)
        page.grid_columnconfigure((0, 1), weight=1)
        self.pages["settings"] = page

        # Üst Sol: Genel Ayarlar
        pref_card = ctk.CTkFrame(page, corner_radius=10)
        pref_card.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        row1 = ctk.CTkFrame(pref_card, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(row1, text="🏫 Kurum / Okul Adı:", font=ctk.CTkFont(size=13, weight="bold")).pack(
            side="left", padx=(0, 8)
        )
        self.ent_school = ctk.CTkEntry(row1, width=280)
        self.ent_school.insert(0, self.cfg.data.get("school_name", "Çatalca Anadolu Lisesi"))
        self.ent_school.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row1,
            text="💾 Kaydet",
            width=100,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_general_settings,
        ).pack(side="left")

        self.var_weekend = ctk.BooleanVar(value=bool(self.cfg.data.get("weekend_disabled", True)))
        ctk.CTkSwitch(
            row1,
            text="Cumartesi ve Pazar Zillerini Devre Dışı Bırak",
            variable=self.var_weekend,
            command=self._save_general_settings,
        ).pack(side="left", padx=24)

        theme_menu = ctk.CTkOptionMenu(
            row1,
            values=["Dark", "Light"],
            width=110,
            command=self._change_theme,
        )
        theme_menu.set(self.cfg.data.get("theme", "Dark"))
        theme_menu.pack(side="right")
        ctk.CTkLabel(row1, text="Tema:", font=ctk.CTkFont(size=13)).pack(side="right", padx=6)

        # Alt Sol: Zil Geçmişi
        hist_card = ctk.CTkFrame(page, corner_radius=10)
        hist_card.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        hist_card.grid_rowconfigure(1, weight=1)
        hist_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hist_card,
            text="🕓 Son Çalan Ziller Geçmişi",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))

        self.txt_history = ctk.CTkTextbox(hist_card, font=ctk.CTkFont(family="Consolas", size=12))
        self.txt_history.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        # Alt Sağ: Özgün Sürüm Notları ve Hakkında
        notes_card = ctk.CTkFrame(page, corner_radius=10)
        notes_card.grid(row=1, column=1, sticky="nsew", padx=(6, 0))
        notes_card.grid_rowconfigure(1, weight=1)
        notes_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            notes_card,
            text="📌 Çınar Zil & Müzik Otomasyonu — Sürüm Notları",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))

        notes_box = ctk.CTkTextbox(notes_card, font=ctk.CTkFont(size=12))
        notes_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        notes_box.insert(
            "1.0",
            "ÇINAR ZİL & MÜZİK OTOMASYONU — SÜRÜM 1.3.0\n"
            "==================================================\n"
            "Tamamen yerel, sade ve akıllı masaüstü mimarisiyle okullar için geliştirilmiştir.\n\n"
            "✨ Sürüm 1.3.0 Yenilikleri:\n"
            "• Metin Seslendirme (TTS) Anons Merkezi: Yazılan Türkçe metni doğal Kadın (Emel) veya "
            "Erkek (Ahmet) sesiyle anında hoparlöre anons eder; isteğe bağlı ding-dong jingle çalar ve "
            "teneffüs müziğini duraklatıp anons sonrası kaldığı yerden devam ettirir.\n"
            "• Hazır Şablonlar & Zamanlı Anonslar: Sık kullanılan okul duyurularını şablon olarak kaydedip "
            "tek tıkla yayınlama, ayrıca belirli bir tarih veya haftalık günlere otomatik anons kurma.\n"
            "• MEB Özel Günler & Duyuru Takvimi: 16 resmi gün/hafta hazır gelir; yeni özel gün eklenebilir, "
            "o gün belirlenen saatte otomatik duyuru yapılır ve çevrimdışı ses önbelleği ile internet olmadan da çalar.\n\n"
            "✨ Sürüm 1.2.0 Yenilikleri:\n"
            "• Akıllı Teneffüs Müzik Yayını: Teneffüs zili bittiğinde çalma listesindeki müzikleri "
            "otomatik başlatır; öğrenci giriş zilinde müziği duraklatıp zil bitince devam ettirir "
            "ve öğretmen ders zilinden 5 saniye önce müziği yumuşak geçişle (fade-out) susturur.\n"
            "• Son Ders (Paydos) Ayrımı: Günün son dersinde 'Okul Çıkışı' kutucuğu işaretlendiğinde "
            "teneffüs müziği başlatılmaz; özel paydos zili ve uğurlama anonsu çalar.\n"
            "• Türkçe Sesli Anons Desteği: Öğrenci, öğretmen, teneffüs ve okul çıkış zilleri için "
            "isteğe bağlı erkek/kadın Türkçe anons veya özel ses dosyası atama imkânı.\n"
            "• Sade ve Yerel Masaüstü Tasarımı: Uzaktan erişim veya karmaşık sunucu ayarları olmadan "
            "doğrudan tek pencerede hızlı kullanım.\n\n"
            "✨ Sürüm 1.1.0:\n"
            "• Hızlı Ders Çizelgesi Sihirbazı ve tek tıkla hafta içine kopyalama modülü.\n"
            "• İstiklal Marşı, Saygı Duruşu ve Acil Durum Sireni hızlı kontrol kartları.\n\n"
            "✨ Sürüm 1.0.0:\n"
            "• Sistem tepsisi (System Tray) arka plan çalışma desteği ve çok kanallı Pygame ses motoru.\n",
        )
        notes_box.configure(state="disabled")

    def _save_general_settings(self):
        name = self.ent_school.get().strip() or "Çınar Okul Zil Otomasyonu"
        self.cfg.data["school_name"] = name
        self.cfg.data["weekend_disabled"] = bool(self.var_weekend.get())
        self.cfg.save()
        self.lbl_school.configure(text=name)

    def _change_theme(self, mode: str):
        ctk.set_appearance_mode(mode)
        self.cfg.data["theme"] = mode
        self.cfg.save()

    def _refresh_history_box(self):
        self.txt_history.configure(state="normal")
        self.txt_history.delete("1.0", "end")
        hist = self.cfg.data.get("bell_history", [])
        if not hist:
            self.txt_history.insert("1.0", "Henüz çalan zil kaydı bulunmuyor.\n")
        else:
            for item in hist:
                self.txt_history.insert(
                    "end", f"[{item.get('date', '')}  {item.get('time', '')}]  🔔 {item.get('title', '')}\n"
                )
        self.txt_history.configure(state="disabled")

    # ── Duraklatma, Canlı Saat ve Sistem Tepsisi (System Tray) ────────────────

    def _toggle_pause_mode(self):
        cur = bool(self.cfg.data.get("system_paused", False))
        self.cfg.data["system_paused"] = not cur
        self.cfg.save()
        if not cur:
            self.audio.stop_all()
        self._refresh_pause_btn()

    def _refresh_pause_btn(self):
        paused = bool(self.cfg.data.get("system_paused", False))
        if paused:
            self.btn_pause_mode.configure(
                text="▶️ Sınav Modu AÇIK (Zilleri Başlat)",
                fg_color="#16A34A",
                hover_color="#15803D",
            )
        else:
            self.btn_pause_mode.configure(
                text="⏸ Sınav / Tatil Moduna Al",
                fg_color="#D97706",
                hover_color="#B45309",
            )

    def _on_bell_event(self, title: str, time_str: str, date_str: str):
        pass

    def _tick_ui(self):
        now = datetime.datetime.now()
        self.lbl_clock.configure(text=now.strftime("%H:%M:%S"))
        day_tr = DAYS_TR[now.weekday()]
        self.lbl_date.configure(text=f"{now.day} {TR_MONTHS[now.month]} {now.year} {day_tr}")

        self.lbl_next_bell.configure(text=self.scheduler.next_bell_text)
        self.lbl_countdown.configure(text=self.scheduler.countdown_text)
        self.lbl_badge.configure(text=self.scheduler.period_badge)
        self.lbl_special_banner.configure(text=self.scheduler.today_special_day_text)

        self.after(500, self._tick_ui)

    def _start_tray_icon(self):
        try:
            import pystray
            from PIL import Image, ImageDraw

            icon_path = os.path.join(self.base_dir, "zill.ico")
            if os.path.isfile(icon_path):
                img = Image.open(icon_path)
            else:
                img = Image.new("RGB", (64, 64), "#2563EB")
                d = ImageDraw.Draw(img)
                d.ellipse((12, 12, 52, 52), fill="#FACC15")

            menu = pystray.Menu(
                pystray.MenuItem("Pencereyi Göster", self._restore_from_tray, default=True),
                pystray.MenuItem("Tüm Sesleri Sustur", lambda icon, item: self.audio.stop_all()),
                pystray.MenuItem("Programdan Tamamen Çık", self._quit_app),
            )
            self._tray_icon = pystray.Icon("CinarZil", img, "Çınar Zil & Müzik Otomasyonu", menu)
            threading.Thread(target=self._tray_icon.run, daemon=True).start()
        except Exception as e:
            print(f"[Tray] Sistem tepsisi başlatılamadı: {e}")

    def _on_close_window(self):
        self._sync_ui_rows_to_memory()
        self.cfg.save()
        if self._tray_icon is not None:
            self.withdraw()
        else:
            self._quit_app()

    def _restore_from_tray(self, icon=None, item=None):
        self.after(0, self._show_window_main_thread)

    def _show_window_main_thread(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def _quit_app(self, icon=None, item=None):
        try:
            self.scheduler.stop()
            self.audio.stop_all()
            if self._tray_icon is not None:
                self._tray_icon.stop()
        except Exception:
            pass
        self.after(0, self.destroy)


if __name__ == "__main__":
    # Tek örnek (Single Instance) kontrolü
    if sys.platform == "win32":
        _mutex = ctypes.windll.kernel32.CreateMutexW(None, True, "CinarZilMuzikOtomasyonu_v1_Mutex")
        if ctypes.windll.kernel32.GetLastError() == 183:
            sys.exit(0)

    app = CinarZilApp()
    app.mainloop()
