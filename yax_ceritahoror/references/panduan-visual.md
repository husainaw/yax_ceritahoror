# Panduan Visual & Audio — yax_ceritahoror

Dokumen ini menjadi acuan kreatif untuk menjaga konsistensi atmosfer horor 16:9 dari awal hingga akhir video.

## 1. Adaptasi Gaya Referensi Portrait ke Landscape `1920×1080`

Tiga video referensi di `Referensi Animasi Motion Horor` berbentuk portrait (`720×1280` dan `600×900`). **Jangan memaksa output menjadi portrait dan jangan membuat pillarbox kosong.** Terjemahkan bahasanya ke *widescreen* `1920×1080`:
- **Referensi 1 (Siluet hitam + bingkai pintu merah menyala + mata bercahaya):** Gunakan untuk adegan penampakan/pintu/ambang ruangan. Di `1920×1080`, tempatkan pintu/celah cahaya merah di sepertiga tengah atau kiri/kanan (*rule of thirds*), sementara sisi samping diisi ruang gelap bertekstur, dinding retak, bayangan memanjang, dan kabut bergerak.
- **Referensi 2 (Latar merah tua bergaris horizontal + siluet bertekstur *grain* + aksen putih kontras):** Cocok untuk adegan ketegangan psikologis, konfrontasi antar tokoh, atau kilas balik mencurigakan. Di `1920×1080`, manfaatkan format lebar untuk memosisikan beberapa siluet berjarak (kedalaman depan–belakang) dengan *film grain* halus dan rim light putih/merah.
- **Referensi 3 (Siluet figur di tengah kabut monokrom + dua titik mata putih menyala):** Cocok untuk momen kemunculan entitas, bisikan, atau transisi mencekam. Di `1920×1080`, buat kabut berlapis bergerak horizontal dengan *parallax* dan sorot cahaya menyebar dari belakang siluet.

**Larangan:** Jangan menyalin adegan referensi *shot-by-shot*, posisi persis, atau urutan geraknya.

## 2. Keseimbangan 65% Gambar Cerita + 35% Animasi 2D Siluet (Pemetaan Psikologis)

Jangan membagi foto dan siluet secara acak; gunakan keduanya sesuai fungsi psikologis adegan:
- **65% Gambar Cerita (Dunia Nyata):** Dipakai untuk adegan keseharian, interaksi antar tokoh, ekspresi takut, serta latar tempat lokal Indonesia agar cerita terasa nyata dan *relatable*.
- **35% Animasi 2D Siluet Kode (Dunia Teror & Kilas Balik):** Dipakai khusus untuk kemunculan entitas/sosok, mimpi buruk, bisikan, kilas balik kutukan/kejadian masa lalu, dan transisi antar babak. Sosok hantu dalam bentuk siluet gelap bermata menyala lebih konsisten dan mencekam daripada foto AI hantu yang rawan berubah-ubah wajahnya.

### Gambar Cerita (±65%) & Video Hook Opsional
Setiap gambar scene (`[PREFIKS]_EPxx_Pxx_Sx`) dan hook (`[PREFIKS]_EP01_HOOK`) wajib terasa hidup:
- **Video Hook Pembuka (opsional, 5–6 detik):** Jika proyek menyediakan klip video *image-to-video* untuk `[PREFIKS]_EP01_HOOK`, tampilkan di 5–6 detik pertama (dinormalisasi ke `1920×1080`, `30 fps` CFR) untuk mendongkrak *retention* awal. Jika tidak ada, gunakan gambar `[PREFIKS]_EP01_HOOK` dengan gerak kamera FFmpeg.
- **Gerak kamera pelan:** Kombinasikan *slow push-in* (scale `1.00 → 1.08`), *slow pull-out*, atau *pan/drift* horizontal/diagonal dengan easing halus (`ease_in_out`), jangan konstan kaku.
- **Lapisan atmosferik:** Vignette gelap bernapas di tepi frame, kabut/asap tipis transparan, partikel debu melayang, serta *flicker* cahaya lampu/obor halus pada momen tegang.
- **Perlindungan objek:** Jaga rasio aspek gambar (crop rapi ke `1920×1080` tanpa *stretching*), pastikan wajah tokoh tidak terpotong di tepi frame.

### Animasi 2D Siluet Horor Buatan Kode (±35%)
Dibangun secara programatik lewat [../scripts/siluet_engine.py](../scripts/siluet_engine.py) agar video tidak terasa seperti slideshow:

#### A. Opsi Preset Shot yang Bisa Dipilih User
User dapat memilih satu preset dominan atau memakai **`auto_variasi` (default)** agar ke-5 tipe shot bergantian secara dinamis mengikuti alur naskah:
1. **`doorway_threshold` (Ref 1 & 2):** Bingkai pintu merah-oranye terbuka perlahan di atas latar bergaris horizontal, figur siluet di ambang pintu + tokoh kecil di *foreground* kiri.
2. **`closeup_eyes_mist` (Ref 3):** *Extreme close-up* sepasang mata putih menyala (*glowing eyes* + kedip halus) dengan helaian rambut melintas di kabut monokrom.
3. **`cast_shadow` (Bayangan Tak Wajar):** Tokoh utama hanya tampak lewat bayangannya di dinding yang memanjang/bergerak tidak sinkron dengan gerakan manusia normal.
4. **`flashlight_window` (Sapuan Cahaya / Kilat Petir):** Siluet awalnya hampir menyatu dengan gelap di balik jendela berjeruji/kelambu, lalu tersingkap oleh sapuan kerucut senter atau kilatan petir singkat.
5. **`hand_prop_detail` (Rig Sendi + Detail Tangan):** Siluet lengan bersendi (bahu → siku → tangan berjari panjang) menggapai pintu/properti, atau figur dengan ***jerky head-snap*** (kepala mendadak patah miring) dan *rim light* kontur.

#### B. Opsi Tekstur Kontur & Teknik Kedalaman
- **Opsi Tekstur Kontur:**
  - `charcoal_boil` *(Default)*: tepi siluet bertekstur *gritty*/arang kasar (*ink/charcoal edge*) dengan *subtle line boil* di **8–12 fps** (berubah tiap 3 frame pada video 30 fps) agar terasa seperti animasi horor gambar tangan.
  - `smooth`: kontur halus tanpa *line boil* untuk nuansa modern minimalis.
- **Teknik wajib di semua preset:**
  - ***2D Joint Rigging*:** Gerakkan kepala, bahu, siku, dan tangan berbasis sudut sendi agar siluet terasa bernapas dan hidup, bukan gambar tempel yang digeser.
  - ***Rim Light* Kontur:** Pendar cahaya tipis merah/putih di satu sisi kontur bahu & rambut dari arah sumber cahaya.
  - **Lapisan *Foreground Parallax*:** Tambahkan kusen pintu, pilar kayu, atau ranting hitam bergerak pelan di sisi kiri–kanan `1920×1080` untuk kedalaman *widescreen*.
- **Dua mode tampilan:**
  1. **Segmen tersendiri:** Mengisi adegan penuh untuk teror entitas, kilas balik, mimpi buruk, atau pengganti gambar cerita yang kurang.
  2. **Sprite Overlay di atas gambar cerita:** Ekspor sprite RGBA (`render_overlay_sprite`) lalu komposit langsung di atas gambar cerita lewat filter `overlay` FFmpeg (hemat CPU/GPU).

### Color Script per Babak (Keterpaduan Suasana)
Arahkan gradasi warna dan palet siluet secara bertahap mengikuti ketegangan cerita:
- **Babak 1 (Episode awal / keseharian & tipu daya):** Biru malam lembap + cahaya hangat redup lampu teplok.
- **Babak 2 (Episode tengah / eskalasi & kecurigaan):** Monokrom kabut dingin abu–hitam (*gaya Referensi 3*) saat teror makin dekat.
- **Babak 3 (Episode akhir / twist & klimaks):** Kontras tinggi **merah darah – hitam pekat** (*gaya Referensi 1 & 2*), selaras dengan naiknya intensitas BGM klimaks.

## 3. Bumper Karakter, Transisi Episode, & Mode Tanpa Subtitle

- **Mode Tanpa Subtitle (Terkunci):** Dilarang menampilkan subtitle atau *kinetic typography* untuk teks narasi di seluruh video.
- **Bumper Pengenalan Karakter (sebelum Episode 1):**
  - Tampilkan potret *face reference* (`[namatokoh].png`) dengan framing horor sinematik (vignette, *slow push-in*, latar gelap bertekstur), nama/peran tokoh dengan font serif tajam atau sans-serif atmosferik yang terbaca jelas, diiringi SFX horor (`Thunder Crack.mp3` atau *riser* halus).
- **Transisi Judul Antar Episode:**
  - Di setiap pergantian episode (Episode 1 → 2, 2 → 3, dst.), buat *title card* berdurasi singkat (mis. 2,5–3 detik) dengan latar siluet/kabut bergerak, teks nomor & judul episode yang diukur presisi dengan fungsi metrik font (tidak terpotong tepi), serta transisi masuk/keluar gelap yang halus.
- **Transisi Antar Scene:**
  - Utamakan *dip to black/shadow*, *cross-dissolve* kabut, sapuan bayangan siluet melintasi layar, dan *vignette close-in*. Hindari transisi glitch murahan atau kilatan silau tanpa konteks.

## 4. Arahan Audio & Mixing

- **Hirarki suara:** VO narator & audio asli klip video host = paling jelas dan dominan.
- **Musik latar (BGM):**
  - Pilih track sesuai intensitas babak (lihat pemetaan di [katalog-aset.md](./katalog-aset.md)).
  - Gunakan *looping* mulus dan *crossfade* antar track saat suasana bergeser dari misteri tenang ke puncak klimaks.
  - Terapkan *sidechain ducking* otomatis saat VO narator aktif, dan turunkan/jeda BGM saat klip host *full-screen* berbicara.
- **SFX:** Gunakan pada jeda antar kalimat, bumper karakter, dan transisi episode. Pastikan tidak menumpuk di atas artikulasi kata narator/host.
- **Penutup:** Musik *fade-out* halus di detik terakhir tanpa memotong ekor suara atau meninggalkan keheningan panjang.
