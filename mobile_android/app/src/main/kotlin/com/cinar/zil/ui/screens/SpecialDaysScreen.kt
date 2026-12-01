package com.cinar.zil.ui.screens

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cinar.zil.data.AppConfig
import com.cinar.zil.data.SPEECH_RATES
import com.cinar.zil.data.SPECIAL_CATEGORIES
import com.cinar.zil.data.SimpleDate
import com.cinar.zil.data.SpecialDay
import com.cinar.zil.data.SpecialDayCalendarHelper
import com.cinar.zil.data.VOICE_STYLES
import com.cinar.zil.data.parseHhMm
import com.cinar.zil.ui.theme.CinarCyan
import com.cinar.zil.ui.theme.CinarGreen
import com.cinar.zil.ui.theme.CinarPurple
import com.cinar.zil.ui.theme.CinarRed
import java.util.Calendar
import java.util.Locale
import java.util.UUID

@Composable
fun SpecialDaysScreen(
    cfg: AppConfig,
    onToggleEnabled: (Boolean) -> Unit,
    onSaveSpecialDays: (List<SpecialDay>) -> Unit,
    onPlayNow: (SpecialDay) -> Unit,
) {
    var selectedFilter by remember { mutableStateOf("Tümü") }
    var editing by remember { mutableStateOf<Pair<String?, SpecialDay>?>(null) }

    val today = SimpleDate.fromCalendar(Calendar.getInstance())
    val todays = SpecialDayCalendarHelper.getTodaysSpecialDays(cfg.specialDays, today, onlyActive = true)
    val nextSpc = SpecialDayCalendarHelper.getNextSpecialDay(cfg.specialDays, today)

    val sortedItems = remember(cfg.specialDays, selectedFilter) {
        val base = if (selectedFilter == "Tümü") {
            cfg.specialDays
        } else {
            cfg.specialDays.filter { it.category == selectedFilter }
        }
        base.sortedWith(
            compareBy(
                { SpecialDayCalendarHelper.resolveNextOccurrence(it, today) == null },
                { SpecialDayCalendarHelper.resolveNextOccurrence(it, today)?.let { occ -> today.daysUntil(occ) } ?: 99999 },
                { it.time },
            )
        )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 12.dp, vertical = 8.dp),
    ) {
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
                    Text("Özel Gün Otomatik Duyuru", fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                    Switch(checked = cfg.specialDaysEnabled, onCheckedChange = onToggleEnabled)
                }
                Spacer(Modifier.height(6.dp))
                val infoTxt = when {
                    todays.isNotEmpty() -> "🎉 BUGÜN: ${todays.joinToString(", ") { it.title }}"
                    nextSpc != null -> "📅 Sıradaki: ${nextSpc.third.title} (${nextSpc.first} gün kaldı)"
                    else -> "ℹ️ Yaklaşan aktif özel gün bulunmuyor."
                }
                Text(
                    text = infoTxt,
                    color = if (todays.isNotEmpty()) CinarGreen else CinarCyan,
                    fontWeight = FontWeight.Bold,
                    fontSize = 13.sp,
                )
            }
        }

        Spacer(Modifier.height(8.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Row(
                modifier = Modifier
                    .weight(1f)
                    .horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                (listOf("Tümü") + SPECIAL_CATEGORIES).forEach { cat ->
                    FilterChip(
                        selected = selectedFilter == cat,
                        onClick = { selectedFilter = cat },
                        label = { Text(cat, fontSize = 11.sp) },
                    )
                }
            }
            Button(
                onClick = {
                    editing = null to SpecialDay(
                        id = "spc_${UUID.randomUUID().toString().take(8)}",
                        active = true,
                        builtin = false,
                        title = "",
                        dateMmDd = today.toMmDd(),
                        recurring = true,
                        category = SPECIAL_CATEGORIES[3],
                        time = "09:12",
                        voiceStyle = cfg.defaultVoiceStyle,
                        rateLabel = cfg.defaultRateLabel,
                        playJingle = true,
                        text = "",
                    )
                },
                colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
            ) {
                Text("➕ Ekle", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
        }

        Spacer(Modifier.height(8.dp))

        LazyColumn(
            verticalArrangement = Arrangement.spacedBy(8.dp),
            contentPadding = PaddingValues(bottom = 16.dp),
        ) {
            items(sortedItems, key = { it.id }) { item ->
                val occ = SpecialDayCalendarHelper.resolveNextOccurrence(item, today)
                val isToday = (occ == today && item.active)
                Card(
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = if (isToday) Color(0xFF14532D) else MaterialTheme.colorScheme.surfaceVariant,
                    ),
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween,
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = (if (isToday) "🎉 BUGÜN • " else "") + item.title,
                                    fontWeight = FontWeight.Bold,
                                    style = MaterialTheme.typography.titleSmall,
                                )
                                Text(
                                    text = "📆 ${SpecialDayCalendarHelper.formatDateBadge(item)}  |  ⏰ ${item.time}  |  ${item.category}",
                                    fontSize = 11.sp,
                                    color = if (isToday) Color(0xFF86EFAC) else CinarCyan,
                                    fontWeight = FontWeight.SemiBold,
                                )
                            }
                            Switch(
                                checked = item.active,
                                onCheckedChange = { act ->
                                    val next = cfg.specialDays.map { if (it.id == item.id) it.copy(active = act) else it }
                                    onSaveSpecialDays(next)
                                },
                            )
                        }
                        Spacer(Modifier.height(4.dp))
                        Text(item.text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.height(8.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(
                                onClick = { onPlayNow(item) },
                                colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                            ) {
                                Text("📢 Şimdi Yayınla", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                            }
                            OutlinedButton(
                                onClick = { editing = item.id to item },
                                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                            ) {
                                Text("✏️ Düzenle", fontSize = 12.sp)
                            }
                            TextButton(
                                onClick = {
                                    onSaveSpecialDays(cfg.specialDays.filterNot { it.id == item.id })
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

    editing?.let { (editId, initial) ->
        SpecialDayEditorDialog(
            initial = initial,
            onDismiss = { editing = null },
            onSave = { saved ->
                val list = if (editId != null) {
                    cfg.specialDays.map { if (it.id == editId) saved else it }
                } else {
                    cfg.specialDays + saved
                }
                onSaveSpecialDays(list)
                editing = null
            },
        )
    }
}

@Composable
private fun SpecialDayEditorDialog(
    initial: SpecialDay,
    onDismiss: () -> Unit,
    onSave: (SpecialDay) -> Unit,
) {
    var title by remember { mutableStateOf(initial.title) }
    var category by remember { mutableStateOf(initial.category) }
    var recurring by remember { mutableStateOf(initial.recurring) }
    var dateVal by remember { mutableStateOf(initial.dateMmDd) }
    var timeVal by remember { mutableStateOf(initial.time) }
    var voice by remember { mutableStateOf(initial.voiceStyle) }
    var rate by remember { mutableStateOf(initial.rateLabel) }
    var playJingle by remember { mutableStateOf(initial.playJingle) }
    var text by remember { mutableStateOf(initial.text) }
    var err by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("🎉 Özel Gün Duyurusu", fontWeight = FontWeight.Bold) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Özel Gün Adı") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                SimpleDropdownField("Kategori", category, SPECIAL_CATEGORIES, Modifier.fillMaxWidth()) { category = it }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Switch(checked = recurring, onCheckedChange = { recurring = it })
                    Text(if (recurring) "  Her Yıl Tekrarla (AA-GG)" else "  Tek Seferlik (YYYY-AA-GG)", fontSize = 12.sp)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = dateVal,
                        onValueChange = { dateVal = it },
                        label = { Text(if (recurring) "Tarih (AA-GG)" else "Tarih (YYYY-AA-GG)") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                    OutlinedTextField(
                        value = timeVal,
                        onValueChange = { timeVal = it },
                        label = { Text("Saat (SS:DD)") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                }
                SimpleDropdownField("Ses", voice, VOICE_STYLES, Modifier.fillMaxWidth()) { voice = it }
                SimpleDropdownField("Hız", rate, SPEECH_RATES.map { it.first }, Modifier.fillMaxWidth()) { rate = it }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = playJingle, onCheckedChange = { playJingle = it })
                    Text("Ding-Dong Çal", fontSize = 12.sp)
                }
                OutlinedTextField(value = text, onValueChange = { text = it }, label = { Text("Duyuru Metni") }, minLines = 4, modifier = Modifier.fillMaxWidth())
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
                    if (parseHhMm(timeVal) == null) {
                        err = "Saat SS:DD biçiminde olmalıdır."
                        return@Button
                    }
                    val normalizedDate = if (recurring) {
                        val parts = dateVal.trim().split("-")
                        val m = parts.getOrNull(0)?.toIntOrNull()
                        val d = parts.getOrNull(1)?.toIntOrNull()
                        if (parts.size != 2 || m == null || d == null || SimpleDate.createValid(2024, m, d) == null) {
                            err = "Tarih AA-GG biçiminde olmalıdır (örn: 04-23)."
                            return@Button
                        }
                        String.format(Locale.US, "%02d-%02d", m, d)
                    } else {
                        val parsed = SimpleDate.parseIso(dateVal)
                        if (parsed == null) {
                            err = "Tam tarih YYYY-AA-GG biçiminde olmalıdır."
                            return@Button
                        }
                        parsed.toIso()
                    }
                    onSave(
                        initial.copy(
                            title = title.trim(),
                            category = category,
                            recurring = recurring,
                            dateMmDd = normalizedDate,
                            time = timeVal.trim(),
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
