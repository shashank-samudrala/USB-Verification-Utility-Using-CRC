"""
Week 4: Prototype Integration and Testing
Product 2 (Group II): USB Backup Verification Utility
-------------------------------------------------------------------
A working Streamlit dashboard that integrates every module built in
Weeks 2-3 into one graphical tool, matching the "Dashboard Features"
list on the Week 4 slide:
  - Select input (file upload simulating source + backup copy)
  - Generate reference CRC-32
  - Verify current input
  - Choose or simulate an error
  - Display reference and current CRC
  - Display verification status (VALID / CORRUPTED)
  - Save verification report (CSV)
  - Show user-friendly error messages

Run with:   streamlit run week4_dashboard.py
"""

import streamlit as st
import zlib
import pandas as pd
import random
import datetime
import io

st.set_page_config(page_title="USB Backup Verification Utility", layout="centered")

st.title("🔐 USB Backup Verification Utility")
st.caption("Product 2 · Group II · CRC-32 based file integrity checker")

if "report_rows" not in st.session_state:
    st.session_state.report_rows = []


def calculate_crc32(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08X")


def apply_error_simulation(data: bytes, method: str) -> bytes:
    data = bytearray(data)
    if method == "None (clean copy)":
        return bytes(data)
    if method == "Flip a random bit":
        if data:
            byte_pos = random.randrange(len(data))
            bit_pos = random.randrange(8)
            data[byte_pos] ^= (1 << bit_pos)
        return bytes(data)
    if method == "Change one byte":
        if data:
            pos = len(data) // 2
            data[pos] ^= 0xFF
        return bytes(data)
    if method == "Truncate file (interrupted copy)":
        return bytes(data[: max(1, len(data) // 2)])
    return bytes(data)


st.header("1. Select Input")
uploaded_file = st.file_uploader(
    "Upload the ORIGINAL source file (lecture notes / question paper / lab record / any file)",
    type=None,
)

if uploaded_file is not None:
    source_bytes = uploaded_file.read()
    source_crc = calculate_crc32(source_bytes)

    st.header("2. Reference CRC-32 (generated from source)")
    st.code(f"Reference CRC-32 : {source_crc}", language="text")
    st.caption(f"File: {uploaded_file.name}  |  Size: {len(source_bytes)} bytes")

    st.header("3. Simulate the USB Backup Copy")
    error_method = st.selectbox(
        "Choose or simulate an error condition for the backup copy:",
        [
            "None (clean copy)",
            "Flip a random bit",
            "Change one byte",
            "Truncate file (interrupted copy)",
        ],
    )

    if st.button("Run Verification"):
        backup_bytes = apply_error_simulation(source_bytes, error_method)
        backup_crc = calculate_crc32(backup_bytes)
        is_valid = backup_crc == source_crc

        st.header("4. Verification Result")
        col1, col2 = st.columns(2)
        col1.metric("Reference CRC-32", source_crc)
        col2.metric("Backup CRC-32", backup_crc)

        if is_valid:
            st.success("✅ VALID — backup file matches the original. No corruption detected.")
        else:
            st.error("❌ CORRUPTED — backup file does NOT match the original. Re-copy recommended.")

        st.session_state.report_rows.append({
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "filename": uploaded_file.name,
            "error_simulated": error_method,
            "reference_crc32": source_crc,
            "backup_crc32": backup_crc,
            "status": "VALID" if is_valid else "CORRUPTED",
        })

st.header("5. Verification Report")
if st.session_state.report_rows:
    df = pd.DataFrame(st.session_state.report_rows)
    st.dataframe(df, use_container_width=True)

    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    st.download_button(
        "⬇️ Download verification_report.csv",
        data=csv_buffer.getvalue(),
        file_name="verification_report.csv",
        mime="text/csv",
    )
else:
    st.info("No files verified yet. Upload a file above and run a verification to build the report.")

st.divider()
st.caption(
    "Faculty checkpoint reference: this dashboard integrates CRC-32 generation, "
    "verification, error simulation, status display and CSV reporting as required "
    "for Week 4 (Prototype Integration and Testing)."
)
