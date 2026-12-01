package com.cinar.zil.ui.screens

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
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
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
import com.cinar.zil.data.BellSoundSet
import com.cinar.zil.ui.theme.CinarBlue
import com.cinar.zil.ui.theme.CinarCyan
import com.cinar.zil.ui.theme.CinarGreen
import com.cinar.zil.ui.theme.CinarPurple
import com.cinar.zil.ui.theme.CinarRed

@Composable
fun MusicScreen(
    cfg: AppConfig,
    isMusicPlaying: Boolean,
    isMusicPaused: Boolean,
    displayNameOf: (String) -> String,
    onToggleBreakMusic: (Boolean) -> Unit,
    onToggleShuffle: (Boolean) -> Unit,
    onChangeMusicVol: (Int) -> Unit,
    onStartMusic: (String?) -> Unit,
    onPauseOrResume: () -> Unit,
    onStopMusic: () -> Unit,
    onPickMusicTracks: () -> Unit,
    onRemoveTrack: (Int) -> Unit,
) {
    var vol by remember(cfg.musicVolume) { mutableStateOf(cfg.musicVolume.toFloat()) }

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
                    Text("Teneffüste Otomatik Müzik", fontWeight = FontWeight.Bold)
                    Switch(checked = cfg.breakMusicEnabled, onCheckedChange = onToggleBreakMusic)
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("Karışık (Shuffle) Çal", fontSize = 13.sp)
                    Switch(checked = cfg.breakMusicShuffle, onCheckedChange = onToggleShuffle)
                }
                Text("🎵 Müzik Ses Seviyesi: %${vol.toInt()}", fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                Slider(
                    value = vol,
                    onValueChange = {
                        vol = it
                        onChangeMusicVol(it.toInt())
                    },
                    valueRange = 0f..100f,
                )
            }
        }

        Spacer(Modifier.height(8.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Button(
                onClick = { onStartMusic(null) },
                colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                modifier = Modifier.weight(1.2f),
                contentPadding = PaddingValues(horizontal = 8.dp, vertical = 10.dp),
            ) {
                Text("▶ Başlat", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
            Button(
                onClick = onPauseOrResume,
                colors = ButtonDefaults.buttonColors(containerColor = CinarBlue, contentColor = Color.White),
                modifier = Modifier.weight(1f),
                contentPadding = PaddingValues(horizontal = 8.dp, vertical = 10.dp),
            ) {
                Text(if (isMusicPaused) "▶ Devam" else "⏸ Duraklat", fontSize = 12.sp)
            }
            Button(
                onClick = onStopMusic,
                colors = ButtonDefaults.buttonColors(containerColor = CinarRed, contentColor = Color.White),
                modifier = Modifier.weight(0.9f),
                contentPadding = PaddingValues(horizontal = 8.dp, vertical = 10.dp),
            ) {
                Text("⏹ Dur", fontSize = 12.sp)
            }
            Button(
                onClick = onPickMusicTracks,
                colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                modifier = Modifier.weight(1f),
                contentPadding = PaddingValues(horizontal = 8.dp, vertical = 10.dp),
            ) {
                Text("➕ Ekle", fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
        }

        Spacer(Modifier.height(8.dp))
        Text(
            text = "🎶 Çalma Listesi (${cfg.musicTracks.size} Parça) — Öğretmen zilinden ${cfg.stopMusicBeforeSec} sn önce susar",
            fontWeight = FontWeight.Bold,
            fontSize = 12.sp,
            color = CinarCyan,
        )
        Spacer(Modifier.height(6.dp))

        LazyColumn(
            verticalArrangement = Arrangement.spacedBy(6.dp),
            contentPadding = PaddingValues(bottom = 16.dp),
        ) {
            itemsIndexed(cfg.musicTracks) { idx, path ->
                Card(
                    shape = RoundedCornerShape(10.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 10.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(
                            text = "${idx + 1}. ${displayNameOf(path)}",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.weight(1f),
                        )
                        Button(
                            onClick = { onStartMusic(path) },
                            colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp),
                        ) {
                            Text("▶", fontSize = 12.sp)
                        }
                        TextButton(onClick = { onRemoveTrack(idx) }) {
                            Text("Sil", color = CinarRed, fontSize = 12.sp)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun CeremonyAndSoundsScreen(
    cfg: AppConfig,
    displayNameOf: (String) -> String,
    onTriggerBell: (kind: String, title: String) -> Unit,
    onPlayCeremony: (source: String, title: String, loop: Boolean) -> Unit,
    onStopAll: () -> Unit,
    onChangeBellVolume: (Int) -> Unit,
    onChangeCeremonyVolume: (Int) -> Unit,
    onUpdateBellSounds: (BellSoundSet) -> Unit,
    onPickMelodyFile: (bellKind: String) -> Unit,
) {
    var bellVol by remember(cfg.bellVolume) { mutableStateOf(cfg.bellVolume.toFloat()) }
    var cerVol by remember(cfg.ceremonyVolume) { mutableStateOf(cfg.ceremonyVolume.toFloat()) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 12.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("🔔 Manuel Hemen Zil Çal", fontWeight = FontWeight.Bold)
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        onClick = { onTriggerBell("student", "🎒 Öğrenci Zili") },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarBlue, contentColor = Color.White),
                        modifier = Modifier.weight(1f),
                    ) { Text("🎒 Öğrenci", fontSize = 12.sp, fontWeight = FontWeight.Bold) }
                    Button(
                        onClick = { onTriggerBell("teacher", "👨‍🏫 Öğretmen Zili") },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarCyan, contentColor = Color.White),
                        modifier = Modifier.weight(1f),
                    ) { Text("👨‍🏫 Öğretmen", fontSize = 12.sp, fontWeight = FontWeight.Bold) }
                }
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        onClick = { onTriggerBell("break", "☕ Teneffüs Zili") },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                        modifier = Modifier.weight(1f),
                    ) { Text("☕ Teneffüs", fontSize = 12.sp, fontWeight = FontWeight.Bold) }
                    Button(
                        onClick = { onTriggerBell("paydos", "🏁 Paydos Zili") },
                        colors = ButtonDefaults.buttonColors(containerColor = CinarPurple, contentColor = Color.White),
                        modifier = Modifier.weight(1f),
                    ) { Text("🏁 Paydos", fontSize = 12.sp, fontWeight = FontWeight.Bold) }
                }
            }
        }

        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("🇹🇷 Tören, Marş ve Acil Siren", fontWeight = FontWeight.Bold)
                Text("🎖️ Tören Ses Seviyesi: %${cerVol.toInt()}", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                Slider(
                    value = cerVol,
                    onValueChange = {
                        cerVol = it
                        onChangeCeremonyVolume(it.toInt())
                    },
                    valueRange = 0f..100f,
                )
                val ceremonies = listOf(
                    Triple("🇹🇷 İstiklal Marşı", cfg.ceremonies.istiklal, false) to CinarRed,
                    Triple("🕯️ 1 Dk Saygı + İstiklal", cfg.ceremonies.saygiIstiklal, false) to Color(0xFF334155),
                    Triple("🎺 Yalnızca Saygı (Ti)", cfg.ceremonies.saygi, false) to Color(0xFF475569),
                    Triple("🚨 Acil Durum Sireni", cfg.ceremonies.siren, true) to Color(0xFFB91C1C),
                )
                ceremonies.forEach { (info, col) ->
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Button(
                            onClick = { onPlayCeremony(info.second, info.first, info.third) },
                            colors = ButtonDefaults.buttonColors(containerColor = col, contentColor = Color.White),
                            modifier = Modifier.weight(1f),
                        ) { Text(info.first, fontSize = 12.sp, fontWeight = FontWeight.Bold) }
                        OutlinedButton(onClick = onStopAll) { Text("⏹", fontSize = 12.sp) }
                    }
                }
            }
        }

        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("🎶 Zil Melodileri ve Zil Sonrası Anons", fontWeight = FontWeight.Bold)
                Text("🔔 Zil Ses Seviyesi: %${bellVol.toInt()}", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                Slider(
                    value = bellVol,
                    onValueChange = {
                        bellVol = it
                        onChangeBellVolume(it.toInt())
                    },
                    valueRange = 0f..100f,
                )

                val bs = cfg.bellSounds
                BellConfigItem(
                    title = "🎒 Öğrenci Giriş Zili",
                    melodyName = displayNameOf(bs.studentMelody),
                    anonsEnabled = bs.studentAnonsEnabled,
                    onToggleAnons = { onUpdateBellSounds(bs.copy(studentAnonsEnabled = it)) },
                    onPickMelody = { onPickMelodyFile("student") },
                )
                BellConfigItem(
                    title = "👨‍🏫 Öğretmen Ders Zili",
                    melodyName = displayNameOf(bs.teacherMelody),
                    anonsEnabled = bs.teacherAnonsEnabled,
                    onToggleAnons = { onUpdateBellSounds(bs.copy(teacherAnonsEnabled = it)) },
                    onPickMelody = { onPickMelodyFile("teacher") },
                )
                BellConfigItem(
                    title = "☕ Teneffüs Zili",
                    melodyName = displayNameOf(bs.breakMelody),
                    anonsEnabled = bs.breakAnonsEnabled,
                    onToggleAnons = { onUpdateBellSounds(bs.copy(breakAnonsEnabled = it)) },
                    onPickMelody = { onPickMelodyFile("break") },
                )
                BellConfigItem(
                    title = "🏁 Okul Çıkışı (Paydos)",
                    melodyName = displayNameOf(bs.paydosMelody),
                    anonsEnabled = bs.paydosAnonsEnabled,
                    onToggleAnons = { onUpdateBellSounds(bs.copy(paydosAnonsEnabled = it)) },
                    onPickMelody = { onPickMelodyFile("paydos") },
                )
            }
        }
        Spacer(Modifier.height(12.dp))
    }
}

@Composable
private fun BellConfigItem(
    title: String,
    melodyName: String,
    anonsEnabled: Boolean,
    onToggleAnons: (Boolean) -> Unit,
    onPickMelody: () -> Unit,
) {
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(title, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                Text("Melodi: $melodyName", fontSize = 11.sp, color = CinarCyan)
            }
            OutlinedButton(
                onClick = onPickMelody,
                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp),
            ) {
                Text("📂 Seç", fontSize = 11.sp)
            }
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Text("Zil sonrası hazır Türkçe anons çalsın", fontSize = 12.sp)
            Switch(checked = anonsEnabled, onCheckedChange = onToggleAnons)
        }
    }
}

@Composable
fun SettingsScreen(
    cfg: AppConfig,
    onSaveGeneral: (schoolName: String, weekendDisabled: Boolean, darkTheme: Boolean) -> Unit,
    onClearHistory: () -> Unit,
) {
    var schoolName by remember(cfg.schoolName) { mutableStateOf(cfg.schoolName) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 12.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("⚙️ Genel Ayarlar", fontWeight = FontWeight.Bold)
                OutlinedTextField(
                    value = schoolName,
                    onValueChange = { schoolName = it },
                    label = { Text("🏫 Okul / Kurum Adı") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Button(
                    onClick = {
                        onSaveGeneral(
                            schoolName.trim().ifEmpty { "Çınar Okul Zil Otomasyonu" },
                            cfg.weekendDisabled,
                            cfg.darkTheme,
                        )
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = CinarGreen, contentColor = Color.White),
                ) {
                    Text("💾 Okul Adını Kaydet", fontWeight = FontWeight.Bold)
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("Cumartesi ve Pazar zilleri kapalı", fontSize = 13.sp)
                    Switch(
                        checked = cfg.weekendDisabled,
                        onCheckedChange = { onSaveGeneral(schoolName, it, cfg.darkTheme) },
                    )
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("Karanlık Tema (Dark Mode)", fontSize = 13.sp)
                    Switch(
                        checked = cfg.darkTheme,
                        onCheckedChange = { onSaveGeneral(schoolName, cfg.weekendDisabled, it) },
                    )
                }
            }
        }

        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("🕓 Son Çalan Ziller ve Anonslar", fontWeight = FontWeight.Bold)
                    TextButton(onClick = onClearHistory) {
                        Text("Temizle", color = CinarRed, fontSize = 12.sp)
                    }
                }
                if (cfg.history.isEmpty()) {
                    Text("Henüz kayıt bulunmuyor.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                } else {
                    cfg.history.take(30).forEach { h ->
                        Text(
                            text = "[${h.date} ${h.time}] ${h.title}",
                            fontFamily = FontFamily.Monospace,
                            fontSize = 11.sp,
                        )
                    }
                }
            }
        }

        Card(
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        ) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("📌 Çınar Zil & Müzik Otomasyonu v1.3.0 (Android)", fontWeight = FontWeight.Bold)
                Text(
                    text = "• Bağımsız Mobil Çalışma: Bilgisayara gerek kalmadan telefon/tabletten AUX veya Bluetooth ile okul amfisine bağlanarak çalışır.\n" +
                        "• Arka Plan Ön Plan Servisi: Ekran kilitlendiğinde bile ders zilleri, zamanlı anonslar ve özel gün duyuruları çalar.\n" +
                        "• Çevrimdışı Türkçe TTS & Ding-Dong: Yazılan duyuruları doğrudan Türkçe seslendirir, 16 MEB özel günü hazır gelir.",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(12.dp))
    }
}
