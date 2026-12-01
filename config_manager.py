# -*- coding: utf-8 -*-
"""
Çınar Zil & Müzik Otomasyonu v1.3 — Yapılandırma ve Ders Çizelgesi Yöneticisi
Taşınabilir (Portable) ve çoklu bilgisayar dağıtımına uyumlu yapılandırma modülü.
"""

import copy
import datetime
import json
import os
import sys
import threading

DAYS_TR = [
    "Pazartesi",
    "Salı",
    "Çarşamba",
    "Perşembe",
    "Cuma",
    "Cumartesi",
    "Pazar",
]

DEFAULT_TTS_VOICE = "Kadın Ses (Emel — Doğal Türkçe)"
DEFAULT_TTS_RATE = "Normal (0%)"

DEFAULT_ANNOUNCEMENT_TEMPLATES = [
    {
        "id": "tpl_nobetci",
        "title": "Nöbetçi Öğrenci Çağrısı",
        "category": "İdare",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "text": "Dikkat! Nöbetçi öğrencimizin acilen müdür yardımcısı odasına gelmesi rica olunur.",
    },
    {
        "id": "tpl_bahce_toren",
        "title": "Bahçede Toplanma / Tören Duyurusu",
        "category": "Tören",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "text": "Değerli öğretmenlerimiz ve sevgili öğrencilerimiz, tören hazırlığı için lütfen sınıf düzeni içinde okul bahçesinde toplanalım.",
    },
    {
        "id": "tpl_ogretmen_toplanti",
        "title": "Öğretmenler Odası Bilgilendirme",
        "category": "Öğretmen",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "text": "Değerli öğretmenlerimizin dikkatine. Teneffüs arasında kısa bilgilendirme için öğretmenler odasında toplanmamız rica olunur.",
    },
    {
        "id": "tpl_sinav_baslangic",
        "title": "Sınav Başlangıç Duyurusu",
        "category": "Sınav",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "text": "Sevgili öğrenciler, sınavımız başlamak üzeredir. Lütfen sıranızın üzerinde yalnızca kalem ve silgi bulundurunuz ve koridorlarda sessiz olunuz. Hepinize başarılar dileriz.",
    },
    {
        "id": "tpl_kayip_esya",
        "title": "Kayıp Eşya Duyurusu",
        "category": "Genel",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "text": "Dikkat! Okul bahçesinde bulunan sahipsiz eşya nöbetçi öğretmenimize teslim edilmiştir. Kaybeden öğrencimiz danışmadan teslim alabilir.",
    },
    {
        "id": "tpl_veli_misafir",
        "title": "Veli / Misafir Bilgilendirme",
        "category": "Genel",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "text": "Okulumuza hoş geldiniz. Sayın velilerimizin ve misafirlerimizin görüşmeleri için zemin kattaki danışma birimine başvurmaları rica olunur.",
    },
]

DEFAULT_SPECIAL_DAYS = [
    {
        "id": "meb_0919",
        "active": True,
        "builtin": True,
        "title": "19 Eylül Gaziler Günü",
        "date_mmdd": "09-19",
        "recurring": True,
        "category": "Anma Günü",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 19 Eylül Gaziler Günü. Vatanımızın bağımsızlığı ve bölünmez bütünlüğü uğruna canlarını ortaya koyan kahraman gazilerimizi minnet ve saygıyla anıyoruz.",
    },
    {
        "id": "meb_1028",
        "active": True,
        "builtin": True,
        "title": "28 Ekim Cumhuriyet Bayramı Kutlama Duyurusu",
        "date_mmdd": "10-28",
        "recurring": True,
        "category": "Milli Bayram",
        "time": "12:20",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Sevgili öğrencilerimiz ve değerli öğretmenlerimiz. Yarın Cumhuriyetimizin kuruluş yıl dönümüdür. 29 Ekim Cumhuriyet Bayramımız şimdiden kutlu olsun. Gazi Mustafa Kemal Atatürk ve silah arkadaşlarını saygıyla anıyoruz.",
    },
    {
        "id": "meb_1029",
        "active": True,
        "builtin": True,
        "title": "29 Ekim Cumhuriyet Bayramı",
        "date_mmdd": "10-29",
        "recurring": True,
        "category": "Milli Bayram",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "29 Ekim Cumhuriyet Bayramımız kutlu olsun. Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk'ü ve tüm şehitlerimizi rahmet ve minnetle anıyoruz.",
    },
    {
        "id": "meb_1110",
        "active": True,
        "builtin": True,
        "title": "10 Kasım Atatürk'ü Anma Günü ve Atatürk Haftası",
        "date_mmdd": "11-10",
        "recurring": True,
        "category": "Anma Günü",
        "time": "08:50",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": "Yavaş (-%15)",
        "play_jingle": True,
        "text": "Bugün 10 Kasım. Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk'ü ebediyete irtihalinin yıl dönümünde derin bir saygı, özlem ve minnetle anıyoruz.",
    },
    {
        "id": "meb_1124",
        "active": True,
        "builtin": True,
        "title": "24 Kasım Öğretmenler Günü",
        "date_mmdd": "11-24",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Geleceğimizi sevgiyle ve bilgiyle inşa eden tüm öğretmenlerimizin 24 Kasım Öğretmenler Günü kutlu olsun. Başöğretmen Mustafa Kemal Atatürk'ü saygıyla anıyoruz.",
    },
    {
        "id": "meb_1203",
        "active": True,
        "builtin": True,
        "title": "3 Aralık Dünya Engelliler Günü",
        "date_mmdd": "12-03",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 3 Aralık Dünya Engelliler Günü. Asıl engelin sevgisizlik olduğunu unutmayalım; empati, anlayış ve dayanışma ile tüm engelleri birlikte aşalım.",
    },
    {
        "id": "meb_1210",
        "active": True,
        "builtin": True,
        "title": "10 Aralık İnsan Hakları ve Demokrasi Günü",
        "date_mmdd": "12-10",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 10 Aralık Dünya İnsan Hakları ve Demokrasi Günü. Her bireyin eşit hak ve özgürlüklere sahip olduğu, adalet ve hoşgörü dolu bir dünya diliyoruz.",
    },
    {
        "id": "meb_1212",
        "active": True,
        "builtin": True,
        "title": "Tutum, Yatırım ve Türk Malları (Yerli Malı) Haftası",
        "date_mmdd": "12-12",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "12-18 Aralık Tutum, Yatırım ve Türk Malları Haftası başladı. İsraftan kaçınalım, yerli üretimimizi destekleyelim ve tasarruf bilincini hayatımızın bir parçası hâline getirelim.",
    },
    {
        "id": "meb_0312",
        "active": True,
        "builtin": True,
        "title": "12 Mart İstiklal Marşı'nın Kabulü ve Mehmet Akif Ersoy'u Anma Günü",
        "date_mmdd": "03-12",
        "recurring": True,
        "category": "Anma Günü",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 12 Mart İstiklal Marşı'nın Kabulü ve Millî Şairimiz Mehmet Akif Ersoy'u Anma Günü. Bağımsızlığımızın simgesi İstiklal Marşımızın şairi Mehmet Akif Ersoy'u rahmet ve saygıyla anıyoruz.",
    },
    {
        "id": "meb_0318",
        "active": True,
        "builtin": True,
        "title": "18 Mart Şehitleri Anma Günü ve Çanakkale Deniz Zaferi",
        "date_mmdd": "03-18",
        "recurring": True,
        "category": "Anma Günü",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 18 Mart Şehitleri Anma Günü ve Çanakkale Deniz Zaferi'nin yıl dönümü. Çanakkale'yi geçilmez kılan aziz şehitlerimizi ve gazilerimizi rahmet, minnet ve saygıyla anıyoruz.",
    },
    {
        "id": "meb_0321",
        "active": True,
        "builtin": True,
        "title": "21 Mart Nevruz ve Orman Haftası",
        "date_mmdd": "03-21",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 21 Mart baharın müjdecisi Nevruz ve Orman Haftası başlangıcı. Doğamızı ve ormanlarımızı koruyalım, geleceğe daha yeşil bir dünya bırakalım.",
    },
    {
        "id": "meb_0423",
        "active": True,
        "builtin": True,
        "title": "23 Nisan Ulusal Egemenlik ve Çocuk Bayramı",
        "date_mmdd": "04-23",
        "recurring": True,
        "category": "Milli Bayram",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "23 Nisan Ulusal Egemenlik ve Çocuk Bayramımız kutlu olsun. Türkiye Büyük Millet Meclisi'nin açılışının ve çocuklara armağan edilen bu güzel bayramın coşkusunu hep birlikte yaşıyoruz.",
    },
    {
        "id": "meb_0519",
        "active": True,
        "builtin": True,
        "title": "19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramı",
        "date_mmdd": "05-19",
        "recurring": True,
        "category": "Milli Bayram",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramımız kutlu olsun. Millî mücadelemizin başlangıcı olan bu anlamlı günde Gazi Mustafa Kemal Atatürk'ü ve silah arkadaşlarını saygıyla anıyoruz.",
    },
    {
        "id": "meb_0605",
        "active": True,
        "builtin": True,
        "title": "5 Haziran Dünya Çevre Günü",
        "date_mmdd": "06-05",
        "recurring": True,
        "category": "Belirli Gün / Hafta",
        "time": "09:12",
        "voice": DEFAULT_TTS_VOICE,
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 5 Haziran Dünya Çevre Günü. Okulumuzu ve çevremizi temiz tutalım, suyu ve enerjiyi tasarruflu kullanalım, doğamıza sahip çıkalım.",
    },
    {
        "id": "meb_0715",
        "active": True,
        "builtin": True,
        "title": "15 Temmuz Demokrasi ve Millî Birlik Günü",
        "date_mmdd": "07-15",
        "recurring": True,
        "category": "Anma Günü",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "Bugün 15 Temmuz Demokrasi ve Millî Birlik Günü. Demokrasimiz ve millî irademiz uğruna canlarını feda eden aziz şehitlerimizi rahmetle, kahraman gazilerimizi minnetle anıyoruz.",
    },
    {
        "id": "meb_0830",
        "active": True,
        "builtin": True,
        "title": "30 Ağustos Zafer Bayramı",
        "date_mmdd": "08-30",
        "recurring": True,
        "category": "Milli Bayram",
        "time": "09:12",
        "voice": "Erkek Ses (Ahmet — Doğal Türkçe)",
        "rate": DEFAULT_TTS_RATE,
        "play_jingle": True,
        "text": "30 Ağustos Zafer Bayramımız kutlu olsun. Büyük Taarruz'un başkomutanı Gazi Mustafa Kemal Atatürk'ü ve bağımsızlık mücadelemizin tüm kahramanlarını saygı ve minnetle anıyoruz.",
    },
]


def get_base_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def generate_day_schedule(
    first_student_str: str = "08:28",
    lesson_count: int = 8,
    lesson_min: int = 40,
    break_min: int = 10,
    prep_min: int = 2,
    lunch_enabled: bool = True,
    lunch_after_lesson: int = 4,
    lunch_min: int = 45,
) -> list:
    """Verilen parametrelere göre günlük ders çizelgesi üretir."""
    try:
        parts = first_student_str.strip().split(":")
        cur_min = int(parts[0]) * 60 + int(parts[1])
    except Exception:
        cur_min = 8 * 60 + 28

    def fmt(m: int) -> str:
        m = m % (24 * 60)
        return f"{m // 60:02d}:{m % 60:02d}"

    rows = []
    for i in range(1, lesson_count + 1):
        student_t = cur_min
        teacher_t = student_t + prep_min
        end_t = teacher_t + lesson_min
        is_last = i == lesson_count
        rows.append(
            {
                "lesson": i,
                "active": True,
                "student": fmt(student_t),
                "teacher": fmt(teacher_t),
                "end": fmt(end_t),
                "is_paydos": is_last,
            }
        )
        if not is_last:
            if lunch_enabled and i == lunch_after_lesson:
                gap = max(lunch_min, prep_min + 1)
            else:
                gap = max(break_min, prep_min + 1)
            cur_min = end_t + gap - prep_min

    return rows


class ConfigManager:
    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or get_base_dir()
        self.config_path = os.path.join(self.base_dir, "config.json")
        self._lock = threading.RLock()
        self.data = self._build_defaults()
        self.load()

    def _rel_sound(self, *parts) -> str:
        return os.path.join(self.base_dir, "sounds", *parts)

    def resolve_path(self, p: str) -> str:
        """Göreli veya başka bilgisayardan taşınmış ses dosya yollarını mevcut klasöre uyarlar."""
        if not p:
            return ""
        if os.path.isfile(p):
            return p
        cand = os.path.join(self.base_dir, p)
        if os.path.isfile(cand):
            return cand
        norm = p.replace("\\", "/")
        if "/sounds/" in norm:
            tail = norm.split("/sounds/", 1)[1]
            repaired = os.path.join(self.base_dir, "sounds", *tail.split("/"))
            if os.path.isfile(repaired):
                return repaired
        return p

    def _build_defaults(self) -> dict:
        weekday_sched = generate_day_schedule()
        weekend_sched = [
            dict(r, active=False) for r in generate_day_schedule(lesson_count=6)
        ]

        muzik_dir = self._rel_sound("muzikler")
        default_tracks = []
        if os.path.isdir(muzik_dir):
            for fn in sorted(os.listdir(muzik_dir)):
                if fn.lower().endswith((".mp3", ".wav", ".ogg")):
                    default_tracks.append(os.path.join("sounds", "muzikler", fn))

        schedules = {}
        for idx, day_name in enumerate(DAYS_TR):
            if idx < 5:
                schedules[day_name] = [dict(r) for r in weekday_sched]
            else:
                schedules[day_name] = [dict(r) for r in weekend_sched]

        return {
            "app_name": "Çınar Zil & Müzik Otomasyonu",
            "version": "1.3.0",
            "school_name": "Okul Zil ve Müzik Otomasyonu",
            "theme": "Dark",
            "system_paused": False,
            "weekend_disabled": True,
            "bell_volume": 85,
            "music_volume": 55,
            "ceremony_volume": 95,
            "anons_volume": 90,
            "break_music_enabled": True,
            "break_music_shuffle": True,
            "stop_music_before_sec": 5,
            "break_music_tracks": default_tracks,
            "melodies": {
                "student": os.path.join("sounds", "melodiler", "klasik_ogrenci.wav"),
                "teacher": os.path.join("sounds", "melodiler", "klasik_ogretmen.wav"),
                "break": os.path.join("sounds", "melodiler", "klasik_teneffus.wav"),
                "paydos": os.path.join("sounds", "melodiler", "klasik_paydos.wav"),
            },
            "anons": {
                "student_enabled": True,
                "student_voice": "Varsayılan Öğrenci Anonsu",
                "student_custom": "",
                "teacher_enabled": True,
                "teacher_voice": "Varsayılan Öğretmen Anonsu",
                "teacher_custom": "",
                "break_enabled": False,
                "break_voice": "Erkek Ses (İyi Teneffüsler)",
                "break_custom": "",
                "paydos_enabled": True,
                "paydos_voice": "Erkek Ses (İyi Akşamlar)",
                "paydos_custom": "",
            },
            "tts_settings": {
                "default_voice": DEFAULT_TTS_VOICE,
                "default_rate": DEFAULT_TTS_RATE,
                "play_jingle": True,
                "jingle_path": os.path.join("sounds", "melodiler", "anons_ding_dong.wav"),
            },
            "announcement_templates": copy.deepcopy(DEFAULT_ANNOUNCEMENT_TEMPLATES),
            "scheduled_announcements": [],
            "special_days_enabled": True,
            "special_days": copy.deepcopy(DEFAULT_SPECIAL_DAYS),
            "ceremonies": {
                "istiklal": os.path.join("sounds", "marslar", "istiklal.wav"),
                "saygi_istiklal": os.path.join("sounds", "marslar", "saygi.wav"),
                "saygi": os.path.join("sounds", "marslar", "saygidurusu.wav"),
                "siren": os.path.join("sounds", "marslar", "siren.wav"),
            },
            "schedules": schedules,
            "bell_history": [],
        }

    def resolve_anons_path(self, bell_type: str) -> str:
        """Zil türüne ('student', 'teacher', 'break', 'paydos') göre çalacak anons dosya yolunu döner."""
        anons = self.data.get("anons", {})
        if not anons.get(f"{bell_type}_enabled", False):
            return ""
        voice = anons.get(f"{bell_type}_voice", "")
        custom = self.resolve_path(anons.get(f"{bell_type}_custom", ""))
        if voice == "Özel Ses Dosyası" and custom and os.path.isfile(custom):
            return custom

        preset_map = {
            "Varsayılan Öğrenci Anonsu": self._rel_sound("melodiler", "anons1.mp3"),
            "Varsayılan Öğretmen Anonsu": self._rel_sound("melodiler", "anons2.mp3"),
            "Erkek Ses (İyi Teneffüsler)": self._rel_sound("melodiler", "ahmet_teneffus.wav"),
            "Kadın Ses (İyi Teneffüsler)": self._rel_sound("melodiler", "emel_teneffus.wav"),
            "Erkek Ses (İyi Akşamlar)": self._rel_sound("melodiler", "ahmet_bitti.wav"),
            "Kadın Ses (İyi Akşamlar)": self._rel_sound("melodiler", "emel_bitti.wav"),
        }
        candidate = preset_map.get(voice, "")
        if candidate and os.path.isfile(candidate):
            return candidate
        return ""

    def get_todays_special_days(self, dt: datetime.date = None, only_active: bool = True) -> list:
        """Verilen tarihe (varsayılan bugün) denk gelen özel gün kayıtlarını döner."""
        ref = dt or datetime.date.today()
        mmdd = ref.strftime("%m-%d")
        full = ref.strftime("%Y-%m-%d")
        out = []
        for item in self.data.get("special_days", []):
            if only_active and not item.get("active", True):
                continue
            val = str(item.get("date_mmdd", "")).strip()
            if item.get("recurring", True):
                if val == mmdd:
                    out.append(item)
            else:
                if val == full:
                    out.append(item)
        return out

    @staticmethod
    def resolve_next_occurrence(item: dict, ref: datetime.date = None):
        """Özel günün bugünden itibaren gerçekleşeceği en yakın tarihi hesaplar."""
        base = ref or datetime.date.today()
        val = str(item.get("date_mmdd", "")).strip()
        if item.get("recurring", True):
            parts = val.split("-")
            if len(parts) != 2:
                return None
            try:
                month, day = int(parts[0]), int(parts[1])
            except ValueError:
                return None
            for yr in (base.year, base.year + 1, base.year + 2):
                try:
                    cand = datetime.date(yr, month, day)
                except ValueError:
                    continue
                if cand >= base:
                    return cand
            return None
        else:
            try:
                cand = datetime.date.fromisoformat(val)
                return cand if cand >= base else None
            except ValueError:
                return None

    def get_next_special_day(self, dt: datetime.date = None):
        """Aktif özel günler içinden bugünden itibaren en yakın (days_left, target_date, item) döner."""
        base = dt or datetime.date.today()
        best = None
        for item in self.data.get("special_days", []):
            if not item.get("active", True):
                continue
            target = self.resolve_next_occurrence(item, base)
            if target is None:
                continue
            days_left = (target - base).days
            cand = (days_left, target, item)
            if best is None or (days_left, item.get("time", "09:00")) < (best[0], best[2].get("time", "09:00")):
                best = cand
        return best

    def load(self) -> None:
        with self._lock:
            if not os.path.isfile(self.config_path):
                self.save()
                return
            try:
                with open(self.config_path, "r", encoding="utf-8-sig") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    defaults = self._build_defaults()
                    changed = False
                    for k, v in defaults.items():
                        if k not in loaded:
                            loaded[k] = copy.deepcopy(v)
                            changed = True
                        elif isinstance(v, dict) and isinstance(loaded.get(k), dict):
                            for sk, sv in v.items():
                                if sk not in loaded[k]:
                                    loaded[k][sk] = copy.deepcopy(sv)
                                    changed = True
                    if loaded.get("version") != "1.3.0":
                        loaded["version"] = "1.3.0"
                        changed = True
                    self.data = loaded
                    if changed:
                        self.save()
            except Exception as e:
                print(f"[Config] Okuma hatası: {e}")

    def save(self) -> bool:
        with self._lock:
            tmp_path = f"{self.config_path}.tmp"
            try:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(self.data, f, ensure_ascii=False, indent=2)
                os.replace(tmp_path, self.config_path)
                return True
            except Exception as e:
                print(f"[Config] Kayıt hatası: {e}")
                return False

    def add_history(self, title: str, time_str: str, date_str: str) -> None:
        with self._lock:
            hist = self.data.get("bell_history", [])
            hist.insert(0, {"date": date_str, "time": time_str, "title": title})
            self.data["bell_history"] = hist[:150]
            self.save()
