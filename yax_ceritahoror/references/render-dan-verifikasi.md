# Render & Verifikasi — yax_ceritahoror

Baca panduan ini sebelum menyusun skrip render dan mengekspor MP4 final.

## 1. Cek Lingkungan Kerja (Windows PowerShell 5.1)

```powershell
ffmpeg -version
ffprobe -version
python -c "import PIL, numpy; print('PIL+numpy ok')"
# Opsional cek hardware encoder Intel (QSV / MediaFoundation)
ffmpeg -hide_banner -v error -f lavfi -i "color=c=black:s=1920x1080:r=30:d=0.5" -pix_fmt nv12 -c:v h264_qsv -global_quality 22 -f null -; "QSV=$LASTEXITCODE"
```

Catatan penting untuk workstation Windows:
- Gunakan sintaks PowerShell (`;` alih-alih `&&`) dan cek `$LASTEXITCODE`.
- Saat membaca file JSON hasil skrip/PowerShell di Python, buka dengan `encoding="utf-8-sig"` agar UTF-8 BOM tidak memicu `JSONDecodeError`.
- Saat menjalankan `subprocess.run(..., text=True)` terhadap `ffmpeg`/`ffprobe` atau encoder Windows, selalu sertakan `encoding="utf-8", errors="replace"` agar karakter driver tidak menyebabkan `UnicodeDecodeError`.
- Font sistem Windows berada di `C:\Windows\Fonts`. Ukur lebar teks memakai `ImageFont.getbbox()` sebelum menggambar judul episode/bumper agar teks tidak pernah terpotong.

## 2. Pipeline Render Video Panjang (Hemat Disk, Cepat, & Deterministik)

Untuk video horor panjang (10–35+ menit / puluhan ribu frame), **jangan menyimpan puluhan ribu PNG ke disk** dan **jangan merender seluruh frame gambar cerita lewat loop NumPy/Pillow single-thread** jika tersedia jalur filter FFmpeg. Gunakan strategi hibrida berikut:

### A. Pembagian Beban Kerja (65% Filter FFmpeg + 35% Python Rawvideo Pipe)
1. **Segmen Gambar Cerita (±65% durasi) → Filter Native FFmpeg:**
   - Proses *slow zoom/pan* bebas *jitter* (`scale` resolusi tinggi + `zoompan` pada kanvas 2× atau `scale`+`crop` dinamis berbasis `t`), `vignette=PI/4`, *grain* (`noise=alls=5:allf=t+u`), *flicker* (`eq`), `fade`, dan *overlay* kabut/siluet transparan langsung di FFmpeg (multithreaded C) lalu encode ke segmen MP4. Saat memakai `-loop 1` untuk gambar/overlay, **selalu sertakan `-framerate 30` sebelum `-i`** (dan hindari `shortest=1` yang bisa memotong 1–2 frame jika input default ke 25 fps).
   - Menghindari perhitungan array `float32` `1920×1080` berulang di Python dapat memangkas waktu render segmen gambar cerita **3×–10× lebih cepat**.
2. **Segmen Animasi 2D Siluet Kode, Bumper Tokoh, & Judul Episode (±35% durasi) → Python Pipe Ringan:**
   - Fungsi Python `render_frame(t)` menghitung visual secara deterministik pada `t = frame_idx / 30.0` (pakai *seed* tetap), lalu menyerahkan *vignette*, *grain* (`noise`), dan `fade` ke filter FFmpeg (atau pra-komputasi mask sekali di awal).
   - **Wajib optimasi pra-komputasi:** Hitung seluruh grid koordinat (`np.mgrid`), *vignette mask*, *backdrop* statis, dan *seamless fog tile* (pakai fungsi periodik agar bebas garis sambungan saat `np.roll`) **satu kali sebelum loop frame** — jangan di dalam fungsi per-frame.
   - Pipe byte RGB24 langsung ke stdin FFmpeg:
     `-f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i -`
3. **Normalisasi seluruh klip video host sebelum concat:**
   - Transcode klip host ke spesifikasi identik sebelum digabung:
     `1920×1080` (scale + pad/crop tanpa distorsi), `30 fps` CFR (`-r 30`), pixel format seragam (`nv12` untuk QSV/MFT atau `yuv420p` untuk `libx264`), audio `48000 Hz` stereo (`-ar 48000 -ac 2`).
   - Langkah ini wajib agar tidak terjadi VFR (*variable frame rate*) atau desync audio saat penggabungan.
4. **Gabungkan segmen visual + master audio:**
   - Susun urutan `01–14` + bumper + transisi judul episode via FFmpeg `concat` demuxer/filter, lalu mux dengan master audio hasil mixing.

### B. Prioritas Video Encoder (Hardware Intel → Fallback CPU)
Pilih encoder pertama yang lolos uji lingkungan pada perangkat:

1. **Utama — Intel Quick Sync Video (`h264_qsv`, disarankan untuk CPU Intel dengan iGPU):**
   ```powershell
   -pix_fmt nv12 -c:v h264_qsv -preset medium -global_quality 22
   ```
   *(Gunakan `-preset fast` bila butuh lebih cepat, atau tambahkan `-look_ahead 1` untuk efisiensi bitrate lebih baik. `nv12` tetap berformat H.264 8-bit 4:2:0 standar untuk YouTube.)*
2. **Cadangan Hardware Windows (`h264_mf`, via Media Foundation):**
   ```powershell
   -pix_fmt nv12 -c:v h264_mf -hw_encoding true -rate_control quality -quality 80
   ```
3. **Fallback Software CPU (`libx264`):**
   ```powershell
   -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 18
   ```
   *(Gunakan `-preset medium` hanya pada video pendek/demo saat ukuran dan detail menjadi prioritas utama; untuk video panjang > 10 menit tanpa akselerasi hardware, `-preset veryfast` atau `-crf 20` menjaga waktu render tetap wajar.)*

## 3. Pengukuran Audio & Timeline Presisi

Ukur semua file di `voiceover/` dengan `ffprobe`:

```powershell
ffprobe -v error -show_entries format=duration -of csv=p=0 "<file>"
```

Deteksi jeda kalimat di setiap file VO untuk memetakan waktu scene dan titik aman SFX:

```powershell
ffmpeg -i "<vo_file>" -af silencedetect=noise=-35dB:d=0.25 -f null -
```

Jika tersedia alat *forced alignment* / ASR lokal (mis. `faster-whisper`), gunakan untuk timing presisi per paragraf. Jika tidak ada, distribusikan waktu antar batas jeda secara proporsional terhadap jumlah kata per paragraf/scene dan catat di laporan bahwa timing scene berbasis jeda audio.

## 4. Mixing Audio Multi-Track (`48 kHz` Stereo)

Catatan: seluruh MP3 bawaan di `Musik Latar Belakang Free Copyright` bersampel **44.100 Hz**, sehingga wajib di-resample ke **48.000 Hz** stereo saat membangun trek master:
1. **`master_dialog.wav` (48 kHz stereo):** Tempatkan seluruh file VO narator dan audio asli klip host tepat pada timestamp timeline masing-masing (padding senyap di sela bumper/transisi episode).
2. **`master_sfx.wav` (48 kHz stereo):** Tempatkan SFX (`Thunder Crack.mp3`, petikan ambience) tepat di bumper, transisi episode, dan jeda kalimat yang tidak berbenturan dengan suara narator/host.
3. **`master_bgm.wav` (48 kHz stereo):** Susun track BGM dengan *looping* dan *crossfade* antar babak sesuai intensitas cerita (turunkan/senyapkan pada rentang timestamp segmen klip host *full-screen*).
4. **Ducking & Final Mix:**
   - Lakukan *sidechain ducking* `master_bgm.wav` menggunakan `master_dialog.wav` sebagai pemicu (`sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300`).
   - Gabungkan `ducked_bgm + master_dialog + master_sfx` (pada FFmpeg 7.0+ gunakan `amix=inputs=3:normalize=0`; pada FFmpeg 6.x kompensasi `volume=3`), tutup dengan `alimiter=limit=0.95` dan *fade-out* halus di akhir.
   - Mux dengan video final memakai encoder terpilih di Bagian 2B (contoh QSV: `-pix_fmt nv12 -c:v h264_qsv -preset medium -global_quality 22 -r 30 -frames:v $FRAMES -c:a aac -b:a 192k -ar 48000 -ac 2 -t $DUR -movflags +faststart`). Jika seluruh segmen video hasil `concat` sudah ter-encode seragam (`1920×1080`, `30 fps` CFR, profil H.264 sama), Anda dapat memakai `-c:v copy` saat muxing final agar tidak perlu re-encode ulang. (Pada fallback `libx264` untuk file sangat panjang, CRF boleh dinaikkan wajar ke `20–21` tanpa menurunkan resolusi maupun `30 fps`).

## 5. Verifikasi Wajib File MP4 Final

Jalankan seluruh pemeriksaan berikut terhadap file MP4 final di folder output proyek:

```powershell
# 1. Metadata container & stream
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,sample_rate,channels,nb_frames -of default=nw=1 output.mp4

# 2. Hitung jumlah frame video aktual (harus tepat == DUR * 30)
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 output.mp4

# 3. Deteksi frame hitam tak disengaja, frame beku, keheningan panjang, & puncak volume
ffmpeg -i output.mp4 -vf blackdetect=d=0.4:pix_th=0.05 -an -f null -
ffmpeg -i output.mp4 -vf freezedetect=n=-60dB:d=2.0 -an -f null -
ffmpeg -i output.mp4 -af silencedetect=noise=-50dB:d=1.0 -vn -f null -
ffmpeg -i output.mp4 -af volumedetect -vn -f null -
```

Target kelulusan:
- `width = 1920`, `height = 1080`, `r_frame_rate = 30/1`, `avg_frame_rate = 30/1`
- `nb_read_frames == DUR * 30` dan durasi aktual cocok dengan `DUR`
- Codec `h264` + `aac` (`48000 Hz`, stereo)
- Tidak ada frame hitam/beku tak disengaja di luar transisi gelap singkat yang direncanakan
- `max_volume < 0.0 dB` (bebas clipping)
- Inspeksi visual sampel frame (awal, bumper tokoh, setiap transisi judul episode, segmen host, animasi siluet kode, dan akhir) memastikan teks judul terbaca rapi dan tidak ada aset terpotong.
