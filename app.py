import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================================
# 1. SISTEM KEAMANAN (GEMBOK PASSWORD)
# =====================================================================
# Silakan ganti password rahasia di bawah ini sesuai keinginan Anda
PASSWORD_RAHASIA = "uinsaid2026"

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

def login_screen():
    st.markdown("<h2 style='text-align: center;'>🔐 Sistem Analisis SAKTI UIN RMS</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Silakan masukkan password akses untuk membuka data keuangan</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        input_password = st.text_input("Password Rahasia:", type="password")
        tombol_login = st.button("Masuk ke Dashboard", use_container_width=True)
        
        if tombol_login:
            if input_password == PASSWORD_RAHASIA:
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("❌ Password salah! Silakan hubungi Bagian Keuangan.")

# Jika belum login, kunci layar dan hentikan proses ke bawah
if not st.session_state["authenticated"]:
    login_screen()
    st.stop()

# =====================================================================
# 2. KONFIGURASI HALAMAN UTAMA DASHBOARD WEBSITE
# =====================================================================
st.set_page_config(layout="wide", page_title="Dashboard Realisasi UIN Raden Mas Said")

st.title("📊 Sistem Analisis Realisasi Anggaran SAKTI")
st.markdown("#### 🏛️ UIN Raden Mas Said Surakarta — Bagian Keuangan (v4)")
st.write("---")

# Mapping 26 Unit Kerja Resmi Anda
UNIT_MAPPING = {
    'A': 'A - BAGIAN UMUM (UMUM)',
    'B': 'B - ORGANISASI, KEPEGAWAIAN DAN HUKUM (OKH)',
    'C': 'C - LAYANAN AKADEMIK DAN KEMAHASISWAAN (AKMA)',
    'D': 'D - UKM - KEMAHASISWAAN (UKM-KMH)',
    'E': 'E - FAKULTAS SAINS DAN TEKNOLOGI (FST)',
    'F': 'F - FAKULTAS TARBIYAH (FATA)',
    'G': 'G - FAKULTAS TARBIYAH (FATA)',
    'H': 'H - FAKULTAS ADAB DAN BAHASA (FAB)',
    'I': 'I - FAKULTAS ADAB DAN BAHASA (FAB)',
    'J': 'J - FAKULTAS SYARIAH (FASYA)',
    'K': 'K - FAKULTAS SYARIAH (FASYA)',
    'L': 'L - FAKULTAS USHULUDDIN DAN DAKWAH (FUD)',
    'M': 'M - PUSAT PENGEMBANGAN BISNIS (P2B)',
    'N': 'N - BIRO AUPK (BIRO)',
    'O': 'O - FAKULTAS EKONOMI DAN BISNIS ISLAM (FEBI)',
    'P': 'P - FAKULTAS EKONOMI DAN BISNIS ISLAM (FEBI)',
    'Q': 'Q - PASCASARJANA (PASCA)',
    'R': 'R - LEMBAGA PENELITIAN DAN PENGABDIAN MASYARAKAT (LP2M)',
    'S': 'S - LEMBAGA PENJAMINAN MUTU (LPM)',
    'T': 'T - UPT TEKNOLOGI INFORMASI DAN PANGKALAN DATA (TIPD)',
    'U': 'U - UPT PUSAT BAHASA (BAHASA)',
    'V': 'V - UPT PERPUSTAKAAN (PERPUS)',
    'W': 'W - SATUAN PENGAWASAN INTERNAL (SPI)',
    'X': 'X - UPT PUSAT PENGEMBANGAN KARIR (KARIR)',
    'Y': "Y - MA'HAD AL JAMI'AH (MAHAD)",
    'Z': 'Z - PERENCANAAN DAN KEUANGAN (RENKEU)'
}

# =====================================================================
# 3. SIDEBAR: UPLOAD DATA & DYNAMIC FILTERING
# =====================================================================
st.sidebar.header("📁 Control Panel Data SAKTI")
uploaded_pagu = st.sidebar.file_uploader("1. Upload Data Pagu DIPA", type=['xlsx', 'csv'])
uploaded_transaksi = st.sidebar.file_uploader("2. Upload Transaksi Bulanan", type=['xlsx', 'csv'])

if uploaded_pagu and uploaded_transaksi:
    # Pembacaan file
    df_pagu = pd.read_excel(uploaded_pagu) if uploaded_pagu.name.endswith('.xlsx') else pd.read_csv(uploaded_pagu)
    df_trans = pd.read_excel(uploaded_transaksi) if uploaded_transaksi.name.endswith('.xlsx') else pd.read_csv(uploaded_transaksi)
    
    df_pagu.columns = df_pagu.columns.str.strip()
    df_trans.columns = df_trans.columns.str.strip()

    # Ekstraksi ID Unit Kerja
    df_pagu['Nama_Unit_Lengkap'] = df_pagu['Subkomponen'].astype(str).str.strip().str[0].str.upper().map(UNIT_MAPPING).fillna('Z - Akun Pusat / Lainnya')
    df_trans['Nama_Unit_Lengkap'] = df_trans['Subkomponen'].astype(str).str.strip().str[0].str.upper().map(UNIT_MAPPING).fillna('Z - Akun Pusat / Lainnya')

    # Tambahan Fitur Filter Jenis Belanja & Sumber Dana di Sidebar
    st.sidebar.write("---")
    st.sidebar.subheader("🎯 Filter Tampilan Dashboard")
    
    # Asumsi nama kolom di Excel SAKTI adalah 'Jenis_Belanja' (51,52,53) dan 'Sumber_Dana' (RM, BLU)
    # Jika nama kolom aslinya berbeda, tinggal kita sesuaikan string di bawah ini
    pilihan_belanja = st.sidebar.multiselect("Pilih Jenis Belanja:", options=list(df_pagu['Jenis_Belanja'].unique()), default=list(df_pagu['Jenis_Belanja'].unique()))
    pilihan_dana = st.sidebar.multiselect("Pilih Sumber Dana:", options=list(df_pagu['Sumber_Dana'].unique()), default=list(df_pagu['Sumber_Dana'].unique()))

    # Lakukan Pemfilteran Data Secara Real-Time berdasarkan pilihan user
    df_pagu_filtered = df_pagu[(df_pagu['Jenis_Belanja'].isin(pilihan_belanja)) & (df_pagu['Sumber_Dana'].isin(pilihan_dana))]
    df_trans_filtered = df_trans[(df_trans['Jenis_Belanja'].isin(pilihan_belanja)) & (df_trans['Sumber_Dana'].isin(pilihan_dana))]

    # =====================================================================
    # 4. KALKULASI METRIK UNIVERSITAS (SETELAH FILTER)
    # =====================================================================
    total_pagu_univ = df_pagu_filtered['Pagu'].sum()
    total_realisasi_univ = df_trans_filtered['Nilai_Transaksi'].sum()
    sisa_anggaran_univ = total_pagu_univ - total_realisasi_univ
    persen_capaian_univ = (total_realisasi_univ / total_pagu_univ) * 100 if total_pagu_univ > 0 else 0

    # =====================================================================
    # 5. STRUKTUR TAB MENU PRESENTASI
    # =====================================================================
    tab1, tab2, tab3 = st.tabs(["🏛️ Ringkasan Universitas", "📊 Grafik Capaian Unit", "🔍 Penelusuran Detail Unit"])

    with tab1:
        st.markdown("### Ringkasan Eksekutif Realisasi Kampus")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Pagu Terfilter", f"Rp {total_pagu_univ:,.0f}")
        c2.metric("Total Realisasi Berjalan", f"Rp {total_realisasi_univ:,.0f}", delta=f"{persen_capaian_univ:.2f}% Serapan")
        c3.metric("Sisa Anggaran", f"Rp {sisa_anggaran_univ:,.0f}")
        c4.metric("Persentase Capaian", f"{persen_capaian_univ:.2f}%")
        
        st.write("---")
        st.markdown("### 📋 Tabel Rekapitulasi Realisasi 26 Unit Kerja")
        
        grp_pagu = df_pagu_filtered.groupby('Nama_Unit_Lengkap')['Pagu'].sum().reset_index()
        grp_trans = df_trans_filtered.groupby('Nama_Unit_Lengkap')['Nilai_Transaksi'].sum().reset_index()
        df_rekap = pd.merge(grp_pagu, grp_trans, on='Nama_Unit_Lengkap', how='outer').fillna(0)
        
        df_rekap['Sisa Pagu (Rp)'] = df_rekap['Pagu'] - df_rekap['Nilai_Transaksi']
        df_rekap['Serapan (%)'] = (df_rekap['Nilai_Transaksi'] / df_rekap['Pagu'] * 100).round(2).fillna(0)
        df_rekap.columns = ['Nama Unit Kerja (ID & Kode)', 'Pagu Awal (Rp)', 'Realisasi (Rp)', 'Sisa Pagu (Rp)', 'Serapan (%)']
        
        st.dataframe(df_rekap.style.format({
            'Pagu Awal (Rp)': 'Rp {:,.0f}', 'Realisasi (Rp)': 'Rp {:,.0f}',
            'Sisa Pagu (Rp)': 'Rp {:,.0f}', 'Serapan (%)': '{:.2f}%'
        }), use_container_width=True)

    with tab2:
        st.markdown("### Analisis Grafik Serapan Anggaran")
        fig_bar = px.bar(df_rekap, x='Nama Unit Kerja (ID & Kode)', y=['Pagu Awal (Rp)', 'Realisasi (Rp)'],
                         barmode='group', title='Perbandingan Alokasi Pagu vs Realisasi Berjalan',
                         color_discrete_sequence=['#0d9488', '#2dd4bf'])
        st.plotly_chart(fig_bar, use_container_width=True)
        
        st.write("---")
        df_sorted = df_rekap.sort_values(by='Serapan (%)', ascending=True)
        fig_persen = px.bar(df_sorted, y='Nama Unit Kerja (ID & Kode)', x='Serapan (%)',
                            orientation='h', title='Peringkat Persentase Serapan (%) per Unit Kerja',
                            color='Serapan (%)', color_continuous_scale='Teal')
        st.plotly_chart(fig_persen, use_container_width=True)

    with tab3:
        st.markdown("### Penelusuran Detail Transaksi Komponen")
        pilihan = st.selectbox("Silakan Pilih Unit Kerja untuk Melihat Detail Transaksinya:", list(UNIT_MAPPING.values()))
        
        df_sub_pagu = df_pagu_filtered[df_pagu_filtered['Nama_Unit_Lengkap'] == pilihan]
        df_sub_trans = df_trans_filtered[df_trans_filtered['Nama_Unit_Lengkap'] == pilihan]
        
        col_kiri, col_kanan = st.columns(2)
        with col_kiri:
            st.info(f"📋 Detail Pagu Anggaran: {pilihan}")
            st.dataframe(df_sub_pagu[['Subkomponen', 'Jenis_Belanja', 'Sumber_Dana', 'Akun', 'Pagu']], use_container_width=True)
        with col_kanan:
            st.success(f"💸 Riwayat Transaksi SAKTI: {pilihan}")
            st.dataframe(df_sub_trans[['Tanggal', 'Subkomponen', 'Jenis_Belanja', 'Sumber_Dana', 'Akun', 'Nilai_Transaksi']], use_container_width=True)

else:
    st.info("💡 Website Siap. Silakan unggah File Excel Pagu Anggaran & Transaksi SAKTI Bulanan pada menu Control Panel di sebelah kiri Anda.")