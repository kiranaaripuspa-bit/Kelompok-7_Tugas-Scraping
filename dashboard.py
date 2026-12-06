
import pandas as pd
import streamlit as st
from urllib.parse import urlparse

from login import init_auth_db, register_user, verify_login
from scraping import run_scraper
from database import get_all_articles


# ==================================================
# 1. KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="DetikScrape Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_auth_db()


# ==================================================
# 2. CSS / TAMPILAN
# ==================================================

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #F5F7FB;
        color: #26354A;
    }

    .hero {
        background: linear-gradient(120deg, #173B70, #3978C9);
        padding: 35px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white !important;
        font-size: 38px;
        margin-bottom: 5px;
    }

    .hero p {
        color: #EAF2FF;
        font-size: 15px;
    }

    .section-title {
        color: #173B70;
        font-size: 23px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E1E8F0;
    }

    .stButton > button {
        background-color: #245A9C;
        color: white;
        border-radius: 9px;
        border: none;
        font-weight: 600;
        min-height: 42px;
    }

    .stButton > button:hover {
        background-color: #173B70;
        color: white;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 12px;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==================================================
# 3. SESSION LOGIN
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ==================================================
# 4. IDENTIFIKASI KANAL
# ==================================================

CHANNEL_MAP = {
    "news": "detikNews",
    "finance": "detikFinance",
    "hot": "detikHot",
    "inet": "detikInet",
    "sport": "detikSport",
    "oto": "detikOto",
    "travel": "detikTravel",
    "food": "detikFood",
    "health": "detikHealth",
    "edu": "detikEdu",
    "properti": "detikProperti",
}


def extract_kanal(url):
    try:
        hostname = urlparse(str(url)).hostname or ""
        subdomain = hostname.split(".")[0].lower()

        if subdomain in CHANNEL_MAP:
            return CHANNEL_MAP[subdomain]

        return "detikcom"

    except Exception:
        return "detikcom"


# ==================================================
# 5. HALAMAN LOGIN
# ==================================================

def show_login_page():

    st.markdown(
        """
        <div class="hero">
            <h1>📰 DetikScrape</h1>
            <p>News Data Scraping Dashboard</p>
            <p>Kelompok 7 • Portal Pengelolaan Data Berita</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([1, 1.2, 1])

    with center:

        st.subheader("Selamat Datang!")
        st.write("Silakan login untuk mengakses dashboard.")

        tab_login, tab_register = st.tabs(
            ["Login", "Daftar Akun"]
        )

        with tab_login:

            with st.form("login_form"):

                username = st.text_input(
                    "Username",
                    placeholder="Masukkan username",
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Masukkan password",
                )

                submitted = st.form_submit_button(
                    "Masuk Dashboard",
                    use_container_width=True,
                )

            if submitted:

                if verify_login(username, password):

                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()

                    st.success("Login berhasil!")
                    st.rerun()

                else:
                    st.error("Username atau password tidak sesuai.")

        with tab_register:

            with st.form("register_form"):

                new_user = st.text_input(
                    "Username Baru",
                    placeholder="Minimal 3 karakter",
                )

                new_pass = st.text_input(
                    "Password Baru",
                    type="password",
                )

                confirm_pass = st.text_input(
                    "Konfirmasi Password",
                    type="password",
                )

                register = st.form_submit_button(
                    "Buat Akun",
                    use_container_width=True,
                )

            if register:

                if new_pass != confirm_pass:
                    st.error("Konfirmasi password tidak sama.")

                else:
                    success, message = register_user(
                        new_user,
                        new_pass,
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)


# ==================================================
# 6. HALAMAN DASHBOARD
# ==================================================

def show_dashboard_page():

    # SIDEBAR
    with st.sidebar:

        st.title("📰 DetikScrape")
        st.caption("News Data Scraping System")

        st.divider()

        st.write("**Pengguna aktif**")
        st.info(st.session_state.username)

        st.divider()

        st.subheader("Navigasi")

        page = st.radio(
            "Pilih Halaman",
            [
                "Dashboard Utama",
                "Data Berita",
            ],
            label_visibility="collapsed",
        )

        st.divider()

        if st.button("Logout", use_container_width=True):

            st.session_state.logged_in = False
            st.session_state.username = ""

            st.rerun()

        st.caption("Sumber data: Detik.com")
        st.caption("Kelompok 7")


    # AMBIL DATA
    articles = get_all_articles()

    if articles:
        df = pd.DataFrame(articles)

        if "kanal" not in df.columns:
            df["kanal"] = df["url"].apply(extract_kanal)

    else:
        df = pd.DataFrame(
            columns=[
                "id",
                "kanal",
                "title",
                "published_at",
                "scraped_at",
                "url",
                "content",
            ]
        )


    # ==================================================
    # HALAMAN DASHBOARD UTAMA
    # ==================================================

    if page == "Dashboard Utama":

        st.markdown(
            """
            <div class="hero">
                <h1>📰 DetikScrape</h1>
                <p>Dashboard Pengumpulan dan Pemantauan Data Berita Detik.com</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-title">Ringkasan Data</div>',
            unsafe_allow_html=True,
        )

        total_berita = len(df)

        total_kanal = (
            df["kanal"].nunique()
            if not df.empty else 0
        )

        if not df.empty and "scraped_at" in df.columns:
            update_terakhir = str(df["scraped_at"].max())
        else:
            update_terakhir = "-"

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Berita",
            f"{total_berita:,}",
        )

        col2.metric(
            "Total Kanal",
            total_kanal,
        )

        col3.metric(
            "Update Terakhir",
            update_terakhir,
        )


        # STATISTIK KANAL
        st.markdown(
            '<div class="section-title">Statistik Berita per Kanal</div>',
            unsafe_allow_html=True,
        )

        if not df.empty:

            statistik = (
                df.groupby("kanal")
                .size()
                .reset_index(name="Jumlah Berita")
                .sort_values(
                    "Jumlah Berita",
                    ascending=False,
                )
            )

            col_chart, col_table = st.columns([2, 1])

            with col_chart:
                st.bar_chart(
                    statistik.set_index("kanal")
                )

            with col_table:
                st.dataframe(
                    statistik,
                    use_container_width=True,
                    hide_index=True,
                )

        else:
            st.info(
                "Belum ada data berita. "
                "Gunakan tombol update untuk mulai mengumpulkan berita."
            )


        # UPDATE BERITA
        st.markdown("---")

        st.markdown(
            '<div class="section-title">Update Data Berita</div>',
            unsafe_allow_html=True,
        )

        st.write(
            "Tekan tombol berikut untuk menjalankan scraping "
            "dan menambahkan berita terbaru ke database."
        )

        with st.form("update_form"):

            col1, col2 = st.columns([3, 1])

            with col1:

                index_url = st.text_input(
                    "URL Indeks Berita",
                    value="https://news.detik.com/indeks",
                )

            with col2:

                limit = st.number_input(
                    "Jumlah Berita",
                    min_value=1,
                    max_value=100,
                    value=10,
                    step=1,
                )

            update_button = st.form_submit_button(
                "🔄 Update Berita Sekarang",
                use_container_width=True,
            )

        if update_button:

            with st.spinner(
                "Sedang mengambil dan menyimpan berita..."
            ):

                try:

                    summary = run_scraper(
                        index_url=index_url.strip(),
                        limit=int(limit),
                        delay=1.0,
                    )

                    st.success(
                        f"Update selesai! "
                        f"Ditemukan: {summary['ditemukan']} berita | "
                        f"Berita baru: {summary['baru_tersimpan']} | "
                        f"Duplikat dilewati: {summary['duplikat_dilewati']}"
                    )

                    st.rerun()

                except Exception as error:
                    st.error(
                        f"Terjadi kesalahan saat scraping: {error}"
                    )


        st.caption(
            "Catatan: tombol ini menjalankan scraper yang sudah tersedia "
            "di scraping.py. Cakupan periode satu tahun dan seluruh kanal "
            "perlu didukung oleh modul scraper."
        )


    # ==================================================
    # HALAMAN DATA BERITA
    # ==================================================

    elif page == "Data Berita":

        st.markdown(
            """
            <div class="hero">
                <h1>Data Berita</h1>
                <p>Daftar berita yang berhasil dikumpulkan dari Detik.com</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if df.empty:

            st.info(
                "Belum ada berita tersimpan di database."
            )

        else:

            st.markdown(
                '<div class="section-title">Filter Data Berita</div>',
                unsafe_allow_html=True,
            )

            col1, col2 = st.columns([2, 1])

            with col1:

                keyword = st.text_input(
                    "Cari Judul Berita",
                    placeholder="Masukkan kata kunci...",
                )

            with col2:

                kanal_options = [
                    "Semua Kanal"
                ] + sorted(
                    df["kanal"].dropna().unique().tolist()
                )

                selected_kanal = st.selectbox(
                    "Pilih Kanal",
                    kanal_options,
                )


            filtered_df = df.copy()

            if selected_kanal != "Semua Kanal":

                filtered_df = filtered_df[
                    filtered_df["kanal"] == selected_kanal
                ]

            if keyword.strip():

                filtered_df = filtered_df[
                    filtered_df["title"]
                    .astype(str)
                    .str.contains(
                        keyword.strip(),
                        case=False,
                        na=False,
                    )
                ]


            st.write(
                f"Menampilkan **{len(filtered_df)} berita**"
            )

            columns_to_show = [
                "id",
                "kanal",
                "title",
                "published_at",
                "scraped_at",
                "url",
            ]

            available_columns = [
                col for col in columns_to_show
                if col in filtered_df.columns
            ]

            st.dataframe(
                filtered_df[available_columns],
                use_container_width=True,
                hide_index=True,
            )


            # DOWNLOAD CSV
            csv_data = filtered_df[
                available_columns
            ].to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "📥 Unduh Data Berita (CSV)",
                data=csv_data,
                file_name="detikscrape_data.csv",
                mime="text/csv",
            )


            # DETAIL BERITA
            st.markdown(
                '<div class="section-title">Detail Berita</div>',
                unsafe_allow_html=True,
            )

            for _, row in filtered_df.iterrows():

                with st.expander(
                    f"{row['id']} | {row['title']}"
                ):

                    st.write(
                        f"**Kanal:** {row['kanal']}"
                    )

                    st.write(
                        f"**Tanggal Publikasi:** {row['published_at']}"
                    )

                    st.write(
                        f"**Waktu Scraping:** {row['scraped_at']}"
                    )

                    st.write(
                        f"**URL:** {row['url']}"
                    )

                    if "content" in row.index:
                        st.write(row["content"])


# ==================================================
# 7. MENJALANKAN APLIKASI
# ==================================================

if not st.session_state.logged_in:

    show_login_page()

else:

    show_dashboard_page()
