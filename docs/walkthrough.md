# Walkthrough: pbi-pangan

Panduan ini menjelaskan setiap langkah proyek: apa yang dibuat, kenapa, dan cara mengulanginya sendiri di Power BI Desktop. Bagian pertama, **Membangun halaman**, wajib kamu kerjakan sekarang. Penjelasan model (Power Query, relasi, DAX) dan pertanyaan wawancara menyusul di bagian akhir.

> Aturan penting selama mengerjakan: **jangan tekan Ctrl+S** di Desktop sebelum saya minta. Fitur "Detect and reload external PBIP changes" membuat Desktop menimpa model dengan isi disk. Visual yang kamu buat aman di memori; nanti saya beri tahu kapan menyimpan.

---

## Bagian 1. Membangun halaman

### Sebelum mulai

1. Buka **Model view** (ikon ketiga di kiri). Kamu akan melihat 7 tabel dan garis relasinya. Ini skema bintang: `Harga` dan `Margin` di tengah (fakta), sisanya dimensi.
2. Kembali ke **Report view** (ikon pertama).
3. Di panel **Data** (kanan), buka tabel `_Measures`. Measure dikelompokkan per folder: `1 Ringkasan`, `2 Antar Provinsi`, `4 Eceran vs Produsen`.

**Aturan utama untuk semua halaman:** setiap halaman wajib punya filter **Tier** dan **Level** yang tetap. Tanpa itu rata-rata mencampur harga eceran dengan produsen, dan angka nasional ikut dihitung dua kali bersama provinsi. Filter halaman dipasang di panel **Filters → Filters on this page**.

Cara memasang filter halaman (dipakai berulang):
1. Klik area kosong di kanvas (jangan klik visual).
2. Panel **Filters** → seret kolom (misalnya `Tier[Nama]`) ke **Filters on this page**.
3. Pilih **Basic filtering**, centang nilainya, misalnya `Pasar Tradisional`.

---

### Halaman 1: Ringkasan

Ganti nama halaman: klik dua kali tab `Page 1` di bawah → `Ringkasan`.

**Filter halaman:** `Wilayah[Level]` = `Nasional`.

**Slicer (pemilih):**
1. Visualizations → **Slicer**. Seret `Komoditas[Nama]` ke **Field**. Format → Slicer settings → Options → Style **Dropdown**; Selection → **Single select** ON. Pilih `Cabai Rawit Merah`.
2. Slicer kedua: `Tier[Nama]`. Dropdown, **Single select** ON. Pilih `Pasar Tradisional`.
3. Slicer ketiga: `Kalender[Tanggal]`. Style **Between** (rentang tanggal).

Single select wajib: measure perubahan dan disparitas hanya bermakna untuk satu komoditas pada satu tingkat pasar.

**Kartu KPI (3 buah):** Visualizations → **Card**, satu per measure:
- `Harga Terakhir`
- `Perubahan MoM %`
- `Perubahan YoY %`

**Grafik tren:** Visualizations → **Line chart**.
- X-axis: `Kalender[Bulan]`
- Y-axis: `Harga Rata-rata`

Judul visual (Format → General → Title): "Harga rata-rata nasional per bulan".

**Footer sumber:** Insert → **Text box** di bawah halaman: `Sumber: Bank Indonesia, PIHPS (tidak resmi)`. Salin text box ini ke setiap halaman.

---

### Halaman 2: Antar Provinsi

Halaman baru (tombol **+** di bawah) → nama `Antar Provinsi`.

**Filter halaman:**
- `Wilayah[Level]` = `Provinsi`
- `Tier[Nama]` = `Pasar Tradisional`

**Slicer:** `Komoditas[Nama]` (Dropdown, Single select) dan `Kalender[Tanggal]` (Between).

Tip: agar pilihan komoditas sama di semua halaman, pilih slicer → View → **Sync slicers** → centang halaman lain.

**Peta:** Visualizations → **Filled map**.
- Location: `Wilayah[Nama]`
- Tooltips: `Harga Rata-rata`
- Format → Fill colors → **fx** → Format style **Gradient**, berdasarkan `Harga Rata-rata`.

Kalau peta tidak muncul (pengaturan keamanan peta mati): File → Options → **Security** → centang "Use Map and Filled Map visuals". Kalau masih bermasalah, ganti dengan **Clustered bar chart**: Y-axis `Wilayah[Nama]`, X-axis `Harga Rata-rata`, urutkan menurun.

**Kartu (3 buah):** `Disparitas Provinsi`, `Provinsi Termahal`, `Provinsi Termurah`.

**Bar ranking:** **Clustered bar chart**, Y-axis `Wilayah[Nama]`, X-axis `Harga Rata-rata`. Klik **...** pada visual → Sort axis → `Harga Rata-rata`, Descending.

---

### Halaman 3: Musiman

Halaman baru → `Musiman`.

**Filter halaman:**
- `Wilayah[Level]` = `Nasional`
- `Tier[Nama]` = `Pasar Tradisional`

**Slicer:** `Komoditas[Nama]` (Dropdown, Single select).

**Heatmap:** Visualizations → **Matrix**.
- Rows: `Kalender[Tahun]`
- Columns: `Kalender[BulanNama]` (sudah urut Januari–Desember karena diurutkan menurut `BulanKe`)
- Values: `Harga Rata-rata`

Warnai: pilih matrix → Format → **Cell elements** → **Background color** ON → **fx** → Gradient, warna rendah terang ke tinggi gelap.

Yang perlu dilihat: pilih `Cabai Rawit Merah` atau `Bawang Merah Ukuran Sedang`, lalu cari bulan sebelum Lebaran yang menggelap.

---

### Halaman 4: Eceran vs Produsen

Halaman baru → `Eceran vs Produsen`.

Halaman ini memakai tabel `Margin`, yang tidak punya Tier (Margin sudah membandingkan eceran dan produsen di setiap baris). Jadi **tidak ada filter Tier** di sini.

**Slicer:** `Komoditas[Nama]` (Dropdown, Single select), `Kalender[Tanggal]` (Between).

**Grafik garis, nasional:** **Line chart**.
- X-axis: `Kalender[Bulan]`
- Y-axis: seret `Margin[Eceran]` dan `Margin[Produsen]`. Di sumur Y-axis, klik panah di tiap kolom → ubah agregasinya ke **Average**.
- **Filter visual** (bukan halaman): pilih grafik → Filters → **Filters on this visual** → `Wilayah[Level]` = `Nasional`.

**Kartu, provinsi:**
1. Card `Margin %`. Filters on this visual: `Wilayah[Level]` = `Provinsi`.
2. Card `Hari Terbalik %`. Filters on this visual: `Wilayah[Level]` = `Provinsi`.

**Catatan di bawah kartu Hari Terbalik:** text box berisi
`Harga produsen hanya bermakna di daerah penghasil, jadi di sebagian provinsi harga eceran tercatat lebih murah.`

Kenapa filter visual, bukan halaman: grafik garis memakai angka nasional, sedangkan kartu memakai angka provinsi. Kedua angka itu berbeda jauh (0,59% vs 6,85%) dan hanya bermakna masing-masing.

---

### Selesai membangun

1. Cek tiap halaman: angka muncul, tidak ada visual kosong atau error.
2. Kabari saya. Saya akan memberi tahu kapan menekan **Ctrl+S**: kali ini aman, karena yang berubah hanya report, dan model di disk sudah sama dengan model live.
3. Setelah tersimpan, ambil screenshot tiap halaman (Win+Shift+S) ke `docs/img/`:
   `1-ringkasan.png`, `2-provinsi.png`, `3-musiman.png`, `4-margin.png`, plus `model.png` dari Model view.
4. Ekspor PDF: File → **Export** → **Export to PDF** → simpan sebagai `docs/pbi-pangan.pdf`.

---

## Bagian 2. Cara model dibangun

Bagian ini menjelaskan apa yang sudah jadi dan kenapa begitu. Tiap bagian ditutup pertanyaan wawancara yang mungkin muncul, beserta jawabannya.

### 2.1 Sumber data: Parquet lokal lewat parameter

Lima file Parquet dari proyek [harga-pangan](https://github.com/v0rein/harga-pangan) ada di folder `data/`. Semua query membacanya lewat satu parameter Power Query bernama `DataFolder`, berisi `D:\Portofolio\pbi-pangan\data\`.

```m
Source = Parquet.Document(File.Contents(DataFolder & "price.parquet"))
```

**Kenapa parameter, bukan path langsung.** Kalau path ditulis di setiap query, orang lain yang meng-clone repo ini harus menyunting 5 query. Dengan parameter, cukup satu nilai yang diubah: Home → Transform data → Manage parameters.

**Kenapa Parquet lokal, bukan URL.** `Parquet.Document` resmi hanya mendukung file lokal, Azure Blob, dan ADLS Gen2. Lewat `Web.Contents` harus dibungkus `Binary.Buffer`, yang memuat seluruh file ke memori dan rawan gagal.

> **Wawancara: kenapa pakai parameter untuk sumber data?**
> Supaya path tidak tersebar di banyak query, dan proyek bisa dipindah folder atau dibagikan tanpa menyunting query satu per satu. Pola yang sama dipakai untuk memisah lingkungan dev dan produksi.

### 2.2 Power Query: memfilter di hulu

Tabel `Harga` dibangun dari `price.parquet`, 17,3 juta baris, lalu disaring:

```m
Kept = Table.SelectRows(Source, each [region_level] <= 1 and not [withdrawn])
```

Hasilnya 5.448.122 baris. Dua filter itu ada alasannya:

- `region_level <= 1` menyimpan angka nasional dan 34 provinsi, membuang level kota. Harga produsen di tingkat kota sering tidak bermakna, karena harga produsen hanya terbit di daerah penghasil.
- `not withdrawn` membuang harga yang ditarik kembali oleh Bank Indonesia. Di data saat ini jumlahnya 0, tapi filternya tetap dipasang supaya revisi sumber di masa depan tidak diam-diam masuk.

Kolom lalu diganti nama ke bahasa Indonesia (`price_idr` → `Harga`) dan tipenya dipastikan, bukan dibiarkan terdeteksi otomatis.

**Catatan penting soal kinerja.** `Parquet.Document` tidak mendukung query folding, artinya filter tidak bisa didorong ke sumber. Power BI membaca seluruh 17,3 juta baris dulu, baru memfilter. Refresh terukur 78 detik. Kalau data membesar, jalan keluarnya memotong Parquet di hulu (misalnya dengan DuckDB), bukan memperbaiki M-nya.

Tabel `Margin` dibangun dari `spread.parquet`. Tabel ini tidak punya kolom `region_level`, jadi baris kota disaring lewat pola id:

```m
Kept = Table.SelectRows(Source, each not Text.Contains([region_id], "/"))
```

Lalu ditambah kolom penanda, bukan dibuang:

```m
WithFlag = Table.AddColumn(Renamed, "Terbalik", each [Eceran] < [Produsen], type logical)
```

Ada 57.703 baris di mana harga eceran lebih murah daripada harga produsen. Itu bukan data rusak, melainkan kenyataan bahwa harga produsen hanya terbit di daerah penghasil. Barisnya ditandai supaya bisa dihitung dan dijelaskan, tidak dihapus.

Tabel `Komoditas` memetakan kategori dari nama komoditas, karena `category_id` di sumber tidak punya tabel nama:

```m
WithKategori = Table.AddColumn(Renamed, "Kategori",
    each List.First(List.Select(Prefixes, (p) => Text.StartsWith([Nama], p)), null), type text)
```

> **Wawancara: kenapa memfilter di Power Query, bukan dengan DAX?**
> Baris yang tidak pernah dipakai sebaiknya tidak masuk model. Memfilter di M memperkecil model dan mempercepat semua measure. Filter DAX harus dievaluasi ulang setiap kali visual digambar.

> **Wawancara: apa itu query folding, dan kenapa di sini tidak terjadi?**
> Folding adalah kemampuan Power Query menerjemahkan langkah transformasi menjadi query di sumber data, misalnya `WHERE` di SQL, sehingga penyaringan dikerjakan di sumber. Konektor Parquet file tidak mendukungnya, jadi seluruh file dibaca dulu. Yang mengecil adalah ukuran model, bukan waktu baca.

### 2.3 Model bintang

Tujuh tabel: dua fakta (`Harga`, `Margin`), empat dimensi (`Komoditas`, `Wilayah`, `Tier`, `Kalender`), dan satu tabel khusus measure (`_Measures`).

```
  Kalender ──┐        ┌── Komoditas
             ├─ Harga ─┤
  Tier ──────┘        └── Wilayah

  Kalender ──┐         ┌── Komoditas
             ├─ Margin ─┤
             ┘         └── Wilayah
```

Tujuh relasi, semuanya banyak-ke-satu dengan **arah filter tunggal** (single direction). Relasi dua arah sengaja dihindari: arah dua membuka jalur filter yang ambigu saat dua tabel fakta berbagi dimensi yang sama, dan hasilnya sulit ditelusuri.

`Margin` tidak tersambung ke `Tier`, karena setiap barisnya sudah merupakan perbandingan antar tingkat pasar (eceran vs produsen).

`Kalender` adalah tabel kalkulasi DAX 2018–2026 yang **ditandai sebagai date table** (Mark as date table). Tanpa itu, fungsi kecerdasan waktu DAX tidak bisa diandalkan. `BulanNama` diurutkan menurut `BulanKe`, supaya heatmap urut Januari–Desember, bukan April–Agustus–Desember menurut alfabet.

> **Wawancara: kenapa skema bintang, bukan satu tabel besar?**
> Dimensi yang terpisah membuat slicer dan pengelompokan konsisten di semua visual, tidak ada duplikasi nama, dan mesin VertiPaq memampatkan tabel fakta yang sempit jauh lebih baik.

> **Wawancara: kenapa arah filter tunggal?**
> Arah dua bisa menciptakan jalur filter berganda, dan dengan dua tabel fakta yang berbagi dimensi, hasilnya bisa membengkak tak terduga. Arah tunggal membuat aliran filter bisa dibaca langsung dari diagram.

### 2.4 Measure DAX

Sepuluh measure, semuanya di tabel `_Measures`, dikelompokkan per halaman lewat display folder.

**Yang sederhana:**

```dax
Harga Rata-rata = AVERAGE(Harga[Harga])
Margin Rata-rata = AVERAGE(Margin[Selisih])
```

**Perubahan bulanan.** Yang perlu dijaga: membandingkan bulan setengah jalan dengan bulan penuh akan menyesatkan. Jadi measure selalu memakai rata-rata bulanan dari bulan terakhir dalam konteks:

```dax
Perubahan MoM % =
VAR TglAkhir = MAX(Kalender[Tanggal])
VAR Mth  = CALCULATE(AVERAGE(Harga[Harga]), ALL(Kalender), Kalender[Bulan] = EOMONTH(TglAkhir, -1) + 1)
VAR Prev = CALCULATE(AVERAGE(Harga[Harga]), ALL(Kalender), Kalender[Bulan] = EOMONTH(MAX(Kalender[Tanggal]), -2) + 1)
RETURN IF(ISBLANK(Mth) || ISBLANK(Prev), BLANK(), DIVIDE(Mth - Prev, Prev))
```

Tiga hal yang disengaja:
- `EOMONTH(tgl, -1) + 1` menghasilkan tanggal 1 bulan tersebut, tanpa merakit tanggal dari tahun dan bulan.
- `ALL(Kalender)` melepas filter tanggal, supaya bulan sebelumnya tetap terbaca meski slicer menyaring bulan ini.
- `IF(ISBLANK(...))` mengembalikan kosong bila salah satu bulan tidak punya data. Tanpa ini, bulan yang hilang akan tampak sebagai turun 100%. Karena itu YoY 2018 kosong: tidak ada 2017 untuk dibandingkan.

Catatan kecil: nama variabel `TglAkhir` dipakai karena `LastDate` ditolak DAX, bentrok dengan fungsi bawaan `LASTDATE`.

**Disparitas antar provinsi**, dengan penjaga:

```dax
Disparitas Provinsi =
VAR Provs = CALCULATETABLE(
    ADDCOLUMNS(VALUES(Wilayah[Nama]), "@avg", CALCULATE(AVERAGE(Harga[Harga]))),
    Wilayah[Level] = "Provinsi")
RETURN IF(HASONEVALUE(Komoditas[KomoditasID]) && HASONEVALUE(Tier[TierID]),
    MAXX(Provs, [@avg]) - MINX(Provs, [@avg]))
```

`HASONEVALUE` adalah intinya. Selisih termahal-termurah hanya bermakna untuk satu komoditas pada satu tingkat pasar. Tanpa penjaga ini, rata-rata akan mencampur harga beras dengan harga daging sapi, dan harga eceran dengan harga produsen, lalu memunculkan angka yang kelihatan meyakinkan tapi tidak berarti apa pun. Measure memilih kosong daripada menyesatkan. Itu sebabnya slicer komoditas wajib single-select.

`Wilayah[Level] = "Provinsi"` membuang baris nasional, yang kalau ikut akan hampir selalu menempati salah satu ujung ekstrem.

**Hari Terbalik %:**

```dax
Hari Terbalik % = DIVIDE(COUNTROWS(FILTER(Margin, Margin[Terbalik])), COUNTROWS(Margin))
```

Namanya "hari", tapi yang dihitung sebenarnya **baris** (kombinasi wilayah-hari), bukan hari kalender. Kalau ditanya saat wawancara, jawab apa adanya: nama itu dipilih agar mudah dibaca pengguna, dan penjelasan teknisnya ada di dokumentasi.

> **Wawancara: kenapa measure memakai `BLANK()`, bukan 0?**
> Nol adalah pernyataan: harganya nol, atau perubahannya nol. Kosong berarti "tidak diketahui". Mencampur keduanya memasukkan data palsu ke grafik. Power BI juga melewati kosong saat menggambar garis, sedangkan nol membuat garis terjun ke dasar.

> **Wawancara: kenapa measure, bukan kolom kalkulasi?**
> Kolom kalkulasi dihitung sekali saat refresh dan menempel di baris, jadi tidak mengikuti filter. Measure dihitung dalam konteks filter, jadi angkanya berubah mengikuti slicer. Untuk rata-rata dan perubahan, konteks filter itulah intinya.

### 2.5 Membuktikan angkanya

Dashboard yang angkanya salah lebih berbahaya daripada tidak ada dashboard. Karena itu tiap angka kunci dibuktikan terhadap DuckDB, mesin query yang sama sekali berbeda:

```
node scripts/mcp.mjs --capture scripts/dax_checks.json checks/dax_results.csv
python scripts/check.py
```

Perintah pertama menjalankan 10 query DAX pada model yang hidup dan menyimpan hasilnya. Perintah kedua menghitung ulang angka yang sama dengan SQL di atas Parquet aslinya, lalu membandingkan. Toleransinya: jumlah baris harus persis, rata-rata 1 rupiah, pecahan 1e-6.

Hasil terakhir: **10/10 cocok**. Misalnya harga Cabai Rawit Merah nasional tingkat Pasar Tradisional tahun 2025: DAX dan DuckDB sama-sama Rp65.790,23.

Pengecekan ini juga diuji negatif: satu query sengaja dibuat salah, dan `check.py` benar-benar gagal (exit 1). Pengecekan yang tidak pernah bisa gagal tidak membuktikan apa pun.

> **Wawancara: bagaimana kamu tahu measure-nya benar?**
> Saya menghitung ulang angka yang sama dengan mesin lain, DuckDB di atas file sumbernya, lalu membandingkan otomatis dengan toleransi eksplisit. Saya juga menguji pengecekannya sendiri dengan merusak satu query, untuk memastikan ia memang bisa gagal.

### 2.6 Yang ditulis lewat MCP

Model ini dibangun lewat Power BI Modeling MCP, bukan klik di Desktop: tabel, kolom, relasi, dan measure dibuat melalui perintah, lalu TMDL diekspor ke disk. Halaman dan visual tetap dikerjakan dengan tangan, karena MCP tidak bisa menyentuh report.

Satu jebakan yang ditemukan: dengan fitur "Detect and reload external PBIP changes" aktif, menekan Ctrl+S setelah MCP mengubah model akan **menimpa model dengan isi disk** dan menghapus tabel yang baru dibuat. Arah sinkron yang benar adalah MCP menulis TMDL ke disk, lalu Desktop memuat ulang.

> **Wawancara: kenapa PBIP, bukan PBIX?**
> PBIX itu berkas biner: tidak bisa di-diff, tidak bisa di-review. PBIP menyimpan model sebagai TMDL dan halaman sebagai JSON, keduanya teks, jadi perubahan satu measure terlihat sebagai satu baris diff di git dan bisa ditinjau seperti kode biasa.

