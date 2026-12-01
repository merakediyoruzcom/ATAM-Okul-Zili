package com.cinar.zil.data

import java.util.Calendar
import java.util.Locale

val DAYS_TR = listOf(
    "Pazartesi",
    "Salı",
    "Çarşamba",
    "Perşembe",
    "Cuma",
    "Cumartesi",
    "Pazar",
)

val TR_MONTHS = listOf(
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
)

val TEMPLATE_CATEGORIES = listOf("İdare", "Tören", "Öğretmen", "Sınav", "Genel")
val SPECIAL_CATEGORIES = listOf("Milli Bayram", "Anma Günü", "Belirli Gün / Hafta", "Okul Özel Günü")

val VOICE_STYLES = listOf(
    "Kadın Tonu (Doğal Türkçe)",
    "Erkek Tonu (Doğal Türkçe)",
    "Sistem Varsayılan Türkçe",
)

val SPEECH_RATES = listOf(
    "Yavaş (-%15)" to 0.85f,
    "Normal (0%)" to 1.0f,
    "Hızlı (+%15)" to 1.15f,
)

data class LessonRow(
    val lesson: Int,
    val active: Boolean = true,
    val student: String = "08:28",
    val teacher: String = "08:30",
    val end: String = "09:10",
    val isPaydos: Boolean = false,
)

data class AnnouncementTemplate(
    val id: String,
    val title: String,
    val category: String,
    val voiceStyle: String = VOICE_STYLES[0],
    val rateLabel: String = "Normal (0%)",
    val text: String,
)

data class ScheduledAnnouncement(
    val id: String,
    val active: Boolean = true,
    val title: String,
    val mode: String = "once", // "once" veya "weekly"
    val date: String = "",     // yyyy-MM-dd
    val days: List<String> = emptyList(),
    val time: String = "09:12",
    val voiceStyle: String = VOICE_STYLES[0],
    val rateLabel: String = "Normal (0%)",
    val playJingle: Boolean = true,
    val text: String,
)

data class SpecialDay(
    val id: String,
    val active: Boolean = true,
    val builtin: Boolean = false,
    val title: String,
    val dateMmDd: String,      // recurring=true -> MM-dd, recurring=false -> yyyy-MM-dd
    val recurring: Boolean = true,
    val category: String = "Belirli Gün / Hafta",
    val time: String = "09:12",
    val voiceStyle: String = VOICE_STYLES[0],
    val rateLabel: String = "Normal (0%)",
    val playJingle: Boolean = true,
    val text: String,
)

data class HistoryItem(
    val date: String,
    val time: String,
    val title: String,
)

data class BellSoundSet(
    val studentMelody: String = "asset:sounds/melodiler/klasik_ogrenci.wav",
    val teacherMelody: String = "asset:sounds/melodiler/klasik_ogretmen.wav",
    val breakMelody: String = "asset:sounds/melodiler/klasik_teneffus.wav",
    val paydosMelody: String = "asset:sounds/melodiler/klasik_paydos.wav",
    val studentAnonsEnabled: Boolean = true,
    val studentAnonsAsset: String = "asset:sounds/melodiler/anons1.mp3",
    val teacherAnonsEnabled: Boolean = true,
    val teacherAnonsAsset: String = "asset:sounds/melodiler/anons2.mp3",
    val breakAnonsEnabled: Boolean = false,
    val breakAnonsAsset: String = "asset:sounds/melodiler/emel_teneffus.wav",
    val paydosAnonsEnabled: Boolean = true,
    val paydosAnonsAsset: String = "asset:sounds/melodiler/ahmet_bitti.wav",
)

data class CeremonySounds(
    val istiklal: String = "asset:sounds/marslar/istiklal.mp3",
    val saygiIstiklal: String = "asset:sounds/marslar/saygi.mp3",
    val saygi: String = "asset:sounds/marslar/saygidurusu.wav",
    val siren: String = "asset:sounds/marslar/siren.mp3",
)

data class AppConfig(
    val version: String = "1.3.0",
    val schoolName: String = "Çınar Okul Zil Otomasyonu",
    val darkTheme: Boolean = true,
    val systemPaused: Boolean = false,
    val weekendDisabled: Boolean = true,
    val bellVolume: Int = 85,
    val musicVolume: Int = 55,
    val ceremonyVolume: Int = 95,
    val anonsVolume: Int = 90,
    val breakMusicEnabled: Boolean = true,
    val breakMusicShuffle: Boolean = true,
    val stopMusicBeforeSec: Int = 5,
    val musicTracks: List<String> = DEFAULT_MUSIC_TRACKS,
    val bellSounds: BellSoundSet = BellSoundSet(),
    val ceremonies: CeremonySounds = CeremonySounds(),
    val defaultVoiceStyle: String = VOICE_STYLES[0],
    val defaultRateLabel: String = "Normal (0%)",
    val playJingle: Boolean = true,
    val jinglePath: String = "asset:sounds/melodiler/anons_ding_dong.wav",
    val specialDaysEnabled: Boolean = true,
    val schedules: Map<String, List<LessonRow>> = buildDefaultSchedules(),
    val templates: List<AnnouncementTemplate> = DEFAULT_TEMPLATES,
    val scheduledAnnouncements: List<ScheduledAnnouncement> = emptyList(),
    val specialDays: List<SpecialDay> = DEFAULT_SPECIAL_DAYS,
    val history: List<HistoryItem> = emptyList(),
)

val DEFAULT_MUSIC_TRACKS = listOf(
    "asset:sounds/muzikler/01_Bahar_Esintisi_Dinleti.wav",
    "asset:sounds/muzikler/02_Huzurlu_Teneffus_Piyano.wav",
    "asset:sounds/muzikler/03_Akustik_Melodi_Yayini.wav",
)

val DEFAULT_TEMPLATES = listOf(
    AnnouncementTemplate(
        id = "tpl_nobetci",
        title = "Nöbetçi Öğrenci Çağrısı",
        category = "İdare",
        voiceStyle = VOICE_STYLES[0],
        text = "Dikkat! Nöbetçi öğrencimizin acilen müdür yardımcısı odasına gelmesi rica olunur.",
    ),
    AnnouncementTemplate(
        id = "tpl_bahce_toren",
        title = "Bahçede Toplanma / Tören Duyurusu",
        category = "Tören",
        voiceStyle = VOICE_STYLES[0],
        text = "Değerli öğretmenlerimiz ve sevgili öğrencilerimiz, tören hazırlığı için lütfen sınıf düzeni içinde okul bahçesinde toplanalım.",
    ),
    AnnouncementTemplate(
        id = "tpl_ogretmen_toplanti",
        title = "Öğretmenler Odası Bilgilendirme",
        category = "Öğretmen",
        voiceStyle = VOICE_STYLES[1],
        text = "Değerli öğretmenlerimizin dikkatine. Teneffüs arasında kısa bilgilendirme için öğretmenler odasında toplanmamız rica olunur.",
    ),
    AnnouncementTemplate(
        id = "tpl_sinav_baslangic",
        title = "Sınav Başlangıç Duyurusu",
        category = "Sınav",
        voiceStyle = VOICE_STYLES[0],
        text = "Sevgili öğrenciler, sınavımız başlamak üzeredir. Lütfen sıranızın üzerinde yalnızca kalem ve silgi bulundurunuz ve koridorlarda sessiz olunuz. Hepinize başarılar dileriz.",
    ),
    AnnouncementTemplate(
        id = "tpl_kayip_esya",
        title = "Kayıp Eşya Duyurusu",
        category = "Genel",
        voiceStyle = VOICE_STYLES[0],
        text = "Dikkat! Okul bahçesinde bulunan sahipsiz eşya nöbetçi öğretmenimize teslim edilmiştir. Kaybeden öğrencimiz danışmadan teslim alabilir.",
    ),
    AnnouncementTemplate(
        id = "tpl_veli_misafir",
        title = "Veli / Misafir Bilgilendirme",
        category = "Genel",
        voiceStyle = VOICE_STYLES[1],
        text = "Okulumuza hoş geldiniz. Sayın velilerimizin ve misafirlerimizin görüşmeleri için zemin kattaki danışma birimine başvurmaları rica olunur.",
    ),
)

val DEFAULT_SPECIAL_DAYS = listOf(
    SpecialDay("meb_0919", true, true, "19 Eylül Gaziler Günü", "09-19", true, "Anma Günü", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "Bugün 19 Eylül Gaziler Günü. Vatanımızın bağımsızlığı ve bölünmez bütünlüğü uğruna canlarını ortaya koyan kahraman gazilerimizi minnet ve saygıyla anıyoruz."),
    SpecialDay("meb_1028", true, true, "28 Ekim Cumhuriyet Bayramı Kutlama Duyurusu", "10-28", true, "Milli Bayram", "12:20", VOICE_STYLES[0], "Normal (0%)", true,
        "Sevgili öğrencilerimiz ve değerli öğretmenlerimiz. Yarın Cumhuriyetimizin kuruluş yıl dönümüdür. 29 Ekim Cumhuriyet Bayramımız şimdiden kutlu olsun. Gazi Mustafa Kemal Atatürk ve silah arkadaşlarını saygıyla anıyoruz."),
    SpecialDay("meb_1029", true, true, "29 Ekim Cumhuriyet Bayramı", "10-29", true, "Milli Bayram", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "29 Ekim Cumhuriyet Bayramımız kutlu olsun. Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk'ü ve tüm şehitlerimizi rahmet ve minnetle anıyoruz."),
    SpecialDay("meb_1110", true, true, "10 Kasım Atatürk'ü Anma Günü ve Atatürk Haftası", "11-10", true, "Anma Günü", "08:50", VOICE_STYLES[1], "Yavaş (-%15)", true,
        "Bugün 10 Kasım. Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk'ü ebediyete irtihalinin yıl dönümünde derin bir saygı, özlem ve minnetle anıyoruz."),
    SpecialDay("meb_1124", true, true, "24 Kasım Öğretmenler Günü", "11-24", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "Geleceğimizi sevgiyle ve bilgiyle inşa eden tüm öğretmenlerimizin 24 Kasım Öğretmenler Günü kutlu olsun. Başöğretmen Mustafa Kemal Atatürk'ü saygıyla anıyoruz."),
    SpecialDay("meb_1203", true, true, "3 Aralık Dünya Engelliler Günü", "12-03", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "Bugün 3 Aralık Dünya Engelliler Günü. Asıl engelin sevgisizlik olduğunu unutmayalım; empati, anlayış ve dayanışma ile tüm engelleri birlikte aşalım."),
    SpecialDay("meb_1210", true, true, "10 Aralık İnsan Hakları ve Demokrasi Günü", "12-10", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "Bugün 10 Aralık Dünya İnsan Hakları ve Demokrasi Günü. Her bireyin eşit hak ve özgürlüklere sahip olduğu, adalet ve hoşgörü dolu bir dünya diliyoruz."),
    SpecialDay("meb_1212", true, true, "Tutum, Yatırım ve Türk Malları (Yerli Malı) Haftası", "12-12", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "12-18 Aralık Tutum, Yatırım ve Türk Malları Haftası başladı. İsraftan kaçınalım, yerli üretimimizi destekleyelim ve tasarruf bilincini hayatımızın bir parçası hâline getirelim."),
    SpecialDay("meb_0312", true, true, "12 Mart İstiklal Marşı'nın Kabulü ve Mehmet Akif Ersoy'u Anma Günü", "03-12", true, "Anma Günü", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "Bugün 12 Mart İstiklal Marşı'nın Kabulü ve Millî Şairimiz Mehmet Akif Ersoy'u Anma Günü. Bağımsızlığımızın simgesi İstiklal Marşımızın şairi Mehmet Akif Ersoy'u rahmet ve saygıyla anıyoruz."),
    SpecialDay("meb_0318", true, true, "18 Mart Şehitleri Anma Günü ve Çanakkale Deniz Zaferi", "03-18", true, "Anma Günü", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "Bugün 18 Mart Şehitleri Anma Günü ve Çanakkale Deniz Zaferi'nin yıl dönümü. Çanakkale'yi geçilmez kılan aziz şehitlerimizi ve gazilerimizi rahmet, minnet ve saygıyla anıyoruz."),
    SpecialDay("meb_0321", true, true, "21 Mart Nevruz ve Orman Haftası", "03-21", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "Bugün 21 Mart baharın müjdecisi Nevruz ve Orman Haftası başlangıcı. Doğamızı ve ormanlarımızı koruyalım, geleceğe daha yeşil bir dünya bırakalım."),
    SpecialDay("meb_0423", true, true, "23 Nisan Ulusal Egemenlik ve Çocuk Bayramı", "04-23", true, "Milli Bayram", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "23 Nisan Ulusal Egemenlik ve Çocuk Bayramımız kutlu olsun. Türkiye Büyük Millet Meclisi'nin açılışının ve çocuklara armağan edilen bu güzel bayramın coşkusunu hep birlikte yaşıyoruz."),
    SpecialDay("meb_0519", true, true, "19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramı", "05-19", true, "Milli Bayram", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramımız kutlu olsun. Millî mücadelemizin başlangıcı olan bu anlamlı günde Gazi Mustafa Kemal Atatürk'ü ve silah arkadaşlarını saygıyla anıyoruz."),
    SpecialDay("meb_0605", true, true, "5 Haziran Dünya Çevre Günü", "06-05", true, "Belirli Gün / Hafta", "09:12", VOICE_STYLES[0], "Normal (0%)", true,
        "Bugün 5 Haziran Dünya Çevre Günü. Okulumuzu ve çevremizi temiz tutalım, suyu ve enerjiyi tasarruflu kullanalım, doğamıza sahip çıkalım."),
    SpecialDay("meb_0715", true, true, "15 Temmuz Demokrasi ve Millî Birlik Günü", "07-15", true, "Anma Günü", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "Bugün 15 Temmuz Demokrasi ve Millî Birlik Günü. Demokrasimiz ve millî irademiz uğruna canlarını feda eden aziz şehitlerimizi rahmetle, kahraman gazilerimizi minnetle anıyoruz."),
    SpecialDay("meb_0830", true, true, "30 Ağustos Zafer Bayramı", "08-30", true, "Milli Bayram", "09:12", VOICE_STYLES[1], "Normal (0%)", true,
        "30 Ağustos Zafer Bayramımız kutlu olsun. Büyük Taarruz'un başkomutanı Gazi Mustafa Kemal Atatürk'ü ve bağımsızlık mücadelemizin tüm kahramanlarını saygı ve minnetle anıyoruz."),
)

fun generateDaySchedule(
    firstStudentStr: String = "08:28",
    lessonCount: Int = 8,
    lessonMin: Int = 40,
    breakMin: Int = 10,
    prepMin: Int = 2,
    lunchEnabled: Boolean = true,
    lunchAfterLesson: Int = 4,
    lunchMin: Int = 45,
): List<LessonRow> {
    val startParsed = parseHhMm(firstStudentStr)
    var curMin = if (startParsed != null) startParsed.first * 60 + startParsed.second else (8 * 60 + 28)

    fun fmt(m: Int): String {
        val norm = ((m % (24 * 60)) + (24 * 60)) % (24 * 60)
        return String.format(Locale.US, "%02d:%02d", norm / 60, norm % 60)
    }

    val rows = mutableListOf<LessonRow>()
    for (i in 1..lessonCount) {
        val studentT = curMin
        val teacherT = studentT + prepMin
        val endT = teacherT + lessonMin
        val isLast = (i == lessonCount)
        rows.add(
            LessonRow(
                lesson = i,
                active = true,
                student = fmt(studentT),
                teacher = fmt(teacherT),
                end = fmt(endT),
                isPaydos = isLast,
            )
        )
        if (!isLast) {
            val gap = if (lunchEnabled && i == lunchAfterLesson) {
                maxOf(lunchMin, prepMin + 1)
            } else {
                maxOf(breakMin, prepMin + 1)
            }
            curMin = endT + gap - prepMin
        }
    }
    return rows
}

fun buildDefaultSchedules(): Map<String, List<LessonRow>> {
    val weekday = generateDaySchedule()
    val weekend = generateDaySchedule(lessonCount = 6).map { it.copy(active = false) }
    val out = linkedMapOf<String, List<LessonRow>>()
    DAYS_TR.forEachIndexed { idx, day ->
        out[day] = if (idx < 5) weekday else weekend
    }
    return out
}

fun parseHhMm(value: String): Pair<Int, Int>? {
    val parts = value.trim().split(":")
    if (parts.size != 2) return null
    val h = parts[0].toIntOrNull() ?: return null
    val m = parts[1].toIntOrNull() ?: return null
    if (h !in 0..23 || m !in 0..59) return null
    return h to m
}

data class SimpleDate(val year: Int, val month: Int, val day: Int) : Comparable<SimpleDate> {
    fun toMmDd(): String = String.format(Locale.US, "%02d-%02d", month, day)
    fun toIso(): String = String.format(Locale.US, "%04d-%02d-%02d", year, month, day)
    fun toDisplayTr(): String = "$day ${TR_MONTHS.getOrElse(month) { month.toString() }} $year"

    override fun compareTo(other: SimpleDate): Int {
        if (year != other.year) return year.compareTo(other.year)
        if (month != other.month) return month.compareTo(other.month)
        return day.compareTo(other.day)
    }

    fun daysUntil(target: SimpleDate): Int {
        val c1 = Calendar.getInstance().apply {
            clear()
            set(year, month - 1, day, 0, 0, 0)
        }
        val c2 = Calendar.getInstance().apply {
            clear()
            set(target.year, target.month - 1, target.day, 0, 0, 0)
        }
        val diffMs = c2.timeInMillis - c1.timeInMillis
        return Math.round(diffMs / 86_400_000.0).toInt()
    }

    companion object {
        fun fromCalendar(cal: Calendar): SimpleDate = SimpleDate(
            cal.get(Calendar.YEAR),
            cal.get(Calendar.MONTH) + 1,
            cal.get(Calendar.DAY_OF_MONTH),
        )

        fun parseIso(text: String): SimpleDate? {
            val parts = text.trim().split("-")
            if (parts.size != 3) return null
            val y = parts[0].toIntOrNull() ?: return null
            val m = parts[1].toIntOrNull() ?: return null
            val d = parts[2].toIntOrNull() ?: return null
            return createValid(y, m, d)
        }

        fun createValid(year: Int, month: Int, day: Int): SimpleDate? {
            if (month !in 1..12 || day !in 1..31) return null
            val cal = Calendar.getInstance().apply {
                isLenient = false
                clear()
                set(year, month - 1, day)
            }
            return try {
                SimpleDate(
                    cal.get(Calendar.YEAR),
                    cal.get(Calendar.MONTH) + 1,
                    cal.get(Calendar.DAY_OF_MONTH),
                )
            } catch (_: Exception) {
                null
            }
        }
    }
}

object SpecialDayCalendarHelper {
    fun getTodaysSpecialDays(
        specialDays: List<SpecialDay>,
        date: SimpleDate,
        onlyActive: Boolean = true,
    ): List<SpecialDay> {
        val mmdd = date.toMmDd()
        val iso = date.toIso()
        return specialDays.filter { item ->
            (!onlyActive || item.active) &&
                if (item.recurring) item.dateMmDd.trim() == mmdd else item.dateMmDd.trim() == iso
        }
    }

    fun resolveNextOccurrence(item: SpecialDay, ref: SimpleDate): SimpleDate? {
        val raw = item.dateMmDd.trim()
        if (item.recurring) {
            val parts = raw.split("-")
            if (parts.size != 2) return null
            val m = parts[0].toIntOrNull() ?: return null
            val d = parts[1].toIntOrNull() ?: return null
            for (yr in ref.year..(ref.year + 2)) {
                val cand = SimpleDate.createValid(yr, m, d) ?: continue
                if (cand >= ref) return cand
            }
            return null
        } else {
            val cand = SimpleDate.parseIso(raw) ?: return null
            return if (cand >= ref) cand else null
        }
    }

    fun getNextSpecialDay(
        specialDays: List<SpecialDay>,
        ref: SimpleDate,
    ): Triple<Int, SimpleDate, SpecialDay>? {
        var best: Triple<Int, SimpleDate, SpecialDay>? = null
        for (item in specialDays) {
            if (!item.active) continue
            val occ = resolveNextOccurrence(item, ref) ?: continue
            val daysLeft = ref.daysUntil(occ)
            val cand = Triple(daysLeft, occ, item)
            if (best == null ||
                daysLeft < best.first ||
                (daysLeft == best.first && item.time < best.third.time)
            ) {
                best = cand
            }
        }
        return best
    }

    fun formatDateBadge(item: SpecialDay): String {
        val raw = item.dateMmDd.trim()
        if (item.recurring) {
            val parts = raw.split("-")
            if (parts.size == 2) {
                val m = parts[0].toIntOrNull()
                val d = parts[1].toIntOrNull()
                if (m != null && d != null && m in 1..12) {
                    return "$d ${TR_MONTHS[m]} • Her Yıl"
                }
            }
            return "$raw • Her Yıl"
        }
        val parsed = SimpleDate.parseIso(raw)
        return parsed?.toDisplayTr() ?: raw
    }
}

fun rateFloatFromLabel(label: String): Float {
    return SPEECH_RATES.firstOrNull { it.first == label }?.second ?: 1.0f
}
