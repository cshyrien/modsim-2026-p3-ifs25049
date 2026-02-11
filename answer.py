import streamlit as st
import simpy
import random
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
from dataclasses import dataclass
import plotly.express as px
import plotly.graph_objects as go

# ============================
# KONFIGURASI SIMULASI
# ============================
@dataclass
class Config:
    NUM_MAHASISWA: int = 7         # Jumlah mahasiswa petugas
    NUM_MEJA: int = 60             # Jumlah meja
    MIN_LAUK: float = 0.5          # detik -> menit: 30 detik
    MAX_LAUK: float = 1.0          # menit -> 1 menit
    MIN_ANGKUT: float = 0.33       # 20 detik -> menit
    MAX_ANGKUT: float = 1.0
    MIN_NASI: float = 0.5
    MAX_NASI: float = 1.0
    START_HOUR: int = 7
    START_MINUTE: int = 0
    RANDOM_SEED: int = 42

# ============================
# MODEL SIMULASI
# ============================
class PiketOmprengDES:
    def __init__(self, config: Config):
        self.config = config
        self.env = simpy.Environment()
        self.mahasiswa = [simpy.Resource(self.env, capacity=1) for _ in range(config.NUM_MAHASISWA)]
        self.statistics = {'tasks': []}
        self.start_time = datetime(2024,1,1,config.START_HOUR,config.START_MINUTE)
        random.seed(config.RANDOM_SEED)
        np.random.seed(config.RANDOM_SEED)
    
    def waktu_ke_jam(self, t):
        return self.start_time + timedelta(minutes=t)
    
    def proses_ompreng(self, mahasiswa_id, meja_id):
        # 1. Masukkan lauk
        waktu_lauk = random.uniform(self.config.MIN_LAUK, self.config.MAX_LAUK)
        yield self.env.timeout(waktu_lauk)
        
        # 2. Angkut ompreng ke meja (4-7 ompreng)
        waktu_angkut = random.uniform(self.config.MIN_ANGKUT, self.config.MAX_ANGKUT)
        yield self.env.timeout(waktu_angkut)
        
        # 3. Tambah nasi
        waktu_nasi = random.uniform(self.config.MIN_NASI, self.config.MAX_NASI)
        yield self.env.timeout(waktu_nasi)
        
        selesai = self.env.now
        self.statistics['tasks'].append({
            'mahasiswa_id': mahasiswa_id,
            'meja_id': meja_id,
            'waktu_selesai': selesai,
            'jam_selesai': self.waktu_ke_jam(selesai)
        })
    
    def jalankan_piket(self):
        for meja_id in range(1, self.config.NUM_MEJA+1):
            mahasiswa_id = (meja_id-1) % self.config.NUM_MAHASISWA
            self.env.process(self.proses_ompreng(mahasiswa_id, meja_id))
        self.env.run()
    
    def get_results(self):
        return pd.DataFrame(self.statistics['tasks'])

# ============================
# STREAMLIT APP
# ============================
def main():
    st.set_page_config(page_title="Simulasi Piket Ompreng", layout="wide")
    st.title("🍱 Simulasi Piket Ompreng IT Del")
    
    # Sidebar
    with st.sidebar:
        st.subheader("⚙️ Parameter Simulasi")
        num_mahasiswa = st.number_input("Jumlah Mahasiswa", 1, 20, 7)
        num_meja = st.number_input("Jumlah Meja", 1, 100, 60)
        min_lauk = st.slider("Waktu Masukkan Lauk (menit)", 0.5, 1.0, 0.5)
        max_lauk = st.slider("Waktu Masukkan Lauk Maks (menit)", 0.5, 1.0, 1.0)
        min_angkut = st.slider("Waktu Angkut ke Meja (menit)", 0.33, 1.0, 0.33)
        max_angkut = st.slider("Waktu Angkut Maks (menit)", 0.33, 1.0, 1.0)
        min_nasi = st.slider("Waktu Tambah Nasi (menit)", 0.5, 1.0, 0.5)
        max_nasi = st.slider("Waktu Tambah Nasi Maks (menit)", 0.5, 1.0, 1.0)
        start_hour = st.slider("Jam Mulai", 0,23,7)
        start_minute = st.slider("Menit Mulai",0,59,0)
        run_sim = st.button("🚀 Jalankan Simulasi")
    
    if run_sim:
        config = Config(
            NUM_MAHASISWA=num_mahasiswa,
            NUM_MEJA=num_meja,
            MIN_LAUK=min_lauk,
            MAX_LAUK=max_lauk,
            MIN_ANGKUT=min_angkut,
            MAX_ANGKUT=max_angkut,
            MIN_NASI=min_nasi,
            MAX_NASI=max_nasi,
            START_HOUR=start_hour,
            START_MINUTE=start_minute
        )
        
        model = PiketOmprengDES(config)
        model.jalankan_piket()
        df = model.get_results()
        
        st.success(f"✅ Simulasi selesai! {num_meja} meja dilayani.")
        st.dataframe(df)
        
        # Visualisasi distribusi waktu selesai
        fig = px.histogram(df, x='waktu_selesai', nbins=30,
                            title="Distribusi Waktu Selesai Tugas Mahasiswa",
                            labels={'waktu_selesai':'Waktu Simulasi (menit)'})
        st.plotly_chart(fig, use_container_width=True)
        
        # Visualisasi timeline mahasiswa
        fig2 = px.scatter(df, x='waktu_selesai', y='mahasiswa_id', color='mahasiswa_id',
                          title="Timeline Penyelesaian Ompreng per Mahasiswa",
                          labels={'mahasiswa_id':'ID Mahasiswa','waktu_selesai':'Waktu Simulasi (menit)'})
        st.plotly_chart(fig2, use_container_width=True)
        
if __name__ == "__main__":
    main()
