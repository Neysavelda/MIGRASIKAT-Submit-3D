# Submit — Game 3D Top-Down Stealth

Tugas Besar Praktikum Komputer Grafik · Kelas D3-2B · Semester 3  
**Mesin Permainan:** Godot 4.7.2 (.NET / Mono, C#) · **Platform:** PC  
**Nama Proyek Godot:** `Submit_MIGRASIKAT`

> *Hindari satpam. Submit tepat waktu.*

## Tim Pengembang — MIGRASIKAT

| Nama Lengkap | NIM | Akun GitHub | Peran Utama |
| :--- | :--- | :--- | :--- |
| Arian Dwi Putra | 251511034 | [@Ariannn19](https://github.com/Ariannn19) | Arsitektur Level Gedung Kampus, Lighting, Collision, & 5 Aset Python |
| R. Neysa Rahma Velda | 251511057 | [@Neysavelda](https://github.com/Neysavelda) | Kontrol Pemain, Kamera Top-Down, Patroli Satpam, UI Main Menu & Intro Cutscene, & 5 Aset Python |
| Tania Dwi Pangesti | 251511061 | [@taniadwip](https://github.com/taniadwip) | Sistem Interaksi `[E]`, Loker Sembunyi, Audio 3 Permukaan, HUD, & 5 Aset Python |

## Premis Permainan
Terbangun di dini hari dengan tugas fisik yang belum dikumpulkan, seorang mahasiswa nekat menyusup ke gedung kampus yang gelap sebelum dosennya tiba pukul 06.00 pagi. Pemain harus mengendap-endap menghindari patroli senter satpam, mencari akses ruang dosen, dan bersembunyi di dalam loker demi meletakkan tugas tersebut tepat waktu tanpa tertangkap.

## Status Pengembangan

### Sudah Berjalan
- [x] *Main Menu (`Stealth Poster`)** Tata letak rata kiri dengan gradien gelap, indikator waktu `23:57`, latar belakang beranimasi *zoom* halus, BGM, serta transisi *fade* layar.
- [x] *Navigasi Menu* Tombol teks tanpa kotak dengan indikator aktif `▸`, panel `PILIH LEVEL` (Level 1 terhubung ke *Intro Cutscene*; Level 2–3 masih dalam pengembangan), panel `TENTANG KAMI`, dan dukungan tombol `Esc` untuk kembali.
- [x] *Intro Cutscene* 4 slide gambar (`cutscene_01.png`–`cutscene_04.png`) lengkap dengan subtitle, audio alarm dan BGM dengan *fade*, serta tombol `SKIP` yang serasi dengan tema Main Menu.
- [x] *Tipografi Kustom* Penggunaan 3 font di `res://assets/fonts/` (`title.ttf` untuk judul, `ui.ttf` untuk teks & tombol, `mono.ttf` untuk indikator jam, footer, & tombol `SKIP`).
- [x] *Aset Awal 3D & Audio* Model `.glb` awal, 4 gambar *cutscene*, dan audio (`Alarm.mp3`, `bgm_intro.mp3`) sudah tersedia di proyek.

### Dalam Pengembangan / Berikutnya
- [ ] Penyambungan `NextScenePath` pada `IntroCutscene` menuju scene *gameplay* Level 1.
- [ ] Pengaturan `Main Scene` di *Project Settings* ke `res://scenes/ui/MainMenu.tscn`.
- [ ] Integrasi penuh level gedung JTK, *gameplay* stealth (Level 1–3), loker sembunyi, interaksi `[E]`, audio 3 permukaan, dan HUD *in-game*.

## Struktur Repositori
```text
MIGRASIKAT-Submit-3D/
├── docs/                           # Game Design Document (GDD), denah level, dan dokumentasi
├── scripts/                        # Kumpulan skrip Python Blender (15 aset 3D, 5 skrip/anggota)
└── godot_project/                  # Proyek utama Godot 4.7.2 (.NET / Mono, C#)
    ├── assets/
    │   ├── audio/                  # Alarm.mp3, bgm_intro.mp3
    │   ├── cutscene/               # cutscene_01.png – cutscene_04.png
    │   ├── fonts/                  # title.ttf, ui.ttf, mono.ttf
    │   └── models/                 # Aset 3D .glb (mahasiswa_x, satpam_body, senter_satpam, topi_satpam, papan_ruang, dll.)
    └── scenes/
        ├── cutscene/               # IntroCutscene.tscn & IntroCutscene.cs
        ├── player/                 # Scene & skrip pemain
        ├── satpam/                 # Scene & skrip patroli satpam
        ├── testing/                # Scene pengujian (TestScene)
        └── ui/                     # MainMenu.tscn & MainMenu.cs
```

## Cara Menjalankan Proyek
1. Pastikan **Godot Engine 4.7.2 .NET (Mono)** dan **.NET SDK** yang kompatibel sudah terpasang.
2. *Clone* repositori ini, lalu buka file `godot_project/project.godot` melalui Godot.
3. Tunggu proses *import* aset dan font selesai.
4. Klik tombol **Build** (ikon palu di pojok kanan atas) untuk mengompilasi skrip C#.
5. Buka `res://scenes/ui/MainMenu.tscn`, lalu tekan **`F6`** untuk menjalankan menu utama (atau **`F5`** jika *Main Scene* sudah diatur ke `MainMenu.tscn`).

### Kontrol UI & Cutscene
- **Main Menu:** Klik mouse atau navigasi tombol untuk memilih menu; tekan **`Esc`** untuk kembali dari panel `PILIH LEVEL` atau `TENTANG KAMI`.
- **Intro Cutscene:** Klik **`SKIP`**, atau tekan **`Enter` / `Space` / `Esc`** untuk langsung melewati *cutscene*.