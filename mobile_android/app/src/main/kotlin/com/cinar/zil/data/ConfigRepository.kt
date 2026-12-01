package com.cinar.zil.data

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

class ConfigRepository(private val configFile: File) {
    private val lock = Any()
    private val _configFlow = MutableStateFlow(loadInternal())
    val configFlow: StateFlow<AppConfig> = _configFlow.asStateFlow()

    val current: AppConfig
        get() = _configFlow.value

    fun update(transform: (AppConfig) -> AppConfig) {
        synchronized(lock) {
            val updated = transform(_configFlow.value)
            saveInternal(updated)
            _configFlow.value = updated
        }
    }

    fun addHistory(title: String, timeStr: String, dateStr: String) {
        update { cfg ->
            val next = (listOf(HistoryItem(dateStr, timeStr, title)) + cfg.history).take(150)
            cfg.copy(history = next)
        }
    }

    private fun loadInternal(): AppConfig {
        if (!configFile.exists()) {
            val def = AppConfig()
            saveInternal(def)
            return def
        }
        return try {
            val raw = configFile.readText(Charsets.UTF_8)
            fromJson(JSONObject(raw))
        } catch (_: Exception) {
            AppConfig()
        }
    }

    private fun saveInternal(cfg: AppConfig) {
        try {
            configFile.parentFile?.mkdirs()
            val tmp = File(configFile.parentFile, "${configFile.name}.tmp")
            tmp.writeText(toJson(cfg).toString(2), Charsets.UTF_8)
            if (configFile.exists()) {
                configFile.delete()
            }
            tmp.renameTo(configFile)
        } catch (_: Exception) {
        }
    }

    companion object {
        fun toJson(cfg: AppConfig): JSONObject {
            val root = JSONObject()
            root.put("version", cfg.version)
            root.put("schoolName", cfg.schoolName)
            root.put("darkTheme", cfg.darkTheme)
            root.put("systemPaused", cfg.systemPaused)
            root.put("weekendDisabled", cfg.weekendDisabled)
            root.put("bellVolume", cfg.bellVolume)
            root.put("musicVolume", cfg.musicVolume)
            root.put("ceremonyVolume", cfg.ceremonyVolume)
            root.put("anonsVolume", cfg.anonsVolume)
            root.put("breakMusicEnabled", cfg.breakMusicEnabled)
            root.put("breakMusicShuffle", cfg.breakMusicShuffle)
            root.put("stopMusicBeforeSec", cfg.stopMusicBeforeSec)
            root.put("defaultVoiceStyle", cfg.defaultVoiceStyle)
            root.put("defaultRateLabel", cfg.defaultRateLabel)
            root.put("playJingle", cfg.playJingle)
            root.put("jinglePath", cfg.jinglePath)
            root.put("specialDaysEnabled", cfg.specialDaysEnabled)

            root.put("musicTracks", JSONArray(cfg.musicTracks))

            root.put(
                "bellSounds",
                JSONObject().apply {
                    put("studentMelody", cfg.bellSounds.studentMelody)
                    put("teacherMelody", cfg.bellSounds.teacherMelody)
                    put("breakMelody", cfg.bellSounds.breakMelody)
                    put("paydosMelody", cfg.bellSounds.paydosMelody)
                    put("studentAnonsEnabled", cfg.bellSounds.studentAnonsEnabled)
                    put("studentAnonsAsset", cfg.bellSounds.studentAnonsAsset)
                    put("teacherAnonsEnabled", cfg.bellSounds.teacherAnonsEnabled)
                    put("teacherAnonsAsset", cfg.bellSounds.teacherAnonsAsset)
                    put("breakAnonsEnabled", cfg.bellSounds.breakAnonsEnabled)
                    put("breakAnonsAsset", cfg.bellSounds.breakAnonsAsset)
                    put("paydosAnonsEnabled", cfg.bellSounds.paydosAnonsEnabled)
                    put("paydosAnonsAsset", cfg.bellSounds.paydosAnonsAsset)
                }
            )

            root.put(
                "ceremonies",
                JSONObject().apply {
                    put("istiklal", cfg.ceremonies.istiklal)
                    put("saygiIstiklal", cfg.ceremonies.saygiIstiklal)
                    put("saygi", cfg.ceremonies.saygi)
                    put("siren", cfg.ceremonies.siren)
                }
            )

            val schedObj = JSONObject()
            cfg.schedules.forEach { (day, rows) ->
                val arr = JSONArray()
                rows.forEach { r ->
                    arr.put(
                        JSONObject().apply {
                            put("lesson", r.lesson)
                            put("active", r.active)
                            put("student", r.student)
                            put("teacher", r.teacher)
                            put("end", r.end)
                            put("isPaydos", r.isPaydos)
                        }
                    )
                }
                schedObj.put(day, arr)
            }
            root.put("schedules", schedObj)

            val tplArr = JSONArray()
            cfg.templates.forEach { t ->
                tplArr.put(
                    JSONObject().apply {
                        put("id", t.id)
                        put("title", t.title)
                        put("category", t.category)
                        put("voiceStyle", t.voiceStyle)
                        put("rateLabel", t.rateLabel)
                        put("text", t.text)
                    }
                )
            }
            root.put("templates", tplArr)

            val schArr = JSONArray()
            cfg.scheduledAnnouncements.forEach { s ->
                schArr.put(
                    JSONObject().apply {
                        put("id", s.id)
                        put("active", s.active)
                        put("title", s.title)
                        put("mode", s.mode)
                        put("date", s.date)
                        put("days", JSONArray(s.days))
                        put("time", s.time)
                        put("voiceStyle", s.voiceStyle)
                        put("rateLabel", s.rateLabel)
                        put("playJingle", s.playJingle)
                        put("text", s.text)
                    }
                )
            }
            root.put("scheduledAnnouncements", schArr)

            val spcArr = JSONArray()
            cfg.specialDays.forEach { sp ->
                spcArr.put(
                    JSONObject().apply {
                        put("id", sp.id)
                        put("active", sp.active)
                        put("builtin", sp.builtin)
                        put("title", sp.title)
                        put("dateMmDd", sp.dateMmDd)
                        put("recurring", sp.recurring)
                        put("category", sp.category)
                        put("time", sp.time)
                        put("voiceStyle", sp.voiceStyle)
                        put("rateLabel", sp.rateLabel)
                        put("playJingle", sp.playJingle)
                        put("text", sp.text)
                    }
                )
            }
            root.put("specialDays", spcArr)

            val histArr = JSONArray()
            cfg.history.forEach { h ->
                histArr.put(
                    JSONObject().apply {
                        put("date", h.date)
                        put("time", h.time)
                        put("title", h.title)
                    }
                )
            }
            root.put("history", histArr)
            return root
        }

        fun fromJson(root: JSONObject): AppConfig {
            val def = AppConfig()
            val tracks = root.optJSONArray("musicTracks")?.let { arr ->
                (0 until arr.length()).map { arr.getString(it) }
            } ?: def.musicTracks

            val bs = root.optJSONObject("bellSounds")?.let { o ->
                BellSoundSet(
                    studentMelody = o.optString("studentMelody", def.bellSounds.studentMelody),
                    teacherMelody = o.optString("teacherMelody", def.bellSounds.teacherMelody),
                    breakMelody = o.optString("breakMelody", def.bellSounds.breakMelody),
                    paydosMelody = o.optString("paydosMelody", def.bellSounds.paydosMelody),
                    studentAnonsEnabled = o.optBoolean("studentAnonsEnabled", def.bellSounds.studentAnonsEnabled),
                    studentAnonsAsset = o.optString("studentAnonsAsset", def.bellSounds.studentAnonsAsset),
                    teacherAnonsEnabled = o.optBoolean("teacherAnonsEnabled", def.bellSounds.teacherAnonsEnabled),
                    teacherAnonsAsset = o.optString("teacherAnonsAsset", def.bellSounds.teacherAnonsAsset),
                    breakAnonsEnabled = o.optBoolean("breakAnonsEnabled", def.bellSounds.breakAnonsEnabled),
                    breakAnonsAsset = o.optString("breakAnonsAsset", def.bellSounds.breakAnonsAsset),
                    paydosAnonsEnabled = o.optBoolean("paydosAnonsEnabled", def.bellSounds.paydosAnonsEnabled),
                    paydosAnonsAsset = o.optString("paydosAnonsAsset", def.bellSounds.paydosAnonsAsset),
                )
            } ?: def.bellSounds

            val cer = root.optJSONObject("ceremonies")?.let { o ->
                CeremonySounds(
                    istiklal = o.optString("istiklal", def.ceremonies.istiklal),
                    saygiIstiklal = o.optString("saygiIstiklal", def.ceremonies.saygiIstiklal),
                    saygi = o.optString("saygi", def.ceremonies.saygi),
                    siren = o.optString("siren", def.ceremonies.siren),
                )
            } ?: def.ceremonies

            val schedules = linkedMapOf<String, List<LessonRow>>()
            val schedObj = root.optJSONObject("schedules")
            DAYS_TR.forEach { day ->
                val arr = schedObj?.optJSONArray(day)
                if (arr != null) {
                    val rows = (0 until arr.length()).map { idx ->
                        val r = arr.getJSONObject(idx)
                        LessonRow(
                            lesson = r.optInt("lesson", idx + 1),
                            active = r.optBoolean("active", true),
                            student = r.optString("student", "08:28"),
                            teacher = r.optString("teacher", "08:30"),
                            end = r.optString("end", "09:10"),
                            isPaydos = r.optBoolean("isPaydos", false),
                        )
                    }
                    schedules[day] = rows
                } else {
                    schedules[day] = def.schedules[day].orEmpty()
                }
            }

            val templates = root.optJSONArray("templates")?.let { arr ->
                (0 until arr.length()).map { idx ->
                    val o = arr.getJSONObject(idx)
                    AnnouncementTemplate(
                        id = o.optString("id"),
                        title = o.optString("title"),
                        category = o.optString("category", "Genel"),
                        voiceStyle = o.optString("voiceStyle", VOICE_STYLES[0]),
                        rateLabel = o.optString("rateLabel", "Normal (0%)"),
                        text = o.optString("text"),
                    )
                }
            } ?: def.templates

            val scheduled = root.optJSONArray("scheduledAnnouncements")?.let { arr ->
                (0 until arr.length()).map { idx ->
                    val o = arr.getJSONObject(idx)
                    val daysArr = o.optJSONArray("days")
                    val days = if (daysArr != null) (0 until daysArr.length()).map { daysArr.getString(it) } else emptyList()
                    ScheduledAnnouncement(
                        id = o.optString("id"),
                        active = o.optBoolean("active", true),
                        title = o.optString("title"),
                        mode = o.optString("mode", "once"),
                        date = o.optString("date"),
                        days = days,
                        time = o.optString("time", "09:12"),
                        voiceStyle = o.optString("voiceStyle", VOICE_STYLES[0]),
                        rateLabel = o.optString("rateLabel", "Normal (0%)"),
                        playJingle = o.optBoolean("playJingle", true),
                        text = o.optString("text"),
                    )
                }
            } ?: def.scheduledAnnouncements

            val specialDays = root.optJSONArray("specialDays")?.let { arr ->
                (0 until arr.length()).map { idx ->
                    val o = arr.getJSONObject(idx)
                    SpecialDay(
                        id = o.optString("id"),
                        active = o.optBoolean("active", true),
                        builtin = o.optBoolean("builtin", false),
                        title = o.optString("title"),
                        dateMmDd = o.optString("dateMmDd"),
                        recurring = o.optBoolean("recurring", true),
                        category = o.optString("category", "Belirli Gün / Hafta"),
                        time = o.optString("time", "09:12"),
                        voiceStyle = o.optString("voiceStyle", VOICE_STYLES[0]),
                        rateLabel = o.optString("rateLabel", "Normal (0%)"),
                        playJingle = o.optBoolean("playJingle", true),
                        text = o.optString("text"),
                    )
                }
            } ?: def.specialDays

            val history = root.optJSONArray("history")?.let { arr ->
                (0 until arr.length()).map { idx ->
                    val o = arr.getJSONObject(idx)
                    HistoryItem(
                        date = o.optString("date"),
                        time = o.optString("time"),
                        title = o.optString("title"),
                    )
                }
            } ?: emptyList()

            return AppConfig(
                version = "1.3.0",
                schoolName = root.optString("schoolName", def.schoolName),
                darkTheme = root.optBoolean("darkTheme", def.darkTheme),
                systemPaused = root.optBoolean("systemPaused", def.systemPaused),
                weekendDisabled = root.optBoolean("weekendDisabled", def.weekendDisabled),
                bellVolume = root.optInt("bellVolume", def.bellVolume),
                musicVolume = root.optInt("musicVolume", def.musicVolume),
                ceremonyVolume = root.optInt("ceremonyVolume", def.ceremonyVolume),
                anonsVolume = root.optInt("anonsVolume", def.anonsVolume),
                breakMusicEnabled = root.optBoolean("breakMusicEnabled", def.breakMusicEnabled),
                breakMusicShuffle = root.optBoolean("breakMusicShuffle", def.breakMusicShuffle),
                stopMusicBeforeSec = root.optInt("stopMusicBeforeSec", def.stopMusicBeforeSec),
                musicTracks = tracks,
                bellSounds = bs,
                ceremonies = cer,
                defaultVoiceStyle = root.optString("defaultVoiceStyle", def.defaultVoiceStyle),
                defaultRateLabel = root.optString("defaultRateLabel", def.defaultRateLabel),
                playJingle = root.optBoolean("playJingle", def.playJingle),
                jinglePath = root.optString("jinglePath", def.jinglePath),
                specialDaysEnabled = root.optBoolean("specialDaysEnabled", def.specialDaysEnabled),
                schedules = schedules,
                templates = templates,
                scheduledAnnouncements = scheduled,
                specialDays = specialDays,
                history = history,
            )
        }
    }
}
