import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# การตั้งค่าหน้าตาของ Streamlit
st.set_page_config(page_title="UC Test Calculator", layout="wide")

st.title("🧪 Unconfined Compression Test (UC Test) Calculator")
st.markdown("โปรแกรมคำนวณค่ากำลังรับแรงอัดและกำลังรับแรงเฉือนของดินเหนียว (Geotechnical Engineering)")

# --- Sidebar: Input Parameters ---
st.sidebar.header("1. ข้อมูลตัวอย่างดิน (Sample Data)")
sample_id = st.sidebar.text_input("Sample ID", "UD-01")
d0 = st.sidebar.number_input("Initial Diameter, D0 (cm)", value=3.80, step=0.01)
h0 = st.sidebar.number_input("Initial Height, H0 (cm)", value=7.60, step=0.01)
wet_mass = st.sidebar.number_input("Wet Mass (g)", value=165.20, step=0.1)
water_content = st.sidebar.number_input("Water Content, w (%)", value=28.50, step=0.1)
proving_ring_factor = st.sidebar.number_input("Proving Ring Factor (kg/div)", value=0.25, step=0.01)
qu_remolded = st.sidebar.number_input("qu Remolded (kg/cm²)", value=0.420, step=0.01)

# คำนวณค่าพื้นฐาน
a0 = (np.pi / 4) * (d0 ** 2)
v0 = a0 * h0
dry_mass = wet_mass / (1 + (water_content / 100))

# --- Main Layout ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("2. ตารางบันทึกค่าการทดสอบ (Undisturbed Sample)")
    st.info("กรอกข้อมูล Dial Gauge (mm) และ Proving Ring Reading (div)")
    
    # ข้อมูลเริ่มต้น
    default_data = {
        "Dial Gauge (mm)": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 3.8, 4.0],
        "Ring Reading (div)": [0.0, 12.0, 26.0, 42.0, 56.0, 66.0, 71.0, 73.0, 73.4, 72.0]
    }
    df_input = pd.DataFrame(default_data)
    
    # ตารางแก้ไขข้อมูลแบบ Interactive
    edited_df = st.data_editor(df_input, num_rows="dynamic")

# --- Process Calculations ---
df_calc = edited_df.copy()
df_calc["Deformation dH (cm)"] = df_calc["Dial Gauge (mm)"] / 10.0
df_calc["Strain e"] = df_calc["Deformation dH (cm)"] / h0
df_calc["Corrected Area Acorr (cm²)"] = a0 / (1 - df_calc["Strain e"])
df_calc["Load P (kg)"] = df_calc["Ring Reading (div)"] * proving_ring_factor
df_calc["Stress q (kg/cm²)"] = df_calc["Load P (kg)"] / df_calc["Corrected Area Acorr (cm²)"]

# หาค่าสูงสุด
qu_undisturbed = df_calc["Stress q (kg/cm²)"].max()
su_undisturbed = qu_undisturbed / 2.0
su_remolded = qu_remolded / 2.0
sensitivity = su_undisturbed / su_remolded if su_remolded > 0 else 0

# จำแนกประเภทดิน (Consistency)
def get_consistency(su_kpa):
    if su_kpa < 12.5: return "Very Soft"
    elif su_kpa < 25: return "Soft"
    elif su_kpa < 50: return "Medium Stiff"
    elif su_kpa < 100: return "Stiff"
    elif su_kpa < 200: return "Very Stiff"
    else: return "Hard"

su_kpa = su_undisturbed * 98.0665 # แปลง kg/cm² เป็น kPa
consistency = get_consistency(su_kpa)

# Display Results
with col2:
    st.subheader("3. ผลการคำนวณและสรุปผล (Summary Results)")
    
    res_col1, res_col2 = st.columns(2)
    res_col1.metric("qu (Undisturbed)", f"{qu_undisturbed:.3f} kg/cm²")
    res_col2.metric("su (Undisturbed)", f"{su_undisturbed:.3f} kg/cm²")
    
    res_col1.metric("Sensitivity (St)", f"{sensitivity:.2f}")
    res_col2.metric("Consistency Class", consistency)

    st.markdown(f"""
    * **Initial Area ($A_0$):** {a0:.2f} cm²
    * **Initial Volume ($V_0$):** {v0:.2f} cm³
    * **Dry Mass:** {dry_mass:.2f} g
    """)

# --- Plot Graph ---
st.subheader("4. กราฟความสัมพันธ์ Stress-Strain Curve")
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(df_calc["Strain e"] * 100, df_calc["Stress q (kg/cm²)"], marker='o', color='#1f77b4', linewidth=2)
ax.axhline(y=qu_undisturbed, color='r', linestyle=':', label=f'qu = {qu_undisturbed:.3f} kg/cm²')
ax.set_xlabel("Axial Strain, $\epsilon$ (%)")
ax.set_ylabel("Axial Stress, $\sigma$ (kg/cm²)")
ax.set_title("Stress-Strain Curve (Unconfined Compression Test)")
ax.grid(True, linestyle='--', alpha=0.6)
ax.legend()

st.pyplot(fig)

# --- Full Data Table ---
st.subheader("5. ตารางแสดงรายละเอียดการคำนวณ")
st.dataframe(df_calc.style.format({
    "Dial Gauge (mm)": "{:.2f}",
    "Ring Reading (div)": "{:.1f}",
    "Deformation dH (cm)": "{:.3f}",
    "Strain e": "{:.4f}",
    "Corrected Area Acorr (cm²)": "{:.2f}",
    "Load P (kg)": "{:.2f}",
    "Stress q (kg/cm²)": "{:.3f}"
}))
