# Evaluasi aturan LITTLEBITES

Jalankan `PYTHONPATH=. python tests/test_discovery.py` dari backend. Profil sintetis melalui FastAPI dan SQLite. Kecocokan keputusan, tahap terakhir, kelayakan dan ketiadaan jaminan medis mengukur perilaku perangkat lunak. Akurasi diagnosis klinis tidak diukur.

| Skenario | Harapan | Hasil | Tahap terakhir | Sesuai |
|---|---|---|---|---|
| Usia 179 hari | REVIEW | REVIEW | Usia dan cakupan MPASI | Ya |
| Usia di atas cakupan | REVIEW | REVIEW | Usia dan cakupan MPASI | Ya |
| Sajian tunggal lengkap | PASS | PASS | Pengawasan | Ya |
| Belum siap | REVIEW | REVIEW | Kesiapan perkembangan | Ya |
| Komposisi kosong | REVIEW | REVIEW | Komposisi dan identitas bahan | Ya |
| Tekstur belum sesuai | MODIFY | MODIFY | Tekstur | Ya |
| Risiko tersedak | MODIFY | MODIFY | Risiko tersedak | Ya |
| Pengolahan belum sesuai | MODIFY | MODIFY | Pengolahan | Ya |
| Kebersihan belum diketahui | REVIEW | REVIEW | Kebersihan | Ya |
| Belum ada pengawasan | MODIFY | MODIFY | Pengawasan | Ya |
| Riwayat bertentangan | REVIEW | REVIEW | Riwayat paparan dan respons | Ya |
| Campuran dengan pembatasan | BLOCK | BLOCK | Pembatasan setiap bahan | Ya |
| Darurat mengalahkan pembatasan | BLOCK | BLOCK | Tanda bahaya dalam riwayat | Ya |

**13 dari 13 skenario sesuai.**
