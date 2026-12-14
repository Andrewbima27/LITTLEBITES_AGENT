# Daftar pangan personal LITTLEBITES

Status prototipe, 14 Desember 2026. Gunakan data sintetis untuk demonstrasi.

## Data dan cakupan

- Dataset komposisi di `dataset/food_dataset_bapanas_gabungan.xlsx`, lembar `data_lengkap`, berisi 22 komoditas dan 1.210 baris. Nama komoditas menghubungkan workbook dan tabel `food_items`. Kelompok di `app/search_engine.py` adalah klasifikasi internal. Mulai ulang API jika workbook berubah.
- Rujukan [WHO 2023, ISBN 978-92-4-008186-4](https://www.who.int/publications/i/item/9789240081864). Implementasi memakai ekstraksi lokal `app/data/littlebites_who_knowledge_v1.json` versi 1.0.0. Bagian 3.3.1 (hlm. 20) dan 3.4.1 (hlm. 24) sudah dicocokkan dengan [PDF asli WHO](https://iris.who.int/server/api/core/bitstreams/5abca011-4db2-4cf1-b959-45b756f7b600/content) pada 14 Desember 2026. Tinjauan tenaga kesehatan tetap diperlukan sebelum pilot.
- [WHO, Complementary feeding](https://www.who.int/health-topics/complementary-feeding), diakses 14 Desember 2026. Ringkasan edukatif memakai tahapan tekstur sekitar 6, 8 dan 12 bulan, perubahan frekuensi pada 9 bulan, serta contoh risiko tersedak dari wortel mentah. Rentang terakhir dibatasi sampai 23 bulan mengikuti cakupan aplikasi. Halaman ini bukan sumber aturan usia untuk 22 komoditas.
- WHO-CF-004, bagian 3.3.1, rekomendasi 3. Ambang prototipe WHO-04 adalah 180 hari. Pedoman populasi tidak menetapkan kesiapan individu. Perhitungan hari menggunakan tanggal server. Cakupan berakhir pada ulang tahun kedua, dengan pembulatan ke hari terakhir bulan untuk kelahiran 29 Februari.
- WHO-CF-007, bagian 3.4.1. Pengingat risiko tersedak untuk bentuk sajian kacang hanya bersifat edukatif. Tidak menetapkan usia pengenalan spesifik, cara pengolahan atau alergi.
- Tidak ada matriks usia minimum per komoditas dalam ekstraksi. Rotasi bulanan adalah variasi isi tampilan yang dibuat LITTLEBITES. Rotasi tidak berasal dari WHO dan tidak membatasi pencarian suatu bahan atas dasar medis.

## Alur keputusan

`GET /recommendations/search?baby_id=ID&browse=true&top_n=22` memerlukan autentikasi pemilik profil. Riwayat tanda bahaya mendapat prioritas di atas keputusan usia. Jika proses ditahan, tampilkan pesan dan tindakan dari API. Kondisi itu berbeda dari pencarian tanpa hasil.

Dengan kata kunci kosong dan `browse=true`, sistem menampilkan maksimal satu contoh per kelompok internal. Pangan hewani digabung untuk variasi tampilan. Tiap kelompok diurutkan menurut nama. Indeks bergeser setiap bulan kalender usia mulai bulan keenam. Jumlah dan isi contoh bergantung pada katalog dan riwayat. Dengan kata kunci, TF-IDF mencari semua nama atau kelompok yang sesuai tanpa rotasi.

`recorded_foods` memisahkan riwayat dari contoh baru. Semua contoh baru berstatus `REVIEW`. Usia dan riwayat saja belum cukup untuk menyatakan kelayakan. Masih diperlukan validasi kesiapan perkembangan, tekstur, pengolahan, kebersihan, risiko tersedak dan alergen. Tidak tersedia pemetaan protein atau bukti reaktivitas silang untuk mengambil keputusan individual. Pengenalan di jurnal tetap dapat dicatat walaupun daftar ditahan.

`POST /chat` memerlukan token dan `baby_id`. Jika ada tanda bahaya, usia di luar cakupan atau riwayat yang perlu ditinjau, server menjawab tanpa memanggil Gemini. Jika Gemini dikonfigurasi, pertanyaan umum MPASI yang lolos pemeriksaan beserta ringkasan panduan otomatis dikirim ke Google untuk menyusun jawaban edukatif. Pertanyaan di luar topik diarahkan kembali ke MPASI. Jangan memasukkan identitas atau catatan medis. Aplikasi tidak mengirim nama, tanggal lahir atau jurnal profil. Filter teks memeriksa beberapa ungkapan dan angka, namun tidak menjamin kebenaran medis. Jika layanan gagal atau jawaban ditolak, aplikasi menggunakan panduan lokal. Ketika ada pembatasan, pertanyaan umum tetap dapat dijawab secara lokal dengan pengingat untuk mengikuti arahan dokter.

## Pemeriksaan sajian dan laporan pengasuh

Di Pencarian Kandidat, pilih profil. Gunakan **Pemicu dan arahan dokter** untuk melaporkan pembatasan. Klik **Periksa sajian** di kartu kandidat untuk memeriksa satu sajian. Hasil berlaku untuk jawaban dan profil saat pemeriksaan. Ulangi pemeriksaan jika keadaan berubah. Perubahan di perangkat lain tidak disinkronkan secara langsung.

- Jalankan `python init_db.py` sebelum menjalankan API pada database pengembangan lama. Tabel tambahan `food_precautions` menyimpan satu laporan per profil dan bahan. Hanya pemilik profil dapat menambah dan mengoreksi laporan lewat `POST /baby-profiles/{baby_id}/precautions` dan `DELETE /baby-profiles/{baby_id}/precautions/{food_id}`. Koreksi menghapus laporan itu, tanpa mengubah jurnal atau laporan untuk bahan lain.
- `suspected` dan `doctor_review` menghasilkan `REVIEW`. Arahan dokter untuk meninjau bahan tertentu dapat merujuk pemicu lain pada profil tersebut. Laporan diagnosis dengan instruksi menghindari semua bentuk bahan yang sama menghasilkan `BLOCK`. Semua arahan ini dilaporkan pengasuh dan belum diverifikasi. Pembatasan yang lebih sempit tetap perlu ditinjau.
- `POST /recommendations/assess` memeriksa ulang usia dan riwayat, termasuk tanda bahaya. Identitas bahan diperiksa menggunakan ID katalog, termasuk bahan tambahan yang dilaporkan. Campuran tetap perlu ditinjau meskipun tidak ditemukan pemicu. Aplikasi tidak membaca label atau mendeteksi kontaminasi.
- Setiap dugaan pemicu pada profil memerlukan jawaban tersendiri. Ketidakpastian tentang kaitannya menghasilkan `REVIEW`. Untuk diagnosis dengan larangan semua bentuk, pengasuh harus melaporkan arahan dokter untuk sajian baru. Jawaban tidak bisa meloloskan bahan yang dibatasi secara langsung. Respons seperti “tidak ada ruam” saja belum membuktikan tidak ada gejala lain.
- Kesiapan, tekstur, tersedak, pemasakan, kebersihan, pengawasan dan risiko alergi dinilai melalui jawaban pengasuh. Informasi yang kurang menghasilkan `REVIEW`. Masalah penyajian menghasilkan `MODIFY`. Hanya bahan tunggal baru yang lolos pemeriksaan dapat memperoleh `PASS`. Setelah itu aplikasi membandingkan komposisi gizi dengan riwayat tanpa reaksi yang tidak dibatasi. Skor hanya mengurutkan sajian yang lolos pada halaman ini. Tidak ada perhitungan peluang alergi.
- Klasifikasi teks mengandalkan kata kunci dan bisa keliru. Jangan mengandalkan aplikasi untuk mengenali keadaan darurat. Sebelum pilot diperlukan tinjauan dokter anak atau alergolog, validasi aturan dan pengujian pada konteks Indonesia.

### Rujukan tambahan dan batas bukti

- [EAACI, pedoman tata laksana alergi pangan IgE, rekomendasi 1 dan 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11724237/) membedakan penghindaran pemicu atau bentuk spesifik dari mempertahankan pangan yang ditoleransi. [NICE CG116](https://www.nice.org.uk/guidance/cg116/chapter/Recommendations) membahas penilaian riwayat klinis.
- [IgE-Mediated Fish Allergy in Children, 2021, bagian 4.1 dan 4.5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7830012/) menjelaskan parvalbumin dan variasi reaksi antarikan. Pengingat di kartu ikan bersifat edukasi. Tidak ada pasangan protein yang diaktifkan untuk memprediksi reaksi silang individual.
- [NHS tentang alergi pangan](https://www.nhs.uk/best-start-in-life/baby/weaning/safe-weaning/food-allergies/), [CDC tentang kesiapan dan pengenalan pangan](https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/when-what-and-how-to-introduce-solid-foods.html) dan [risiko tersedak](https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/choking-hazards.html) mendasari pertanyaan edukatif. Formulir ini belum divalidasi sebagai instrumen klinis.
- [CDC tentang merkuri](https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/foods-and-drinks-to-avoid-or-limit.html) menyebut tuna mata besar. Entri generik Ikan Tuna tetap memerlukan klarifikasi spesies.

## Pengujian lokal

Dari direktori backend, gunakan lingkungan Python proyek. Untuk database pengembangan yang sudah dikonfigurasi, `python init_db.py` membuat tabel jika belum ada dan menambahkan nama komoditas yang belum tercatat. Tidak ada penghapusan atau penggantian ID. Jangan menjalankannya pada data produksi tanpa pemeriksaan terpisah.

Jalankan `python -m unittest discover -s tests -v`. Pengujian menggunakan SQLite di memori dan tidak memanggil Gemini. Dari direktori frontend, jalankan `npm run build` dan `npx eslint src/App.jsx src/components/Discovery.jsx src/components/ChatBot.jsx`.

## Referensi protein alergen

Versi 1 dalam `app/data/allergen_references.json` memuat 27 contoh protein dari [WHO/IUIS Allergen Nomenclature](https://allergen.org/). Setiap kode dicocokkan dengan halaman detail berdasarkan ID registri pada 14 Desember 2026. Data lokal dibaca saat API dimulai. Tidak ada data anak yang dikirim ke registri.

- Sepuluh komoditas memiliki contoh protein berdasarkan bahan. Telur dan daging ayam menggunakan entri terpisah.
- Jeruk, pisang dan tuna menggunakan contoh spesies. Nama komoditas belum memastikan spesies sajian. Sembilan bahan lainnya serta campuran berstatus belum dipetakan.
- Referensi tampil di hasil pencarian dan riwayat. Kode menunjukkan nomenklatur, tanpa memastikan kandungan sajian, sensitisasi atau alergi anak. Kesamaan nama protein tidak memicu perubahan keputusan.
- Untuk perluasan, verifikasi spesies, bagian pangan, rute paparan pangan dan halaman entri. Naikkan versi, catat tanggal pemeriksaan dan uji ulang. Setiap hubungan klinis memerlukan bukti dan tinjauan tersendiri sesuai bagian 7.6 dokumen induk.
