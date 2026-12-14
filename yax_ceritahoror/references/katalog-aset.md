# Katalog Aset Bawaan — yax_ceritahoror

Lokasi root paket aset lokal pada workstation ini:
`d:\BISMILLAH KONTEN\FREE ASET ANTIGRAVITY-20261207T151554Z-1-001\FREE ASET ANTIGRAVITY`

*(Jika user menyalin folder aset ke dalam `[FOLDER_PROYEK]`, prioritaskan salinan di dalam `[FOLDER_PROYEK]` terlebih dahulu.)*

---

## 1. Musik Latar Belakang & SFX (`Musik Latar Belakang Free Copyright`)

Semua file bersumber MP3 `44.100 Hz` (`320 kbps`, kecuali `Thunder Crack.mp3` `326 kbps`). Selalu resample ke `48.000 Hz` stereo saat mixing.

| Nama File | Durasi | Peran & Suasana Disarankan | Catatan Lisensi |
|---|---|---|---|
| `Maestro Tlakaelel - Jesse Gallagher.mp3` | 15m 15s (914,94 dtk) | BGM utama naratif panjang, mistis tenang, membangun atmosfer awal–tengah | Bebas atribusi di paket |
| `AETHER - Density & Time.mp3` | 8m 47s (526,98 dtk) | BGM gelap atmosferik, cocok untuk misteri investigasi & malam sunyi | Bebas atribusi di paket |
| `Hostile Planet - Quincas Moreira.mp3` | 6m 45s (404,59 dtk) | BGM tegang/mengancam, cocok untuk eskalasi konflik babak 2 | Bebas atribusi di paket |
| `Voices in My Head - Quincas Moreira.mp3` | 4m 55s (294,52 dtk) | BGM psikologis/paranoia, cocok untuk adegan bisikan, halusinasi, atau pengungkapan | Bebas atribusi di paket |
| `Heaven and Hell - Jeremy Blake (untuk puncak).mp3` | 4m 25s (265,46 dtk) | **BGM babak puncak / klimaks** dan konfrontasi utama | Bebas atribusi di paket |
| `Anxious - Sextile.mp3` | 3m 57s (237,23 dtk) | BGM cemas berdetak, cocok untuk adegan pengejaran, ketergesaan, atau cliffhanger | Bebas atribusi di paket |
| `Deep Horrors - Kevin MacLeod.mp3` | 2m 57s (176,88 dtk) | BGM horor klasik mencekam, cocok untuk teror supernatural/entitas | **WAJIB CC BY 4.0:** ingatkan user mencantumkan kredit *Kevin MacLeod — incompetech.com* di deskripsi YouTube |
| `Thunderstorm - Long.mp3` | 3m 19s (198,76 dtk) | Ambience hujan & badai panjang (bisa dilayer pelan di bawah BGM atau saat adegan malam hujan) | Bebas atribusi di paket |
| `Thunder Crack.mp3` | 3,43 dtk | **SFX** dentuman petir tajam untuk bumper tokoh, *jumpscare* halus, atau transisi episode | Bebas atribusi di paket |

### Panduan Penempatan Track per Babak (Default)
- **Hook & Babak 1 (Intro & Misteri Awal):** `Maestro Tlakaelel` atau `AETHER` (dipadukan `Thunderstorm - Long` pelan bila latar malam/hujan).
- **Bumper Tokoh & Transisi Episode:** Aksen singkat `Thunder Crack.mp3` (atau fade cepat dari ambience) tanpa menutupi suara narator.
- **Babak 2 (Eskalasi & Kecurigaan):** Crossfade ke `Anxious`, `Hostile Planet`, atau `Deep Horrors`.
- **Babak 3 (Twist & Klimaks):** Crossfade ke `Voices in My Head` atau `Heaven and Hell - Jeremy Blake (untuk puncak).mp3`, lalu turunkan kembali ke track tenang di **Penutup Narator**.
- **Segmen Klip Video Host:** Turunkan drastis atau jeda BGM agar suara asli host bersih.

---

## 2. Referensi Gaya Animasi Siluet (`Referensi Animasi Motion Horor`)

| File | Spesifikasi Asli | Ciri Visual Utama untuk Diadaptasi ke `1920×1080` |
|---|---|---|
| `Referensi Style Animasi Horor (1).mp4` | `720×1280`, 30 fps, 5,23 dtk | Siluet hitam pekat bermata oranye/putih menyala menghadap pintu cahaya merah menyala berisi bayangan figur lain; kontras tinggi hitam–merah dengan tekstur lantai kasar. |
| `Referensi Style Animasi Horor (2).mp4` | `600×900`, 24 fps, 10,00 dtk | Latar merah tua bergaris horizontal bertekstur *grain* gelap dengan siluet tokoh hitam dan aksen putih minimal yang kontras (kerah/mata). |
| `Referensi Style Animasi Horor (3).mp4` | `720×1280`, ~23,97 fps, 15,63 dtk | Siluet hitam figur berambut panjang dengan dua titik mata putih menyala di tengah kabut/vignette monokrom abu-hitam. |

---

## 3. Peta Input dari `long-story-and-prompt-generator`

Saat membaca `[FOLDER_PROYEK]`, petakan file sesuai konvensi penamaan `long-story-and-prompt-generator`:
- `voiceover/`: `01` s.d. `14` (VO narator untuk Hook, Episode 1–9, Penutup Narator; klip video host *full-screen* untuk Host Intro `02`, Host Jeda Tengah `07`, dan Host Outro `14`, atau sesuai jumlah episode pada naskah).
- `media/`:
  - `[namatokoh].png` → *face reference* (dipakai untuk bumper pengenalan karakter sebelum Episode 1).
  - `[PREFIKS]_EP01_HOOK` → visual pembuka segmen Hook.
  - `[PREFIKS]_EPxx_Pxx_Sx` → gambar scene per paragraf dan shot (dibagi sesuai jumlah kata/jeda di tiap episode).
