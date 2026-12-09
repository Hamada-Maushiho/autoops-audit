#!/bin/bash

# --- 1. VARIABLES ---
LOG_DIR="./logs"
REPORT_FILE="$LOG_DIR/bau_activity.log"
DISK_THRESHOLD=80
TARGETS=("8.8.8.8" "1.1.1.1" "github.com")

mkdir -p "$LOG_DIR"

# --- 2. FUNCTIONS ---
log_message() {
    local current_time
    current_time=$(date +"%Y-%m-%d %H:%M:%S")
    echo "[$current_time] $1" | tee -a "$REPORT_FILE"
}

check_system_health() {
    log_message "--- Memulai Pemeriksaan Kesehatan Sistem (System Diagnostics) ---"
    DISK_USAGE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
    MEM_FREE=$(free -m | awk '/Mem:/ {print $4}')
    
    log_message "Penggunaan Disk Utama: ${DISK_USAGE}% (Batas Aman: <${DISK_THRESHOLD}%)"
    log_message "Sisa Memori (RAM) Bebas: ${MEM_FREE} MB"

    if [ "$DISK_USAGE" -gt "$DISK_THRESHOLD" ]; then
        log_message "[WARNING] Kapasitas disk melebihi batas! Menjalankan pembersihan log..."
    else
        log_message "[OK] Kapasitas disk dalam kondisi aman."
    fi
}

check_network_diagnostics() {
    log_message "--- Memulai Diagnostik Jaringan (Network Diagnostics) ---"
    # --- 3. LOOP / ITERATION ---
    for host in "${TARGETS[@]}"; do
        if ping -c 1 -W 2 "$host" > /dev/null 2>&1 || timeout 2 bash -c "echo > /dev/tcp/$host/443" > /dev/null 2>&1; then
            log_message "[OK] Koneksi ke $host berhasil."
        else
            log_message "[FAIL] Koneksi ke $host terputus!"
        fi
    done
}

cleanup_dummy_logs() {
    log_message "--- Menjalankan Pemeliharaan File System (Log Cleanup) ---"
    # Membuat 3 file log simulasi lama untuk dibersihkan otomatis
    touch "$LOG_DIR/transaction_old_1.tmp" "$LOG_DIR/transaction_old_2.tmp" "$LOG_DIR/transaction_old_3.tmp"
    COUNT=0
    for tmpfile in "$LOG_DIR"/*.tmp; do
        if [ -f "$tmpfile" ]; then
            rm -f "$tmpfile"
            COUNT=$((COUNT + 1))
        fi
    done
    log_message "[OK] Berhasil membersihkan $COUNT file sementara (.tmp)."
}

# --- EKSEKUSI UTAMA ---
log_message "=== MEMULAI RUTINITAS BAU INFRASTRUKTUR ==="
check_system_health
check_network_diagnostics
cleanup_dummy_logs
log_message "=== RUTINITAS BAU SELESAI ==="
