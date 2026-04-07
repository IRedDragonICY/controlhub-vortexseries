# Control Hub Vortex Series (Bahasa Indonesia)

Klien desktop super ringan dan 100% offline untuk mouse Vortex Series, dibangun menggunakan Rust dan engine Electron bawaan sistem. Arsitektur ini menghindari pembengkakan ukuran aplikasi karena tidak membundel browser engine sendiri, melainkan melayani aset web secara lokal melalui backend Rust yang sangat optimal.

## Fitur Utama
- Berjalan sepenuhnya secara offline.
- Penggunaan memori (RAM) dan penyimpanan yang sangat minim.
- Pembaruan aset dan kompilasi otomatis melalui skrip Python.
- Melewati pop-up izin WebHID secara otomatis.

## Persyaratan Sistem
- Arch Linux (atau distribusi Linux lain yang memiliki paket `electron` di tingkat sistem).
- Rust toolchain (Disarankan menggunakan versi Nightly).
- Python 3.

## Cara Penggunaan
1. Jalankan `python3 update.py` untuk mengunduh aset terbaru dan mengkompilasi aplikasi Rust.
2. Jalankan `./target/release/controlhub-vortexseries` untuk membuka aplikasi.
