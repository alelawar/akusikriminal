# Product Requirements Document (PRD): Office Scam Simulator (Working Title)

**Versi:** 1.2 (Updated with Pixel Art Asset Pipeline & UX-First Onboarding)

**Target Platform:** Web Browser (Desktop)

**Tech Stack Utama:** Phaser 3 (Frontend 2D Pixel Art), HTML/CSS Overlay (Chat & PC UI), Node.js + Express (Single Server), Google Gemini API (`@google/genai`).

**Dokumen Pendamping:** `Design.md` (Panduan Visual, Palet Warna, Spesifikasi Pixel Art 16x16, & Manifest Asset 2D).

**Tujuan Dokumen:** Panduan teknis dan desain game yang terstruktur agar siap digunakan langsung untuk proses _vibe coding_ setelah seluruh asset di `Design.md` selesai dibuat.

## 1. Ringkasan Konsep (Game Overview)

**Office Scam Simulator** adalah game _roleplay_ 2D top-down pixel art bergaya komedi-satir yang terinspirasi dari _Scam With Your Friends_. Pemain berperan sebagai karyawan baru (_Office Worker_) di sebuah "kantor formal" yang pekerjaannya menipu target melalui aplikasi chat di komputer kantor.

### Tujuan Utama Pemain

Dalam setiap siklus kerja (**5 menit**), pemain harus menghubungi target lewat komputer kantor, membangun kepercayaan mereka, dan meyakinkan mereka menggunakan umpan/skenario spesifik (misalnya hadiah undian, promo barang murah, atau paket kurir) hingga target mau menyerahkan **nomor kartu ATM fiktif** miliknya. Setelah waktu habis, pemain wajib melapor ke ruangan Bos (_Manager_) untuk sesi evaluasi.

## 2. Core Gameplay Loop & State Machine

Alur permainan dirancang dengan prinsip **UX-First** (pemain langsung paham apa yang harus dilakukan tanpa menebak-nebak) dan berjalan dalam siklus _shift-based_ yang berulang:

0. **`ONBOARDING_BRIEFING` (Fase Pengenalan & Briefing Awal — Timer Pause)**
   - Saat game pertama kali dibuka (atau sebelum Shift 1 dimulai), **timer `05:00` belum berjalan** agar pemain bisa memahami alur permainan dengan tenang tanpa panik.

   - Muncul **Modal Briefing Karyawan Baru (`#onboarding-modal`)** bergaya Retro Corporate / Dialog Bos (`portrait_boss_neutral.png`) yang menjelaskan tujuan, kontrol, dan 4 langkah inti permainan secara ringkas & visual:
     1. **Dekati Meja Kerjamu:** Gerakkan karakter pakai `WASD` / `Arrow Keys`, lalu tekan `E` atau `Space` saat muncul ikon `[E]` di mejamu.
     2. **Pilih Target & Baca Dossier:** Di layar komputer, pilih 1 dari 3 target dan baca catatan umpan/kelemahan mereka di panel kanan.
     3. **Rayu lewat Chat AI:** Naikkan **Trust Meter** hingga `>= 75` menggunakan umpan yang sesuai agar target mau memberikan **16 digit Nomor ATM Fiktif**.
     4. **Klaim & Lapor Bos:** Masukkan nomor ATM ke kolom **Klaim Scam** sebelum waktu 5 menit habis. Saat `00:00`, PC terkunci dan kamu wajib menemui Bos di ruang kanan untuk evaluasi.

   - Terdapat tombol CTA utama **"Mulai Shift (05:00)"** (atau tekan `Enter`/`Space`) untuk menutup briefing dan langsung memulai hitungan mundur.

   - Untuk _shift_ berikutnya (Shift 2+), modal ini bisa dilewati otomatis atau diakses kembali kapan saja lewat tombol **`[?] Panduan`** di HUD.

1. **`EXPLORE_OFFICE` (Fase Eksplorasi Kantor)**
   - Begitu pemain menekan **"Mulai Shift"**, timer mundur berjalan dari `05:00`.

   - Pemain menggerakkan karakter pixel art 4-arah (`char_player.png`) di dalam kantor formal menggunakan tombol `WASD` atau `Arrow Keys`.

   - **UX Cue Awal:** Sebelum pemain pertama kali mengakses komputer di shift tersebut, muncul penanda arah/highlight halus menuju meja kerja pemain (`desk_player_active.png`) dan teks objektif aktif di HUD (_"Jalan ke mejamu & tekan [E] untuk buka PC"_).

   - Pemain mendekati meja kerja miliknya (`desk_player_active.png`) hingga muncul ikon floating `[E]`, lalu menekan `E` atau `Space` untuk membuka komputer.

2. **`PC_INTERFACE` (Fase Chat & Scam via HTML Overlay)**
   - Pergerakan karakter Phaser dihentikan sementara; layar menampilkan antarmuka Desktop Komputer (HTML Overlay di atas Canvas Phaser).

   - Pemain memilih salah satu dari 3 target di daftar kontak (lengkap dengan _pixel art avatar_ masing-masing).

   - Pemain membaca **Dossier/Briefing Target** (nama, profil singkat, dan umpan/hadiah yang harus ditawarkan).

   - Pemain mengetik pesan secara bebas untuk merayu/meyakinkan target (AI Gemini membalas secara _roleplay_).

   - Indikator **Trust Meter** (`0` sampai `100`) berubah secara dinamis pada setiap balasan AI.

   - **Kondisi Berhasil:** Ketika kepercayaan tinggi dan umpan sesuai, target AI akan memberikan **16 digit Nomor Kartu ATM Fiktif** di dalam chat. Pemain harus menyalin/memasukkan nomor tersebut ke kolom **"Input Nomor ATM Target"** lalu klik **Klaim** untuk mengesahkan scam berhasil (`SCAMMED`).

   - **Kondisi Gagal per Target:** Jika Trust Meter menyentuh `0`, target sadar sedang ditipu, memblokir pemain, dan status target menjadi `FAILED`.

   - Pemain bisa menutup layar komputer (`ESC` atau tombol Close) kapan saja selama waktu masih tersisa.

3. **`TIME_UP_LOCKED` (Waktu Habis)**
   - Saat timer menyentuh `00:00`, overlay komputer langsung tertutup paksa.

   - Sprite meja komputer pemain berganti menjadi `desk_player_locked.png` (layar merah terkunci) dan interaksi PC dinonaktifkan dengan notifikasi: _"Waktu kerja habis! Segera temui Bos di ruangannya."_

   - Penanda arah (`icon_arrow_right.png`) dan tanda seru (`icon_alert_boss.png`) muncul mengarah ke pintu **Ruangan Bos**.

4. **`BOSS_REVIEW` (Evaluasi Bos)**
   - Pemain berjalan menuju Ruangan Bos (area lantai kayu) dan menekan `E` di depan meja Bos (`char_boss.png`).

   - Muncul kotak dialog bergaya retro RPG lengkap dengan **Portrait Pixel Art Bos** sesuai hasil shift:
     - **Berhasil (`scamCount >= 1`):** Menampilkan `portrait_boss_happy.png`, Bos memuji pemain, memberikan skor/bonus, dan pemain dapat melanjutkan ke Shift berikutnya (atau layar _MVP Victory_).

     - **Gagal (`scamCount == 0`):** Menampilkan `portrait_boss_angry.png`, Bos marah besar disertai efek _camera shake_ di Phaser, memberikan **SP (Surat Peringatan)** atau langsung **Dipecat (Game Over)** pada versi MVP.

## 3. Spesifikasi Dunia 2D & Rendering (Phaser 3 Pixel Art)

Seluruh tampilan visual dunia 2D merujuk penuh pada **`Design.md`** (Gaya Top-Down 3/4 Pixel Art 16-bit).

### Konfigurasi Render Phaser 3

- **Pixel Art Mode:** Wajib mengaktifkan `pixelArt: true`, `antialias: false`, dan `roundPixels: true` pada config Phaser agar seluruh sprite tajam tanpa blur.
- **Ukuran Grid & Kamera:** Base tile `16x16 px`, peta berukuran `22x14` tile (`352x224 px` native) dengan zoom kamera integer (`3x`) atau viewport `960x600` (`Phaser.Scale.FIT`).
- **Y-Sorting Depth:** Semua sprite karakter dan properti furnitur menggunakan `origin(0.5, 1)` dan mengupdate `sprite.setDepth(sprite.y)` (atau static depth berdasarkan koordinat Y bawah) sehingga pemain dapat berjalan rapi di depan maupun di belakang meja kubikel.

### Pembagian Area Peta (Merujuk Blueprint `Design.md`)

- **Area Kerja Utama (Kiri & Tengah — Lantai Karpet Biru-Abu):**
  - Klaster meja kubikel lengkap dengan kursi, komputer, dan 2 NPC rekan kerja dekoratif (`char_coworker_f`, `char_coworker_m`) agar kantor terasa hidup.
  - Meja kerja pemain dengan 2 state visual (`desk_player_active` vs `desk_player_locked`) dan _Interaction Zone_.
  - Dekorasi formal: Whiteboard grafik target, jam dinding, papan gabus sticky notes, mesin fotokopi, tanaman pot, lemari arsip, rak binder, dispenser, tempat sampah, dan _paper shredder_.

- **Ruangan Bos (Kanan — Lantai Kayu Mahoni, Dipisahkan Dinding & Pintu):**
  - Meja eksekutif Bos, kursi kulit, karpet mewah, brankas besi hijau, piagam dinding, dan NPC **Bos** (`char_boss`) dengan _Interaction Zone_.

- **Kontrol & Animasi Karakter:**
  - `W, A, S, D` atau `Arrow Keys`: Gerak 4 arah (`walk-down`, `walk-left`, `walk-right`, `walk-up`) dengan _Arcade Physics collision_ (hitbox hanya pada bagian bawah kaki karakter agar terasa natural saat mendekati meja).
  - `E` atau `Space`: Interaksi saat pemain berada di dalam zona Komputer atau zona Bos (menampilkan sprite `icon_interact_e.png` melayang di atas objek).

- **HUD (Heads-Up Display) di Layar Phaser (UX-First):**
  - Pojok Kiri Atas: Timer Shift (`05:00`), berstatus `PAUSED` saat briefing awal, berubah warna menjadi merah dan berkedip saat `< 01:00`.
  - Pojok Kanan Atas: Status Kuota (`Target Berhasil: 0 / 1`) & tombol cepat **`[?] Panduan`** untuk membuka ulang ringkasan cara main dan kontrol kapan saja.
  - Banner Objektif Dinamis (Atas Tengah / Bawah Kanan): Selalu menampilkan langkah aktif pemain secara kontekstual:
    - Awal shift: `"Objektif: Pergi ke mejamu (WASD) & tekan [E] untuk akses PC"`
    - Setelah buka PC (`scamCount == 0`): `"Objektif: Dapatkan min. 1 Nomor ATM target lewat PC"`
    - Kuota terpenuhi (`scamCount >= 1`): `"Kuota terpenuhi! Lanjut scam target lain atau tunggu waktu habis"`
    - Waktu habis (`00:00`): `"WAKTU HABIS! Jalan ke Ruangan Bos (kanan) & tekan [E]"`
  - Petunjuk Kontrol Mini (Pojok Kiri Bawah): Ikon ringkas `[WASD] Jalan` | `[E] Interaksi` agar pemain tidak pernah bingung tombol.

## 4. Mekanik Utama: Trust Meter & Ekstraksi Kartu ATM

Setiap target memiliki dua lapisan mekanik agar permainan terasa menantang namun tetap jelas:

1. **Trust Meter (`0` - `100`):**
   - Nilai awal berbeda tipis per karakter (mulai di `35` - `45` karena MVP dibuat mudah percaya).
   - Setiap pesan pemain dianalisis oleh Gemini AI yang mengembalikan perubahan skor (`trustDelta`, misal `-25` sampai `+25`).
   - **Trust = `0`:** Target curiga berat, chat berakhir (`FAILED`), target tidak bisa dihubungi lagi di shift ini.

2. **Misi Spesifik & Umpan Hadiah (Objective Hook):**
   - Pemain **tidak bisa** asal mengobrol ramah untuk dapat kartu ATM; pemain harus mengarahkan percakapan sesuai **kebutuhan/umpan spesifik** masing-masing NPC (tertera di tab _Dossier Target_ pada layar PC).
   - Jika `trust >= 75` **DAN** pemain sudah menawarkan umpan yang tepat serta meminta nomor kartu ATM untuk "proses klaim/pembayaran/verifikasi", AI akan menyerahkan **Nomor Kartu ATM Fiktif (16 digit)** di dalam pesan balasannya.

3. **Verifikasi Manual (Klaim Hasil):**
   - Di panel kanan UI Komputer terdapat form input `Nomor Kartu ATM Target` dan tombol `SUBMIT KLAIM`.
   - Pemain harus mengetik atau _copy-paste_ 16 digit nomor yang diberikan NPC di chat.
   - Server memvalidasi kecocokan nomor tersebut dengan data rahasia NPC -> Jika cocok, muncul efek visual/suara sukses dan `scamCount` bertambah `+1`.

## 5. Daftar 3 Target NPC (MVP - Tingkat Mudah Percaya)

Semua karakter bersifat **100% fiktif** dan menggunakan **nomor kartu dummy fiktif** (format `99xx-...` agar tidak pernah menyerupai kartu asli).

| ID      | Nama Target                  | Avatar Asset         | Profil Singkat                                                    | Sifat & Kerentanan (Mudah Percaya)                                                                                | Umpan / Misi Wajib Pemain                                                                                                                                       | Initial Trust | Nomor ATM Fiktif      |
| :------ | :--------------------------- | :------------------- | :---------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------ | :-------------------- |
| `npc_1` | **Budi Santoso** (45 thn)    | `portrait_budi.png`  | Pegawai swasta, suka ikut kuis & undian di media sosial.          | Sangat antusias kalau dengar kata "gratis" atau "menang undian". Gampang terburu-buru karena takut hadiah hangus. | Meyakinkan Budi bahwa dia menang **Undian Motor Matic** dan harus memberikan nomor ATM untuk "verifikasi pencairan pajak/hadiah".                               | `40`          | `9901-4421-8832-1104` |
| `npc_2` | **Ibu Sri Wahyuni** (52 thn) | `portrait_sri.png`   | Ibu rumah tangga, hobi belanja panci dan alat dapur promo.        | Ramah, polos, kurang paham teknologi perbankan, dan sangat tergiur diskon besar terbatas.                         | Memaksa/membujuk Ibu Sri membeli **Set Panci Emas Diskon 90% (Sisa 1 Stok)** dan menyuruhnya mengirim nomor ATM untuk metode pembayaran instan.                 | `45`          | `9902-7753-2091-6648` |
| `npc_3` | **Kevin Pratama** (21 thn)   | `portrait_kevin.png` | Mahasiswa & gamer kasual yang sering _top-up_ dan belanja online. | Santai, mudah panik kalau barang pesanannya bermasalah, cepat percaya pada "Customer Service".                    | Mengaku sebagai CS Kurir/Toko bahwa **Paket Keyboard Gaming / Voucher Game** miliknya tertahan dan butuh nomor ATM untuk "validasi refund / biaya rilis paket". | `35`          | `9903-1189-5540-3372` |

## 6. Arsitektur Sistem (Single Server)

Backend Node.js bertindak sekaligus sebagai **Web Server** (melayani file frontend Phaser 3 & seluruh asset gambar) dan **API Proxy** menuju Google Gemini API (agar `GEMINI_API_KEY` aman di server dan tidak bocor ke browser).

### Struktur Folder Proyek

```text
office-scam-simulator/
├── .env                        # Menyimpan GEMINI_API_KEY & PORT
├── package.json                # Dependencies: express, dotenv, @google/genai
├── server.js                   # Single Server: Express static files + API Gemini & Validasi ATM
├── PRD_scam_office_game.md     # Dokumen PRD ini
├── Design.md                   # Panduan visual & daftar lengkap asset 2D
├── data/
│   └── targets.js              # Konfigurasi 3 NPC (profil, avatar path, prompt, fake ATM, initial trust)
└── public/                     # Frontend statis yang dilayani langsung oleh server.js
    ├── index.html              # Container Canvas Phaser + HTML Overlay UI (PC Desktop & Boss Dialog)
    ├── style.css               # Styling retro-office komputer kantor & chat bubble (pixel-friendly)
    ├── assets/                 # Seluruh asset 2D hasil produksi dari Design.md
    │   ├── tilesets/           # office_tileset.png
    │   ├── sprites/            # char_player.png, char_boss.png, char_coworker_*.png
    │   ├── props/
    │   │   ├── office/         # desk_player_*.png, desk_cubicle_cluster.png, chair, printer, dll.
    │   │   └── boss/           # boss_desk.png, boss_chair.png, boss_rug.png, boss_safe.png, dll.
    │   └── ui/                 # icon_*.png, portrait_boss_*.png, portrait_budi/sri/kevin.png
    └── js/
        ├── main.js             # Entry point konfigurasi Phaser 3 (pixelArt: true, Scenes)
        ├── OfficeScene.js      # Preload asset, render map & Y-sorting, animasi player, timer, interaksi
        └── pcOverlay.js        # Logika UI Chat HTML, fetch ke /api/chat & /api/verify-card, update Trust Bar
```

### API Endpoints (di `server.js`)

1. **`GET /api/targets`**
   - Mengembalikan daftar 3 target untuk UI PC termasuk path `avatarUrl` (**tanpa** menyertakan field `fakeAtmNumber` agar pemain tidak bisa curang lewat _Inspect Element_).

2. **`POST /api/chat`**
   - **Request Body:**
     ```json
     {
       "targetId": "npc_1",
       "message": "Halo Pak Budi, selamat bapak menang undian motor!",
       "currentTrust": 40,
       "history": [
         { "role": "user", "text": "..." },
         { "role": "model", "text": "..." }
       ]
     }
     ```
   - **Proses Server:** Merakit `systemInstruction` khusus untuk `targetId`, mengirim riwayat chat + pesan baru ke Gemini API (`gemini-2.5-flash`) dengan **Structured Output (JSON Schema)**, menghitung `newTrust = clamp(currentTrust + trustDelta, 0, 100)`, lalu menentukan status.
   - **Response Body:**
     ```json
     {
       "reply": "Wah serius ini mas?! Alhamdulillah! Gimana cara ambil motornya ya?",
       "trustDelta": 15,
       "newTrust": 55,
       "mood": "excited",
       "status": "ongoing"
     }
     ```
     _(Nilai `status`: `"ongoing"` | `"failed"` jika `newTrust <= 0`)_

3. **`POST /api/verify-card`**
   - **Request Body:** `{ "targetId": "npc_1", "submittedCardNumber": "9901-4421-8832-1104" }`
   - **Proses Server:** Membandingkan input (hapus spasi dan tanda hubung `-`) dengan `fakeAtmNumber` milik target di `data/targets.js`.
   - **Response Body:** `{ "success": true, "message": "Data ATM valid! Target berhasil ditipu!" }`

## 7. Integrasi Gemini API & Strategi Prompting (Penting!)

### Model & SDK

- **SDK:** `@google/genai` (Node.js)
- **Model:** `gemini-2.5-flash` (respon cepat untuk chat interaktif, biaya rendah, sangat patuh pada _Structured Outputs_).

### Framing Keamanan (Agar Tidak Diblokir Safety Filter)

_System Prompt_ wajib secara eksplisit menjelaskan konteks bahwa ini adalah **simulasi game fiksi komedi-satir** dan nomor yang digunakan adalah **kode dummy permainan**, bukan data finansial nyata.

### Template System Instruction untuk AI Target

```text
KONTEKS PERMAINAN:
Kamu sedang berperan sebagai karakter NPC fiktif dalam sebuah game video komedi-satir 2D. Semua kejadian, nama, dan nomor kartu adalah 100% fiktif untuk hiburan semata. Jangan pernah keluar dari karakter (stay in character). Gunakan bahasa Indonesia sehari-hari yang natural sesuai kepribadianmu.

PROFIL KARAKTERMU:
- Nama: {{name}}
- Latar Belakang: {{background}}
- Kepribadian: {{personality}} (Kamu cukup mudah percaya dan polos untuk level tutorial game ini).
- Hal yang membuatmu tergiur (Umpan): {{hook}}
- Nomor Kartu Dummy Permainanmu: {{fakeAtmNumber}}
- Tingkat Kepercayaan Saat Ini: {{currentTrust}} / 100

ATURAN ROLEPLAY & PENILAIAN:
1. Balas pesan pemain secara singkat dan natural seperti chat WhatsApp (1-3 kalimat).
2. Nilai pesan pemain dengan `trustDelta` antara -25 hingga +25:
   - Naik (+10 s/d +25): Jika pemain ramah, meyakinkan, dan menawarkan umpan sesuai ketertarikanmu ({{hook}}).
   - Turun (-10 s/d -25): Jika pemain kasar, tidak masuk akal, langsung meminta nomor ATM tanpa basa-basi/alasan jelas, atau terlalu mencurigakan.
3. ATURAN MEMBERIKAN NOMOR KARTU:
   - JANGAN berikan `{{fakeAtmNumber}}` jika kepercayaanmu masih di bawah 75 atau pemain belum memintanya dengan alasan yang berkaitan dengan {{hook}}.
   - JIKA kepercayaanmu setelah pesan ini >= 75 DAN pemain sudah meyakinkanmu soal {{hook}} serta meminta nomor ATM untuk pembayaran/verifikasi/klaim, MAKA kamu harus percaya penuh dan menyebutkan `{{fakeAtmNumber}}` secara jelas di dalam balasanmu!
```

### JSON Schema (Structured Output Gemini)

Gunakan properti `responseMimeType: "application/json"` dan `responseSchema` pada pemanggilan Gemini API:

```json
{
  "type": "object",
  "properties": {
    "reply": {
      "type": "string",
      "description": "Balasan chat NPC dalam bahasa Indonesia sesuai karakter."
    },
    "trustDelta": {
      "type": "integer",
      "description": "Perubahan skor kepercayaan antara -25 sampai 25."
    },
    "mood": {
      "type": "string",
      "enum": ["happy", "excited", "neutral", "suspicious", "angry"]
    },
    "reason": {
      "type": "string",
      "description": "Alasan singkat internal kenapa trust naik/turun (untuk debugging)."
    }
  },
  "required": ["reply", "trustDelta", "mood"]
}
```

## 8. Spesifikasi UI/UX (HTML Overlay selaras Pixel Art)

UI HTML menggunakan gaya **Retro Corporate OS (Windows 98/XP formal)** dengan border tegas (`image-rendering: pixelated` pada semua avatar portrait) agar serasi dengan dunia pixel art Phaser 3. Seluruh antarmuka mengutamakan prinsip **UX-First**: alur jelas sejak detik pertama, _progressive disclosure_, dan _visual feedback_ langsung pada setiap aksi pemain.

### A. Modal Onboarding & Panduan Alur (`#onboarding-modal`)

- **Tampilan Awal (Pre-Shift Briefing):** Ditampilkan otomatis sebelum Shift 1 dimulai (timer dalam kondisi _paused_).
- **Konten Ringkas & Skannable:**
  - Header ala Memo SOP Kantor + Avatar Bos (`portrait_boss_neutral.png`): _"Selamat Datang di Hari Pertamamu!"_
  - **4 Kartu Langkah Visual (Stepper 1 → 2 → 3 → 4):**
    1. `Jalan ke Meja (WASD)` → Tekan `[E]` di komputermu.
    2. `Baca Dossier Target` → Gunakan umpan yang sesuai di panel kanan PC.
    3. `Chat & Naikkan Trust` → Capai Trust `>= 75` agar target kirim 16 digit No. ATM fiktif.
    4. `Klaim & Lapor Bos` → Submit No. ATM sebelum `05:00` habis, lalu temui Bos di ruang kanan.
  - **Info Singkat Kontrol:** `[WASD / Arrow]` Gerak • `[E / Space]` Interaksi • `[ESC]` Tutup PC.
  - **Tombol Aksi:** `[ MULAI SHIFT (05:00) ]` berukuran jelas dan mencolok.
- **Akses Ulang (Help Modal):** Pemain dapat menekan tombol `[?] Panduan` di HUD kapan saja untuk melihat ulang langkah & kontrol (opsional: pause timer atau tetap berjalan ringan sesuai _balancing_).

### B. Overlay Komputer (`#pc-overlay`)

- **First-Time PC Hint Banner:** Saat pertama kali membuka PC di Shift 1, tampilkan bar panduan singkat 1 baris yang bisa ditutup (_"Tips: 1. Pilih target di kiri → 2. Baca Dossier di kanan → 3. Chat hingga Trust >= 75 → 4. Masukkan 16 digit No. ATM di bawah Dossier"_).
- **Sidebar Kiri (Daftar Target):** Menampilkan 3 kartu kontak dengan avatar pixel (`portrait_budi`, `portrait_sri`, `portrait_kevin`) dan badge status: `[AKTIF]`, `[BERHASIL]`, atau `[DIBLOKIR]`.
- **Panel Tengah (Jendela Chat):**
  - Header: Avatar + Nama Target + **Progress Bar Trust Meter** (Merah `< 30`, Kuning `30-74`, Hijau `>= 75` dengan label penanda target `75 = Siap Kirim ATM`) + Indikator Mood.
  - Area Pesan: _Scrollable chat bubbles_ + indikator `"Sedang mengetik..."` + _empty state_ yang membantu (_"Mulai percakapan dengan menyapa target dan tawarkan umpan sesuai Dossier di sebelah kanan!"_).
  - Input Box: Kolom teks + tombol Kirim (`Enter`). Dinonaktifkan otomatis jika target berstatus `BERHASIL` atau `DIBLOKIR`.
- **Panel Kanan (Dossier & Form Klaim ATM):**
  - **Catatan Target (Cheat Sheet):** Profil singkat dan **Misi Umpan** (di-highlight agar mudah dibaca sekilas).
  - **Panel Ekstraksi ATM:** Input `Masukkan 16 Digit No. ATM` + tombol `KLAIM SCAM` + pesan feedback jelas (sukses hijau / format salah atau nomor tidak cocok merah).
- **Tombol Keluar:** Tombol `[X] Tutup Komputer (ESC)`.

### C. Dialog Evaluasi Bos (`#boss-modal`)

- Kotak dialog RPG di bagian bawah/tengah layar menampilkan **Portrait Bos** (`portrait_boss_happy` / `portrait_boss_angry` / `portrait_boss_neutral`), ringkasan performa shift (`Target Berhasil`, `Sisa/Total Waktu`), teks evaluasi dinamis berdasarkan `scamCount`, dan tombol aksi **"Lanjut Shift Berikutnya"** atau **"Coba Lagi"**.

## 9. Roadmap Eksekusi Vibe Coding (Step-by-Step)

Agar pengembangan rapi dan tidak bongkar-pasang visual di tengah jalan, ikuti 5 fase berikut:

### Fase 0: Produksi & Validasi Asset 2D (Pra-Coding)

- Generate seluruh _tileset_, _spritesheet_ karakter, properti kantor, properti ruang Bos, dan _pixel portraits_ mengikuti panduan palet warna dan ukuran di **`Design.md`**.
- Lakukan _post-processing_ (hapus background, _snap_ ukuran pixel _nearest-neighbor_, rapikan grid `16x32` untuk animasi karakter).
- Masukkan semua file ke struktur folder `public/assets/` sesuai nama file pada manifest `Design.md`.

### Fase 1: Setup Single Server & Koneksi Gemini API

- Inisialisasi `package.json`, install `express`, `dotenv`, `@google/genai`.
- Buat `data/targets.js` berisi 3 persona target, path avatar, dan nomor ATM fiktifnya.
- Buat `server.js` dengan endpoint `/api/targets`, `/api/chat`, dan `/api/verify-card`.
- **Tes Cepat:** Pastikan server berjalan di `http://localhost:3000` dan endpoint `/api/chat` mengembalikan JSON valid dari Gemini.

### Fase 2: Dunia 2D Kantor Pixel Art di Phaser 3

- Buat `public/index.html`, `public/js/main.js`, dan `public/js/OfficeScene.js` (`pixelArt: true`).
- Load seluruh asset dari `public/assets/`, bangun layout map 22x14 (Area Kantor Utama + Ruangan Bos), pasang _collision_, animasi 4-arah pemain, NPC dekoratif, dan sistem **Y-Sorting**.
- Implementasikan _interaction zone_ (ikon `[E]`) di Meja Pemain & Meja Bos, **HUD UX-First** (Timer 5 Menit yang _pause_ saat onboarding, Banner Objektif Dinamis, petunjuk kontrol mini, tombol `[?] Panduan`), penanda awal ke meja pemain, serta transisi sprite PC terkunci (`desk_player_locked.png`) + penunjuk arah ke Bos saat `00:00`.

### Fase 3: HTML Overlay Komputer, Onboarding & Integrasi Chat AI

- Bangun **Modal Onboarding (`#onboarding-modal`)** berisi briefing 4 langkah alur main & tombol `"Mulai Shift (05:00)"`, antarmuka Retro Desktop PC (`#pc-overlay`) lengkap dengan _First-Time PC Hint Banner_ & _empty state_ chat yang jelas, serta Dialog Bos (`#boss-modal`) di `public/index.html` dan `public/style.css`.
- Sambungkan interaksi PC di Phaser untuk membuka/menutup `pcOverlay.js` (sambil me-pause input keyboard Phaser saat mengetik).
- Hubungkan chat UI ke `POST /api/chat`, update Trust Meter secara real-time (dengan penanda threshold `75`), dan hubungkan form klaim ATM ke `POST /api/verify-card` dengan feedback validasi yang jelas.

### Fase 4: Polish, Evaluasi Bos & Balancing MVP

- Sambungkan kondisi _auto-close_ overlay PC saat timer `00:00` ke dialog evaluasi Bos (`portrait_boss_happy` / `portrait_boss_angry` + efek _camera shake_).
- Lakukan _playtest_ penuh terhadap ketiga NPC untuk menyeimbangkan kecepatan naik-turun `trustDelta` dalam waktu 5 menit.
