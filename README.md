# USB Backup Verification Utility (32-Bit CRC)

An Operating Systems & Computer Networks project that verifies USB backup integrity using the **IEEE 802.3 32-Bit Cyclic Redundancy Check (CRC-32)** standard.

Includes:
- **Standalone Web Dashboard** (`index.html`) — pure HTML/CSS/JavaScript with live file verification, fault injection, CSV audit export, and a step-by-step 32-bit modulo-2 division visualizer.
- **First-Principles Python Engine** (`week2_crc32_math.py`) — manual bitwise XOR long division using the 33-bit IEEE 802.3 generator polynomial (`0x104C11DB7`).
- **Real-File USB Fault Simulator** (`week3_crc32_backup.py`) — creates reference hashes, simulates physical and transfer corruptions, and outputs `verification_report.csv`.
- **Interactive Streamlit Prototype** (`week4_dashboard.py`) — upload any file, simulate errors, compare CRC-32 values, and download CSV reports.

---

## Repository Structure

```text
usb-backup-verification/
├── index.html                  # Standalone white-theme Web App (GitHub Pages entry point)
├── README.md                   # Project documentation
├── requirements.txt            # Python dependencies for the Streamlit dashboard
├── .gitignore                  # Git ignore rules
├── week2_crc32_math.py         # Pure 32-bit CRC modulo-2 division (no external CRC libs)
├── week3_crc32_backup.py       # File backup verification & fault simulation CLI
├── week4_dashboard.py          # Streamlit web dashboard prototype
├── reference_records.csv       # Baseline CRC-32 reference records
├── verification_report.csv     # Sample verification audit report
├── source_files/               # Original sample academic files
│   ├── lecture_notes_unit1.txt
│   ├── lab_attendance.csv
│   └── question_paper.txt
└── backup_files/               # Simulated USB backup copies (corrupted, clean, renamed)
    ├── lecture_notes_unit1.txt
    ├── lab_attendance.csv
    ├── lab_attendance_clean.csv
    ├── question_paper.txt
    └── question_paper_RENAMED.txt
```

---

## How to Run

### 1. Standalone Website (No Setup Required)
- Open [`index.html`](index.html) directly in Chrome, Edge, or Firefox.
- **GitHub Pages:** Enable **Settings -> Pages -> Deploy from branch (`main` / `root`)** to host the website live on GitHub.

### 2. Python CLI Scripts
Requires Python 3.8+ (uses standard library only):
```bash
# Run first-principles 32-bit CRC modulo-2 division demo
python week2_crc32_math.py

# Run file backup verification & fault simulation
python week3_crc32_backup.py
```

### 3. Streamlit Dashboard
```bash
pip install -r requirements.txt
streamlit run week4_dashboard.py
```

---

## IEEE 802.3 32-Bit CRC Specification
- **Generator Polynomial:** $G(x) = x^{32} + x^{26} + x^{23} + x^{22} + x^{16} + x^{12} + x^{11} + x^{10} + x^8 + x^7 + x^5 + x^4 + x^2 + x + 1$
- **33-bit Binary Divisor:** `100000100110000010001110110110111` (`0x104C11DB7`)
- **Verification Rule:** A backup is `VALID` if the 32-bit CRC matches the baseline reference (receiver syndrome = `0x00000000`), and `CORRUPTED` otherwise.
