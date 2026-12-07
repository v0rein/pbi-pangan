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

_(menyusul: Power Query, relasi, tiap measure DAX, dan pertanyaan wawancara)_
