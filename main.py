import os
import time
import random
import configparser
from datetime import datetime
import serial
import serial.tools.list_ports
from nmeasim.simulator import Simulator

# Nama File Konfigurasi
CONFIG_FILE = "config.ini"

def tampilkan_header():
    print("=" * 50)
    print("          NMEA SIMULATOR - RAMPA PRADITYA          ")
    print("=" * 50)

def dapatkan_atau_pilih_port():
    config = configparser.ConfigParser()
    
    # Jika file config sudah ada, langsung pakai port yang tersimpan
    if os.path.exists(CONFIG_FILE):
        config.read(CONFIG_FILE)
        if "SERIAL_SETTINGS" in config and "port" in config["SERIAL_SETTINGS"]:
            saved_port = config["SERIAL_SETTINGS"]["port"]
            print(f"[INFO] Menggunakan port tersimpan dari config: {saved_port}")
            return saved_port

    # Jika file config belum ada atau kosong, lakukan scan port COM
    print("\n[INFO] Memindai daftar port serial yang aktif...")
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("[ERROR] Tidak ada port serial/COM yang terdeteksi!")
        print("Silakan hubungkan perangkat Anda atau gunakan Virtual COM port.")
        input("\nTekan Enter untuk keluar...")
        exit()
        
    print("\nDaftar Port Serial yang Tersedia:")
    for i, port in enumerate(ports, start=1):
        print(f"[{i}] {port.device} - {port.description}")
        
    # Meminta input user untuk memilih port
    while True:
        try:
            pilihan = int(input(f"\nPilih nomor port (1-{len(ports)}): "))
            if 1 <= pilihan <= len(ports):
                selected_port = ports[pilihan - 1].device
                break
            else:
                print(f"Masukkan angka antara 1 sampai {len(ports)}.")
        except ValueError:
            print("Input harus berupa angka.")
            
    # Simpan port terpilih ke file config.ini
    config["SERIAL_SETTINGS"] = {"port": selected_port}
    with open(CONFIG_FILE, "w") as configfile:
        config.write(configfile)
    print(f"[INFO] Port {selected_port} berhasil disimpan ke '{CONFIG_FILE}'.\n")
    
    return selected_port

# === MAIN PROGRAM ===
tampilkan_header()

# Proses deteksi, pemilihan, dan penyimpanan port serial
target_port = dapatkan_atau_pilih_port()

# 1. SETTING AWAL KAPAL (LOKASI AWAL)
sim = Simulator()
with sim.lock:
    sim.gps.output = ('GGA', 'RMC')
    sim.gps.lat = -7.2504      # Koordinat awal: Surabaya (Selat Madura)
    sim.gps.lon = 112.7688     
    sim.gps.altitude = 0.0     # Di atas permukaan laut
    sim.gps.num_sats = 12      
    sim.gps.kph = 15.0         # Kecepatan awal (15 km/jam)
    sim.gps.heading = 90.0     # Menghadap penuh ke Timur (90 derajat)

try:
    # 2. BUKA PORT SERIAL SESUAI CONFIG
    ser = serial.Serial(target_port, 9600, timeout=1)
    print(f"[INFO] Berhasil terhubung ke {target_port}.")
    print("Menggunakan mode Non-Blocking (Data dipaksa kirim terus-menerus).")
    print("Tekan Ctrl+C untuk menghentikan simulasi.\n")
    time.sleep(2) # Jeda agar port stabil

    # 3. AKTIFKAN SIMULASI OTOMATIS (NON-BLOCKING)
    # nmeasim akan otomatis mengirim data NMEA ke port serial setiap detik di background
    sim.serve(output=ser, blocking=False)

    # 4. LOOP UTAMA UNTUK UPDATE DAN MONITORING STATUS
    while True:
        with sim.lock:
            # Simulasi Kemudi: Arah kapal sedikit bergeser acak setiap detik
            sim.gps.heading += random.uniform(-1.0, 3.0) 
            sim.gps.heading %= 360.0
            
            # Ambil data koordinat terbaru yang terus bergerak maju
            current_lat = sim.gps.lat
            current_lon = sim.gps.lon
            current_kph = sim.gps.kph
            current_heading = sim.gps.heading

        # Tampilkan Status Kapal di Terminal Anda
        print(f"--- MONITOR AKTIVITAS KAPAL ---")
        print(f"Posisi    : Lat {current_lat:.6f}, Lon {current_lon:.6f}")
        print(f"Kecepatan : {current_kph:.1f} km/jam | Arah: {current_heading:.1f}°")
        print("[INFO] Data NMEA dipancarkan di background thread ke serial...")
        print("-" * 50 + "\n")
        
        # Jeda 1 detik untuk refresh tampilan layar monitor
        time.sleep(1)

except serial.SerialException:
    print(f"\n[ERROR] Gagal membuka port {target_port}.")
    print("Pastikan perangkat tidak dicabut atau port tidak sedang dibuka aplikasi lain.")
except KeyboardInterrupt:
    print("\nSimulasi selesai. Menghentikan simulator...")
finally:
    # Hentikan proses simulator background sebelum menutup port
    if 'sim' in locals():
        sim.kill()
    # Tutup port serial dengan aman saat program berhenti
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("[INFO] Port serial telah ditutup.")
