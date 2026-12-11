"""
Week 3: Build Day - II
Product 2 (Group II): USB Backup Verification Utility
-------------------------------------------------------------------
Implements CRC-32 generation using Python's built-in software library
(zlib), applies it to actual files (as the USB backup scenario requires),
stores reference records, and simulates the error conditions listed on
the Week 3 "CRC-32 Error Simulation Workflow" slide:
  - change one character in a text file
  - modify one numerical value in a CSV file
  - delete one record
  - add an extra record
  - truncate a message
  - change a byte in a copied file
  - introduce a random bit error in a packet
  - rename the file and check whether the content-based CRC changes
"""

import zlib
import os
import csv
import random
import shutil
import datetime

SOURCE_DIR = "source_files"
BACKUP_DIR = "backup_files"
REFERENCE_CSV = "reference_records.csv"
REPORT_CSV = "verification_report.csv"


# ---------------------------------------------------------------------------
# CORE CRC-32 FUNCTIONS  (Week 3 workflow: read bytes -> CRC-32 -> hex)
# ---------------------------------------------------------------------------
def calculate_crc32(filepath: str) -> str:
    """Reads a file as bytes and returns its CRC-32 value as an 8-character hex string."""
    with open(filepath, "rb") as f:
        data = f.read()
    crc_value = zlib.crc32(data) & 0xFFFFFFFF
    return format(crc_value, "08X")


def create_reference_record(filepath: str, input_type: str, remarks: str = "") -> dict:
    """Builds one 'Reference Record' as specified on the Week 3 slide:
    Record ID, Filename, Date and time, Reference CRC-32, Input type, Remarks."""
    return {
        "record_id": os.path.basename(filepath),
        "filename": os.path.basename(filepath),
        "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reference_crc32": calculate_crc32(filepath),
        "input_type": input_type,
        "remarks": remarks,
    }


def store_reference_records(records: list, path: str = REFERENCE_CSV):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)


# ---------------------------------------------------------------------------
# ERROR SIMULATION METHODS (from the Week 3 "CRC Error Simulation" slide)
# ---------------------------------------------------------------------------
def sim_change_one_character(src: str, dst: str):
    """Change one character in a text file."""
    with open(src, "r") as f:
        content = f.read()
    idx = len(content) // 2
    content = content[:idx] + ("X" if content[idx] != "X" else "Y") + content[idx + 1:]
    with open(dst, "w") as f:
        f.write(content)


def sim_modify_csv_value(src: str, dst: str):
    """Modify one numerical value in a CSV file."""
    with open(src, "r") as f:
        rows = list(csv.reader(f))
    for r in rows:
        for i, val in enumerate(r):
            if val.strip().lstrip("-").isdigit():
                r[i] = str(int(val) + 1)
                break
        else:
            continue
        break
    with open(dst, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def sim_delete_one_record(src: str, dst: str):
    """Delete one record (row) from a CSV file."""
    with open(src, "r") as f:
        rows = list(csv.reader(f))
    if len(rows) > 1:
        rows.pop(random.randint(1, len(rows) - 1))
    with open(dst, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def sim_add_extra_record(src: str, dst: str):
    """Add an extra record (row) to a CSV file."""
    with open(src, "r") as f:
        rows = list(csv.reader(f))
    if rows:
        rows.append(["EXTRA"] * len(rows[0]))
    with open(dst, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def sim_truncate_message(src: str, dst: str):
    """Truncate a message / file (simulates interrupted USB copy)."""
    with open(src, "rb") as f:
        data = f.read()
    truncated = data[: len(data) // 2]
    with open(dst, "wb") as f:
        f.write(truncated)


def sim_change_a_byte(src: str, dst: str):
    """Change a byte in a copied file (simulates storage-level bit rot)."""
    with open(src, "rb") as f:
        data = bytearray(f.read())
    if data:
        pos = len(data) // 3
        data[pos] = data[pos] ^ 0xFF
    with open(dst, "wb") as f:
        f.write(data)


def sim_random_bit_error(src: str, dst: str):
    """Introduce a random bit error in a packet/file."""
    with open(src, "rb") as f:
        data = bytearray(f.read())
    if data:
        byte_pos = random.randrange(len(data))
        bit_pos = random.randrange(8)
        data[byte_pos] ^= (1 << bit_pos)
    with open(dst, "wb") as f:
        f.write(data)


def sim_rename_only(src: str, dst: str):
    """Rename the file only -- content is untouched, so CRC-32 must NOT change."""
    shutil.copyfile(src, dst)


# ---------------------------------------------------------------------------
# VERIFICATION
# ---------------------------------------------------------------------------
def verify_file(filepath: str, reference_crc32: str) -> dict:
    current_crc = calculate_crc32(filepath)
    return {
        "filename": os.path.basename(filepath),
        "reference_crc32": reference_crc32,
        "current_crc32": current_crc,
        "status": "VALID" if current_crc == reference_crc32 else "CORRUPTED",
    }


# ---------------------------------------------------------------------------
# DEMO / LAB RUN
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    os.makedirs(SOURCE_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)

    # Create sample source files representative of the faculty's backup scenario
    with open(f"{SOURCE_DIR}/lecture_notes_unit1.txt", "w") as f:
        f.write("Unit 1: Introduction to Operating Systems.\n" * 5)

    with open(f"{SOURCE_DIR}/lab_attendance.csv", "w", newline="") as f:
        csv.writer(f).writerows([
            ["RollNo", "Name", "MarksObtained"],
            ["101", "Asha", "18"],
            ["102", "Ravi", "20"],
            ["103", "Meena", "15"],
        ])

    with open(f"{SOURCE_DIR}/question_paper.txt", "w") as f:
        f.write("Q1. Explain CRC-based error detection with an example. " * 4)

    with open(f"{SOURCE_DIR}/sensor_packet.bin", "wb") as f:
        f.write(bytes(random.getrandbits(8) for _ in range(64)))

    print("=" * 80)
    print("STEP 1: Generate reference CRC-32 records for all source files")
    print("=" * 80)
    records = [
        create_reference_record(f"{SOURCE_DIR}/lecture_notes_unit1.txt", "text file"),
        create_reference_record(f"{SOURCE_DIR}/lab_attendance.csv", "CSV record"),
        create_reference_record(f"{SOURCE_DIR}/question_paper.txt", "text file"),
        create_reference_record(f"{SOURCE_DIR}/sensor_packet.bin", "binary packet"),
    ]
    store_reference_records(records)
    for r in records:
        print(f"  {r['filename']:28s} CRC-32 = {r['reference_crc32']}")

    print("\n" + "=" * 80)
    print("STEP 2: Simulate the USB backup copy, applying each error method")
    print("        from the Week 3 'Error Simulation Workflow' to one file each")
    print("=" * 80)

    scenarios = [
        ("lecture_notes_unit1.txt", sim_change_one_character, "1 character changed"),
        ("lab_attendance.csv",      sim_modify_csv_value,      "1 numeric value modified"),
        ("question_paper.txt",      sim_truncate_message,      "message truncated (interrupted copy)"),
        ("sensor_packet.bin",       sim_random_bit_error,      "random bit error introduced"),
    ]

    report_rows = []
    ref_lookup = {r["filename"]: r["reference_crc32"] for r in records}

    for filename, sim_func, description in scenarios:
        src = f"{SOURCE_DIR}/{filename}"
        dst = f"{BACKUP_DIR}/{filename}"
        sim_func(src, dst)
        result = verify_file(dst, ref_lookup[filename])
        result["error_simulated"] = description
        report_rows.append(result)
        print(f"  {filename:28s} [{description:38s}] -> {result['status']} "
              f"(ref={result['reference_crc32']}, got={result['current_crc32']})")

    # Also include one clean, uncorrupted copy to show a MATCH case
    clean_file = "lab_attendance_clean.csv"
    shutil.copyfile(f"{SOURCE_DIR}/lab_attendance.csv", f"{SOURCE_DIR}/{clean_file}")
    clean_ref = create_reference_record(f"{SOURCE_DIR}/{clean_file}", "CSV record")
    shutil.copyfile(f"{SOURCE_DIR}/{clean_file}", f"{BACKUP_DIR}/{clean_file}")
    clean_result = verify_file(f"{BACKUP_DIR}/{clean_file}", clean_ref["reference_crc32"])
    clean_result["error_simulated"] = "none (clean copy)"
    report_rows.append(clean_result)
    print(f"  {clean_file:28s} [{'none (clean copy)':38s}] -> {clean_result['status']} "
          f"(ref={clean_result['reference_crc32']}, got={clean_result['current_crc32']})")

    print("\n" + "=" * 80)
    print("STEP 3: Rename-only test -- content unchanged, CRC-32 must be identical")
    print("=" * 80)
    sim_rename_only(f"{SOURCE_DIR}/question_paper.txt", f"{BACKUP_DIR}/question_paper_RENAMED.txt")
    renamed_crc = calculate_crc32(f"{BACKUP_DIR}/question_paper_RENAMED.txt")
    original_crc = ref_lookup["question_paper.txt"]
    print(f"  Original CRC-32 (question_paper.txt)         : {original_crc}")
    print(f"  Renamed-copy CRC-32 (question_paper_RENAMED) : {renamed_crc}")
    print(f"  Match: {'YES -> rename alone does not affect content integrity' if renamed_crc == original_crc else 'NO (unexpected)'}")

    print("\n" + "=" * 80)
    print("STEP 4: Save verification report as CSV")
    print("=" * 80)
    with open(REPORT_CSV, "w", newline="") as f:
        fieldnames = ["filename", "error_simulated", "reference_crc32", "current_crc32", "status"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report_rows)
    print(f"  Report written to {REPORT_CSV}")

    matched = sum(1 for r in report_rows if r["status"] == "VALID")
    corrupted = sum(1 for r in report_rows if r["status"] == "CORRUPTED")
    print(f"\n  SUMMARY: {matched} file(s) VALID, {corrupted} file(s) CORRUPTED out of {len(report_rows)} checked.")
