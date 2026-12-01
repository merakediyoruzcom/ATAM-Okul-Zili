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
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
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
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cinar.zil.data.AppConfig
import com.cinar.zil.data.DAYS_TR
import com.cinar.zil.data.LessonRow
import com.cinar.zil.data.generateDaySchedule
import com.cinar.zil.ui.theme.CinarBlue
import com.cinar.zil.ui.theme.CinarCyan
import com.cinar.zil.ui.theme.CinarPurple
import com.cinar.zil.ui.theme.CinarRed
import java.util.Calendar

@Composable
fun ScheduleScreen(
    cfg: AppConfig,
    onUpdateSchedule: (day: String, rows: List<LessonRow>) -> Unit,
    onCopyDayToWeekdays: (sourceDay: String) -> Unit,
    onApplyWizard: (targetDay: String, rows: List<LessonRow>, applyWeekdays: Boolean) -> Unit,
) {
    val defaultDayIdx = remember {
        val dow = Calendar.getInstance().get(Calendar.DAY_OF_WEEK)
        when (dow) {
            Calendar.MONDAY -> 0
            Calendar.TUESDAY -> 1
            Calendar.WEDNESDAY -> 2
            Calendar.THURSDAY -> 3
            Calendar.FRIDAY -> 4
            Calendar.SATURDAY -> 5
            else -> 6
        }
    }
    var selectedDay by remember { mutableStateOf(DAYS_TR[defaultDayIdx]) }
    var showWizard by remember { mutableStateOf(false) }

    val rows = cfg.schedules[selectedDay].orEmpty()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 12.dp, vertical = 8.dp),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            DAYS_TR.forEach { d ->
                FilterChip(
                    selected = selectedDay == d,
                    onClick = { selectedDay = d },
                    label = { Text(d, fontWeight = FontWeight.SemiBold) },
                )
            }
        }

        Spacer(Modifier.height(6.dp))

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Button(
                onClick = { showWizard = true },
                colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp),
            ) {
                Text("🪄 Oto Program", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
            Button(
                onClick = {
                    val updated = rows.map { it.copy(isPaydos = false) } + LessonRow(
                        lesson = rows.size + 1,
                        active = true,
                        student = "15:28",
                        teacher = "15:30",
                        end = "16:10",
                        isPaydos = true,
                    )
                    onUpdateSchedule(selectedDay, updated)
                },
                colors = ButtonDefaults.buttonColors(containerColor = CinarBlue, contentColor = Color.White),
                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp),
            ) {
                Text("➕ Ders Ekle", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
            Button(
                onClick = { onCopyDayToWeekdays(selectedDay) },
                colors = ButtonDefaults.buttonColors(containerColor = CinarCyan, contentColor = Color.White),
                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp),
            ) {
                Text("📋 Hafta İçine Kopyala", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
        }

        Spacer(Modifier.height(8.dp))

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(8.dp),
            contentPadding = PaddingValues(bottom = 16.dp),
        ) {
            itemsIndexed(rows, key = { idx, r -> "${selectedDay}_${idx}_${r.lesson}" }) { idx, row ->
                LessonRowCard(
                    row = row,
                    onChange = { updatedRow ->
                        val next = rows.toMutableList()
                        next[idx] = updatedRow
                        onUpdateSchedule(selectedDay, next)
                    },
                    onDelete = {
                        val next = rows.toMutableList().apply { removeAt(idx) }
                            .mapIndexed { i, item -> item.copy(lesson = i + 1) }
                        onUpdateSchedule(selectedDay, next)
                    },
                )
            }
        }
    }

    if (showWizard) {
        AutoScheduleDialog(
            onDismiss = { showWizard = false },
            onApply = { newRows, applyWeekdays ->
                onApplyWizard(selectedDay, newRows, applyWeekdays)
                showWizard = false
            },
        )
    }
}

@Composable
private fun LessonRowCard(
    row: LessonRow,
    onChange: (LessonRow) -> Unit,
    onDelete: () -> Unit,
) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Column(modifier = Modifier.padding(10.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Switch(
                        checked = row.active,
                        onCheckedChange = { onChange(row.copy(active = it)) },
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = "${row.lesson}. Ders",
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(
                        checked = row.isPaydos,
                        onCheckedChange = { onChange(row.copy(isPaydos = it)) },
                    )
                    Text("🏁 Paydos", fontSize = 12.sp)
                    Spacer(Modifier.width(4.dp))
                    TextButton(onClick = onDelete) {
                        Text("Sil", color = CinarRed, fontWeight = FontWeight.Bold)
                    }
                }
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                TimeMiniField(
                    label = "Öğrenci",
                    value = row.student,
                    modifier = Modifier.weight(1f),
                    onValueChange = { onChange(row.copy(student = it)) },
                )
                TimeMiniField(
                    label = "Öğretmen",
                    value = row.teacher,
                    modifier = Modifier.weight(1f),
                    onValueChange = { onChange(row.copy(teacher = it)) },
                )
                TimeMiniField(
                    label = if (row.isPaydos) "Okul Çıkış" else "Teneffüs",
                    value = row.end,
                    modifier = Modifier.weight(1f),
                    onValueChange = { onChange(row.copy(end = it)) },
                )
            }
        }
    }
}

@Composable
private fun TimeMiniField(
    label: String,
    value: String,
    modifier: Modifier = Modifier,
    onValueChange: (String) -> Unit,
) {
    OutlinedTextField(
        value = value,
        onValueChange = onValueChange,
        label = { Text(label, fontSize = 11.sp) },
        singleLine = true,
        textStyle = MaterialTheme.typography.bodyMedium.copy(
            fontFamily = FontFamily.Monospace,
            fontWeight = FontWeight.Bold,
        ),
        modifier = modifier,
    )
}

@Composable
private fun AutoScheduleDialog(
    onDismiss: () -> Unit,
    onApply: (List<LessonRow>, Boolean) -> Unit,
) {
    var firstTime by remember { mutableStateOf("08:28") }
    var countStr by remember { mutableStateOf("8") }
    var lessonStr by remember { mutableStateOf("40") }
    var breakStr by remember { mutableStateOf("10") }
    var prepStr by remember { mutableStateOf("2") }
    var lunchEnabled by remember { mutableStateOf(true) }
    var lunchAfterStr by remember { mutableStateOf("4") }
    var lunchMinStr by remember { mutableStateOf("45") }
    var applyWeekdays by remember { mutableStateOf(true) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("🪄 Hızlı Ders Çizelgesi Sihirbazı", fontWeight = FontWeight.Bold) },
        text = {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = firstTime,
                        onValueChange = { firstTime = it },
                        label = { Text("İlk Zil (SS:DD)") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                    OutlinedTextField(
                        value = countStr,
                        onValueChange = { countStr = it },
                        label = { Text("Ders Sayısı") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = lessonStr,
                        onValueChange = { lessonStr = it },
                        label = { Text("Ders (Dk)") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                    OutlinedTextField(
                        value = breakStr,
                        onValueChange = { breakStr = it },
                        label = { Text("Teneffüs (Dk)") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                }
                OutlinedTextField(
                    value = prepStr,
                    onValueChange = { prepStr = it },
                    label = { Text("Öğrenci–Öğretmen Arası (Dk)") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = lunchEnabled, onCheckedChange = { lunchEnabled = it })
                    Text("Öğle Arası Ekle", fontWeight = FontWeight.SemiBold)
                }
                if (lunchEnabled) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(
                            value = lunchAfterStr,
                            onValueChange = { lunchAfterStr = it },
                            label = { Text("Kaçıncı Dersten Sonra") },
                            singleLine = true,
                            modifier = Modifier.weight(1f),
                        )
                        OutlinedTextField(
                            value = lunchMinStr,
                            onValueChange = { lunchMinStr = it },
                            label = { Text("Süre (Dk)") },
                            singleLine = true,
                            modifier = Modifier.weight(1f),
                        )
                    }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = applyWeekdays, onCheckedChange = { applyWeekdays = it })
                    Text("Hafta içi tüm günlere uygula")
                }
            }
        },
        confirmButton = {
            Button(
                onClick = {
                    val cnt = (countStr.toIntOrNull() ?: 8).coerceIn(1, 16)
                    val les = (lessonStr.toIntOrNull() ?: 40).coerceIn(5, 180)
                    val brk = (breakStr.toIntOrNull() ?: 10).coerceIn(2, 120)
                    val prp = (prepStr.toIntOrNull() ?: 2).coerceIn(0, 15)
                    val lAfter = (lunchAfterStr.toIntOrNull() ?: 4).coerceIn(1, maxOf(1, cnt - 1))
                    val lMin = (lunchMinStr.toIntOrNull() ?: 45).coerceIn(10, 180)
                    val generated = generateDaySchedule(
                        firstStudentStr = firstTime,
                        lessonCount = cnt,
                        lessonMin = les,
                        breakMin = brk,
                        prepMin = prp,
                        lunchEnabled = lunchEnabled,
                        lunchAfterLesson = lAfter,
                        lunchMin = lMin,
                    )
                    onApply(generated, applyWeekdays)
                },
            ) {
                Text("Oluştur ve Uygula")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("İptal") }
        },
    )
}
