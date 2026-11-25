# Art Direction & 2D Asset Design Specification (`Design.md`)

**Proyek:** Office Scam Simulator (Phaser 3)
**Versi:** 1.0 (Pre-Production Asset Pipeline)
**Referensi Visual:** Modern Corporate Top-Down Pixel Art (16-bit / Chibi Office RPG)

Dokumen ini menjadi panduan utama sebelum tahap coding dimulai agar seluruh *tileset*, *spritesheet* karakter, properti ruangan, dan *portrait* UI memiliki proporsi, sudut pandang, palet warna, dan kualitas pixel yang 100% konsisten.

---

## 1. Visual Direction & Aturan Gaya (Style Rules)

Berdasarkan referensi yang digunakan, seluruh asset 2D wajib mematuhi aturan visual berikut:

* **Genre Visual:** Modern 16-bit Pixel Art (gaya RPG top-down seperti *Stardew Valley* / *Pokémon GBA* versi perkantoran formal).
* **Perspektif Kamera:** **Top-Down 3/4 Oblique**.
  * Dinding utara (atas) terlihat tampak depan setinggi 2 tile agar bisa ditempeli objek (jam dinding, papan tulis, papan catatan).
  * Dinding pembatas luar (kiri, kanan, bawah, dan tepi atas) digambarkan sebagai potongan dinding tebal datar berwarna abu-abu solid.
  * Meja, kursi, dan furnitur terlihat bagian atasnya sekaligus sisi depannya.
* **Proporsi Karakter (Chibi 1:1):**
  * Kepala besar membulat (~50% dari tinggi tubuh), bahu sempit, tubuh kompak.
  * Wajah minimalis: mata berupa 2 pixel vertikal hitam (`1x2 px`), tanpa mulut (kecuali ekspresi khusus pada portrait), dan pipi merona halus (`1-2 px`).
* **Outline & Shading:**
  * **Strict Crisp Pixels:** Tidak boleh ada *blur*, *anti-aliasing*, atau *mixels* (ukuran pixel yang berbeda-beda antar objek).
  * **Outline:** Gunakan outline 1px berwarna abu-abu gelap/ungu arang (`#28242c`), **hindari hitam pekat murni (`#000000`)** untuk garis tepi agar tampilan terasa hangat dan modern.
  * **Pencahayaan:** Sumber cahaya dari atas-kiri (*top-left*). Beri *drop shadow* tipis datar langsung di bawah kaki karakter dan dasar furnitur.

---

## 2. Master Color Palette (Hex Reference)

Gunakan palet warna terkunci ini agar warna ruangan, furnitur, dan karakter menyatu tanpa terlihat kontras secara acak:

| Kategori | Nama Warna | Hex Code | Penggunaan Utama |
| :--- | :--- | :--- | :--- |
| **Outline & Shadow** | Charcoal Outline | `#28242c` | Garis tepi 1px seluruh sprite & furnitur |
| | Soft Shadow | `#3a3f4a` | Bayangan bawah meja, kursi, dan kaki karakter |
| **Arsitektur & Lantai** | Wall Border Grey | `#7b7d85` | Potongan dinding pembatas ruangan (outer wall) |
| | North Wall Cream | `#d9d5cc` | Dinding tampak depan ruang kerja & ruang bos |
| | Carpet Slate Light | `#677685` | Lantai karpet kantor utama (grid terang) |
| | Carpet Slate Dark | `#5b6978` | Lantai karpet kantor utama (grid gelap/garis) |
| | Executive Wood Light | `#87593e` | Lantai kayu parket Ruangan Bos (terang) |
| | Executive Wood Dark | `#6e452e` | Lantai kayu parket Ruangan Bos (gelap) |
| | Hallway Tile | `#cfd2d6` | Lantai keramik pintu masuk / pemisah area |
| **Furnitur & Tech** | Oak Desk Top | `#a87e58` | Permukaan meja kubikel kantor |
| | Oak Desk Shadow | `#7d5a3c` | Sisi depan & laci meja kubikel |
| | Mahogany Boss Desk | `#5e3326` | Meja besar eksklusif milik Bos |
| | Tech Charcoal | `#3b3f47` | Monitor PC, keyboard, kursi kantor, tempat sampah |
| | Tech Highlight | `#5c626e` | Pantulan tepi monitor & bodi mesin |
| | Office Plastic White | `#e2e5ea` | Mesin fotokopi, bodi dispenser, papan tulis |
| **Aksen & Status** | Water Blue / Tie | `#5998c5` | Galon dispenser, dasi biru player, grafik chart |
| | Alert Red / Boss Tie | `#c43e3e` | Dasi merah Bos, layar PC terkunci, grafik merah |
| | Plant Green | `#3d7033` | Tanaman hias pot kantor & brankas Bos |
| | Sticky Note Yellow | `#f2d661` | Catatan tempel, penanda interaksi `[E]` |

---

## 3. Spesifikasi Teknis Asset untuk Phaser 3

* **Ukuran Base Tile:** `16 x 16 px`
* **Skala Render di Phaser 3:** Integer scaling **3x** (1 tile = `48 x 48 px` di layar) dengan konfigurasi `pixelArt: true` dan `roundPixels: true`.
* **Dimensi Map Keseluruhan:** `22 x 14` tile (`352 x 224 px` native -> dirender `1056 x 672 px` atau `Scale.FIT` dalam viewport `960 x 600`).
* **Format File:** `.png` 32-bit dengan latar belakang **transparan** (kecuali tile lantai & dinding).
* **Y-Sorting Anchor:** Semua karakter dan properti lantai (*props*) akan diset `origin(0.5, 1)` di Phaser 3 agar saat karakter berjalan di belakang/depan meja, urutan *layer* (`depth`) otomatis rapi sesuai posisi Y.

### Layout Standar Character Spritesheet
Setiap karakter yang bergerak menggunakan grid **4 kolom x 4 baris**, ukuran per frame **`16 x 32 px`** (total ukuran file: **`64 x 128 px`**):
* **Baris 1 (Row 0):** Menghadap Bawah / Depan (`down`)
* **Baris 2 (Row 1):** Menghadap Kiri (`left`)
* **Baris 3 (Row 2):** Menghadap Kanan (`right`)
* **Baris 4 (Row 3):** Menghadap Atas / Belakang (`up`)
* **Urutan Kolom (Frames 0–3):** `[0] Idle`, `[1] Walk Step Left`, `[2] Idle`, `[3] Walk Step Right`

---

## 4. Master Asset Inventory (Checklist Lengkap)

Buat seluruh file berikut dan simpan di dalam folder `public/assets/` sebelum memulai fase coding.

### A. Tileset Arsitektur (`public/assets/tilesets/`)
| Nama File | Ukuran | Deskripsi & Variasi yang Dibutuhkan |
| :--- | :--- | :--- |
| `office_tileset.png` | `128 x 128 px` (Grid 16x16) | 1 file *tileset* berisi: Lantai karpet biru-abu (2 variasi), Lantai kayu Ruangan Bos (2 variasi), Lantai keramik pintu masuk, Dinding utara krem (atas & baseboard bawah), Dinding pembatas luar abu-abu (tengah, sudut, vertikal, horizontal), Pintu masuk terbuka, dan Pintu penghubung menuju Ruangan Bos. |

### B. Character Spritesheets (`public/assets/sprites/`)
| Nama File | Ukuran | Deskripsi Visual (Mengacu Referensi 2) |
| :--- | :--- | :--- |
| `char_player.png` | `64 x 128 px` (16x32/frame) | **Office Worker (Pemain):** Rambut cokelat pendek, kemeja putih lengan panjang, dasi biru, celana panjang abu-abu tua. (4 arah: Idle + Walk). |
| `char_boss.png` | `64 x 128 px` (16x32/frame) | **Manager (Bos):** Rambut putih/perak rapi, berkacamata, alis tegas, jas biru dongker gelap, dasi merah, celana gelap. (Minimal butuh arah Bawah/Kiri + variasi animasi marah/menggeleng). |
| `char_coworker_f.png` | `64 x 128 px` (16x32/frame) | **Office Lady (NPC Dekorasi):** Rambut cokelat sebahu, blus biru muda, rok biru tua, sepatu merah marun. |
| `char_coworker_m.png` | `64 x 128 px` (16x32/frame) | **Staff / Developer (NPC Dekorasi):** Kulit sawo matang, rambut keriting gelap dengan headset merah, sweter hijau/kemeja santai, celana biru. |

### C. Properti Area Kantor Utama (`public/assets/props/office/`)
| Nama File | Ukuran Native | Keterangan & Interaksi |
| :--- | :--- | :--- |
| `desk_player_active.png` | `32 x 32 px` | **Meja Kerja Pemain (PC Nyala):** Meja kayu oak, monitor layar menyala biru-hijau terang (menandakan PC bisa diakses), keyboard, mouse, cangkir kopi. |
| `desk_player_locked.png` | `32 x 32 px` | **Meja Kerja Pemain (PC Terkunci):** Sama dengan di atas, tetapi layar monitor berubah **merah menyala** dengan ikon gembok/silang saat waktu habis (`00:00`). |
| `desk_cubicle_cluster.png` | `64 x 64 px` | Klaster meja 2x2 dengan sekat abu-abu tengah, monitor belakang/samping, telepon kantor, cangkir kopi, dan tumpukan kertas (seperti referensi 1). |
| `chair_office.png` | `64 x 32 px` (4 variasi 16x32) | Kursi putar kerja warna abu-abu gelap menghadap: Kiri, Kanan, Atas, Bawah. |
| `wall_whiteboard.png` | `48 x 32 px` | Papan tulis dinding dengan grafik batang naik (merah & biru) + daftar target (ikonik untuk target scam). |
| `wall_clock.png` | `16 x 16 px` | Jam dinding kantor bundar dengan bingkai hitam kotak. |
| `wall_corkboard.png` | `48 x 24 px` | Papan gabus cokelat dengan kalender kecil dan *sticky notes* kuning, merah muda, dan biru. |
| `prop_printer.png` | `32 x 32 px` | Mesin fotokopi/printer kantor besar warna putih-abu. |
| `prop_plant.png` | `16 x 32 px` | Tanaman hias hijau rimbun dalam pot keramik putih-abu. |
| `prop_bookshelf.png` | `48 x 32 px` | Rak kayu penuh map/binder warna-warni (merah, biru, kuning, hijau) dan laci. |
| `prop_filing_cabinet.png` | `24 x 32 px` | Lemari arsip besi abu-abu terang (2-3 laci). |
| `prop_water_cooler.png` | `16 x 32 px` | Dispenser air putih dengan galon air biru transparan di atasnya. |
| `prop_trash_bin.png` | `16 x 16 px` | Tempat sampah jaring hitam berisi kertas remasan putih. |
| `prop_shredder.png` | `16 x 24 px` | Mesin penghancur kertas (*paper shredder*) gelap dengan kertas masuk di atasnya (pas untuk kantor penipuan). |

### D. Properti Ruangan Bos (`public/assets/props/boss/`)
| Nama File | Ukuran Native | Keterangan |
| :--- | :--- | :--- |
| `boss_desk.png` | `64 x 32 px` | Meja eksekutif kayu mahoni gelap berukuran lebar, lengkap dengan papan nama kecil, laptop/monitor, dan tumpukan berkas evaluasi. |
| `boss_chair.png` | `24 x 32 px` | Kursi kulit eksekutif hitam bersandaran tinggi. |
| `boss_rug.png` | `64 x 48 px` | Karpet permadani mewah warna merah marun/emas di depan meja Bos (berada di layer lantai, di bawah karakter). |
| `boss_safe.png` | `24 x 32 px` | Brankas besi berat warna hijau tua militer (mengacu referensi 3) tempat Bos menyimpan hasil scam. |
| `boss_wall_frame.png` | `32 x 24 px` | Bingkai foto dinding emas / piagam *"SCAMMER OF THE MONTH"*. |

### E. UI Icons & Pixel Portraits (`public/assets/ui/`)
Asset ini dipakai untuk *floating indicator* di dalam map Phaser 3 dan *avatar* pada jendela Chat Komputer serta Dialog Evaluasi Bos.

| Nama File | Ukuran Native | Penggunaan |
| :--- | :--- | :--- |
| `icon_interact_e.png` | `16 x 16 px` | Tombol keyboard pixel `[E]` berwarna kuning-putih yang melayang saat pemain dekat PC atau Bos. |
| `icon_alert_boss.png` | `16 x 16 px` | Balon tanda seru merah `[!]` yang melayang di atas kepala Bos saat waktu habis (`00:00`). |
| `icon_arrow_right.png` | `16 x 16 px` | Panah penunjuk arah kuning/merah berkedip menuju pintu Ruangan Bos. |
| `portrait_boss_neutral.png` | `64 x 64 px` | Portrait wajah Bos ekspresi datar/serius (kacamata, dasi merah). |
| `portrait_boss_happy.png` | `64 x 64 px` | Portrait wajah Bos tersenyum puas/mata berbinar (saat target berhasil di-scam). |
| `portrait_boss_angry.png` | `64 x 64 px` | Portrait wajah Bos merah padam berteriak marah dengan urat dahi (saat `scamCount == 0`). |
| `portrait_budi.png` | `64 x 64 px` | **Avatar Target 1 (Budi Santoso):** Pria 45 thn, kumis tipis, kemeja batik/polo kasual, ekspresi ramah/polos. |
| `portrait_sri.png` | `64 x 64 px` | **Avatar Target 2 (Ibu Sri Wahyuni):** Wanita 52 thn, berkerudung/rambut sanggul rapi, kacamata baca, senyum keibuan. |
| `portrait_kevin.png` | `64 x 64 px` | **Avatar Target 3 (Kevin Pratama):** Pemuda 21 thn, hoodie/kaos kasual, memakai headphone di leher/kepala, gaya santai. |

---

## 5. Blueprint Layout Map Kantor (`22 x 14` Tiles)

Sketsa grid presisi **1 karakter = 1 tile (`16 x 16 px`)** dengan total **22 kolom × 14 baris**. Area Kerja Utama menempati kolom `1–13` (**13×10 tile**), dinding pemisah di kolom `14`, dan Ruangan Bos menempati kolom `15–20` (**6×10 tile**) agar cukup luas untuk meja eksekutif (`4×2`), karpet (`4×3`), brankas, dan ruang gerak pemain.

```text
Legenda (1 karakter = 1 tile 16x16):
[W] = Outer / Divider Wall   [N] = North Wall (2 tile)  [D] = Doorway (2 tile)
[.] = Office Carpet          [,] = Boss Wood Floor      [G] = Boss Rug (4x3, walkable)
[P] = Player Desk (2x2)      [C] = Cubicle Cluster(4x4) [R] = Printer/Photocopier (2x2)
[B] = Boss Desk (4x2)        [K] = Boss + Chair (2x1)   [S] = Boss Safe (2x2)
[T] = Trash Bin (1x1)        [O] = Props (Plant, Filing Cabinet, Shredder, Water Cooler)

Kolom: 0123456789012345678901
Row 00: WWWWWWWWWWWWWWWWWWWWWW  <-- Dinding Luar Atas
Row 01: WNNNNNNNNNNNNNWNNNNNNW  <-- Dinding Utara Atas (Whiteboard, Jam, Corkboard, Rak | Piagam Bos)
Row 02: WNNNNNNNNNNNNNWNNNNNNW  <-- Dinding Utara Bawah (Baseboard)
Row 03: WO...RR......OW,,,,SSW  <-- Tanaman, Printer (2x2) | Brankas Bos (2x2) di pojok kanan atas
Row 04: W....RR.......W,,KKSSW  <-- Printer bawah | Kursi & NPC Bos di belakang meja
Row 05: W..CCCC...PP..W,BBBB,W  <-- Klaster Kubikel (4x4) & Meja Pemain (2x2) | Meja Bos (4x2)
Row 06: W..CCCC...PP..W,BBBB,W  <-- Zona Interaksi PC di depan/samping [PP]   | Meja Bos bawah
Row 07: W..CCCC.......W,GGGG,W  <-- Klaster Kubikel | Karpet Bos (4x3) & Zona Interaksi Bos
Row 08: W..CCCC.......D,GGGG,W  <-- [D] Pintu penghubung terbuka lebar (2 tile) ke Ruang Bos
Row 09: W.............D,GGGG,W  <-- Akses langsung ke depan karpet & meja Bos
Row 10: W.............W,,,,,,W  <-- Area jalan / ruang gerak lega
Row 11: W.............W,,,,,,W
Row 12: WOO...T.....OOW,,,,,OW  <-- Lemari Arsip + Shredder (kiri), Sampah, Dispenser | Tanaman
Row 13: WWWWWWDDWWWWWWWWWWWWWW  <-- Pintu Masuk Utama (2 tile)
```

---

## 6. Master Prompt Templates (Untuk Generate Asset Konsisten)

Jika kamu menggunakan AI Image Generator (seperti Gemini Imagen / Midjourney / DALL-E / PixelLab) untuk menghasilkan asset, gunakan **Style Lock Prefix** dan **Negative Prompt** yang sama persis di setiap generasi agar hasilnya seragam.

### Style Lock Prefix (Wajib dipasang di awal prompt)
> `16-bit top-down 3/4 oblique view pixel art game asset, modern corporate office RPG style, clean crisp 1px dark charcoal outline (#28242c), flat retro pixel shading with top-left lighting, muted slate grey and warm oak wood color palette, no anti-aliasing, no blur, solid magenta (#ff00ff) or pure white background for easy extraction.`

### Negative Prompt (Wajib dihindari)
> `3D render, isometric 45 degree, blurry, anti-aliased edges, smooth gradients, realistic photography, mixels, inconsistent pixel grid, text watermarks, complex shadows.`

### Contoh Prompt Siap Pakai per Kategori

1. **Generate Spritesheet Karakter (Contoh: Player & Bos):**
   > `[Style Lock Prefix] Pixel art character spritesheet on a clean 4x4 grid, chibi 1:1 head-to-body ratio, minimal 1x2px dot eyes, rosy cheeks. Character: male office worker with brown hair, white dress shirt, blue tie, dark grey trousers. 4 rows facing: Row 1 front/down, Row 2 left, Row 3 right, Row 4 back/up. 4 frames per row: idle, walk left foot, idle, walk right foot. Centered consistently in equal 16x32 rectangular cells.`
   *(Untuk Bos, ganti deskripsi karakter menjadi: `strict older male office manager with slicked-back silver grey hair, glasses, dark navy suit, red tie, stern eyebrows`.)*

2. **Generate Tileset Lantai & Dinding:**
   > `[Style Lock Prefix] Seamless 16x16 top-down pixel art office tileset sheet arranged in a clean grid: muted slate blue-grey tiled office carpet, warm dark mahogany wood parquet floor for boss office, warm cream north wall with dark grey baseboard, solid medium grey border walls, wooden office doorway.`

3. **Generate Properti Kantor (Sprite Sheet Props):**
   > `[Style Lock Prefix] Top-down 3/4 pixel art office furniture prop sheet neatly spaced on a flat solid white background without overlapping: oak wood computer desk with black monitor glowing blue, same desk with monitor glowing red error screen, dark grey ergonomic swivel chair facing 4 directions, white office photocopier, potted green office plant, whiteboard with rising red and blue bar chart, corkboard with colorful sticky notes, grey metal filing cabinet, white water dispenser with blue gallon, heavy dark green metal safe box.`

4. **Generate Portrait Avatar (Untuk Chat & Dialog Bos):**
   > `16-bit pixel art character bust portrait, 64x64 pixel resolution style, clean 1px dark charcoal outline, expressive retro RPG dialogue box avatar, soft office background. Subject: [Ganti: "angry older Indonesian male office manager with silver hair, glasses, red tie, shouting with red face and anger vein" / "friendly 45yo Indonesian man with thin mustache wearing casual polo shirt smiling naively" / "kind 52yo Indonesian housewife wearing neat hijab and reading glasses smiling warmly" / "relaxed 21yo Indonesian male gamer college student wearing casual hoodie and headphones around neck"].`

---

## 7. Checklist Post-Processing Sebelum Masuk ke Phaser 3

Sebelum file asset dimasukkan ke folder `public/assets/`, lakukan pengecekan cepat ini (bisa menggunakan Aseprite, Pixilart, atau skrip Python/Pillow):
1. **Hapus Background:** Pastikan semua sprite karakter dan properti sudah berlatar transparan (`.png`).
2. **Snap to Grid (Nearest-Neighbor):** Jika hasil generate AI beresolusi tinggi (misal `1024x1024`), kecilkan ke ukuran native (`16x32`, `32x32`, `64x64`) menggunakan metode **Nearest-Neighbor** (jangan Bilinear/Bicubic) agar pixel tetap tajam.
3. **Cek Keselarasan Frame:** Pastikan posisi kaki karakter pada tiap sel `16x32` berada pada koordinat Y yang sama agar animasi jalan tidak melompat-lompat di Phaser 3.
4. **Validasi Nama File:** Pastikan seluruh nama file 100% cocok dengan tabel di **Bagian 4** agar saat *vibe coding* di Phaser (`preload()`), tidak terjadi error `404 Not Found`.