import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

# Konfigurasi Halaman
st.set_page_config(page_title="Kalkulator Gradasi", layout="wide")

st.title("🏗️ Mesin Hitung Gradasi Agregat")
st.write("Edit angka di tabel, grafik akan berubah otomatis.")

# 1. DATA AWAL (Default)
if 'df_data' not in st.session_state:
    data = {
        'No. Saringan': ['4', '8', '16', '35', '50', '120', '200', 'Pan'],
        'Diameter (mm)': [4.75, 2.36, 1.18, 0.5, 0.3, 0.125, 0.075, 0.0],
        'Berat Saringan (gr)': [500.0, 450.0, 420.0, 380.0, 350.0, 330.0, 310.0, 300.0],
        'Berat Tanah + Saringan (gr)': [550.0, 525.0, 520.0, 480.0, 425.0, 380.0, 345.0, 315.0]
    }
    st.session_state.df_data = pd.DataFrame(data)

# 2. LAYOUT
col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("📝 Input Data")
    # Editor tabel yang stabil
    df_input = st.data_editor(st.session_state.df_data, num_rows="dynamic", use_container_width=True)

with col2:
    st.subheader("📊 Grafik Gradasi")
    
    try:
        # Hitung Berat Tertahan
        df_input['Tertahan (gr)'] = df_input['Berat Tanah + Saringan (gr)'] - df_input['Berat Saringan (gr)']
        total_berat = df_input['Tertahan (gr)'].sum()
        
        if total_berat > 0:
            # Hitung % Lolos
            df_input['% Tertahan'] = (df_input['Tertahan (gr)'] / total_berat) * 100
            df_input['% Lolos'] = 100 - df_input['% Tertahan'].cumsum()
            df_input.loc[df_input.index[-1], '% Lolos'] = 0 # Pan paksa 0
            
            # --- PEMBUATAN GRAFIK ---
            fig, ax = plt.subplots(figsize=(8, 5))
            plot_df = df_input[df_input['Diameter (mm)'] > 0] # Buang Pan untuk log scale
            
            ax.plot(plot_df['Diameter (mm)'], plot_df['% Lolos'], marker='o', color='#FF8C00', linewidth=2, markersize=8)
            
            # Set Skala Logaritma & Balik Sumbu X
            ax.set_xscale('log')
            ax.invert_xaxis()
            
            # Format Angka Sumbu X agar Jelas (Bukan Pangkat)
            ax.xaxis.set_major_formatter(ScalarFormatter())
            ticks = [10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05] # Titik bantu standar
            ax.set_xticks(ticks)
            
            # Gaya Visual
            ax.grid(True, which="both", ls="-", alpha=0.3)
            ax.set_xlabel("Diameter Saringan (mm)", fontsize=10)
            ax.set_ylabel("Persen Lolos (%)", fontsize=10)
            ax.set_ylim(0, 105)
            
            # Label Persentase di Tiap Titik
            for x, y in zip(plot_df['Diameter (mm)'], plot_df['% Lolos']):
                ax.text(x, y + 3, f'{y:.1f}%', ha='center', fontsize=8, fontweight='bold')
            
            st.pyplot(fig)
            st.metric("Total Berat Sampel", f"{total_berat:.2f} gr")
        else:
            st.warning("Silakan isi data berat tanah di tabel.")
            
    except Exception as e:
        st.error(f"Ada kesalahan input: {e}")

# Tombol Download
st.download_button("💾 Simpan ke CSV (Excel)", df_input.to_csv(index=False), "hasil_lab.csv")