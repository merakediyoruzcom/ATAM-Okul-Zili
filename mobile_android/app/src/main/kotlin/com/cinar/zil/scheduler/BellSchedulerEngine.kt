package com.cinar.zil.scheduler

import com.cinar.zil.data.AppConfig
import com.cinar.zil.data.DAYS_TR
import com.cinar.zil.data.ScheduledAnnouncement
import com.cinar.zil.data.SimpleDate
import com.cinar.zil.data.SpecialDay
import com.cinar.zil.data.SpecialDayCalendarHelper
import com.cinar.zil.data.TR_MONTHS
import com.cinar.zil.data.parseHhMm
import java.util.Calendar
import java.util.Locale

data class SchedulerState(
    val clockText: String = "00:00:00",
    val dateText: String = "",
    val nextBellText: String = "Hesaplanıyor...",
    val countdownText: String = "--:--",
    val periodBadge: String = "🟢 Sistem Aktif",
    val todaySpecialDayText: String = "",
    val isMusicPlaying: Boolean = false,
    val isMusicPaused: Boolean = false,
    val currentTrackName: String = "",
)

sealed class ScheduledTrigger {
    data class Bell(val bellKind: String, val title: String, val hhmm: String) : ScheduledTrigger()
    data class ScheduledAnons(val item: ScheduledAnnouncement, val hhmm: String) : ScheduledTrigger()
    data class SpecialDayAnons(val item: SpecialDay, val hhmm: String) : ScheduledTrigger()
}

private data class TimelineEvent(
    val sec: Int,
    val kind: String,
    val title: String,
    val hhmm: String,
    val trigger: ScheduledTrigger,
    val uniqueId: String = "",
)

class BellSchedulerEngine {
    private val triggeredKeys = mutableSetOf<String>()
    private var lastDayStr = ""

    fun clearTriggered() {
        triggeredKeys.clear()
    }

    fun evaluate(
        nowCal: Calendar,
        cfg: AppConfig,
        isMusicPlaying: Boolean,
        isMusicPaused: Boolean,
        currentTrackName: String,
        audioStatus: String,
        onFadeOutMusic: () -> Unit,
        onTrigger: (ScheduledTrigger) -> Unit,
    ): SchedulerState {
        val date = SimpleDate.fromCalendar(nowCal)
        val todayIso = date.toIso()
        if (todayIso != lastDayStr) {
            triggeredKeys.clear()
            lastDayStr = todayIso
        }

        val calDow = nowCal.get(Calendar.DAY_OF_WEEK)
        // Calendar.MONDAY=2..SUNDAY=1 -> 0..6 (Pazartesi..Pazar)
        val weekdayIdx = when (calDow) {
            Calendar.MONDAY -> 0
            Calendar.TUESDAY -> 1
            Calendar.WEDNESDAY -> 2
            Calendar.THURSDAY -> 3
            Calendar.FRIDAY -> 4
            Calendar.SATURDAY -> 5
            else -> 6
        }
        val dayName = DAYS_TR[weekdayIdx]

        val clockText = String.format(
            Locale.US,
            "%02d:%02d:%02d",
            nowCal.get(Calendar.HOUR_OF_DAY),
            nowCal.get(Calendar.MINUTE),
            nowCal.get(Calendar.SECOND),
        )
        val dateText = "${date.day} ${TR_MONTHS[date.month]} ${date.year} $dayName"

        val todaysSpecial = SpecialDayCalendarHelper.getTodaysSpecialDays(
            cfg.specialDays,
            date,
            onlyActive = true,
        )
        val specialBanner = if (todaysSpecial.isNotEmpty()) {
            "🎉 Bugün: " + todaysSpecial.joinToString(" • ") { it.title }
        } else {
            ""
        }

        if (cfg.systemPaused) {
            return SchedulerState(
                clockText = clockText,
                dateText = dateText,
                nextBellText = "Sınav / Tatil Modu Aktif",
                countdownText = "DURAKLATILDI",
                periodBadge = "⏸ Sınav / Tatil Modu (Ziller Duraklatıldı)",
                todaySpecialDayText = specialBanner,
                isMusicPlaying = isMusicPlaying,
                isMusicPaused = isMusicPaused,
                currentTrackName = currentTrackName,
            )
        }

        if (weekdayIdx >= 5 && cfg.weekendDisabled) {
            return SchedulerState(
                clockText = clockText,
                dateText = dateText,
                nextBellText = "Hafta sonu zilleri kapalı",
                countdownText = "TATİL",
                periodBadge = "🌴 Hafta Sonu Tatili",
                todaySpecialDayText = specialBanner,
                isMusicPlaying = isMusicPlaying,
                isMusicPaused = isMusicPaused,
                currentTrackName = currentTrackName,
            )
        }

        val nowSec = nowCal.get(Calendar.HOUR_OF_DAY) * 3600 +
            nowCal.get(Calendar.MINUTE) * 60 +
            nowCal.get(Calendar.SECOND)

        val events = mutableListOf<TimelineEvent>()
        val rows = cfg.schedules[dayName].orEmpty().filter { it.active }
        for (r in rows) {
            parseHhMm(r.student)?.let { (h, m) ->
                val title = "${r.lesson}. Ders Öğrenci Zili"
                events.add(
                    TimelineEvent(
                        sec = h * 3600 + m * 60,
                        kind = "student",
                        title = title,
                        hhmm = r.student,
                        trigger = ScheduledTrigger.Bell("student", title, r.student),
                    )
                )
            }
            parseHhMm(r.teacher)?.let { (h, m) ->
                val title = "${r.lesson}. Ders Öğretmen Zili"
                events.add(
                    TimelineEvent(
                        sec = h * 3600 + m * 60,
                        kind = "teacher",
                        title = title,
                        hhmm = r.teacher,
                        trigger = ScheduledTrigger.Bell("teacher", title, r.teacher),
                    )
                )
            }
            parseHhMm(r.end)?.let { (h, m) ->
                val kind = if (r.isPaydos) "paydos" else "break"
                val title = if (r.isPaydos) "${r.lesson}. Ders Okul Çıkış (Paydos)" else "${r.lesson}. Ders Teneffüs Zili"
                events.add(
                    TimelineEvent(
                        sec = h * 3600 + m * 60,
                        kind = kind,
                        title = title,
                        hhmm = r.end,
                        trigger = ScheduledTrigger.Bell(kind, title, r.end),
                    )
                )
            }
        }

        for (item in cfg.scheduledAnnouncements) {
            if (!item.active) continue
            val matchDay = when (item.mode) {
                "once" -> item.date.trim() == todayIso
                "weekly" -> dayName in item.days
                else -> false
            }
            if (!matchDay) continue
            parseHhMm(item.time)?.let { (h, m) ->
                events.add(
                    TimelineEvent(
                        sec = h * 3600 + m * 60,
                        kind = "scheduled_anons",
                        title = "🎙️ ${item.title}",
                        hhmm = item.time,
                        trigger = ScheduledTrigger.ScheduledAnons(item, item.time),
                        uniqueId = item.id,
                    )
                )
            }
        }

        if (cfg.specialDaysEnabled) {
            for (item in todaysSpecial) {
                parseHhMm(item.time)?.let { (h, m) ->
                    events.add(
                        TimelineEvent(
                            sec = h * 3600 + m * 60,
                            kind = "special_day",
                            title = "🎉 ${item.title}",
                            hhmm = item.time,
                            trigger = ScheduledTrigger.SpecialDayAnons(item, item.time),
                            uniqueId = item.id,
                        )
                    )
                }
            }
        }

        if (events.isEmpty()) {
            return SchedulerState(
                clockText = clockText,
                dateText = dateText,
                nextBellText = "Tanımlı zil bulunmuyor",
                countdownText = "--:--",
                periodBadge = "ℹ️ Bugün İçin Aktif Ders veya Duyuru Yok",
                todaySpecialDayText = specialBanner,
                isMusicPlaying = isMusicPlaying,
                isMusicPaused = isMusicPaused,
                currentTrackName = currentTrackName,
            )
        }

        events.sortBy { it.sec }

        // Öğretmen zilinden önce müziği durdur
        if (isMusicPlaying && cfg.stopMusicBeforeSec > 0) {
            for (ev in events) {
                if (ev.kind == "teacher") {
                    val diff = ev.sec - nowSec
                    if (diff in 1..cfg.stopMusicBeforeSec) {
                        onFadeOutMusic()
                        break
                    }
                }
            }
        }

        // Zamanı gelen olayları tetikle (0..2 sn penceresinde bir kez)
        for (ev in events) {
            val diff = nowSec - ev.sec
            if (diff in 0..2) {
                val trigKey = "${todayIso}_${ev.hhmm}_${ev.kind}_${ev.uniqueId}"
                if (trigKey !in triggeredKeys) {
                    triggeredKeys.add(trigKey)
                    onTrigger(ev.trigger)
                }
            }
        }

        val upcoming = events.firstOrNull { it.sec > nowSec }
        val (nextText, countdownText) = if (upcoming != null) {
            val rem = upcoming.sec - nowSec
            val rh = rem / 3600
            val rm = (rem % 3600) / 60
            val rs = rem % 60
            val cd = if (rh > 0) {
                String.format(Locale.US, "%02d:%02d:%02d", rh, rm, rs)
            } else {
                String.format(Locale.US, "%02d:%02d", rm, rs)
            }
            "${upcoming.title} (${upcoming.hhmm})" to cd
        } else {
            "Bugünkü tüm ders zilleri tamamlandı" to "BİTTİ"
        }

        val badge = when {
            isMusicPlaying -> "🎵 Teneffüs Müziği: $currentTrackName"
            audioStatus != "Hazır" -> audioStatus
            else -> "🟢 Sistem Aktif — Zamanlayıcı Çalışıyor"
        }

        return SchedulerState(
            clockText = clockText,
            dateText = dateText,
            nextBellText = nextText,
            countdownText = countdownText,
            periodBadge = badge,
            todaySpecialDayText = specialBanner,
            isMusicPlaying = isMusicPlaying,
            isMusicPaused = isMusicPaused,
            currentTrackName = currentTrackName,
        )
    }
}
