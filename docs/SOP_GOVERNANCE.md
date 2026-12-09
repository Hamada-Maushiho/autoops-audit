# Standard Operating Procedure (SOP): Infrastructure BAU & Security Audit

## 1. Tujuan & Tata Kelola (Corporate Governance)
Dokumen ini menjadi panduan resmi bagi tim IT Infrastructure dan staf operasional dalam menjalankan pemeliharaan rutin (*Business As Usual* / BAU) serta memastikan seluruh server dan klaster Kubernetes mematuhi standar keamanan perusahaan.

## 2. Jadwal & Prosedur Operasional BAU
Setiap anggota tim operasional wajib memahami dan menjalankan prosedur berikut:
1. **Pemeliharaan Harian (Automated BAU):**
   - Skrip `scripts/bau_maintenance.sh` dijalankan setiap hari untuk memeriksa kapasitas disk (<80%), ketersediaan RAM, konektivitas jaringan, dan pembersihan file sementara (`.tmp`).
   - Log aktivitas tersimpan otomatis di `logs/bau_activity.log` untuk kebutuhan penelusuran (*traceability*).
2. **Audit Keamanan & Kepatuhan (Risk/Findings Audit):**
   - Skrip `scripts/security_audit.py` dijalankan secara berkala untuk memvalidasi 5 kontrol utama (`AUD-01` hingga `AUD-05`).
   - Hasil audit diekspor ke format CSV (`reports/audit_report_YYYY-MM-DD.csv`) sebagai bukti kepatuhan (*audit trail*).

## 3. Penanganan Temuan Audit (Remediation Guide)
Jika laporan audit menampilkan status **`FAIL`**, staf wajib segera melakukan tindakan perbaikan sesuai kode kontrol:
- **AUD-01 (Cluster Node Down):** Periksa status runtime Docker dan hidupkan ulang klaster dengan `kind get clusters`.
- **AUD-02 (Pod Replicas < 2):** Lakukan pemulihan layanan dengan `kubectl rollout restart deployment/payment-api-deployment`.
- **AUD-03 (Service Exposure):** Pastikan tipe Kubernetes Service menggunakan `ClusterIP` agar tidak mengekspos port API secara langsung ke internet publik.
- **AUD-04 (Image Tag Policy):** Dilarang menggunakan tag `:latest` pada environment produksi/staging; wajib mencantumkan versi spesifik (contoh: `payment-api:v1`).
- **AUD-05 (Disk Threshold > 80%):** Jalankan ulang skrip pembersihan log dan arsipkan laporan lama.

## 4. Sosialisasi & Pelatihan Staf
Setiap staf baru atau anggota tim yang bertugas di area infrastruktur wajib melakukan simulasi menjalankan kedua skrip di lingkungan *sandbox* sebelum diberikan akses ke server produksi.
