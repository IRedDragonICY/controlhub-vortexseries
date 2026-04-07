# Control Hub Vortex Series

An ultra-lightweight, fully offline desktop client for Vortex Series mice, built with Rust and the system's native Electron engine. This architecture avoids bundling heavy browser engines by serving downloaded assets locally through a highly optimized Rust backend.

## Features
- Fully offline operation.
- Extremely low memory and disk footprint.
- Automated asset updates and compilation via Python.
- Bypasses WebHID permission prompts automatically.

## Requirements
- Arch Linux (or any Linux distribution with a system-level `electron` package).
- Rust toolchain (Nightly recommended).
- Python 3.

## Usage
1. Run `python3 update.py` to download the latest assets and compile the Rust application.
2. Execute `./target/release/controlhub-vortexseries` to start the client.
