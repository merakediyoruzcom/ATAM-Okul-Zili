package com.cinar.zil

import com.cinar.zil.data.AppConfig
import com.cinar.zil.data.DEFAULT_SPECIAL_DAYS
import com.cinar.zil.data.DEFAULT_TEMPLATES
import com.cinar.zil.data.ScheduledAnnouncement
import com.cinar.zil.data.SimpleDate
import com.cinar.zil.data.SpecialDay
import com.cinar.zil.data.SpecialDayCalendarHelper
import com.cinar.zil.data.generateDaySchedule
import com.cinar.zil.scheduler.BellSchedulerEngine
import com.cinar.zil.scheduler.ScheduledTrigger
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Calendar

class ScheduleAndSpecialDayTest {

    @Test
    fun generateDaySchedule_creates8LessonsWithLunchAndPaydos() {
        val rows = generateDaySchedule()
        assertEquals(8, rows.size)
        assertEquals("08:28", rows.first().student)
        assertEquals("08:30", rows.first().teacher)
        assertEquals("09:10", rows.first().end)
        assertFalse(rows.first().isPaydos)
        assertTrue(rows.last().isPaydos)
        // 4. ders 11:40 bitis + 45 dk ogle arasi = 12:25 ogretmen -> 12:23 ogrenci
        assertEquals("11:40", rows[3].end)
        assertEquals("12:23", rows[4].student)
        assertEquals("12:25", rows[4].teacher)
    }

    @Test
    fun specialDayHelper_matchesRecurringAndSingleDates() {
        val nov24 = SimpleDate(2026, 11, 24)
        val matches = SpecialDayCalendarHelper.getTodaysSpecialDays(DEFAULT_SPECIAL_DAYS, nov24)
        assertTrue(matches.any { it.title.contains("Öğretmenler Günü") })

        val dec01 = SimpleDate(2026, 12, 1)
        val next = SpecialDayCalendarHelper.getNextSpecialDay(DEFAULT_SPECIAL_DAYS, dec01)
        assertNotNull(next)
        assertEquals(2, next!!.first)
        assertTrue(next.third.title.contains("Engelliler"))

        val single = SpecialDay(
            id = "once_1",
            active = true,
            builtin = false,
            title = "Okul Bilim Şenliği",
            dateMmDd = "2026-12-01",
            recurring = false,
            time = "10:15",
            text = "Bilim şenliği başlıyor.",
        )
        val singleMatches = SpecialDayCalendarHelper.getTodaysSpecialDays(listOf(single), dec01)
        assertEquals(1, singleMatches.size)
        assertEquals(16, DEFAULT_SPECIAL_DAYS.size)
        assertEquals(6, DEFAULT_TEMPLATES.size)
    }

    @Test
    fun scheduler_triggersScheduledAnonsAndSpecialDayOnce_andRespectsPause() {
        val engine = BellSchedulerEngine()
        val cal = Calendar.getInstance().apply {
            set(2026, Calendar.DECEMBER, 1, 10, 15, 1) // Salı 10:15:01
        }
        val specialToday = SpecialDay(
            id = "spc_today",
            active = true,
            builtin = false,
            title = "Test Özel Gün",
            dateMmDd = "2026-12-01",
            recurring = false,
            time = "10:15",
            text = "Özel gün metni",
        )
        val schedAnons = ScheduledAnnouncement(
            id = "sch_1",
            active = true,
            title = "Test Zamanlı",
            mode = "once",
            date = "2026-12-01",
            time = "10:15",
            text = "Zamanlı anons metni",
        )
        val cfg = AppConfig(
            weekendDisabled = false,
            systemPaused = false,
            specialDays = listOf(specialToday),
            scheduledAnnouncements = listOf(schedAnons),
        )

        val triggered = mutableListOf<ScheduledTrigger>()
        val st1 = engine.evaluate(
            nowCal = cal,
            cfg = cfg,
            isMusicPlaying = false,
            isMusicPaused = false,
            currentTrackName = "",
            audioStatus = "Hazır",
            onFadeOutMusic = {},
            onTrigger = { triggered.add(it) },
        )
        engine.evaluate(
            nowCal = cal,
            cfg = cfg,
            isMusicPlaying = false,
            isMusicPaused = false,
            currentTrackName = "",
            audioStatus = "Hazır",
            onFadeOutMusic = {},
            onTrigger = { triggered.add(it) },
        )

        assertTrue(st1.todaySpecialDayText.contains("Test Özel Gün"))
        assertEquals(1, triggered.count { it is ScheduledTrigger.ScheduledAnons })
        assertEquals(1, triggered.count { it is ScheduledTrigger.SpecialDayAnons })

        // Sınav modu aktifken tetikleme olmamalı
        engine.clearTriggered()
        triggered.clear()
        val pausedCfg = cfg.copy(systemPaused = true)
        val stPaused = engine.evaluate(
            nowCal = cal,
            cfg = pausedCfg,
            isMusicPlaying = false,
            isMusicPaused = false,
            currentTrackName = "",
            audioStatus = "Hazır",
            onFadeOutMusic = {},
            onTrigger = { triggered.add(it) },
        )
        assertEquals(0, triggered.size)
        assertEquals("DURAKLATILDI", stPaused.countdownText)
    }
}
