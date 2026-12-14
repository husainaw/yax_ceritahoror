---
name: yax_ceritahoror
description: >-
  Studio produksi video storytelling horor panjang YouTube 16:9 (1920x1080, 30 fps CFR, H.264 + AAC 48 kHz)
  berbasis paket aset horor dan output naskah/media `long-story-and-prompt-generator` (urutan VO 01–14 dan klip video host).
  Memadukan ±65% gambar cerita sinematik (gerak kamera pelan + atmosfer horor) dengan ±35% animasi 2D siluet horor
  buatan kode yang terinspirasi referensi siluet lokal, tanpa subtitle narasi (teks hanya pada bumper tokoh dan judul episode),
  lengkap dengan BGM ducking, SFX jeda/transisi, dan verifikasi `ffprobe`/`ffmpeg`. Gunakan saat user meminta membuat atau
  me-render video cerita horor panjang dari aset proyek (`voiceover/`, `media/`, atau `FREE ASET ANTIGRAVITY`). Jangan gunakan
  untuk video explainer/promo/logo umum (`motion-director`) maupun workflow 2.5D Shuimo/Doodle/Remotion (`yaxstudio`).
---

# yax_ceritahoror — Produksi Video Storytelling Horor Panjang

Skill mandiri ini mengubah paket aset proyek cerita horor (`voiceover` + `media` hasil `long-story-and-prompt-generator`) bersama koleksi BGM/SFX dan referensi gaya siluet di `FREE ASET ANTIGRAVITY` menjadi **video MP4 final siap tayang di YouTube (16:9 Landscape, Full HD 1080p, 30 fps CFR)**.

Seluruh komunikasi dengan user menggunakan **Bahasa Indonesia**.

---

## 1. Spesifikasi Wajib & Konsistensi

| Parameter | Nilai Terkunci |
|---|---|
| Format & Orientasi | Long video **16:9 Landscape**, `1920×1080` (Full HD 1080p) |
| Frame Rate & Frame | `30 fps` Constant Frame Rate (CFR), tepat `DUR × 30` frame |
| Codec & Container | `H.264` (**prioritas Hardware Encode Intel `h264_mf` / `h264_qsv`**, fallback `libx264`, `yuv420p`-kompatibel) + `AAC` `48000 Hz` stereo, MP4 (`-movflags +faststart`) |
| Pipeline Filter | **Hibrida:** filter C native FFmpeg (`scale`/`crop`, `vignette`, `noise`, `overlay`, `fade`) untuk gambar cerita + generator Python ringan khusus animasi 2D siluet |
| Proporsi Visual | ±**65%** gambar cerita bergerak + ±**35%** animasi 2D siluet horor buatan kode |
| Mode Teks / Subtitle | **Tanpa subtitle narasi.** Teks hanya muncul di *bumper* tokoh dan *motion graphic* judul episode |
| Durasi Total (`DUR`) | Mengikuti total durasi audio VO + klip host asli + bumper + transisi episode + jeda napas terencana, dibulatkan ke atas ke detik penuh |

> **Aturan Rasio Video Referensi:** Video di folder `Referensi Animasi Motion Horor` berbentuk portrait (`720×1280` / `600×900`). Ambil **gaya visual, palet warna, kontras siluet, tekstur, dan atmosfernya saja** — seluruh komposisi **wajib diadaptasi ke 1920×1080 landscape**.

---

## 2. Alur Kerja Produksi

Ikuti tahapan berikut secara berurutan:

### Tahap 1 — Validasi Folder Proyek & Kelengkapan Aset
Periksa apakah `[FOLDER_PROYEK]` sudah memiliki aset berikut (bila user baru punya naskah/ide, arahkan atau jalankan alur `long-story-and-prompt-generator` terlebih dahulu):
1. **Folder `voiceover/` (atau setara):** File audio VO narator dan klip video host berurutan (`01` s.d. `14` atau sesuai jumlah episode naskah).
2. **Folder `media/` (atau setara):**
   - Gambar *face reference* tokoh (`[namatokoh].png`) untuk bumper perkenalan karakter.
   - Gambar *hook* (`[PREFIKS]_EP01_HOOK`) — dan opsional **1 klip Video Hook bergerak (5–6 detik)** hasil *image-to-video* bila tersedia.
   - Gambar scene bernomor (`[PREFIKS]_EPxx_Pxx_Sx`) sesuai hasil `long-story-and-prompt-generator`.
3. **Aset Bawaan Paket Horor** (lihat path & pemetaan lengkap di [references/katalog-aset.md](./references/katalog-aset.md)):
   - Koleksi BGM & SFX (`Musik Latar Belakang Free Copyright`).
   - Referensi gaya siluet (`Referensi Animasi Motion Horor`).

**Aturan aset kurang / tidak lengkap:**
- Bila ada gambar scene yang kurang lengkap atau tidak sesuai dengan naskah/prompt, **abaikan gambar bermasalah tersebut** dan isi bagian kosongnya dengan **animasi 2D siluet horor buatan kode** yang relevan dengan adegan.
- Bila file VO atau klip host tidak ada/rusak, berhenti dan laporkan ke user (jangan mengarang atau mempercepat audio).

### Tahap 2 — Analisis Audio, Struktur `01–14`, & Kunci Timeline (`DUR`)
1. Ukur durasi asli **seluruh** file di `voiceover/` (baik MP3/WAV narator maupun MP4 klip host ber-audio asli) memakai `ffprobe`.
2. Deteksi jeda antar kalimat di tiap file VO dengan `ffmpeg -af silencedetect` untuk memetakan perpindahan scene (`[PREFIKS]_EPxx_Pxx_Sx`) dan titik aman penempatan SFX jeda.
3. Tetapkan durasi tetap elemen struktural:
   - **Bumper Perkenalan Karakter** sebelum Episode 1 (`[namatokoh].png` + teks nama/peran + SFX horor, mis. 4–6 detik).
   - **Motion Graphic Judul Episode** di setiap pergantian episode (Episode 1 → 2, 2 → 3, dst., mis. 2,5–3 detik).
4. Hitung total durasi video:
   > `DUR = ceil(jumlah seluruh durasi VO + klip host + bumper + transisi judul episode + jeda napas terencana)`
   > `FRAMES = DUR × 30`
5. Susun rencana timeline internal dari `00:00` sampai `DUR` yang memetakan: segmen VO/host, aset gambar atau animasi siluet kode (menjaga rasio ±65/35), gerakan kamera, efek atmosferik, transisi, track BGM aktif, dan SFX.

### Tahap 3 — Arahan Visual, Opsi Gaya Siluet, & Audio
Baca [references/panduan-visual.md](./references/panduan-visual.md) dan [references/katalog-aset.md](./references/katalog-aset.md) sebelum menulis skrip render.

**Opsi Pilihan Gaya Visual (bila user memilih saat intake/brief; tanpa pilihan, gunakan default otomatis dan sebutkan di ringkasan):**
- **Preset Shot Siluet 2D (`scripts/siluet_engine.py`):**
  1. `auto_variasi` *(Default)* — Memadukan ke-5 tipe shot di bawah secara bergantian mengikuti babak & *color script*.
  2. `doorway_threshold` — Bingkai pintu cahaya merah terbuka + siluet menjulang (Ref 1 & 2).
  3. `closeup_eyes_mist` — *Extreme close-up* mata putih menyala + rambut melintas di kabut monokrom (Ref 3).
  4. `cast_shadow` — Bayangan tak wajar memanjang di dinding bergaris/bertekstur + *rim light*.
  5. `flashlight_window` — Siluet tersorot kerucut senter atau kilatan petir di balik jendela/kelambu.
  6. `hand_prop_detail` — Siluet tangan ber-rig sendi meraih properti (pintu/sisir/lilin) + *head-snap*.
- **Tekstur Kontur Siluet:** `charcoal_boil` *(Default — tepi arang gritty + subtle line boil 8–12 fps)* atau `smooth` *(vektor halus tanpa boil)*.
- **Video Hook Pembuka (`5–6 dtk`):** Pakai klip video hook di `media/` bila tersedia, atau otomatis pakai foto `[PREFIKS]_EP01_HOOK` + gerak kamera FFmpeg.

Aturan visual & audio:
- **Gambar Cerita (±65% — Dunia Nyata):** Dilarang dibiarkan statis seperti slideshow. Wajib diberi gerak kamera pelan (*slow zoom/pan/drift*) + efek horor atmosferik (vignette gelap, kabut bergerak, partikel debu, flicker cahaya halus). Jika ada klip *Video Hook* (5–6 dtk), tampilkan di pembuka `01` setelah dinormalisasi ke `1920×1080` `30 fps` CFR.
- **Animasi 2D Siluet (±35% — Teror, Entitas, & Kilas Balik):** Gunakan modul [scripts/siluet_engine.py](./scripts/siluet_engine.py) (atau generator deterministik setara) dengan *2D joint rigging*, *rim light*, lapisan *foreground parallax*, serta *color script* bertahap (malam lembap → kabut monokrom → merah darah-hitam di klimaks). Dapat tampil sebagai segmen tersendiri maupun *sprite overlay* RGBA di atas gambar cerita via FFmpeg.
- **Klip Video Host:** Ditampilkan *full-screen* (`1920×1080`, dinormalisasi `30 fps` CFR, `yuv420p`, `48000 Hz` stereo) dengan audio aslinya tetap utuh.
- **Tanpa Subtitle:** Jangan menampilkan subtitle atau *kinetic typography* untuk isi narasi.
- **Audio Mix:**
  - Suara VO narator dan audio asli host wajib paling jelas dan dominan.
  - BGM dari [references/katalog-aset.md](./references/katalog-aset.md) di-loop dan di-*crossfade* mengikuti intensitas adegan (mis. `Heaven and Hell - Jeremy Blake (untuk puncak).mp3` untuk babak klimaks), dengan *sidechain ducking* otomatis saat narator bicara dan diturunkan/dijeda saat host bicara.
  - Resample semua MP3 sumber (`44.100 Hz`) ke `48.000 Hz` stereo saat mixing.
  - SFX ditempatkan di jeda kalimat, bumper, dan transisi agar tidak *overlapping* mengganggu artikulasi suara.

### Tahap 4 — Render Deterministik (Intel Hardware Encode) & Verifikasi Kualitas
Ikuti prosedur lengkap di [references/render-dan-verifikasi.md](./references/render-dan-verifikasi.md):
1. Deteksi hardware encoder yang tersedia di workstation (**Intel Quick Sync via `h264_mf -hw_encoding true` atau `h264_qsv`**) sebelum render, dengan fallback otomatis ke `libx264` bila hardware encode tidak tersedia.
2. Terapkan **pipeline hibrida** per segmen agar render video panjang tetap cepat dan hemat disk:
   - **Segmen gambar cerita (~65%) & bumper/title card:** gerakkan kamera (*slow zoom/pan*), *vignette*, *grain*, *fog overlay*, dan *fade* langsung lewat **filter native FFmpeg** menuju encoder Intel.
   - **Segmen animasi 2D siluet (~35%):** render lapisan vektor siluet ringan di Python dan pipe `rawvideo` ke FFmpeg agar *vignette*, *grain*, dan *hardware encode* dikerjakan FFmpeg.
3. Simpan MP4 final ke folder output di dalam `[FOLDER_PROYEK]`.
4. Wajib jalankan verifikasi langsung pada file MP4 final:
   - `ffprobe`: cek durasi aktual (`≈ DUR`), jumlah frame terbaca (`nb_read_frames == DUR × 30`), `r_frame_rate == avg_frame_rate == 30/1`, resolusi `1920×1080`, codec `h264` + `aac` (`48000 Hz` stereo).
   - `ffmpeg`: cek `blackdetect`, `freezedetect`, `silencedetect`, dan `volumedetect` (`max_volume < 0.0 dB`).
   - Ekstrak frame sampel di awal, bumper, perpindahan episode, segmen host, animasi siluet, dan akhir untuk inspeksi visual langsung.
5. *(Opsional)* Hanya jika user meminta pemecahan file karena batas ukuran unggah platform, pecah MP4 final menjadi file `.part` dan sertakan perintah penggabungannya di Command Prompt (`copy /b ...`).

---

## 3. Format Laporan Serah Terima

Sampaikan ringkasan padat berisi:
1. **Path file MP4 final** di folder output proyek.
2. **Hasil verifikasi aktual (`ffprobe`/`ffmpeg`)**: durasi aktual, jumlah frame, resolusi, fps, codec video/audio, dan `max_volume`.
3. **Ringkasan komposisi visual & aset**: porsi gambar cerita vs. animasi siluet buatan kode, gambar yang diabaikan/diganti siluet (jika ada), serta daftar BGM/SFX yang dipakai.
4. **Pengingat atribusi wajib:** Bila `Deep Horrors - Kevin MacLeod.mp3` digunakan dalam mix, cantumkan teks atribusi **CC BY 4.0 (Kevin MacLeod — incompetech.com)** siap salin untuk deskripsi YouTube.

## Kejujuran Teknis
- Jangan menyatakan video selesai sebelum MP4 final benar-benar ter-render dan diverifikasi `ffprobe`.
- Jangan mengeklaim durasi atau jumlah frame tanpa membaca output `ffprobe` dari file MP4 hasil ekspor.
- Selalu jujur membedakan gambar cerita milik user dengan segmen/overlay animasi 2D siluet yang dibuat lewat kode.
