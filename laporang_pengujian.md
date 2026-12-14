# Pengujian Prototype LITTLEBITES

## 1. Pendahuluan

Pengujian prototype LITTLEBITES dilakukan untuk memastikan setiap komponen utama sistem dapat berjalan sesuai dengan fungsi yang dirancang. Pengujian dilaksanakan menggunakan Google Colab dengan bahasa pemrograman Python dan dataset komposisi pangan yang telah diproses.

Metode pengujian yang digunakan adalah **Black Box Testing**, yaitu pengujian berdasarkan masukan (*input*) dan keluaran (*output*) sistem tanpa berfokus pada struktur internal kode program.

Pengujian ini mencakup pencarian bahan pangan, integrasi panduan WHO, pemeriksaan data komposisi pangan, panduan usia bayi, serta pencatatan riwayat pengenalan makanan dan respons yang diamati oleh orang tua.

## 2. Tujuan Pengujian

Pengujian prototype LITTLEBITES bertujuan untuk:

1. Memastikan fungsi pencarian bahan pangan dapat menampilkan hasil berdasarkan kata kunci.
2. Memastikan panduan WHO dapat diintegrasikan dengan hasil pencarian berdasarkan kategori bahan pangan.
3. Memastikan sistem dapat memeriksa ketersediaan data komposisi pangan.
4. Memastikan panduan usia bayi ditampilkan sesuai rentang usia yang didukung.
5. Memastikan pencatatan pengenalan makanan dan respons dapat berjalan.
6. Memastikan sistem menolak input yang tidak valid dan mencegah pencatatan duplikat.

## 3. Lingkungan Pengujian

| Komponen | Keterangan |
|---|---|
| Nama sistem | LITTLEBITES |
| Jenis pengujian | Black Box Testing |
| Platform | Google Colab |
| Bahasa pemrograman | Python |
| Pengolahan data | Pandas |
| Metode pencarian | TF-IDF dan Cosine Similarity |
| Dataset | Dataset komposisi pangan Bapanas |
| Sumber panduan | WHO Guideline for complementary feeding of infants and young children 6–23 months of age (2023) |
| Data pengujian | Data simulasi profil bayi dan riwayat makanan |

## 4. Skenario dan Hasil Pengujian

### 4.1 Pengujian Pencarian Bahan Pangan

Pengujian dilakukan untuk memastikan sistem dapat menemukan bahan pangan berdasarkan kata kunci yang dimasukkan pengguna.

| ID | Input | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-01 | `ikan` | Menampilkan bahan pangan yang memiliki kemiripan dengan kata kunci ikan | Menampilkan beberapa jenis ikan | Berhasil |
| TC-02 | `ayam` | Menampilkan bahan pangan yang relevan dengan kata kunci ayam | Menampilkan Daging Ayam dan Telur Ayam | Berhasil |
| TC-03 | `buah` | Menampilkan bahan pangan dalam kategori buah | Menampilkan Apel, Jeruk, Pepaya, dan Pisang | Berhasil |
| TC-04 | `sayuran` | Menampilkan bahan pangan dalam kategori sayuran | Menampilkan Bayam, Wortel, dan Kacang Panjang | Berhasil |
| TC-05 | `kacang` | Menampilkan bahan pangan yang relevan dengan kata kunci kacang | Menampilkan Kacang Tanah, Kacang Kedelai, dan Kacang Panjang | Berhasil |
| TC-06 | `umbi-umbian` | Menampilkan bahan pangan dalam kategori umbi-umbian | Menampilkan Kentang dan Ubi Jalar | Berhasil |

### 4.2 Pengujian Integrasi Panduan WHO

Pengujian dilakukan untuk memastikan hasil pencarian bahan pangan dapat dihubungkan dengan panduan WHO berdasarkan kategori bahan pangan yang telah ditentukan dalam prototype.

| ID | Input | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-07 | Pencarian `ikan` | Menampilkan panduan WHO-05 tentang pangan hewani | Panduan WHO-05 berhasil ditampilkan | Berhasil |
| TC-08 | Pencarian `buah` | Menampilkan panduan WHO-06 tentang buah dan sayuran | Panduan WHO-06 berhasil ditampilkan | Berhasil |
| TC-09 | Pencarian `sayuran` | Menampilkan panduan WHO-06 tentang buah dan sayuran | Panduan WHO-06 berhasil ditampilkan | Berhasil |

### 4.3 Pengujian Pemeriksaan Data Komposisi Pangan

Pengujian dilakukan untuk memastikan sistem dapat mengenali ketersediaan data komposisi pangan dan tidak menyimpulkan keamanan bahan pangan hanya berdasarkan ketersediaan data nutrisi.

| ID | Skenario | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-10 | Bahan pangan memiliki data komposisi | Sistem menampilkan status `informational_only` | Status `informational_only` ditampilkan | Berhasil |
| TC-11 | Bahan pangan tidak ditemukan | Sistem menampilkan status `insufficient_data` | Status `insufficient_data` ditampilkan | Berhasil |
| TC-12 | Seluruh nilai komposisi bahan pangan kosong | Sistem menampilkan status `insufficient_data` | Status `insufficient_data` ditampilkan | Berhasil |

### 4.4 Pengujian Profil dan Panduan Usia Bayi

Pengujian dilakukan untuk memastikan sistem dapat menampilkan panduan berdasarkan usia bayi yang dimasukkan pada profil.

| ID | Input Usia | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-13 | 5 bulan | Menampilkan status `di_luar_rentang_mpasi` | Status sesuai | Berhasil |
| TC-14 | 8 bulan | Menampilkan status `panduan_tersedia` | Panduan WHO-04 berhasil ditampilkan | Berhasil |
| TC-15 | 24 bulan | Menampilkan status `di_luar_rentang_panduan` | Status sesuai | Berhasil |

### 4.5 Pengujian Pencatatan Riwayat Makanan

Pengujian dilakukan untuk memastikan sistem dapat mencatat makanan yang telah diperkenalkan kepada bayi dan menampilkan riwayatnya.

| ID | Skenario | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-16 | Mencatat Ikan Bandeng sebagai makanan yang sudah diperkenalkan | Data berhasil disimpan | Data berhasil dicatat | Berhasil |
| TC-17 | Mencatat Wortel sebagai makanan yang sudah diperkenalkan | Data berhasil disimpan | Data berhasil dicatat | Berhasil |
| TC-18 | Menampilkan riwayat makanan bayi | Sistem menampilkan riwayat pengenalan dan respons | Riwayat berhasil ditampilkan | Berhasil |
| TC-19 | Mencatat kembali makanan yang sudah tercatat dengan status yang sama | Sistem menolak pencatatan duplikat | Pesan makanan sudah tercatat sebelumnya ditampilkan | Berhasil |

### 4.6 Pengujian Validasi Pencatatan Respons

Pengujian dilakukan untuk memastikan pencatatan respons hanya dapat dilakukan apabila makanan telah tercatat diperkenalkan kepada bayi.

| ID | Skenario | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-20 | Memeriksa respons Ikan Bandeng yang sudah diperkenalkan | Validasi menghasilkan `True` | `valid: True` | Berhasil |
| TC-21 | Memeriksa respons Wortel yang sudah diperkenalkan | Validasi menghasilkan `True` | `valid: True` | Berhasil |
| TC-22 | Memeriksa respons Apel yang belum diperkenalkan | Validasi menghasilkan `False` | `valid: False` | Berhasil |
| TC-23 | Memeriksa makanan yang tidak ditemukan dalam riwayat | Validasi menghasilkan `False` | `valid: False` | Berhasil |

### 4.7 Pengujian Integrasi Pencatatan Respons

Pengujian dilakukan untuk memastikan validasi pengenalan makanan telah terintegrasi langsung dengan fungsi pencatatan respons.

| ID | Skenario | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-24 | Mencatat respons Apel yang belum diperkenalkan | Sistem menolak pencatatan | Pesan pencatatan ditolak ditampilkan | Berhasil |
| TC-25 | Mencatat respons Wortel yang sudah diperkenalkan | Sistem menerima pencatatan | Respons makanan berhasil dicatat | Berhasil |
| TC-26 | Mencatat respons Wortel kembali pada hari yang sama | Sistem menolak pencatatan duplikat | Pesan respons sudah tercatat hari ini ditampilkan | Berhasil |

### 4.8 Pengujian Input Kategori Respons Tidak Valid

Pengujian dilakukan untuk memastikan sistem hanya menerima kategori respons yang telah ditentukan.

| ID | Input | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|
| TC-27 | `alergi` | Sistem menolak kategori respons yang tidak tersedia | Pesan kategori respons tidak valid ditampilkan | Berhasil |

## 5. Ringkasan Hasil Pengujian

Berdasarkan skenario pengujian yang telah dijalankan, seluruh kasus pengujian yang tercantum dalam tabel menunjukkan hasil sesuai dengan keluaran yang diharapkan.

| Keterangan | Hasil |
|---|---:|
| Total kasus pengujian yang didokumentasikan | 27 |
| Kasus dengan hasil sesuai harapan | 27 |
| Kasus dengan hasil tidak sesuai harapan | 0 |
| Persentase kesesuaian hasil pengujian | 100% |

Persentase kesesuaian dihitung menggunakan rumus:

\[
\text{Persentase} =
\frac{\text{Jumlah kasus sesuai harapan}}
{\text{Total kasus pengujian}}
\times 100\%
\]

\[
= \frac{27}{27} \times 100\% = 100\%
\]

Hasil tersebut menunjukkan bahwa fungsi-fungsi yang diuji pada prototype LITTLEBITES telah menghasilkan keluaran sesuai dengan skenario pengujian yang ditetapkan.

## 6. Batasan Pengujian

Pengujian ini memiliki beberapa batasan yang perlu diperhatikan:

1. Pengujian dilakukan pada prototype berbasis Google Colab dan belum menggunakan aplikasi dengan antarmuka pengguna berbasis web atau mobile.
2. Data profil bayi dan riwayat makanan masih disimpan menggunakan DataFrame di memori, sehingga belum menggunakan penyimpanan database permanen.
3. TF-IDF dan Cosine Similarity digunakan untuk mengukur kemiripan teks antara kata kunci dan katalog bahan pangan. Nilai kemiripan tidak menunjukkan tingkat keamanan, kecukupan gizi, atau kelayakan bahan pangan untuk bayi.
4. Data komposisi pangan Bapanas digunakan sebagai informasi komposisi. Ketersediaan nilai nutrisi tidak dapat digunakan sebagai satu-satunya dasar untuk menyimpulkan keamanan bahan pangan.
5. Integrasi panduan WHO dilakukan berdasarkan pemetaan kategori bahan pangan yang digunakan dalam prototype. Panduan tersebut merupakan informasi umum dan bukan penilaian klinis terhadap setiap bahan pangan.
6. Pencatatan respons hanya merepresentasikan pengamatan orang tua. Sistem tidak melakukan diagnosis alergi, intoleransi, atau kondisi medis lainnya.
7. Pengujian belum mencakup validasi keamanan pangan secara klinis, pengujian oleh tenaga kesehatan, pengujian keamanan aplikasi, dan pengujian performa pada lingkungan produksi.

## 7. Kesimpulan

Berdasarkan pengujian Black Box yang telah dilakukan, prototype LITTLEBITES berhasil menjalankan fungsi-fungsi dasar yang telah diimplementasikan. Sistem dapat melakukan pencarian bahan pangan menggunakan TF-IDF dan Cosine Similarity, menampilkan panduan WHO berdasarkan pemetaan kategori, memeriksa ketersediaan data komposisi, serta mengelola profil dan riwayat pengenalan makanan bayi.

Selain itu, sistem dapat melakukan validasi sebelum pencatatan respons, menolak kategori respons yang tidak valid, dan mencegah pencatatan duplikat berdasarkan aturan yang diterapkan pada prototype.

Dengan demikian, prototype LITTLEBITES telah memenuhi hasil pengujian fungsional dasar yang dilakukan pada lingkungan Google Colab. Namun, pengembangan lebih lanjut tetap diperlukan, terutama dalam penerapan database permanen, pengembangan antarmuka pengguna, pengujian keamanan sistem, dan validasi aturan bersama sumber serta tenaga ahli yang relevan.
