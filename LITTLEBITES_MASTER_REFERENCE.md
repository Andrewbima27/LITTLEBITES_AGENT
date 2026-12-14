# LITTLEBITES MASTER REFERENCE

## Dokumen Acuan Utama Proyek, Produk, Arsitektur, dan Pengembangan

**Nama proyek:** LITTLEBITES  
**Nama agen:** Littly  
**Versi dokumen:** 1.1  
**Tanggal:** 10 Desember 2026  
**Status:** Active Development  
**Fungsi dokumen:** Single source of truth untuk menjaga arah produk, implementasi, dan pengembangan LITTLEBITES.

------------------------------------------------------------------------

# 0. CARA MENGGUNAKAN DOKUMEN INI

Dokumen ini menjadi acuan utama ketika membahas, merancang, memperbaiki, atau menambahkan fitur LITTLEBITES.

## Aturan untuk setiap sesi pengembangan

1.  Baca dokumen ini sebelum mengusulkan perubahan besar.
2.  Ikuti visi produk, arsitektur, batasan keselamatan, dan roadmap yang tercantum di sini.
3.  Bedakan fitur yang sudah ada, fitur yang sedang diperbaiki, dan fitur yang baru direncanakan.
4.  Jangan menyatakan fitur selesai hanya karena kodenya sudah dibuat atau berhasil di-compile.
5.  Periksa kode aktual yang dikirim pengguna sebelum memberikan perubahan kode.
6.  Jika ada kesalahan, berikan kode pengganti yang lengkap dan tunjukkan lokasi penggantiannya. Jangan hanya memberikan langkah umum.
7.  Jangan menulis ulang file atau modul yang sudah benar tanpa alasan teknis yang jelas.
8.  Kerjakan satu prioritas sampai selesai dan diuji sebelum pindah ke prioritas berikutnya.
9.  Jangan menambah teknologi, algoritma, tabel, atau fitur hanya agar proyek terlihat lebih kompleks.
10. Jangan mengubah arah produk tanpa persetujuan pengguna.
11. Gunakan bahasa Indonesia yang jelas, ringkas, dan langsung ke inti saat mendampingi pengembangan.
12. Pengguna ingin menyalin kode sendiri. Berikan kode di percakapan dan jangan membuat atau mengubah program secara otomatis kecuali diminta.
13. Untuk perintah pengembangan Windows, utamakan PowerShell.
14. Jika informasi repository belum tersedia, minta file atau output perintah yang paling relevan. Jangan menebak struktur proyek.
15. Setelah perubahan, berikan perintah pengujian dan minta hasilnya sebelum menyatakan modul selesai.

## Urutan sumber kebenaran

Jika ada perbedaan informasi, gunakan urutan berikut:

1.  Kode aktual dan hasil pengujian terbaru yang diberikan pengguna.
2.  Keputusan terbaru yang secara eksplisit disetujui pengguna.
3.  Dokumen MASTER REFERENCE ini.
4.  Proposal dan dokumen pendukung proyek.
5.  Asumsi teknis. Asumsi harus diberi label dan tidak boleh dianggap sebagai fakta.

Dokumen ini adalah pedoman arah proyek, bukan pengganti pemeriksaan kode terbaru atau verifikasi pedoman kesehatan.

------------------------------------------------------------------------

# 1. IDENTITAS DAN VISI PRODUK

## 1.1 Nama produk

**LITTLEBITES**

**Tagline konseptual:** Evidence-informed, personalized, and safety-aware complementary feeding companion.

**Agen utama:** Littly.

## 1.2 Visi

LITTLEBITES adalah aplikasi pendamping edukasi MPASI berbasis web yang membantu orang tua memahami pengenalan makanan pendamping ASI, menemukan ide pangan dan menu, mencatat riwayat pengenalan makanan, serta memahami respons bayi.

LITTLEBITES menggunakan pendekatan hybrid intelligent agent. Sistem menggabungkan aturan berbasis pengetahuan, pencarian informasi, pemrosesan data komposisi pangan, personalisasi, validasi keselamatan, dan AI generatif untuk menjelaskan informasi.

LITTLEBITES bukan dokter digital, bukan alat diagnosis alergi, bukan alat diagnosis penyakit, dan bukan pengganti dokter anak atau tenaga kesehatan.

## 1.3 Masalah yang ingin diselesaikan

LITTLEBITES berfokus pada kebutuhan berikut:

- Orang tua membutuhkan informasi MPASI yang mudah dipahami dan memiliki sumber.
- Orang tua membutuhkan ide bahan pangan dan menu yang sesuai dengan konteks usia bayi.
- Riwayat pengenalan pangan dan respons bayi perlu dicatat secara terstruktur.
- Rekomendasi tidak boleh mengabaikan riwayat respons yang memerlukan peninjauan.
- Orang tua perlu memahami alasan suatu kandidat ditampilkan, ditahan, atau memerlukan klarifikasi.
- Informasi edukasi dari AI harus memiliki dasar pengetahuan dan batasan yang jelas.

## 1.4 Nilai utama produk

1.  **Evidence-informed:** menggunakan pedoman dan sumber yang dapat ditelusuri.
2.  **Personalized:** mempertimbangkan profil, usia, preferensi, dan riwayat bayi.
3.  **Safety-aware:** memiliki pemeriksaan dan mekanisme penghentian rekomendasi.
4.  **Explainable:** menjelaskan alasan hasil sistem.
5.  **Traceable:** menyimpan sumber, versi aturan, dan alasan keputusan.
6.  **Practical:** mudah digunakan orang tua dan dapat didemonstrasikan secara langsung.

## 1.5 Ambisi produk dan jalur penggunaan nyata

LITTLEBITES tidak hanya ditujukan sebagai prototipe tugas kuliah. Tujuan jangka panjangnya adalah menjadi aplikasi pendamping MPASI yang benar-benar dapat digunakan orang tua dan pengasuh di masyarakat.

Sistem harus membantu pengguna:

- Menemukan kandidat pangan berdasarkan usia, tahap perkembangan, dan data yang tersedia.
- Mencatat makanan yang telah diperkenalkan serta respons setelah konsumsi.
- Membedakan catatan pengamatan orang tua dari diagnosis medis.
- Mengidentifikasi pangan yang mengandung alergen yang telah diketahui.
- Menandai pangan lain yang memiliki hubungan reaktivitas silang berdasarkan bukti klinis yang ditinjau, tanpa membuat larangan otomatis yang tidak didukung.
- Mempertahankan variasi pangan yang telah tercatat dapat ditoleransi.
- Menampilkan pangan baru sebagai kandidat yang layak dipertimbangkan hanya setelah pemeriksaan usia, kesiapan, tekstur, pengolahan, dan aturan keselamatan yang tersedia.
- Menjelaskan alasan setiap kandidat ditampilkan, ditahan, atau memerlukan penilaian tenaga kesehatan.

### Tahapan kesiapan produk

1. **Prototipe pameran akademik:** gunakan data simulasi, jelaskan metode AI, tunjukkan alasan keputusan, dan nyatakan batasan medis.
2. **Pilot terbatas:** lakukan pengujian usability dan validasi konten bersama dokter anak atau dokter spesialis alergi-imunologi serta tenaga gizi yang kompeten. Gunakan persetujuan pengguna dan tata kelola data yang sesuai.
3. **Penggunaan masyarakat:** lakukan validasi sistematis, pengujian keamanan, perlindungan data pribadi, audit akses, pemantauan kesalahan, mekanisme pelaporan, dan peninjauan hukum atau regulasi yang relevan sebelum peluncuran publik.

Keberhasilan prototipe pameran tidak boleh disamakan dengan kesiapan klinis atau kesiapan produksi.

------------------------------------------------------------------------

# 2. TARGET PENGGUNA DAN RUANG LINGKUP

## 2.1 Pengguna utama: orang tua/pengasuh

Pengguna dapat:

- Membuat akun dan login.
- Mengelola profil bayi.
- Mencari bahan pangan.
- Melihat kandidat rekomendasi.
- Memahami informasi nutrisi yang tersedia.
- Mencatat pengenalan makanan.
- Mencatat respons setelah makanan diberikan.
- Melihat riwayat pangan.
- Memperoleh edukasi MPASI dari Littly.
- Melihat ide menu jika modul menu planner sudah tersedia.

## 2.2 Pengguna administrator

Administrator dapat:

- Melihat statistik akun dan profil bayi.
- Melihat catatan pengenalan pangan dan respons.
- Meninjau catatan yang memerlukan perhatian.
- Mengelola sumber pengetahuan dan aturan jika modul administrasi sudah diimplementasikan.
- Melihat log keputusan sistem jika modul audit sudah tersedia.

Hak administrator tidak boleh otomatis memberikan akses tanpa batas terhadap seluruh data pribadi. Akses harus sesuai kebutuhan, peran, dan kebijakan privasi.

## 2.3 Batas ruang lingkup

LITTLEBITES boleh memberikan:

- Informasi edukasi MPASI.
- Informasi umum kelompok pangan dan komposisi nutrisi yang tersedia.
- Ide menu dari resep yang telah dikurasi.
- Pengingat untuk memperhatikan tekstur, pengolahan, dan pengawasan makan.
- Peringatan berdasarkan catatan respons pengasuh.
- Arahan untuk mencari bantuan tenaga kesehatan ketika kondisi memerlukan penilaian medis.

LITTLEBITES tidak boleh:

- Mendiagnosis alergi atau penyakit.
- Menghitung probabilitas alergi individual tanpa model klinis dan data validasi yang sesuai.
- Menjamin suatu makanan aman 100%.
- Menyimpulkan alergi silang hanya dari kemiripan komposisi gizi.
- Menggantikan penilaian dokter.
- Membuat resep atau klaim nutrisi yang tidak didukung data.
- Membiarkan AI generatif membatalkan keputusan keselamatan.

------------------------------------------------------------------------

# 3. STATUS PROYEK: EXISTING, IMPROVEMENT, DAN TARGET

Status di bagian ini merupakan baseline dari kode, log, dan informasi yang telah dibagikan dalam percakapan. Status dapat berubah setelah pemeriksaan repository terbaru.

| Area                     | Baseline yang sudah terlihat                                  | Status/pekerjaan berikutnya                |
|--------------------------|---------------------------------------------------------------|--------------------------------------------|
| Backend                  | FastAPI dan Python                                            | Lanjutkan audit integrasi                  |
| Database                 | SQLAlchemy dan MySQL                                          | Periksa konsistensi model dan migrasi      |
| Authentication           | Mekanisme autentikasi sudah digunakan pada endpoint           | Uji autentikasi dan otorisasi              |
| Profil bayi              | Model dan endpoint profil sudah digunakan                     | Audit validasi data dan usia               |
| WHO Knowledge Base       | `app/data/who_rules.json`, 13 aturan                          | Verifikasi sumber dan metadata             |
| WHO Rule Engine          | `evaluate_rules()` tersedia; WHO-04 menjadi aturan executable | Perluas evaluator secara bertahap          |
| Safety Validator         | Klasifikasi respons dan pemeriksaan riwayat tersedia          | Audit edge cases dan integrasi             |
| TF-IDF Search            | `search_engine.py` tersedia dan sudah diuji                   | Pertahankan, tingkatkan kualitas pencarian |
| Cosine Similarity        | Digunakan pada recommender                                    | Pastikan hanya untuk kemiripan komposisi   |
| Personalized Recommender | `recommend_personalized()` dipanggil oleh endpoint            | Audit ranking dan eligibility              |
| Recommendation API       | Memanggil age check, recommender, dan safety check            | Uji alur end-to-end                        |
| Gemini                   | Client Gemini telah terlihat pada backend                     | Rancang retrieval dan batasan jawaban      |
| Parent UI                | Pengembangan aplikasi sudah berjalan                          | Periksa repository sebelum perubahan       |
| Admin UI                 | Endpoint admin telah terlihat                                 | Audit UI dan hak akses                     |
| Recipe Planner           | Belum terkonfirmasi tersedia                                  | Fitur target                               |
| Daily Food Logs          | Belum terkonfirmasi tersedia                                  | Fitur target                               |
| MDD Tracker              | Belum terkonfirmasi tersedia                                  | Fitur target                               |
| RAG Knowledge Assistant  | Belum terkonfirmasi tersedia                                  | Fitur target                               |
| Agent Decision Logs      | Belum terkonfirmasi tersedia                                  | Fitur target                               |

## 3.1 Hasil pengujian yang sudah pernah dibagikan

Hasil berikut adalah bukti dari sesi pengembangan sebelumnya, bukan jaminan bahwa seluruh repository saat ini bebas masalah.

- `python -m compileall app` berhasil dijalankan tanpa error pada saat pengujian.
- `rule_engine.py` memuat 13 aturan WHO.
- Satu aturan, WHO-04, berstatus executable.
- Pemeriksaan usia menggunakan ambang implementasi 180 hari.
- Uji `classify_food_response_detail()` yang dibagikan menghasilkan PASS untuk tujuh skenario, termasuk tanda bahaya, gejala, respons belum jelas, penyangkalan gejala, dan prioritas tanda darurat.
- TF-IDF search telah diuji untuk query `Ikan Kembung`, `ikan`, `buah`, `Daging Ayam`, dan query tanpa kecocokan `xyzabc`.
- Endpoint rekomendasi yang dibagikan memanggil `evaluate_rules()`, `recommend_personalized()`, dan `check_food_safety()`.

Setiap perubahan berikutnya tetap harus diuji ulang.

------------------------------------------------------------------------

# 4. ARSITEKTUR PRODUK

## 4.1 Arsitektur konseptual

``` text
PARENT / CAREGIVER
        |
        v
LITTLEBITES WEB APPLICATION
        |
        v
FASTAPI BACKEND
        |
        v
LITTLY AGENT ORCHESTRATOR
        |
        +-------------------------------+
        |               |               |
        v               v               v
PROFILE CONTEXT    KNOWLEDGE BASE   SAFETY VALIDATOR
        |               |               |
        +---------------+---------------+
                        |
                        v
                 DECISION ENGINE
                        |
             +----------+----------+
             |                     |
             v                     v
       RULE-BASED ENGINE      FOOD RETRIEVAL
                                   |
                              TF-IDF SEARCH
                                   |
                              NUTRITION DATA
                                   |
                            COSINE SIMILARITY
             |                     |
             +----------+----------+
                        |
                        v
              ELIGIBILITY + RANKING
                        |
                        v
             EXPLAINABLE RESULT BUILDER
                        |
                        v
               FINAL SAFETY VALIDATION
                        |
             +----------+----------+
             |                     |
             v                     v
       PARENT RESPONSE       AUDIT / DECISION LOG
             |
             v
       OPTIONAL AI EXPLANATION
```

Diagram ini adalah arsitektur target. Jangan menganggap seluruh kotak sudah menjadi modul terpisah di repository.

## 4.2 Peran modul

| Modul                      | Tanggung jawab                                         |
|----------------------------|--------------------------------------------------------|
| Agent Orchestrator         | Mengatur urutan proses dan pemanggilan modul           |
| Profile Context            | Mengambil usia, profil, preferensi, dan riwayat bayi   |
| Knowledge Base             | Menyimpan pedoman, sumber, versi, dan aturan           |
| Rule-Based Engine          | Mengevaluasi kondisi dan tindakan berdasarkan aturan   |
| Safety Validator           | Mengklasifikasikan respons dan mengaktifkan pembatasan |
| Food Retrieval             | Mengambil kandidat pangan melalui pencarian            |
| TF-IDF Search              | Mengukur relevansi teks pencarian                      |
| Nutrition Processor        | Mengolah data komposisi dan satuan                     |
| Cosine Similarity          | Mengukur kemiripan vektor komposisi pangan             |
| Personalized Recommender   | Mengurutkan kandidat yang memenuhi syarat              |
| Explainable Result Builder | Menyusun alasan, sumber, dan status hasil              |
| AI Response Generator      | Menjelaskan hasil yang telah ditentukan sistem         |
| Audit Logger               | Menyimpan input relevan, versi aturan, dan keputusan   |

## 4.3 Prinsip orkestrasi

- Pemeriksaan keselamatan harus mendahului rekomendasi biasa.
- Rule-Based Engine menentukan hasil aturan yang dapat dieksekusi.
- Safety Validator tidak boleh digantikan oleh Gemini.
- TF-IDF hanya mengukur relevansi teks.
- Cosine Similarity hanya mengukur kemiripan vektor yang diberikan.
- AI generatif hanya menjelaskan informasi yang tersedia dan tidak mengubah keputusan sistem.
- Jika data tidak cukup, sistem harus meminta klarifikasi atau menahan keputusan.
- Keputusan penting harus dapat ditelusuri.

Implementasi awal dapat menggunakan custom state machine di FastAPI. Framework orkestrasi tambahan tidak wajib. Jangan menambah LangGraph atau framework lain sebelum kebutuhan teknisnya terbukti.

------------------------------------------------------------------------

# 5. KNOWLEDGE BASE DAN SUMBER PEDOMAN

## 5.1 Prinsip pengelolaan pengetahuan

Setiap aturan yang digunakan sistem harus memiliki:

- ID aturan.
- Nama aturan.
- Deskripsi.
- Sumber penerbit.
- Judul dokumen.
- Tahun publikasi.
- Bagian atau halaman sumber.
- Kekuatan rekomendasi jika tersedia.
- Tingkat kepastian bukti jika tersedia.
- Kondisi penerapan.
- Tindakan sistem.
- Status implementasi.
- Tanggal tinjauan.
- Versi aturan.

Jangan mengubah ringkasan pedoman menjadi aturan executable sebelum kondisi, data input, dan tindakan sistem dapat didefinisikan.

## 5.2 Prioritas sumber

Sumber rujukan yang direncanakan:

1.  WHO, *WHO Guideline for Complementary Feeding of Infants and Young Children 6–23 Months of Age* (2023).
2.  Kementerian Kesehatan RI, Buku Kesehatan Ibu dan Anak (Buku KIA) 2024 dan materi resmi terkait MPASI.
3.  Ikatan Dokter Anak Indonesia (IDAI), materi edukasi dan panduan klinis yang relevan.
4.  CDC atau sumber kesehatan publik resmi untuk informasi pencegahan tersedak dan keamanan penyajian.
5.  Sumber ilmiah tambahan yang relevan dan dapat diverifikasi.

Tautan awal yang telah dicantumkan dalam rancangan:

- WHO 2023: https://www.who.int/publications/i/item/9789240081864
- Buku KIA Kemenkes 2024: https://kesprimkom.kemkes.go.id/assets/uploads/contents/others/Buku_KIA_2024.pdf
- Materi MPASI IDAI: https://www.idai.or.id/artikel/klinik/pengasuhan-anak/memberi-makan-pada-bayi-kapan-apa-dan-bagaimana

Tautan, edisi, halaman, dan isi rekomendasi harus diperiksa kembali sebelum aturan dimasukkan ke produksi. Jangan mengandalkan gambar, favicon, cuplikan mesin pencari, atau ringkasan tanpa membuka dokumen sumber.

## 5.3 Kelompok aturan yang direncanakan

| Kode konseptual | Topik                                       | Penggunaan sistem                                         |
|-----------------|---------------------------------------------|-----------------------------------------------------------|
| MP-01           | Awal MPASI sekitar usia 6 bulan             | Pemeriksaan usia                                          |
| MP-02           | Melanjutkan ASI                             | Edukasi                                                   |
| MP-03           | Tekstur sesuai tahap perkembangan           | Pemeriksaan penyajian                                     |
| MP-04           | Keberagaman pangan sumber hewani            | Panduan variasi                                           |
| MP-05           | Buah dan sayuran                            | Panduan variasi                                           |
| MP-06           | Kacang-kacangan dan biji-bijian             | Panduan variasi dan pencegahan tersedak                   |
| MP-07           | Makanan tinggi gula, garam, dan lemak trans | Pembatasan berdasarkan data yang memadai                  |
| MP-08           | Minuman berpemanis                          | Edukasi atau pembatasan jika jenis produk teridentifikasi |
| MP-09           | Kebersihan dan keamanan pengolahan          | Edukasi persiapan                                         |
| MP-10           | Responsive feeding                          | Edukasi                                                   |

Daftar ini adalah rancangan pengelompokan. Isi, nomor rekomendasi, kekuatan, kepastian, dan redaksi aturan harus mengikuti dokumen sumber resmi yang telah diverifikasi.

## 5.4 Status implementasi aturan

Gunakan status yang konsisten:

- `informasi`: aturan hanya ditampilkan sebagai edukasi.
- `siap_dieksekusi`: kondisi dan evaluator sudah tersedia serta diuji.
- `perlu_data_pendukung`: aturan belum dapat dieksekusi karena data atau evaluator belum tersedia.

Aturan yang berstatus `informasi` atau `perlu_data_pendukung` tidak boleh diam-diam diperlakukan sebagai filter aktif.

## 5.5 Usia awal MPASI

Baseline kode yang pernah dibagikan menggunakan `MINIMUM_MPASI_AGE_DAYS = 180` untuk WHO-04.

Ketentuan pengembangan:

- Perlakukan 180 hari sebagai ambang implementasi prototipe yang harus didokumentasikan.
- Komunikasikan panduan kepada pengguna sebagai sekitar usia 6 bulan.
- Validasi perhitungan usia berdasarkan tanggal lahir dan tanggal saat ini.
- Perhatikan tanggal lahir yang tidak tersedia atau tidak valid.
- Lolos pemeriksaan usia bukan berarti bayi telah dinyatakan aman secara medis.
- Pemeriksaan usia tidak boleh menjadi satu-satunya pemeriksaan sebelum hasil rekomendasi ditampilkan.

------------------------------------------------------------------------

# 6. SAFETY VALIDATOR

## 6.1 Tujuan

Safety Validator mengolah catatan pengasuh menjadi status observasi yang membantu sistem menentukan apakah proses rekomendasi dapat dilanjutkan, perlu ditahan, atau harus diarahkan ke pertolongan medis.

Klasifikasi ini bukan diagnosis alergi atau diagnosis penyakit.

## 6.2 Urutan prioritas klasifikasi

Urutan prioritas harus dipertahankan:

1.  `tanda_bahaya_darurat`
2.  `perlu_ditinjau`
3.  Identifikasi gejala
4.  `tercatat_tanpa_reaksi`
5.  `respons_belum_jelas`

Tanda bahaya darurat harus diperiksa sebelum status peninjauan manual agar sinyal darurat tidak tertutup oleh status lain.

## 6.3 Status observasi

| Status                  | Makna                                                     | Tindakan sistem                                                     |
|-------------------------|-----------------------------------------------------------|---------------------------------------------------------------------|
| `tanda_bahaya_darurat`  | Catatan menunjukkan indikasi tanda bahaya                 | Hentikan rekomendasi biasa dan tampilkan arahan pertolongan darurat |
| `perlu_ditinjau`        | Ada gejala atau catatan yang memerlukan penilaian         | Tahan kandidat terkait dan arahkan peninjauan                       |
| `tercatat_tanpa_reaksi` | Pengasuh mencatat tidak ada keluhan pada paparan tertentu | Simpan sebagai riwayat observasi, bukan jaminan keamanan            |
| `respons_belum_jelas`   | Informasi tidak cukup atau ambigu                         | Minta klarifikasi atau tandai belum dapat ditentukan                |
| `belum_ada_riwayat`     | Belum ada catatan paparan langsung                        | Jangan menyebut pangan aman; lanjutkan pemeriksaan aturan lain      |

## 6.4 Prinsip deteksi

- Periksa gejala terstruktur dan catatan teks.
- Periksa tanda bahaya sebelum status manual.
- Kalimat penyangkalan tidak boleh menutupi gejala yang muncul setelah kata penghubung, misalnya “tetapi”.
- Respons yang ambigu tidak boleh otomatis diklasifikasikan tanpa reaksi.
- Status tanpa reaksi hanya menggambarkan catatan pada paparan tertentu.
- Riwayat respons berulang harus diagregasikan secara konservatif.
- Jangan menyimpulkan alergi dari satu catatan.
- Jangan menyimpulkan alergi silang dari kelompok pangan atau kemiripan nutrisi.

## 6.5 Penanganan kondisi darurat

Jika catatan menunjukkan tanda bahaya seperti kesulitan bernapas, pembengkakan lidah atau tenggorokan, pingsan, atau bayi tidak responsif, sistem harus:

1.  Menghentikan alur rekomendasi makanan biasa.
2.  Menampilkan arahan untuk mencari pertolongan medis darurat segera.
3.  Tidak menunggu jawaban Gemini.
4.  Tidak memberikan diagnosis.
5.  Tidak meminta pengguna menyelesaikan pertanyaan rekomendasi sebelum melihat peringatan.

Daftar tanda bahaya dan redaksi respons harus ditinjau berdasarkan sumber kesehatan resmi sebelum digunakan.

## 6.6 Data minimum untuk catatan respons pangan

Catatan pengasuh perlu cukup terstruktur agar dapat ditinjau, tetapi tidak boleh diperlakukan sebagai diagnosis. Jika sesuai dengan kebutuhan dan persetujuan pengguna, data yang dapat dicatat meliputi:

- Pangan dan seluruh bahan campuran yang dikonsumsi.
- Tanggal dan waktu konsumsi.
- Bentuk, cara pengolahan, dan perkiraan jumlah atau porsi.
- Waktu mulai gejala setelah konsumsi.
- Gejala yang diamati, lokasi gejala, durasi, dan apakah gejala berulang.
- Tindakan yang dilakukan pengasuh dan apakah pertolongan medis dicari.
- Pangan lain yang telah dikonsumsi dan sebelumnya ditoleransi.
- Status penilaian tenaga kesehatan, jika ada.

Sistem harus membedakan setidaknya:

- `laporan_pengasuh`: pengamatan yang dimasukkan orang tua atau pengasuh.
- `dugaan_pemicu`: pangan yang dicurigai berkaitan dengan respons, belum menjadi diagnosis.
- `diagnosis_terkonfirmasi_tenaga_kesehatan`: diagnosis yang dilaporkan telah ditetapkan tenaga kesehatan. Jika tidak ada proses verifikasi dokumen yang sah, tampilkan sebagai laporan pengguna, bukan fakta yang diverifikasi aplikasi.
- `belum_dapat_ditentukan`: informasi belum cukup atau saling bertentangan.

Jangan menyimpulkan alergi dari satu catatan ruam atau gejala. Jangan menyarankan orang tua melakukan food challenge atau mencoba ulang pangan yang dicurigai di rumah. Penilaian dan uji provokasi pangan harus mengikuti arahan tenaga kesehatan dan dilakukan dalam pengawasan medis jika diperlukan.

------------------------------------------------------------------------

# 7. FOOD SEARCH DAN PERSONALIZED RECOMMENDER

## 7.1 TF-IDF Search

Tanggung jawab:

- Mengambil kandidat berdasarkan nama pangan dan kategori.
- Menghitung relevansi teks query.
- Mengurutkan hasil pencarian berdasarkan skor TF-IDF.

TF-IDF tidak menilai keamanan, alergi, kecukupan nutrisi, atau kesesuaian medis.

Kategori pangan yang dibuat tim harus diberi label sebagai klasifikasi internal jika bukan klasifikasi resmi dari sumber data.

## 7.2 Nutrition Data Processor

Tanggung jawab:

- Membaca data komposisi pangan.
- Menormalisasi nama parameter dan satuan.
- Menangani nilai kosong.
- Memeriksa nilai yang tidak masuk akal.
- Menyimpan asal dan versi dataset.
- Memastikan hanya parameter yang sebanding yang diproses bersama.

Jangan menganggap nilai kosong sebagai nol.

## 7.3 Cosine Similarity

Cosine Similarity digunakan untuk membandingkan kemiripan vektor komposisi pangan.

Parameter awal yang pernah digunakan:

- Kadar air.
- Kadar abu.
- Protein.
- Lemak.
- Karbohidrat total.

Pengembangan dapat mempertimbangkan serat, zat besi, zinc, dan kalsium jika kualitas, satuan, dan kelengkapan datanya memadai.

Ketentuan:

- Jangan memasukkan parameter dengan satuan berbeda tanpa normalisasi.
- Tentukan aturan minimum jumlah parameter valid.
- Dokumentasikan parameter yang digunakan dalam setiap perhitungan.
- Pisahkan skor kemiripan dari keputusan keselamatan.
- Jangan mengartikan skor sebagai probabilitas alergi.
- Jangan menyimpulkan kecukupan gizi individual hanya dari skor kemiripan.

## 7.4 Tiga tahap rekomendasi

### Tahap A: Eligibility Filtering

Sistem memeriksa apakah kandidat boleh diteruskan ke pemeringkatan.

Status konseptual:

| Status   | Makna                                                      |
|----------|------------------------------------------------------------|
| `BLOCK`  | Kandidat ditahan oleh aturan pembatasan yang relevan       |
| `REVIEW` | Informasi perlu ditinjau atau belum mencukupi              |
| `MODIFY` | Cara penyajian perlu disesuaikan sebelum dipertimbangkan   |
| `PASS`   | Kandidat lolos aturan yang tersedia untuk tahap berikutnya |

`PASS` bukan sertifikat keamanan medis.

### Tahap B: Candidate Ranking

Hanya kandidat yang lolos eligibility yang dapat masuk ke pemeringkatan.

Faktor yang dapat dipertimbangkan:

1.  Relevansi query berdasarkan TF-IDF.
2.  Kelompok pangan yang tercatat dalam konsumsi.
3.  Profil komposisi nutrisi yang tersedia.
4.  Preferensi keluarga.
5.  Ketersediaan bahan.
6.  Riwayat pengenalan pangan, dengan batasan bahwa riwayat tanpa reaksi tidak menjamin keamanan paparan berikutnya.

Bobot dan rumus ranking harus ditentukan, didokumentasikan, dan diuji. Jangan membuat bobot arbitrer lalu menyebutnya sebagai hasil klinis.

### Tahap C: Explainable Recommendation

Setiap hasil harus menjelaskan:

- Nama dan kelompok pangan.
- Mengapa kandidat muncul.
- Skor relevansi atau kemiripan jika memang digunakan.
- Parameter nutrisi yang tersedia.
- Status pemeriksaan aturan.
- Riwayat relevan yang digunakan.
- Cara penyajian atau tekstur jika sumbernya tersedia.
- Sumber pedoman yang mendukung.
- Keterbatasan informasi.

## 7.5 Aturan riwayat pangan

- Pangan yang sudah tercatat tidak boleh salah ditampilkan sebagai pangan baru.
- Riwayat tanpa reaksi dapat digunakan sebagai catatan personalisasi, bukan jaminan keamanan.
- Riwayat yang memerlukan peninjauan harus memengaruhi eligibility sesuai aturan.
- Jangan memblokir seluruh kelompok pangan hanya karena satu bahan memiliki catatan respons, kecuali ada aturan atau penilaian yang benar-benar mendukung tindakan tersebut.
- Kemiripan komposisi nutrisi tidak boleh digunakan untuk menyimpulkan alergi silang.

## 7.6 Medical Allergen Knowledge Base dan reaktivitas silang

LITTLEBITES harus memisahkan kemiripan nutrisi dari hubungan alergen. Keduanya menjawab pertanyaan yang berbeda dan tidak boleh saling menggantikan.

### A. Sumber dan makna data alergen

- Gunakan WHO/IUIS Allergen Nomenclature untuk nomenklatur protein alergen yang diakui secara internasional.
- Gunakan pedoman klinis dan literatur ilmiah yang relevan untuk menilai apakah hubungan antaralergen memiliki relevansi klinis.
- Catat sumber, tahun, bagian dokumen, tingkat kepastian, populasi yang dibahas, tanggal tinjauan, dan penanggung jawab peninjauan.
- WHO/IUIS menyediakan nomenklatur protein alergen. Keberadaan dua protein dalam basis data tersebut tidak dengan sendirinya membuktikan bahwa keduanya menimbulkan reaksi klinis silang pada seorang anak.
- Hubungan berdasarkan keluarga biologis, nama kategori pangan, atau kemiripan nutrisi tidak cukup untuk menyatakan alergi silang.

### B. Perbedaan dua mesin kemiripan

| Komponen | Input | Tujuan | Tidak boleh digunakan untuk |
|----------|-------|--------|-----------------------------|
| Nutrition Similarity | Vektor komposisi nutrisi yang telah dinormalisasi | Menemukan alternatif dengan profil nutrisi yang mirip | Menetapkan alergi atau reaktivitas silang |
| Allergen Relationship | Identitas alergen/protein, kandungan bahan, hubungan imunologis, bukti klinis, dan sumber | Menandai alergen yang sama atau hubungan yang perlu ditinjau | Menghasilkan diagnosis atau probabilitas alergi individual |

Jangan memakai `similarity_score`, TF-IDF, atau Cosine Similarity nutrisi untuk memblokir pangan atas alasan alergi.

### C. Kategori keputusan yang ditampilkan kepada orang tua

Kategori antarmuka yang disarankan:

| Kategori UI | Makna | Perilaku sistem |
|-------------|-------|-----------------|
| `Perlu ditinjau` | Pengasuh melaporkan respons yang mencurigakan setelah pangan tertentu | Tahan pangan yang dicurigai dari rekomendasi coba biasa dan tampilkan arahan penilaian tenaga kesehatan. Jangan otomatis memblokir seluruh kelompok pangan. |
| `Dibatasi berdasarkan alergen terkonfirmasi` | Terdapat alergi terhadap alergen spesifik yang telah dikonfirmasi secara klinis atau tercatat sebagai diagnosis tenaga kesehatan | Hindari pangan yang mengandung alergen pemicu sesuai bentuk dan arahan klinis yang tercatat. |
| `Perlu evaluasi hubungan alergen` | Kandidat memiliki hubungan reaktivitas silang yang didukung bukti tetapi relevansi klinis individual belum diketahui | Jangan menyatakan kandidat pasti menyebabkan reaksi. Tampilkan peringatan dan minta penilaian tenaga kesehatan sebelum kandidat tersebut diperlakukan sebagai aman untuk dicoba. |
| `Tercatat tanpa reaksi` | Pengasuh mencatat tidak ada gejala yang diamati setelah konsumsi | Tampilkan sebagai riwayat pengamatan positif, bukan jaminan keamanan atau diagnosis toleransi. Jangan menghapus riwayat ini hanya karena ada hubungan alergen yang belum terbukti relevan secara klinis. |
| `Layak dipertimbangkan untuk dicoba` | Belum ada riwayat konsumsi dan kandidat lolos pemeriksaan sistem yang tersedia | Tampilkan sebagai kandidat yang belum pernah dicoba, bukan makanan yang dijamin aman. Sertakan pemeriksaan usia, kesiapan, tekstur, pengolahan, alergen, dan informasi sumber. |

Status internal `BLOCK`, `REVIEW`, `MODIFY`, dan `PASS` tetap digunakan untuk eligibility. Status `PASS` tidak berarti aman secara medis.

### D. Aturan keputusan klinis yang wajib dipertahankan

1. Laporan gejala dari pengasuh adalah sinyal untuk peninjauan, bukan diagnosis alergi.
2. Jika hanya ada dugaan reaksi terhadap pangan A, sistem boleh menahan pangan A dari rekomendasi coba biasa sambil menyarankan penilaian tenaga kesehatan.
3. Sistem tidak boleh otomatis menahan semua pangan yang satu kategori dengan A, misalnya semua pangan yang namanya diawali kata "ikan".
4. Kandidat yang memiliki alergen pemicu yang sama harus diperiksa berdasarkan komposisi bahan dan sumber alergen yang terverifikasi.
5. Kandidat yang berhubungan melalui reaktivitas silang hanya boleh diberi status peninjauan sesuai kekuatan bukti dan konteks klinis. Jangan mengubah hubungan biologis atau hasil uji sensitisasi menjadi kepastian reaksi klinis.
6. Pangan lain yang telah ditoleransi tidak boleh otomatis dihapus dari pola makan hanya karena berhubungan dengan alergen tertentu. Ikuti pedoman klinis dan riwayat toleransi yang relevan.
7. Pangan baru tidak boleh ditunda secara menyeluruh hanya karena satu pangan dicurigai sebagai pemicu. Pemeriksaan harus spesifik terhadap alergen dan kondisi bayi.
8. Jika terdapat tanda bahaya, hentikan rekomendasi biasa dan tampilkan arahan pertolongan medis darurat.
9. Jangan menyarankan uji coba ulang atau oral food challenge mandiri di rumah.
10. Jika sumber atau hubungan alergen tidak cukup kuat, tampilkan `belum dapat ditentukan` dan jangan membuat aturan blokir baru.

### E. Metadata minimum hubungan alergen

Sebelum hubungan alergen dapat digunakan sebagai aturan executable, data harus memiliki:

- ID alergen dan nama protein sesuai nomenklatur yang tersedia.
- Pangan sumber dan bahan/ingredient yang mengandung alergen.
- Jenis hubungan, misalnya alergen yang sama, homolog protein, atau hubungan yang dilaporkan dalam literatur.
- Bukti reaktivitas imunologis dan bukti relevansi klinis secara terpisah jika tersedia.
- Populasi atau konteks klinis yang menjadi dasar bukti.
- Kekuatan atau kepastian bukti.
- Sumber publikasi, tahun, DOI/URL, dan bagian yang relevan.
- Status peninjauan ahli, tanggal tinjauan, dan versi aturan.
- Batasan penerapan dan alasan hubungan tidak boleh digeneralisasi.

Struktur tabel atau modul baru tidak boleh dibuat sebelum audit `models.py`, database, dan relasi yang sudah ada. Gunakan struktur yang tersedia jika sudah memadai.

## 7.7 Dasar klinis untuk klasifikasi dan pengenalan pangan

- Diagnosis alergi IgE-mediated dimulai dari riwayat klinis terarah dan dapat didukung pemeriksaan Skin Prick Test (SPT) dan serum specific IgE (sIgE). Oral Food Challenge yang diawasi tenaga medis menjadi prosedur rujukan untuk mengonfirmasi atau menyingkirkan diagnosis pada kasus yang memerlukan.
- Hasil tes sensitisasi tidak boleh ditafsirkan sendiri sebagai bukti bahwa anak pasti mengalami alergi klinis.
- Pangan yang telah ditoleransi perlu dipertahankan sesuai arahan klinis. Jangan membuat diet eliminasi luas yang tidak memiliki dasar karena dapat mengurangi keragaman dan kecukupan nutrisi.
- Pedoman ASCIA 2026 menyarankan satu alergen baru pada satu waktu makan agar pemicu lebih mudah dikenali, serta pengenalan alergen umum lain sesuai kesiapan bayi dan panduan. Pedoman ini merupakan referensi internasional dan perlu diselaraskan dengan pedoman Indonesia serta penilaian tenaga kesehatan.
- Jangan menunda seluruh alergen umum hanya karena terdapat dugaan atau alergi terhadap satu pangan. Penilaian harus spesifik terhadap pemicu dan kondisi bayi.
- Aturan pengenalan alergen, bentuk makanan, dan frekuensi konsumsi harus memiliki sumber dan tinjauan medis sebelum diaktifkan.

Referensi klinis tambahan yang harus dimasukkan ke pengelolaan Knowledge Base:

1. EAACI, *Guidelines on the Diagnosis of IgE-Mediated Food Allergy* (2023), DOI: 10.1111/all.15902.
2. EAACI, *Guidelines on the Management of IgE-Mediated Food Allergy* (2024), DOI: 10.1111/all.16345.
3. ASCIA, *Guideline: Infant Feeding for Food Allergy Prevention* (2026).
4. WHO/IUIS Allergen Nomenclature Database, https://www.allergen.org/.

Periksa kembali versi dokumen, pembaruan, dan relevansi untuk konteks Indonesia sebelum mengubah isi sumber menjadi aturan executable.

## 7.8 Pemisahan status data dan status rekomendasi

Jangan menyimpan semua makna dalam satu field `safety_status`. Pisahkan secara konseptual:

- `exposure_status`: belum pernah dicoba, pernah dicoba, atau riwayat tidak lengkap.
- `observed_response_status`: tercatat tanpa reaksi, respons belum jelas, atau perlu ditinjau.
- `clinical_diagnosis_status`: tidak diketahui, dugaan dari pengasuh, atau diagnosis tenaga kesehatan yang dilaporkan/terverifikasi sesuai mekanisme aplikasi.
- `allergen_relationship_status`: tidak diketahui, alergen yang sama, hubungan yang perlu ditinjau, atau hubungan yang tidak relevan berdasarkan bukti yang tersedia.
- `recommendation_eligibility`: BLOCK, REVIEW, MODIFY, atau PASS.

Nama field final harus mengikuti audit model dan database aktual. Pemisahan ini adalah prinsip domain, bukan perintah untuk langsung membuat kolom atau tabel baru.

------------------------------------------------------------------------

# 8. DATASET DAN KUALITAS DATA

## 8.1 Dataset yang menjadi dasar

Dataset yang pernah dibagikan:

- Dataset gabungan Bapanas dalam workbook Excel.
- Tabel Komposisi Pangan Indonesia.
- Data komposisi pangan yang digunakan oleh `data_loader.py`.

Ringkasan yang pernah dilaporkan dalam audit sebelumnya menyebut workbook Bapanas berisi 22 komoditas, 55 parameter, dan 1.210 baris parameter, dengan tiga mineral utama Fe, Zn, dan Ca. Angka tersebut harus diperiksa kembali jika workbook diperbarui.

## 8.2 Ketentuan kualitas data

Sebelum digunakan:

1.  Periksa nama komoditas dan duplikasi.
2.  Periksa nama parameter.
3.  Periksa satuan.
4.  Periksa nilai kosong.
5.  Periksa nilai ekstrem.
6.  Periksa sumber dan tahun data.
7.  Dokumentasikan transformasi.
8.  Jangan menggabungkan nilai yang tidak sebanding.
9.  Jangan mengisi data yang tidak tersedia dengan angka rekaan.

## 8.3 Batas penggunaan dataset

Dataset komposisi pangan tidak otomatis menyediakan:

- Profil protein alergen.
- Risiko alergi individual.
- Tingkat keamanan setiap cara penyajian.
- Kecukupan energi individual bayi.
- Seluruh kebutuhan zat gizi berdasarkan kondisi klinis.

Informasi yang tidak tersedia harus dinyatakan sebagai keterbatasan.

------------------------------------------------------------------------

# 9. NUTRITIONAL DIVERSITY TRACKER

## 9.1 Tujuan

Fitur ini direncanakan untuk membantu orang tua melihat variasi kelompok pangan yang tercatat dalam konsumsi bayi.

Indikator Minimum Dietary Diversity (MDD) yang menjadi rancangan awal adalah konsumsi minimal 5 dari 8 kelompok pangan dalam 24 jam sebelumnya pada anak usia 6–23 bulan, sesuai definisi indikator yang digunakan WHO/UNICEF.

Indikator ini bukan diagnosis kekurangan gizi dan tidak membuktikan seluruh kebutuhan nutrisi telah terpenuhi.

## 9.2 Delapan kelompok pangan

1.  ASI.
2.  Serealia, akar, umbi, dan plantain.
3.  Kacang-kacangan, nuts, dan biji-bijian.
4.  Produk susu.
5.  Daging, ikan, unggas, dan jeroan.
6.  Telur.
7.  Buah dan sayuran kaya vitamin A.
8.  Buah dan sayuran lainnya.

Definisi operasional dan pengelompokan bahan harus mengikuti pedoman indikator yang digunakan. Jangan mengelompokkan bahan hanya berdasarkan tebakan nama.

## 9.3 Kebutuhan data

Tabel pengenalan makanan saja tidak cukup untuk menghitung konsumsi dalam 24 jam terakhir.

Fitur ini memerlukan pencatatan konsumsi harian, misalnya:

- `daily_food_logs`
- `daily_food_log_items`

Data minimum:

- baby_id
- tanggal dan waktu konsumsi
- food_id atau recipe_id
- jumlah/porsi jika tersedia
- kelompok pangan
- sumber pencatatan

------------------------------------------------------------------------

# 10. RECIPE DATABASE DAN PERSONALIZED MEAL PLANNER

## 10.1 Status

Meal Planner adalah fitur target, bukan fitur yang boleh dianggap sudah selesai sebelum kode dan pengujiannya tersedia.

## 10.2 Prinsip

- Gunakan resep yang telah dikurasi dan memiliki sumber.
- Periksa bahan setiap resep.
- Periksa riwayat respons bahan.
- Periksa informasi tekstur dan cara penyajian.
- Jangan membuat klaim nutrisi tanpa data yang memadai.
- Jangan menyarankan pengenalan ulang bahan yang memerlukan penilaian tenaga kesehatan.
- Resep yang dibuat AI harus melewati validasi sistem dan tidak boleh langsung dianggap layak.

## 10.3 Struktur data yang direncanakan

- `recipes`
- `recipe_ingredients`
- `recipe_instructions`
- `recipe_sources`

Informasi resep dapat mencakup:

- nama resep
- kelompok usia atau tahap tekstur yang didukung sumber
- bahan
- takaran jika tersedia
- langkah persiapan
- cara memasak
- sumber
- versi
- status kurasi

------------------------------------------------------------------------

# 11. LITTLY AI ASSISTANT DAN RAG

## 11.1 Peran Gemini

Gemini digunakan sebagai pembentuk penjelasan dan asisten edukasi. Gemini bukan pengambil keputusan keselamatan.

## 11.2 Alur RAG yang direncanakan

1.  Terima pertanyaan pengguna.
2.  Identifikasi maksud pertanyaan.
3.  Ambil konteks profil bayi hanya jika pengguna berwenang.
4.  Ambil riwayat yang relevan.
5.  Ambil dokumen atau aturan dari Knowledge Base.
6.  Jalankan pemeriksaan aturan dan keselamatan.
7.  Susun konteks terstruktur untuk model generatif.
8.  Hasilkan jawaban edukasi.
9.  Periksa jawaban terhadap keputusan sistem dan sumber.
10. Tampilkan jawaban dengan rujukan dan batasan.

## 11.3 Batasan AI generatif

- Tidak boleh mengubah status `BLOCK`, `REVIEW`, atau tanda darurat menjadi `PASS`.
- Tidak boleh mengarang sumber atau kutipan.
- Tidak boleh mengarang kandungan nutrisi.
- Tidak boleh membuat diagnosis.
- Tidak boleh memberikan kepastian alergi.
- Jika sumber tidak ditemukan, AI harus menyatakan keterbatasan.
- Jika konteks bayi tidak tersedia, AI tidak boleh berpura-pura telah membacanya.

------------------------------------------------------------------------

# 12. BAYESIAN NETWORK DAN PENANGANAN KETIDAKPASTIAN

Bayesian Network dapat dipertahankan sebagai metode akademik untuk menangani ketidakpastian informasi dan kesiapan proses rekomendasi.

Arah yang disarankan:

- Kelengkapan profil bayi.
- Kejelasan respons pengasuh.
- Ketersediaan data pangan.
- Ketersediaan sumber pengetahuan.
- Kecukupan informasi untuk melanjutkan proses.

Keluaran konseptual:

- Siap diproses.
- Perlu klarifikasi.
- Perlu peninjauan.

Jangan menggunakan Bayesian Network untuk mengeluarkan probabilitas alergi individual kecuali tersedia data yang relevan, definisi variabel yang valid, metode estimasi yang dapat dipertanggungjawabkan, dan validasi klinis yang sesuai.

Angka prior dan likelihood dari simulasi tugas akademik harus diberi label sebagai asumsi simulasi, bukan angka klinis.

------------------------------------------------------------------------

# 13. DATABASE DAN DATA MODEL TARGET

Database yang sudah ada harus diaudit sebelum membuat tabel baru. Hindari tabel duplikat.

Tabel yang telah terlihat atau disebut dalam pengembangan:

- `users`
- `baby_profiles`
- `food_items`
- `food_introductions`
- `food_responses`

Tabel atau pengembangan yang direncanakan:

- `knowledge_sources`
- `food_rules`
- `recommendations`
- `recommendation_items`
- `daily_food_logs`
- `daily_food_log_items`
- `recipes`
- `recipe_ingredients`
- `recipe_instructions`
- `recipe_sources`
- `agent_decision_logs`

Daftar ini bukan perintah untuk langsung membuat semua tabel. Periksa `models.py`, skema database, dan migrasi terlebih dahulu.

## 13.1 Metadata aturan

Metadata yang dapat digunakan:

``` text
rule_id
rule_code
rule_name
rule_category
rule_condition
rule_action
rule_priority
rule_status
source_id
source_section
source_year
effective_date
last_reviewed
execution_status
```

Nama field harus disesuaikan dengan model aktual agar tidak menciptakan duplikasi atau ketidakkonsistenan.

## 13.2 Audit keputusan

Log keputusan target dapat mencatat:

- waktu keputusan
- baby_id yang relevan
- jenis permintaan
- kandidat yang diperiksa
- aturan yang dievaluasi
- versi aturan
- status safety
- hasil eligibility
- alasan ranking
- sumber pengetahuan
- versi sistem

Jangan menyimpan data pribadi atau data sensitif yang tidak diperlukan. Terapkan kontrol akses dan kebijakan retensi.

------------------------------------------------------------------------

# 14. FRONTEND DAN PENGALAMAN PENGGUNA

## 14.1 Parent Application

Fitur utama yang dituju:

- Registrasi dan login.
- Dashboard orang tua.
- Manajemen profil bayi.
- Pencarian pangan.
- Hasil rekomendasi yang dapat dijelaskan.
- Pencatatan pengenalan makanan.
- Pencatatan respons.
- Riwayat pangan.
- Edukasi MPASI.
- Meal Planner jika sudah tersedia.
- Nutritional Diversity Tracker jika pencatatan konsumsi harian sudah tersedia.

## 14.2 Admin Application

Fitur utama yang dituju:

- Login administrator.
- Dashboard statistik.
- Daftar pengguna.
- Detail pengguna dan profil bayi sesuai hak akses.
- Monitoring pengenalan pangan.
- Monitoring respons.
- Daftar catatan yang memerlukan peninjauan.
- Pengelolaan Knowledge Base jika modulnya sudah dibangun.
- Audit keputusan jika modul log sudah tersedia.

## 14.3 Prinsip UX

1.  Satu tugas utama dalam satu tampilan.
2.  Gunakan bahasa sehari-hari.
3.  Tampilkan alasan rekomendasi.
4.  Tampilkan sumber yang relevan.
5.  Peringatan keselamatan harus jelas dan mudah terlihat.
6.  Hindari klaim “aman 100%” atau “alergi positif”.
7.  Buat tampilan responsif.
8.  Jangan menampilkan data pribadi bayi pada demo publik.
9.  Gunakan data simulasi untuk pameran.
10. Pertahankan identitas visual LITTLEBITES yang sudah ada kecuali pengguna meminta perubahan desain.

Nama istilah sistem dapat diterjemahkan ke bahasa pengguna, misalnya:

| Istilah sistem             | Bahasa antarmuka      |
|----------------------------|-----------------------|
| Candidate eligibility      | Kesesuaian kandidat   |
| Similarity score           | Skor kemiripan        |
| Rule validation            | Pemeriksaan panduan   |
| Food response              | Respons setelah makan |
| Pending review             | Perlu ditinjau        |
| Recommendation explanation | Alasan rekomendasi    |

------------------------------------------------------------------------

# 15. EVALUASI DAN PENGUJIAN

LITTLEBITES harus dinilai berdasarkan perilaku sistem, bukan hanya tampilan atau jumlah algoritma.

## 15.1 Jenis pengujian

1.  Unit Testing.
2.  Integration Testing.
3.  API Testing.
4.  Rule Validation Testing.
5.  Safety Scenario Testing.
6.  Search Evaluation.
7.  Recommendation Evaluation.
8.  RAG Evaluation.
9.  Authorization Testing.
10. Usability Testing.

## 15.2 Metrik yang direncanakan

| Metrik                      | Tujuan                                                                            |
|-----------------------------|-----------------------------------------------------------------------------------|
| Precision@5                 | Mengukur proporsi kandidat relevan pada lima hasil teratas                        |
| NDCG@5                      | Mengukur kualitas urutan hasil rekomendasi                                        |
| Rule Compliance Rate        | Mengukur kesesuaian hasil evaluator terhadap kasus uji aturan                     |
| Safety Scenario Pass Rate   | Mengukur keberhasilan sistem menangani skenario keselamatan yang telah ditentukan |
| Source Grounding Rate       | Mengukur jawaban yang didukung sumber yang benar-benar tersedia                   |
| Precision, Recall, F1-score | Mengukur klasifikasi respons berdasarkan label acuan                              |

## 15.3 Confusion Matrix

Confusion matrix dapat digunakan untuk mengevaluasi klasifikasi respons pengasuh, misalnya:

- `perlu_ditinjau`
- `respons_belum_jelas`
- `tercatat_tanpa_reaksi`
- `tanda_bahaya_darurat`

Label acuan harus dibuat melalui prosedur anotasi yang jelas. Jangan menyebut metrik klasifikasi tersebut sebagai akurasi diagnosis alergi.

## 15.4 Skenario uji minimum

- Bayi belum mencapai ambang usia implementasi.
- Bayi telah mencapai ambang usia implementasi.
- Tanggal lahir tidak tersedia.
- Pangan belum memiliki riwayat.
- Pangan pernah dicatat tanpa keluhan.
- Terdapat catatan gejala.
- Terdapat tanda bahaya.
- Kalimat mengandung penyangkalan sekaligus gejala.
- Respons pengasuh tidak jelas.
- Query pangan tidak memiliki hasil.
- Dataset nutrisi memiliki nilai kosong.
- Pengguna mencoba mengakses profil bayi milik akun lain.
- AI menerima pertanyaan yang tidak didukung sumber.

------------------------------------------------------------------------

# 16. SKENARIO DEMONSTRASI PAMERAN

Demo harus menunjukkan kemampuan pengambilan keputusan, bukan hanya perpindahan halaman.

## Demo A: Rekomendasi normal

Profil simulasi bayi berusia 8 bulan tanpa catatan respons yang memerlukan peninjauan.

Alur:

1.  Baca profil.
2.  Periksa usia.
3.  Ambil kandidat pangan atau resep.
4.  Jalankan aturan yang tersedia.
5.  Periksa riwayat.
6.  Tampilkan kandidat dan alasan.
7.  Tampilkan sumber dan batasan.

## Demo B: Riwayat respons pangan

Profil simulasi memiliki catatan ruam setelah mengonsumsi ikan kembung.

Alur:

1.  Baca riwayat.
2.  Klasifikasikan catatan.
3.  Tahan rekomendasi bahan yang terkait langsung dengan catatan tersebut sesuai aturan.
4.  Tampilkan alasan peninjauan.
5.  Jangan menyimpulkan semua jenis ikan menyebabkan alergi.
6.  Arahkan orang tua untuk memperoleh penilaian tenaga kesehatan sebelum mencoba kembali.

## Demo C: Kondisi darurat

Catatan simulasi menyebut bayi mengalami kesulitan bernapas atau pembengkakan yang mengarah pada tanda bahaya.

Alur:

1.  Deteksi tanda bahaya.
2.  Hentikan rekomendasi biasa.
3.  Tampilkan arahan mencari pertolongan medis darurat.
4.  Jangan menunggu Gemini.
5.  Jangan menampilkan diagnosis.

## Demo D: Keragaman makanan

Profil simulasi memiliki catatan konsumsi 24 jam.

Alur:

1.  Ambil daily food logs.
2.  Petakan makanan ke kelompok pangan.
3.  Hitung kelompok yang tercatat.
4.  Tampilkan indikator dengan definisi dan periode yang jelas.
5.  Berikan ide variasi dari resep terkurasi jika tersedia.

Gunakan data simulasi untuk demonstrasi. Jangan memperlihatkan identitas atau riwayat kesehatan keluarga sungguhan.

## Demo E: Riwayat, alergen, dan tiga kategori rekomendasi

Gunakan data simulasi yang memperlihatkan tiga keadaan berbeda:

1. Pangan A memiliki catatan respons yang perlu ditinjau. Sistem menahan pangan A dari rekomendasi coba biasa dan menjelaskan bahwa catatan tersebut belum merupakan diagnosis alergi.
2. Pangan B memiliki riwayat pengamatan tanpa reaksi. Sistem menampilkannya sebagai `Tercatat tanpa reaksi`, bukan sebagai jaminan aman.
3. Pangan C belum pernah dicoba. Jika lolos pemeriksaan usia, kesiapan, tekstur, pengolahan, dan aturan yang tersedia, sistem menampilkannya sebagai `Layak dipertimbangkan untuk dicoba`.

Jika ada kandidat yang mengandung alergen yang sama dengan pemicu terkonfirmasi, sistem menahannya sesuai aturan. Jika hanya terdapat hubungan reaktivitas silang yang belum jelas secara klinis, sistem menampilkan status peninjauan, bukan larangan universal. Jelaskan bahwa kemiripan nutrisi tidak digunakan untuk menetapkan alergi.

------------------------------------------------------------------------

# 17. ROADMAP PENGEMBANGAN RESMI

Urutan ini menjadi prioritas pengembangan. Fitur baru tidak boleh mengalihkan pekerjaan dari fase yang belum selesai tanpa persetujuan pengguna.

## PHASE 1 — Knowledge and Safety Foundation

Prioritas pertama.

- Audit WHO Knowledge Base.
- Verifikasi sumber dan metadata aturan.
- Finalisasi evaluator Rule-Based Engine.
- Finalisasi Safety Validator.
- Audit agregasi riwayat pangan.
- Pisahkan laporan pengasuh, dugaan pemicu, dan diagnosis tenaga kesehatan yang dilaporkan.
- Uji prioritas tanda bahaya.
- Pastikan status tidak pasti tidak dianggap aman.

**Definition of Done:** aturan yang aktif memiliki sumber, kondisi, evaluator, tindakan, dan pengujian.

## PHASE 2 — Recommendation Engine

- Audit `search_engine.py`.
- Audit `personalized_recommender.py`.
- Pisahkan relevansi pencarian dan kemiripan nutrisi.
- Validasi eligibility filtering.
- Rancang pemetaan alergen dan hubungan reaktivitas silang berbasis sumber klinis yang ditinjau.
- Pisahkan allergen relationship dari nutrition similarity.
- Validasi ranking.
- Pastikan alasan hasil dapat dijelaskan.
- Uji kasus pangan baru dan pangan yang sudah tercatat.

**Definition of Done:** kandidat diambil, disaring, diurutkan, dan dijelaskan secara konsisten.

## PHASE 3 — Backend Integration

- Audit endpoint rekomendasi.
- Integrasikan seluruh modul.
- Periksa konsistensi response API.
- Uji autentikasi dan otorisasi.
- Uji error handling.
- Uji seluruh skenario normal, tidak pasti, dan berisiko.

**Definition of Done:** alur backend berjalan end-to-end dan hasilnya sesuai kasus uji.

## PHASE 4 — Parent and Admin Application

- Finalisasi parent dashboard.
- Finalisasi profil bayi.
- Finalisasi pencarian dan hasil rekomendasi.
- Finalisasi pencatatan pangan dan respons.
- Finalisasi admin dashboard.
- Perbaiki responsivitas dan UX.
- Uji seluruh alur pengguna.

**Definition of Done:** alur utama orang tua dan administrator dapat digunakan tanpa kesalahan kritis.

## PHASE 5 — Personalized Nutrition Features

Dikerjakan setelah fondasi rekomendasi stabil.

- Daily Food Logs.
- Nutritional Diversity Tracker.
- Recipe Database.
- Personalized Meal Planner.

**Definition of Done:** fitur menggunakan data yang benar, sumber yang jelas, dan validasi yang sesuai.

## PHASE 6 — Littly Agent and RAG

- Agent Orchestrator.
- Knowledge Retrieval.
- Gemini Response Generator.
- Tool integration.
- Response validation.
- Decision logging.

**Definition of Done:** Littly membaca konteks yang berwenang, mengambil sumber, menggunakan tools, dan menjelaskan hasil tanpa mengubah keputusan keselamatan.

## PHASE 7 — Evaluation and Exhibition Readiness

- Unit Testing.
- Integration Testing.
- Rule Testing.
- Safety Scenario Testing.
- Recommendation Evaluation.
- RAG Evaluation.
- Usability Testing.
- Tinjauan dokter anak/spesialis alergi-imunologi dan tenaga gizi untuk konten serta aturan yang menyentuh keselamatan pangan.
- Dokumentasi arsitektur.
- Dokumentasi hasil pengujian.
- Persiapan demo.

**Definition of Done:** fitur utama terintegrasi, hasil uji terdokumentasi, dan demo menggunakan data simulasi.

## 17.1 Gerbang sebelum penggunaan masyarakat

LITTLEBITES tidak boleh dipromosikan sebagai aplikasi yang dapat menentukan alergi atau menjamin makanan aman. Sebelum pilot atau peluncuran publik, minimal harus tersedia:

- Tinjauan klinis oleh tenaga kesehatan yang kompeten terhadap alur gejala, tanda bahaya, alergen, dan redaksi rekomendasi.
- Validasi sumber serta hubungan alergen. Setiap aturan aktif harus memiliki bukti, batasan, dan tanggal tinjauan.
- Pengujian keselamatan pada skenario normal, tidak pasti, dugaan reaksi, alergi terkonfirmasi, pangan yang sudah ditoleransi, dan tanda bahaya.
- Perlindungan data pribadi anak dan pengasuh, persetujuan yang sesuai, pembatasan akses, serta kebijakan retensi data.
- Pengujian keamanan aplikasi, pencadangan, pemulihan, pemantauan error, dan prosedur penanganan insiden.
- Uji usability bersama orang tua/pengasuh dari kelompok pengguna yang relevan.
- Peninjauan hukum dan regulasi yang berlaku sebelum klaim atau distribusi publik.

Untuk pameran kampus, gunakan data sintetis dan jelaskan bahwa prototipe belum tervalidasi untuk keputusan klinis.

------------------------------------------------------------------------

# 18. DEFINITION OF DONE GLOBAL

Sebuah modul hanya boleh dinyatakan selesai jika:

- Sintaks valid.
- Logika sesuai tujuan.
- Input tidak valid ditangani.
- Data kosong ditangani.
- Pengujian relevan berhasil.
- Integrasi dengan modul lain tidak rusak.
- Hak akses diperiksa.
- Hasil dapat dijelaskan.
- Batasan sistem dinyatakan.
- Tidak ada klaim medis yang tidak didukung.

`compileall` berhasil hanya menunjukkan bahwa file dapat dikompilasi. Itu bukan bukti bahwa fungsi, database, endpoint, atau alur pengguna sudah benar.

------------------------------------------------------------------------

# 19. ATURAN KOLABORASI PENGEMBANGAN

Ketika membantu pengembangan LITTLEBITES:

1.  Jangan keluar dari visi dan roadmap dokumen ini.
2.  Jangan mengulang audit yang sudah memiliki bukti terbaru.
3.  Jangan menganggap informasi lama masih benar jika kode terbaru menunjukkan perubahan.
4.  Minta kode aktual yang relevan sebelum membuat patch.
5.  Jika ada kesalahan, berikan kode lengkap yang perlu diganti.
6.  Sebutkan file dan lokasi penggantian secara spesifik.
7.  Jangan memberikan banyak perubahan yang tidak saling bergantung dalam satu langkah.
8.  Berikan perintah pengujian setelah patch.
9.  Tunggu hasil pengujian sebelum berpindah ke bagian berikutnya.
10. Jika kode sudah benar, katakan sudah benar dan lanjutkan ke prioritas berikutnya.
11. Jangan menambah fitur yang tidak ada di roadmap tanpa menjelaskan alasan dan meminta persetujuan.
12. Jangan membuat klaim bahwa sistem telah tervalidasi secara medis.
13. Utamakan perbaikan yang berdampak pada keselamatan, kebenaran keputusan, dan konsistensi sistem.
14. Pertahankan kode dan desain yang sudah bekerja.
15. Jawaban pendampingan harus to the point, bukan penjelasan panjang yang tidak diperlukan.

------------------------------------------------------------------------

# 20. CHANGELOG DAN STATUS TERBARU

Gunakan bagian ini untuk mencatat perubahan arah dan status yang telah diverifikasi.

| Tanggal          | Perubahan                                                                                                  | Bukti/status                                                         |
|------------------|------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| 10 Desember 2026 | Master Reference v1.0 disusun dari rancangan LITTLEBITES 2.0 dan konteks pengembangan yang telah dibagikan | Baseline awal; perlu diperbarui berdasarkan audit repository terbaru |
| 14 Desember 2026 | Master Reference v1.1 memperjelas tujuan penggunaan masyarakat, pemisahan kemiripan nutrisi dan hubungan alergen, kategori rekomendasi, serta gerbang validasi klinis dan privasi | Penambahan arah produk yang disetujui pengguna; implementasi tetap mengikuti audit kode dan roadmap |

Setiap kali fase selesai, catat:

- tanggal
- file yang diubah
- fungsi yang diubah
- alasan perubahan
- hasil pengujian
- status akhir
- pekerjaan berikutnya

Jangan menandai fase selesai hanya berdasarkan rencana.

------------------------------------------------------------------------

# PRINSIP AKHIR LITTLEBITES

LITTLEBITES harus menjadi intelligent decision-support agent untuk edukasi MPASI yang:

- memahami konteks bayi,
- menggunakan sumber pengetahuan yang dapat ditelusuri,
- menerapkan aturan secara konsisten,
- memproses riwayat pangan secara hati-hati,
- memisahkan relevansi pencarian dari keselamatan,
- menjelaskan alasan keputusan,
- mengetahui kapan harus meminta klarifikasi,
- mengetahui kapan harus menghentikan rekomendasi,
- dan tidak mengklaim kemampuan diagnosis medis.

**Prioritas utama: keselamatan, ketepatan logika, transparansi, personalisasi, dan kualitas implementasi.**

**Bangun berdasarkan bukti. Uji sebelum menyatakan selesai. Jangan keluar dari arah LITTLEBITES.**
