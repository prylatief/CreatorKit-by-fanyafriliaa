---
name: analisa-akun
description: Analisa berkala performa akun sosmed lewat Tebar MCP (tiap 3 hari). Cari post yang menonjol dibanding median akunnya sendiri, buat hipotesis penyebab, usulkan angle/POV baru, dan catat pelajaran per akun. Hanya menulis laporan, tidak memposting.
---

# Analisa akun (Tebar)

Tujuan: dari angka nyata Tebar, tentukan apa yang dipertahankan, dihentikan, dan dicoba berikutnya, per akun.

## Lokasi file
- `<folder-skill>` = folder tempat SKILL.md ini berada (mis. `~/.claude/skills/analisa-akun`). `rank.py` harus ada di folder yang sama.
- `<workspace>` = folder kerja untuk keluaran. Default `~/workspace/analisa-akun/`. Semua path `laporan/...` dan `akun/...` di bawah relatif ke folder ini. Buat kalau belum ada.

## Aturan keras
- **Hanya membaca dan menulis laporan.** Jangan memanggil `create_post`, `update_scheduled_post`, `cancel_scheduled_post`, `remove_post`, `retry_post`, `send_dm`, `reply_to_comment`, `hide_comment`, `like_comment`, atau tool Tebar lain yang mengubah sesuatu. Usulan konten diberikan sebagai teks untuk disetujui pemilik.
- **Bandingkan ke akun itu sendiri**, bukan ke rata-rata platform. Akun-akun ini kecil (2 sampai ~200 pengikut).
- **Hanya post berumur >= 72 jam.** Angka 24 jam pertama belum stabil.
- **Sampel < 20 post: tulis "petunjuk", bukan "kesimpulan".** Sebab-akibat tidak bisa dibuktikan dari data ini. Semua penjelasan penyebab harus berlabel *Hipotesis* dengan keyakinan [High/Medium/Low].
- **null bukan 0.** Metrik yang tidak dikirim platform ditulis "tidak tersedia". Jangan dihitung sebagai nol.
- Jangan menyalin saran yang sudah dicoba. Baca `<workspace>/akun/<nama>/pelajaran.md` dulu.

## Langkah
1. `list_accounts`. Lewati akun tanpa statistik (LinkedIn) dan akun dengan `media_count` 0 atau kosong.
2. Per akun: `get_account_insights` (days=14) untuk tren pengikut, views, profile_views.
3. Per akun: `get_post_performance` (days=30). Hasilnya besar (60-190 ribu karakter untuk akun yang aktif). **Jangan dibaca mentah.**
   - Kalau MCP menyimpannya ke file, pakai path file itu.
   - Kalau hasilnya kembali langsung di percakapan (terjadi di beberapa lingkungan), ambil `structuredContent` dan simpan sendiri ke disk, atau kirim lewat stdin (`-`).
   - Jalankan: `python3 <folder-skill>/rank.py <file | -> --top 5` (zona waktu default WIB, ubah dengan `--tz-offset`).
   - Keluarannya: median, metrik yang tersedia, teratas menurut **views mentah**, teratas menurut **kelipatan Tebar**, terbawah, daftar post yang **kelipatan Tebar-nya menyesatkan**, median per minggu, jam tayang.
4. Baca teks lengkap post yang akan dibahas. Teks di `get_post_performance` terpotong 200 karakter, jadi langkah ini wajib untuk 2 sampai 3 post teratas dan 2 terbawah.
   - `list_posts` hanya bisa difilter per akun (`account_id`), maksimal 50 per halaman, pakai `cursor` untuk halaman berikutnya.
   - Cocokkan dengan `post_id` dari hasil `rank.py`. Isi lengkapnya ada di field `content` tiap item (dilaporkan dari VM, cek bentuk respons nyata sebelum mengandalkannya).
5. Tulis laporan (format di bawah) ke `<workspace>/laporan/<tanggal>-<akun>.md`.
6. Tambahkan 3 sampai 6 baris ke `<workspace>/akun/<nama>/pelajaran.md`: apa yang diuji, hasilnya, dan keyakinan.

## Cara membaca peringkat (penting)
- **Views mentah dan kelipatan Tebar bisa bertentangan.** Kelipatan dihitung terhadap median 10 post sebelumnya. Setelah beberapa post ramai, post yang wajar terbaca jelek (mis. 140 views = 0,4x padahal median akun 177). Sebaliknya, post tanpa kelipatan (post awal yang tidak punya 10 pembanding) tetap bisa jadi yang terbesar.
- Selalu lihat **dua** daftar teratas. Pemenang yang hanya muncul di salah satunya harus disebut dan dijelaskan.
- Pakai kolom "x median akun" untuk menilai sebuah post jelek atau tidak. Jangan menyatakan sebuah post gagal hanya dari kelipatan Tebar.

## Metrik per platform (terverifikasi dari panggilan nyata, Des 2026)
- **TikTok:** views, likes, comments, shares, saves, follows, average_view_duration, completion_rate, minutes_watched, traffic_sources.
- **Instagram (reel):** views, reach, likes, comments, saves, shares, average_view_duration, skip_rate. `follows` dan `profile_views` selalu null, jadi **pertumbuhan pengikut per post tidak bisa dihitung**. Pakai `get_account_insights` untuk tren akun.
- **Facebook (Page):** views, reach, reactions, post_clicks, average_view_duration. Tidak ada shares, saves, follows, maupun completion atau skip rate. Sinyal kualitasnya paling lemah di antara ketiganya.
- **Threads:** views, likes, replies, reposts, quotes. Angkanya sangat kecil di akun saat ini (views 0 sampai 8). Setiap post punya `replies` = 1, kemungkinan balasan akun itu sendiri berisi link. **Perlu verifikasi** sebelum dihitung sebagai interaksi.
- **LinkedIn:** tidak ada statistik. Lewati.
- **Durasi video tidak ada di Tebar.** `average_view_duration` sulit dinilai tanpa panjang video. Kalau mengambil panjang video dari sumber lain (mis. spek lane), **sebutkan sumbernya** di laporan. Persentase yang dihitung dari sumber itu bukan data Tebar.

## Format laporan per akun
1. **Ringkas:** median views, tren median per minggu, pengikut 14 hari, jumlah post yang dianalisa dan yang dikeluarkan (karena umur atau null).
2. **Yang menonjol:** teratas menurut views mentah dan menurut kelipatan Tebar, dengan completion/skip, shares, follows bila tersedia. Jam ditulis dalam WIB.
3. **Hipotesis penyebab** (berlabel, alasan singkat, keyakinan). Bila pola hanya didukung 1 post, tulis begitu.
4. **Angle baru:** 3 sudut berbeda dari pola pemenang (POV lain, konflik lain, format lain). Bukan ulangan judul yang sama.
5. **Hentikan:** hanya bila ada **dua post dengan pola yang sama** (hook, format, atau topik yang bisa dinamai) yang **keduanya di bawah 0,7x median akun**. Dua post berurutan yang polanya berbeda tidak dihitung. Sebut kedua post dan polanya.
6. **Satu eksperimen** untuk 3 hari berikutnya, dengan metrik yang akan dibandingkan. Eksperimen yang mengubah jadwal atau job otomatis hanya diusulkan, tidak dijalankan sendiri.
7. **Batas data:** apa yang tidak bisa disimpulkan, termasuk penyebab yang sudah dicek dan ditolak.

## Ringkasan lintas akun
Satu file ringkas: akun mana yang paling menarik dibaca, akun yang metriknya mencurigakan (mis. views ada, follower nol), dan pola yang muncul di lebih dari satu akun.
