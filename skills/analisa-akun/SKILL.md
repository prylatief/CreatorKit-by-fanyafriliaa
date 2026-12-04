---
name: analisa-akun
description: Analisa berkala performa akun sosmed lewat Tebar MCP (tiap 3 hari). Cari post yang menonjol dibanding median akunnya sendiri, buat hipotesis penyebab, usulkan angle/POV baru, dan catat pelajaran per akun. Hanya menulis laporan, tidak memposting.
---

# Analisa akun (Tebar)

Tujuan: dari angka nyata Tebar, tentukan apa yang dipertahankan, dihentikan, dan dicoba berikutnya, per akun.

## Aturan keras
- **Hanya membaca dan menulis laporan.** Jangan memanggil `create_post`, `update_scheduled_post`, `remove_post`, `send_dm`, atau tool tulis Tebar lain. Usulan konten diberikan sebagai teks untuk disetujui pemilik.
- **Bandingkan ke akun itu sendiri**, bukan ke rata-rata platform. Akun-akun ini kecil (2 sampai ~200 pengikut).
- **Hanya post berumur >= 72 jam.** Angka 24 jam pertama belum stabil.
- **Sampel < 20 post: tulis "petunjuk", bukan "kesimpulan".** Sebab-akibat tidak bisa dibuktikan dari data ini. Semua penjelasan penyebab harus berlabel *Hipotesis*.
- Jangan menyalin saran yang sudah dicoba. Baca `akun/<nama>/pelajaran.md` dulu.

## Langkah
1. `list_accounts`. Lewati akun tanpa statistik (LinkedIn tidak punya) dan akun dengan `media_count` 0.
2. Per akun: `get_account_insights` (days=14) untuk tren pengikut, views, profile_views.
3. Per akun: `get_post_performance` (days=30). Hasilnya sangat besar (60-120 ribu karakter per akun TikTok) dan MCP menyimpannya ke file. **Jangan dibaca mentah.** Jalankan:
   `python3 <folder-skill-ini>/rank.py <path file hasil> --top 5`
   (`<folder-skill-ini>` = folder tempat SKILL.md ini berada, mis. `~/.claude/skills/analisa-akun`. File `rank.py` harus ada di folder yang sama.)
   Skrip menampilkan median, post teratas dan terbawah menurut kelipatan Tebar (`outlier.multiplier`), median per minggu, dan jam tayang.
4. Untuk 2 sampai 3 post teratas dan 2 terbawah, baca teks lengkap lewat `list_posts` dengan `account_id` bila perlu, lalu bandingkan: hook, format, topik, durasi.
5. Tulis laporan (format di bawah) ke `laporan/<tanggal>-<akun>.md`.
6. Tambahkan 3 sampai 6 baris ke `akun/<nama>/pelajaran.md`: apa yang diuji, hasilnya, dan keyakinan.

## Metrik per platform (terverifikasi dari panggilan nyata, Des 2026)
- **TikTok:** views, likes, comments, shares, saves, follows, average_view_duration, completion_rate, minutes_watched, traffic_sources.
- **Instagram (reel):** views, reach, likes, comments, saves, shares, average_view_duration, skip_rate. `follows` dan `profile_views` selalu null, jadi **pertumbuhan pengikut per post tidak bisa dihitung**. Pakai `get_account_insights` untuk tren akun.
- **Facebook (Page):** views, reach, reactions, post_clicks, average_view_duration. Tidak ada shares, saves, follows, maupun completion atau skip rate. Sinyal kualitasnya paling lemah di antara ketiganya.
- **Threads:** views, likes, replies, reposts, quotes. Angkanya sangat kecil di akun saat ini (views 0 sampai 8). Setiap post punya `replies` = 1, kemungkinan balasan akun itu sendiri berisi link. **Perlu verifikasi** sebelum dihitung sebagai interaksi.
- **LinkedIn:** tidak ada statistik. Lewati.
- Semua platform: tidak ada durasi video, jadi `average_view_duration` sulit dinilai tanpa tahu panjang videonya.
- Kelipatan Tebar (`outlier.multiplier`) bernilai null untuk post lama yang tidak punya 10 post pembanding. `rank.py` mengeluarkan post itu dari peringkat dan melaporkan jumlahnya.
- Hasil `get_post_performance` kadang kecil dan langsung tampil di percakapan (Instagram 39 post, Threads), kadang disimpan ke file. Kalau tidak ada file, simpan sendiri JSON-nya ke disk sebelum menjalankan `rank.py`.

## Format laporan per akun
1. **Ringkas:** median views, tren median per minggu, pengikut 14 hari, jumlah post yang dianalisa.
2. **Yang menonjol:** post teratas dengan kelipatan, completion, shares, follows.
3. **Hipotesis penyebab** (berlabel, dengan alasan singkat dan keyakinan [High/Medium/Low]).
4. **Angle baru:** 3 sudut berbeda dari pola pemenang (POV lain, konflik lain, format lain). Bukan ulangan judul yang sama.
5. **Hentikan:** pola yang hasilnya buruk dua kali berturut-turut.
6. **Satu eksperimen** untuk 3 hari berikutnya, dengan metrik yang akan dibandingkan.
7. **Batas data:** apa yang tidak bisa disimpulkan.

## Ringkasan lintas akun
Satu file ringkas: akun mana yang paling menarik dibaca, akun yang metriknya mencurigakan (mis. views ada, follower nol), dan pola yang muncul di lebih dari satu akun.
