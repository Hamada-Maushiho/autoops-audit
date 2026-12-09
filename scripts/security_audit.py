import subprocess
import shutil
import csv
import os
from datetime import datetime

# --- 1. VARIABLES ---
REPORT_DIR = "reports"
DATE_STR = datetime.now().strftime("%Y-%m-%d")
TIMESTAMP = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
OUTPUT_CSV = os.path.join(REPORT_DIR, f"audit_report_{DATE_STR}.csv")

# --- 2. HELPER FUNCTION ---
def run_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout.strip()

# --- 3. AUDIT CHECK FUNCTIONS ---
def audit_k8s_node():
    code, out = run_command("kubectl get nodes --no-headers")
    if code == 0 and "Ready" in out:
        return ("AUD-01", "Kubernetes", "Status Kesiapan Node Cluster", "PASS", "Node control-plane berstatus Ready", "Tidak ada")
    return ("AUD-01", "Kubernetes", "Status Kesiapan Node Cluster", "FAIL", "Node tidak siap atau cluster mati", "Jalankan: kind get clusters & cek docker")

def audit_k8s_pods():
    code, out = run_command("kubectl get pods -l app=payment-api --no-headers")
    running_pods = [line for line in out.splitlines() if "Running" in line]
    if code == 0 and len(running_pods) >= 2:
        return ("AUD-02", "Kubernetes", "High Availability Payment API (Min 2 Pod)", "PASS", f"{len(running_pods)}/2 Pod berstatus Running", "Tidak ada")
    return ("AUD-02", "Kubernetes", "High Availability Payment API (Min 2 Pod)", "FAIL", f"Hanya {len(running_pods)}/2 Pod yang aktif", "Jalankan: kubectl rollout restart deployment/payment-api-deployment")

def audit_service_exposure():
    code, out = run_command("kubectl get svc payment-api-service -o jsonpath='{.spec.type}'")
    if code == 0 and out == "ClusterIP":
        return ("AUD-03", "Network Security", "Isolasi Jaringan Internal Payment Service", "PASS", "Service menggunakan ClusterIP (tidak terekspos langsung ke publik)", "Tidak ada")
    return ("AUD-03", "Network Security", "Isolasi Jaringan Internal Payment Service", "FAIL", f"Tipe service adalah {out}", "Ubah tipe Service menjadi ClusterIP")

def audit_docker_image_tag():
    with open("k8s/deployment.yaml", "r") as f:
        content = f.read()
    if ":latest" not in content and "payment-api:v1" in content:
        return ("AUD-04", "Container Governance", "Penggunaan Versi Image Spesifik (Non-Latest)", "PASS", "Menggunakan tag versi eksplisit (payment-api:v1)", "Tidak ada")
    return ("AUD-04", "Container Governance", "Penggunaan Versi Image Spesifik (Non-Latest)", "FAIL", "Ditemukan penggunaan tag :latest yang berisiko", "Ganti tag image menjadi versi spesifik")

def audit_disk_capacity():
    total, used, free = shutil.disk_usage("/")
    percent = (used / total) * 100
    if percent < 80:
        return ("AUD-05", "Linux System", "Kapasitas Penyimpanan Server (<80%)", "PASS", f"Penggunaan disk saat ini {percent:.1f}%", "Tidak ada")
    return ("AUD-05", "Linux System", "Kapasitas Penyimpanan Server (<80%)", "FAIL", f"Penggunaan disk kritis: {percent:.1f}%", "Jalankan scripts/bau_maintenance.sh")

# --- 4. MAIN EXECUTION & LOOP ---
def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    audit_checks = [
        audit_k8s_node,
        audit_k8s_pods,
        audit_service_exposure,
        audit_docker_image_tag,
        audit_disk_capacity
    ]

    results = []
    print(f"\n=== MENJALANKAN AUTOMATED RISK & SECURITY AUDIT ({TIMESTAMP}) ===\n")

    for check_func in audit_checks:
        check_id, category, desc, status, detail, remediation = check_func()
        results.append([TIMESTAMP, check_id, category, desc, status, detail, remediation])
        print(f"[{status}] {check_id} | {category}: {desc} -> {detail}")

    with open(OUTPUT_CSV, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Timestamp", "Check_ID", "Category", "Control_Description", "Status", "Finding_Detail", "Remediation_Action"])
        writer.writerows(results)

    print(f"\nLaporan audit berhasil disimpan ke: {OUTPUT_CSV}\n")

if __name__ == "__main__":
    main()
