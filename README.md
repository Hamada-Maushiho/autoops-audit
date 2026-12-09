# AutoOps-Audit: Infrastructure BAU & Security Compliance Automation

Proyek otomasi infrastruktur yang dirancang untuk menyederhanakan operasional harian (*Business As Usual* / BAU), memantau kesehatan klaster kontainer, dan menjalankan audit kepatuhan keamanan otomatis pada layanan simulasi infrastruktur pembayaran (*Mock Payment API*).

## Pemetaan Kompetensi Infrastruktur
Proyek ini mencakup seluruh siklus dasar operasional IT Infrastructure & Automation:
- **Linux Administration:** Manajemen sistem file, hak akses eksekusi (`chmod`), penjadwalan (`cron`), pembersihan log otomatis, serta diagnostik sistem (`df`, `free`) dan jaringan (`ping`, `ss`, TCP check).
- **Container & Orchestration (Docker & Kubernetes):** Pengemasan aplikasi Python menjadi Docker image (`payment-api:v1`) dan orkestrasi High Availability (2 replika Pod) menggunakan Kubernetes (`kind` & `kubectl`).
- **Bash Scripting & Scheduling:** Skrip pemeliharaan BAU modular dengan *real-time timestamp*, fungsi, perulangan (`loop`), dan penjadwalan otomatis via **Cron Job** serta **GitHub Actions**.
- **Python Automation & Risk Audit:** Mesin audit otomatis berbasis Python untuk memeriksa kesiapan klaster Kubernetes, isolasi jaringan (`ClusterIP`), kebijakan versi image, dan kapasitas server, lengkap dengan ekspor laporan audit dalam format CSV.
- **Cloud Infrastructure as Code (Terraform):** Definisi provisi instance EC2, jaringan VPC, dan aturan firewall Security Group pada AWS (`cloud/main.tf`).
- **IT Governance & SOP:** Dokumentasi standar operasional dan panduan remediasi temuan audit bagi staf operasional (`docs/SOP_GOVERNANCE.md`).

## Struktur Repositori
```text
autoops-audit/
├── .github/workflows/    # Pipeline otomasi CI & jadwal harian GitHub Actions
├── app/                  # Aplikasi simulasi Payment API & Dockerfile
├── assets/               # Bukti screenshot eksekusi klaster & otomasi
├── cloud/                # Konfigurasi Terraform AWS (Instance, Network, Security)
├── cron/                 # Contoh konfigurasi jadwal rutin Linux Cron Job
├── docs/                 # Panduan SOP & Corporate Governance
├── k8s/                  # Manifest Kubernetes (Deployment & ClusterIP Service)
├── reports/              # Hasil laporan audit kepatuhan otomatis (CSV)
└── scripts/              # Skrip otomasi BAU (Bash) & Security Audit (Python)
```

## Cara Menjalankan Proyek

1. **Build Image & Deploy ke Kubernetes:**
   ```bash
   docker build -t payment-api:v1 ./app
   kind create cluster --name alto-cluster
   kind load docker-image payment-api:v1 --name alto-cluster
   kubectl apply -f k8s/deployment.yaml
   ```

2. **Jalankan Rutinitas Pemeliharaan BAU (Bash):**
   ```bash
   chmod +x scripts/bau_maintenance.sh
   ./scripts/bau_maintenance.sh
   ```

3. **Jalankan Audit Keamanan & Cetak Laporan CSV (Python):**
   ```bash
   python3 scripts/security_audit.py
   ```

## Bukti Eksekusi & Output Laporan Audit

### Status Klaster Kubernetes (Node & High Availability Pods)
![Kubernetes Nodes and Pods](assets/k8s-status.png)

### Output Otomasi BAU & Audit
![BAU and Audit Execution](assets/bau-audit.png)

### Ringkasan Hasil Laporan Audit (`reports/audit_report.csv`)
| Check_ID | Category | Control_Description | Status | Finding_Detail |
| :--- | :--- | :--- | :--- | :--- |
| `AUD-01` | Kubernetes | Status Kesiapan Node Cluster | `PASS` | Node control-plane berstatus Ready |
| `AUD-02` | Kubernetes | High Availability Payment API (Min 2 Pod) | `PASS` | 2/2 Pod berstatus Running |
| `AUD-03` | Network Security | Isolasi Jaringan Internal Payment Service | `PASS` | Service menggunakan ClusterIP |
| `AUD-04` | Container Governance | Penggunaan Versi Image Spesifik (Non-Latest) | `PASS` | Menggunakan tag versi eksplisit (`payment-api:v1`) |
| `AUD-05` | Linux System | Kapasitas Penyimpanan Server (<80%) | `PASS` | Penggunaan disk saat ini di bawah 80% |
