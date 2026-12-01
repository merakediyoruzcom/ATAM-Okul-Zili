package com.cinar.zil.ui.screens

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Tab
import androidx.compose.material3.TabRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cinar.zil.data.AnnouncementTemplate
import com.cinar.zil.data.AppConfig
import com.cinar.zil.data.DAYS_TR
import com.cinar.zil.data.SPEECH_RATES
import com.cinar.zil.data.ScheduledAnnouncement
import com.cinar.zil.data.SimpleDate
import com.cinar.zil.data.TEMPLATE_CATEGORIES
import com.cinar.zil.data.VOICE_STYLES
import com.cinar.zil.data.parseHhMm
import com.cinar.zil.ui.theme.CinarCyan
import com.cinar.zil.ui.theme.CinarGreen
import com.cinar.zil.ui.theme.CinarPurple
import com.cinar.zil.ui.theme.CinarRed
import java.util.Calendar
import java.util.UUID

@Composable
fun AnonsScreen(
    cfg: AppConfig,
    onSpeakNow: (text: String, voiceStyle: String, rateLabel: String, playJingle: Boolean, label: String) -> Unit,
    onStopAll: () -> Unit,
    onSaveTtsPrefs: (voiceStyle: String, rateLabel: String, playJingle: Boolean, volume: Int) -> Unit,
    onSaveTemplates: (List<AnnouncementTemplate>) -> Unit,
    onSaveScheduled: (List<ScheduledAnnouncement>) -> Unit,
) {
    var subTab by remember { mutableIntStateOf(0) }
    var liveText by remember {
        mutableStateOf("Sevgili öğrencilerimiz ve değerli öğretmenlerimiz, lütfen okul bahçesindeki tören alanında sıraya geçelim.")
    }
    var selectedVoice by remember(cfg.defaultVoiceStyle) { mutableStateOf(cfg.defaultVoiceStyle) }
    var selectedRate by remember(cfg.defaultRateLabel) { mutableStateOf(cfg.defaultRateLabel) }
    var playJingle by remember(cfg.playJingle) { mutableStateOf(cfg.playJingle) }
    var anonsVol by remember(cfg.anonsVolume) { mutableStateOf(cfg.anonsVolume.toFloat()) }

    var editingTemplate by remember { mutableStateOf<Pair<Int?, AnnouncementTemplate>?>(null) }
    var editingScheduled by remember { mutableStateOf<Pair<Int?, ScheduledAnnouncement>?>(null) }

    Column(modifier = Modifier.fillMaxSize()) {
        TabRow(selectedTabIndex = subTab) {
            Tab(selected = subTab == 0, onClick = { subTab = 0 }, text = { Text("🗣️ Anlık") })
            Tab(selected = subTab == 1, onClick = { subTab = 1 }, text = { Text("📋 Şablonlar") })
            Tab(selected = subTab == 2, onClick = { subTab = 2 }, text = { Text("⏰ Zamanlı") })
        }

        when (subTab) {
            0 -> Column(
                modifier = Modifier
                    .fillMaxSize()
                    .verticalScroll(rememberScrollState())
                    .padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Card(
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                ) {
                    Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            SimpleDropdownField(
                                label = "Ses Tonu",
                                value = selectedVoice,
                                options = VOICE_STYLES,
                                modifier = Modifier.weight(1.4f),
                                onSelect = {
                                    selectedVoice = it
                                    onSaveTtsPrefs(it, selectedRate, playJingle, anonsVol.toInt())
                                },
                            )
                            SimpleDropdownField(
                                label = "Hız",
                                value = selectedRate,
                                options = SPEECH_RATES.map { it.first },
                                modifier = Modifier.weight(1f),
                                onSelect = {
                                    selectedRate = it
                                    onSaveTtsPrefs(selectedVoice, it, playJingle, anonsVol.toInt())
                                },
                            )
                        }

                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Checkbox(
                                checked = playJingle,
                                onCheckedChange = {
                                    playJingle = it
                                    onSaveTtsPrefs(selectedVoice, selectedRate, it, anonsVol.toInt())
                                },
                            )
                            Text("🔔 Anons öncesi Ding-Dong giriş melodisi çal", fontWeight = FontWeight.SemiBold)
                        }

                        Text("🔊 Anons Ses Seviyesi: %${anonsVol.toInt()}", fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                        Slider(
                            value = anonsVol,
                            onValueChange = { anonsVol = it },
                            onValueChangeFinished = {
                                onSaveTtsPrefs(selectedVoice, selectedRate, playJingle, anonsVol.toInt())
                            },
                            valueRange = 0f..100f,
                        )
                    }
                }

                OutlinedTextField(
                    value = liveText,
                    onValueChange = { liveText = it },
                    label = { Text("🎙️ Okunacak Anons Metni") },
                    minLines = 5,
                    maxLines = 8,
                    modifier = Modifier.fillMaxWidth(),
                )

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Button(
                        onClick = {
                            val clean = liveText.trim()
                            if (clean.isNotEmpty()) {
                                val lbl = if (clean.length > 36) clean.take(36) + "..." else clean
                                onSpeakNow(clean, selectedVoice, selectedRate, playJingle, lbl)
                            }
                        },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                        modifier = Modifier.weight(1.5f).height(46.dp),
                    ) {
                        Text("📢 Şimdi Anons Yap", fontWeight = FontWeight.Bold)
                    }
                    Button(
                        onClick = onStopAll,
                        colors = ButtonDefaults.buttonColors(containerColor = CinarRed, contentColor = Color.White),
                        modifier = Modifier.weight(0.8f).height(46.dp),
                    ) {
                        Text("⏹ Durdur", fontWeight = FontWeight.Bold)
                    }
                }

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    OutlinedButton(
                        onClick = {
                            editingTemplate = null to AnnouncementTemplate(
                                id = "tpl_${UUID.randomUUID().toString().take(8)}",
                                title = "",
                                category = "Genel",
                                voiceStyle = selectedVoice,
                                rateLabel = selectedRate,
                                text = liveText,
                            )
                        },
                        modifier = Modifier.weight(1f),
                    ) {
                        Text("💾 Şablon Olarak Kaydet")
                    }
                    OutlinedButton(
                        onClick = { liveText = "" },
                        modifier = Modifier.weight(0.6f),
                    ) {
                        Text("🧹 Temizle")
                    }
                }
            }

            1 -> Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(12.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("Hazır Okul Duyuruları", fontWeight = FontWeight.Bold)
                    Button(
                        onClick = {
                            editingTemplate = null to AnnouncementTemplate(
                                id = "tpl_${UUID.randomUUID().toString().take(8)}",
                                title = "",
                                category = TEMPLATE_CATEGORIES[0],
                                voiceStyle = selectedVoice,
                                rateLabel = selectedRate,
                                text = "",
                            )
                        },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                    ) {
                        Text("➕ Şablon Ekle", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                }
                Spacer(Modifier.height(8.dp))
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                    contentPadding = PaddingValues(bottom = 16.dp),
                ) {
                    itemsIndexed(cfg.templates, key = { _, it -> it.id }) { idx, tpl ->
                        Card(
                            shape = RoundedCornerShape(12.dp),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                Text(
                                    text = "[${tpl.category}] ${tpl.title}",
                                    fontWeight = FontWeight.Bold,
                                    style = MaterialTheme.typography.titleSmall,
                                )
                                Spacer(Modifier.height(4.dp))
                                Text(
                                    text = tpl.text,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                                Spacer(Modifier.height(8.dp))
                                Row(
                                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                                ) {
                                    Button(
                                        onClick = {
                                            onSpeakNow(tpl.text, tpl.voiceStyle, tpl.rateLabel, playJingle, tpl.title)
                                        },
                                        colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                                        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                                    ) {
                                        Text("📢 Anons Et", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                    }
                                    Button(
                                        onClick = {
                                            liveText = tpl.text
                                            selectedVoice = tpl.voiceStyle
                                            selectedRate = tpl.rateLabel
                                            subTab = 0
                                        },
                                        colors = ButtonDefaults.buttonColors(containerColor = CinarCyan, contentColor = Color.White),
                                        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                                    ) {
                                        Text("📝 Editöre Al", fontSize = 12.sp)
                                    }
                                    OutlinedButton(
                                        onClick = { editingTemplate = idx to tpl },
                                        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                                    ) {
                                        Text("✏️ Düzenle", fontSize = 12.sp)
                                    }
                                    TextButton(
                                        onClick = {
                                            val next = cfg.templates.toMutableList().apply { removeAt(idx) }
                                            onSaveTemplates(next)
                                        },
                                    ) {
                                        Text("Sil", color = CinarRed, fontSize = 12.sp)
                                    }
                                }
                            }
                        }
                    }
                }
            }

            else -> Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(12.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("Otomatik Zamanlı Anonslar", fontWeight = FontWeight.Bold)
                    Button(
                        onClick = {
                            val todayIso = SimpleDate.fromCalendar(Calendar.getInstance()).toIso()
                            editingScheduled = null to ScheduledAnnouncement(
                                id = "sch_${UUID.randomUUID().toString().take(8)}",
                                active = true,
                                title = "",
                                mode = "once",
                                date = todayIso,
                                days = DAYS_TR.take(5),
                                time = "09:12",
                                voiceStyle = selectedVoice,
                                rateLabel = selectedRate,
                                playJingle = true,
                                text = "",
                            )
                        },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                    ) {
                        Text("➕ Zamanlı Ekle", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                }
                Spacer(Modifier.height(8.dp))
                if (cfg.scheduledAnnouncements.isEmpty()) {
                    Text(
                        text = "Henüz zamanlı anons tanımlanmadı. Sağ üstten tek seferlik veya haftalık otomatik anons kurabilirsiniz.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(16.dp),
                    )
                } else {
                    LazyColumn(
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        contentPadding = PaddingValues(bottom = 16.dp),
                    ) {
                        itemsIndexed(cfg.scheduledAnnouncements, key = { _, it -> it.id }) { idx, item ->
                            val whenText = if (item.mode == "weekly") {
                                "🔁 ${item.days.joinToString(", ") { it.take(3) }} • ${item.time}"
                            } else {
                                "📅 ${item.date} • ${item.time}"
                            }
                            Card(
                                shape = RoundedCornerShape(12.dp),
                                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                            ) {
                                Column(modifier = Modifier.padding(12.dp)) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                    ) {
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(item.title, fontWeight = FontWeight.Bold)
                                            Text(whenText, fontSize = 12.sp, color = CinarCyan, fontWeight = FontWeight.SemiBold)
                                        }
                                        Switch(
                                            checked = item.active,
                                            onCheckedChange = { act ->
                                                val next = cfg.scheduledAnnouncements.toMutableList()
                                                next[idx] = item.copy(active = act)
                                                onSaveScheduled(next)
                                            },
                                        )
                                    }
                                    Spacer(Modifier.height(4.dp))
                                    Text(item.text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    Spacer(Modifier.height(8.dp))
                                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                        Button(
                                            onClick = {
                                                onSpeakNow(item.text, item.voiceStyle, item.rateLabel, item.playJingle, item.title)
                                            },
                                            colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                                            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                                        ) {
                                            Text("▶ Test Et", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                        }
                                        OutlinedButton(
                                            onClick = { editingScheduled = idx to item },
                                            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                                        ) {
                                            Text("✏️ Düzenle", fontSize = 12.sp)
                                        }
                                        TextButton(
                                            onClick = {
                                                val next = cfg.scheduledAnnouncements.toMutableList().apply { removeAt(idx) }
                                                onSaveScheduled(next)
                                            },
                                        ) {
                                            Text("Sil", color = CinarRed, fontSize = 12.sp)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    editingTemplate?.let { (idx, initial) ->
        TemplateEditorDialog(
            initial = initial,
            onDismiss = { editingTemplate = null },
            onSave = { saved ->
                val list = cfg.templates.toMutableList()
                if (idx != null && idx in list.indices) {
                    list[idx] = saved
                } else {
                    list.add(0, saved)
                }
                onSaveTemplates(list)
                editingTemplate = null
            },
        )
    }

    editingScheduled?.let { (idx, initial) ->
        ScheduledAnonsEditorDialog(
            initial = initial,
            onDismiss = { editingScheduled = null },
            onSave = { saved ->
                val list = cfg.scheduledAnnouncements.toMutableList()
                if (idx != null && idx in list.indices) {
                    list[idx] = saved
                } else {
                    list.add(saved)
                }
                onSaveScheduled(list)
                editingScheduled = null
            },
        )
    }
}

@Composable
fun SimpleDropdownField(
    label: String,
    value: String,
    options: List<String>,
    modifier: Modifier = Modifier,
    onSelect: (String) -> Unit,
) {
    var expanded by remember { mutableStateOf(false) }
    Box(modifier = modifier) {
        OutlinedButton(
            onClick = { expanded = true },
            modifier = Modifier.fillMaxWidth(),
            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp),
        ) {
            Text("$label: $value", fontSize = 11.sp, maxLines = 1)
        }
        DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            options.forEach { opt ->
                DropdownMenuItem(
                    text = { Text(opt) },
                    onClick = {
                        onSelect(opt)
                        expanded = false
                    },
                )
            }
        }
    }
}

@Composable
private fun TemplateEditorDialog(
    initial: AnnouncementTemplate,
    onDismiss: () -> Unit,
    onSave: (AnnouncementTemplate) -> Unit,
) {
    var title by remember { mutableStateOf(initial.title) }
    var category by remember { mutableStateOf(initial.category) }
    var voice by remember { mutableStateOf(initial.voiceStyle) }
    var rate by remember { mutableStateOf(initial.rateLabel) }
    var text by remember { mutableStateOf(initial.text) }
    var err by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("📋 Anons Şablonu", fontWeight = FontWeight.Bold) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Başlık") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                SimpleDropdownField("Kategori", category, TEMPLATE_CATEGORIES, Modifier.fillMaxWidth()) { category = it }
                SimpleDropdownField("Ses", voice, VOICE_STYLES, Modifier.fillMaxWidth()) { voice = it }
                SimpleDropdownField("Hız", rate, SPEECH_RATES.map { it.first }, Modifier.fillMaxWidth()) { rate = it }
                OutlinedTextField(value = text, onValueChange = { text = it }, label = { Text("Anons Metni") }, minLines = 4, modifier = Modifier.fillMaxWidth())
                if (err.isNotEmpty()) Text(err, color = CinarRed, fontSize = 12.sp)
            }
        },
        confirmButton = {
            Button(
                onClick = {
                    if (title.isBlank() || text.isBlank()) {
                        err = "Başlık ve metin zorunludur."
                    } else {
                        onSave(initial.copy(title = title.trim(), category = category, voiceStyle = voice, rateLabel = rate, text = text.trim()))
                    }
                },
            ) { Text("Kaydet") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("İptal") } },
    )
}

@Composable
private fun ScheduledAnonsEditorDialog(
    initial: ScheduledAnnouncement,
    onDismiss: () -> Unit,
    onSave: (ScheduledAnnouncement) -> Unit,
) {
    var title by remember { mutableStateOf(initial.title) }
    var mode by remember { mutableStateOf(initial.mode) }
    var date by remember { mutableStateOf(initial.date) }
    var days by remember { mutableStateOf(initial.days.toSet()) }
    var time by remember { mutableStateOf(initial.time) }
    var voice by remember { mutableStateOf(initial.voiceStyle) }
    var rate by remember { mutableStateOf(initial.rateLabel) }
    var playJingle by remember { mutableStateOf(initial.playJingle) }
    var text by remember { mutableStateOf(initial.text) }
    var err by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("⏰ Zamanlı Anons Planla", fontWeight = FontWeight.Bold) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Başlık") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                OutlinedTextField(value = time, onValueChange = { time = it }, label = { Text("Saat (SS:DD)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                Row(verticalAlignment = Alignment.CenterVertically) {
                    RadioButton(selected = mode == "once", onClick = { mode = "once" })
                    Text("Tek Seferlik", fontSize = 12.sp)
                    Spacer(Modifier.width(8.dp))
                    RadioButton(selected = mode == "weekly", onClick = { mode = "weekly" })
                    Text("Haftalık", fontSize = 12.sp)
                }
                if (mode == "once") {
                    OutlinedTextField(value = date, onValueChange = { date = it }, label = { Text("Tarih (YYYY-AA-GG)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                } else {
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        DAYS_TR.forEach { d ->
                            val sel = d in days
                            FilterChip(
                                selected = sel,
                                onClick = { days = if (sel) days - d else days + d },
                                label = { Text(d.take(3), fontSize = 11.sp) },
                            )
                        }
                    }
                }
                SimpleDropdownField("Ses", voice, VOICE_STYLES, Modifier.fillMaxWidth()) { voice = it }
                SimpleDropdownField("Hız", rate, SPEECH_RATES.map { it.first }, Modifier.fillMaxWidth()) { rate = it }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = playJingle, onCheckedChange = { playJingle = it })
                    Text("Ding-Dong Çal", fontSize = 12.sp)
                }
                OutlinedTextField(value = text, onValueChange = { text = it }, label = { Text("Anons Metni") }, minLines = 3, modifier = Modifier.fillMaxWidth())
                if (err.isNotEmpty()) Text(err, color = CinarRed, fontSize = 12.sp)
            }
        },
        confirmButton = {
            Button(
                onClick = {
                    if (title.isBlank() || text.isBlank()) {
                        err = "Başlık ve metin zorunludur."
                        return@Button
                    }
                    if (parseHhMm(time) == null) {
                        err = "Saat SS:DD biçiminde olmalıdır."
                        return@Button
                    }
                    if (mode == "once" && SimpleDate.parseIso(date) == null) {
                        err = "Tarih YYYY-AA-GG biçiminde olmalıdır."
                        return@Button
                    }
                    if (mode == "weekly" && days.isEmpty()) {
                        err = "En az bir gün seçiniz."
                        return@Button
                    }
                    onSave(
                        initial.copy(
                            title = title.trim(),
                            mode = mode,
                            date = date.trim(),
                            days = DAYS_TR.filter { it in days },
                            time = time.trim(),
                            voiceStyle = voice,
                            rateLabel = rate,
                            playJingle = playJingle,
                            text = text.trim(),
                        )
                    )
                },
            ) { Text("Kaydet") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("İptal") } },
    )
}
