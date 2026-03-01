import streamlit as st
import simpy
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# ==============================
# SIMULASI FIXED TIME (30 DETIK PER TAHAP)
# ==============================
def run_simulation(jumlah_meja,
                   mahasiswa_per_meja,
                   petugas_lauk,
                   petugas_angkat,
                   petugas_nasi):

    total_ompreng = jumlah_meja * mahasiswa_per_meja
    env = simpy.Environment()

    lauk_res = simpy.Resource(env, capacity=petugas_lauk)
    angkat_res = simpy.Resource(env, capacity=petugas_angkat)
    nasi_res = simpy.Resource(env, capacity=petugas_nasi)

    finish_times = []

    def proses_ompreng(env, id):

        # === LAUK (30 detik) ===
        with lauk_res.request() as req:
            yield req
            yield env.timeout(30)

        # === ANGKAT (30 detik) ===
        with angkat_res.request() as req2:
            yield req2
            yield env.timeout(30)

        # === NASI (30 detik) ===
        with nasi_res.request() as req3:
            yield req3
            yield env.timeout(30)

        finish_times.append(env.now)

    for i in range(total_ompreng):
        env.process(proses_ompreng(env, i))

    env.run()

    return total_ompreng, finish_times, max(finish_times)


# ==============================
# STREAMLIT DASHBOARD
# ==============================
st.set_page_config(layout="wide")
st.title("🍱 Simulasi Sistem Piket Ompreng")
st.caption("Model DES dengan 3 tahap: Lauk → Angkat → Nasi")

# Sidebar Parameter
st.sidebar.header("⚙️ Parameter Sistem")

jumlah_meja = st.sidebar.slider("Jumlah Meja", 10, 100, 60)
mahasiswa_per_meja = st.sidebar.number_input("Mahasiswa per Meja", 1, 10, 3)

st.sidebar.subheader("👨‍🍳 Petugas Lauk")
petugas_lauk = st.sidebar.slider("Jumlah Petugas Lauk", 1, 10, 3)

st.sidebar.subheader("🚚 Petugas Angkat")
petugas_angkat = st.sidebar.slider("Jumlah Petugas Angkat", 1, 10, 2)

st.sidebar.subheader("🍚 Petugas Nasi")
petugas_nasi = st.sidebar.slider("Jumlah Petugas Nasi", 1, 10, 3)

if st.button("Jalankan Simulasi"):

    total_ompreng, finish_times, last_finish = run_simulation(
        jumlah_meja,
        mahasiswa_per_meja,
        petugas_lauk,
        petugas_angkat,
        petugas_nasi
    )

    # ==============================
    # PERHITUNGAN WAKTU REAL
    # ==============================
    START_TIME = datetime(2025, 1, 1, 7, 0, 0)

    total_seconds = last_finish
    total_minutes = total_seconds / 60
    finish_real = START_TIME + timedelta(seconds=total_seconds)

    st.success(f"Simulasi selesai! Total ompreng: {total_ompreng}")

    # ==============================
    # METRIC CARDS
    # ==============================
    col1, col2, col3 = st.columns(3)

    col1.metric("🍱 Total Ompreng", total_ompreng)
    col2.metric("⏱ Total Waktu Piket", f"{total_minutes:.1f} menit")
    col3.metric("🕒 Selesai Pukul", finish_real.strftime("%H:%M:%S"))

    st.markdown("---")
    st.header("📊 Visualisasi Waktu Selesai")

    # Histogram
    fig = plt.figure()
    plt.hist(finish_times, bins=20)
    plt.xlabel("Waktu Selesai (detik)")
    plt.ylabel("Frekuensi")
    st.pyplot(fig)

    # Detail Data
    with st.expander("📄 Detail Waktu Selesai per Ompreng"):
        df = pd.DataFrame({
            "ID Ompreng": range(1, total_ompreng + 1),
            "Waktu Selesai (detik)": finish_times
        })
        st.dataframe(df)
