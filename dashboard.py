import pandas as pd
import streamlit as st
from login import init_auth_db, register_user, verify_login
from scraping import run_scraper
from database import get_all_articles

st.set_page_config(
    page_title="Kelompok 7 • detikcom Scraper Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi tabel autentikasi dari modul login.py
init_auth_db()

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #FDFBF7;
        color: #2C3E35;
    }
    .hero-banner {
        background: linear-gradient(135deg, #3A4D39 0%, #2C3E35 100%);
        color: #FFFFFF;
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        box-shadow: 0 6px 20px rgba(44, 62, 53, 0.12);
    }
    .hero-banner h1 {
        color: #FFFFFF !important;
        margin: 0 0 0.25rem 0;
        font-size: 1.65rem;
    }
    .hero-banner p {
        color: #E8EFE9;
        margin: 0;
        font-size: 0.95rem;
    }
    .badge-pill {
        display: inline-block;
        background-color: #D8A7B1;
        color: #2C3E35;
        font-weight: 600;
        font-size: 0.78rem;
        padding: 0.22rem 0.7rem;
        border-radius: 999px;
        margin-bottom: 0.5rem;
    }
    .panel-card {
        background-color: #FFFFFF;
        border: 1px solid #E6E2D8;
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        box-shadow: 0 2px 10px rgba(44, 62, 53, 0.04);
        margin-bottom: 1rem;
    }
    .article-meta {
        font-size: 0.85rem;
        color: #52665B;
        margin-bottom: 0.6rem;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E6E2D8;
        padding: 0.85rem 1rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(44, 62, 53, 0.04);
    }
    .stButton > button, .stFormSubmitButton > button {
        background-color: #3A4D39;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.45rem 1.1rem;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background-color: #2C3E35;
        color: #FFFFFF;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""


def extract_kanal(url: str) -> str:
    try:
        parts = url.replace("https://", "").replace("http://", "").split("/")
        return parts[1] if len(parts) > 1 and parts[1] else "umum"
    except Exception:
        return "umum"


def show_login_page() -> None:
    _, col_center, _ = st.columns([1, 1.35, 1])
    with col_center:
        st.markdown(
            """
            <div class="hero-banner">
                <span class="badge-pill">KELOMPOK 7 • LOGIN & SCRAPING</span>
                <h1>Portal Akses Dashboard</h1>
                <p>Login atau daftar akun baru untuk mengakses data berita detikcom.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["Login", "Daftar Akun Baru"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Masukkan username")
                password = st.text_input("Password", type="password", placeholder="Masukkan password")
                submitted = st.form_submit_button("Masuk Dashboard", use_container_width=True)

            if submitted:
                if verify_login(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.success("Login berhasil! Mengarahkan ke dashboard...")
                    st.rerun()
                else:
                    st.error("Username atau password tidak sesuai.")

            st.caption("Akun bawaan: **kelompok7** / **detik123** atau **dosen** / **nilai95**")

        with tab_register:
            with st.form("register_form"):
                new_user = st.text_input(
                    "Username Baru",
                    placeholder="Minimal 3 karakter, tanpa spasi",
                )
                new_pass = st.text_input(
                    "Password Baru",
                    type="password",
                    placeholder="Minimal 6 karakter",
                )
                confirm_pass = st.text_input(
                    "Konfirmasi Password",
                    type="password",
                    placeholder="Ketik ulang password",
                )
                reg_submitted = st.form_submit_button("Buat Akun", use_container_width=True)

            if reg_submitted:
                if new_pass != confirm_pass:
                    st.error("Konfirmasi password tidak sama.")
                else:
                    ok, msg = register_user(new_user, new_pass)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

        st.markdown("</div>", unsafe_allow_html=True)


def show_dashboard_page() -> None:
    with st.sidebar:
        st.markdown("### Kelompok 7")
        st.caption(f"Pengguna aktif: **{st.session_state.username}**")
        st.divider()
        st.markdown("**Modul Aplikasi**")
        st.markdown("- `login.py` • Autentikasi pengguna\n- `scraping.py` • Pengambilan data detikcom\n- `database.py` • Penyimpanan SQLite\n- `dashboard.py` • Tampilan & filter")
        st.divider()
        if st.button("Keluar (Logout)", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    st.markdown(
        f"""
        <div class="hero-banner">
            <span class="badge-pill">KELOMPOK 7 • DATABASE DASHBOARD</span>
            <h1>Dashboard Data Scraping detikcom</h1>
            <p>Kelola, cari, baca, dan ekspor data berita yang tersimpan di database • User: <strong>{st.session_state.username}</strong></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Ambil Data Baru")
    with st.form("scrape_form"):
        c1, c2, c3 = st.columns([5, 2, 2])
        with c1:
            index_url = st.text_input(
                "URL Indeks / Kanal detikcom",
                value="https://news.detik.com/indeks",
            )
        with c2:
            limit = st.number_input("Jumlah Berita", min_value=1, max_value=20, value=3, step=1)
        with c3:
            st.write("")
            st.write("")
            run_btn = st.form_submit_button("Jalankan Scraper", use_container_width=True)

    if run_btn:
        with st.spinner("Menjalankan scraping dari detikcom dan menyimpan ke database..."):
            summary = run_scraper(index_url=index_url.strip(), limit=int(limit), delay=1.0)
        st.success(
            f"Selesai! Ditemukan: **{summary['ditemukan']}** • "
            f"Baru tersimpan: **{summary['baru_tersimpan']}** • "
            f"Duplikat dilewati: **{summary['duplikat_dilewati']}** • "
            f"Total di DB: **{summary['total_di_db']}**"
        )
    st.markdown("</div>", unsafe_allow_html=True)

    articles = get_all_articles()
    if not articles:
        st.info("Belum ada data di database. Klik **Jalankan Scraper** di atas untuk mengambil berita.")
        return

    df = pd.DataFrame(articles)
    df["kanal"] = df["url"].apply(extract_kanal)

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Berita Tersimpan", len(df))
    m2.metric("Jumlah Kanal", df["kanal"].nunique())
    m3.metric("Update Terakhir", str(df["scraped_at"].iloc[0]) if not df.empty else "-")

    st.write("")
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Filter & Tabel Data")

    f1, f2 = st.columns([3, 1.5])
    with f1:
        keyword = st.text_input("Cari judul atau isi berita", placeholder="Ketik kata kunci...")
    with f2:
        kanal_options = ["Semua Kanal"] + sorted(df["kanal"].unique().tolist())
        selected_kanal = st.selectbox("Filter Kanal", kanal_options)

    filtered_df = df.copy()
    if selected_kanal != "Semua Kanal":
        filtered_df = filtered_df[filtered_df["kanal"] == selected_kanal]
    if keyword.strip():
        mask = (
            filtered_df["title"].astype(str).str.contains(keyword.strip(), case=False, na=False)
            | filtered_df["content"].astype(str).str.contains(keyword.strip(), case=False, na=False)
        )
        filtered_df = filtered_df[mask]

    st.dataframe(
        filtered_df[["id", "kanal", "title", "published_at", "scraped_at", "url"]],
        use_container_width=True,
        hide_index=True,
    )

    csv_bytes = filtered_df.drop(columns=["kanal"], errors="ignore").to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Unduh Data Terfilter (CSV)",
        data=csv_bytes,
        file_name="kelompok7_detikcom.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Pembaca Detail Berita")
    if filtered_df.empty:
        st.warning("Tidak ada berita yang cocok dengan filter pencarian.")
    else:
        for _, row in filtered_df.iterrows():
            with st.expander(f"[{row['id']}] [{row['kanal'].upper()}] {row['title']}"):
                st.markdown(
                    f'<div class="article-meta">Tanggal Tayang: <strong>{row["published_at"]}</strong> • '
                    f'Diambil: <strong>{row["scraped_at"]}</strong></div>',
                    unsafe_allow_html=True,
                )
                st.write(f"**Sumber URL:** {row['url']}")
                st.write(row["content"])


if not st.session_state.logged_in:
    show_login_page()
else:
    show_dashboard_page()