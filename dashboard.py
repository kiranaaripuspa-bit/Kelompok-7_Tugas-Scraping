
import re
import threading
import pandas as pd
import streamlit as st
from urllib.parse import urlparse

from login import init_auth_db, register_user, verify_login
from scraping import run_scraper
from database import get_all_articles


# ==================================================
# 1. KONFIGURASI
# ==================================================

st.set_page_config(
<<<<<<< HEAD
    page_title="WartaLens • Portal & Arsip Berita Terkini",
=======
    page_title="DetikScrape Dashboard",
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_auth_db()


# ==================================================
# 2. URL INDEKS KANAL
# ==================================================

CHANNEL_URLS = {
    "detikNews": "https://news.detik.com/indeks",
    "detikFinance": "https://finance.detik.com/indeks",
    "detikHot": "https://hot.detik.com/indeks",
    "detikInet": "https://inet.detik.com/indeks",
    "detikSport": "https://sport.detik.com/indeks",
    "detikOto": "https://oto.detik.com/indeks",
    "detikTravel": "https://travel.detik.com/indeks",
    "detikFood": "https://food.detik.com/indeks",
    "detikHealth": "https://health.detik.com/indeks",
    "detikEdu": "https://www.detik.com/edu/indeks",
    "detikProperti": "https://www.detik.com/properti/indeks",
}


# ==================================================
# 3. CSS / FONT / TAMPILAN
# ==================================================

CUSTOM_CSS = """
<style>

/* FONT MODERN */
@import url(
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap'
);

html,
body,
[class*="css"],
.stApp,
button,
input,
textarea,
select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont,
                 'SF Pro Display', 'Segoe UI', sans-serif !important;
}

/* BACKGROUND */
.stApp {
    background: linear-gradient(
        135deg,
        #eef2ff 0%,
        #f5f3ff 45%,
        #eaf4ff 100%
    );
    color: #26354A;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #ffffff 0%,
        #f1f4ff 100%
    );
    border-right: 1px solid #e2e8f0;
}

/* SIDEBAR FONT */
section[data-testid="stSidebar"] * {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont,
                 'SF Pro Display', 'Segoe UI', sans-serif !important;
}

section[data-testid="stSidebar"] h1 {
    font-size: 23px !important;
    font-weight: 800 !important;
    letter-spacing: -0.8px;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-weight: 700 !important;
}

/* HERO */
.hero {
    background: linear-gradient(
        120deg,
        #173B70 0%,
        #426DB5 55%,
        #8176C9 100%
    );
    padding: 35px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(42, 66, 125, 0.15);
}

.hero h1 {
    color: white !important;
    font-size: 38px !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
    margin-bottom: 8px;
}

.hero p {
    color: #EAF2FF !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    letter-spacing: 0.1px;
}

/* SECTION TITLE */
.section-title {
    color: #173B70;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.7px;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* GENERAL HEADINGS */
h1, h2, h3, h4 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: -0.6px;
}

/* BODY TEXT */
p, label, span, div {
    font-family: 'Inter', sans-serif;
}

/* BUTTON */
.stButton > button {
    background: linear-gradient(
        120deg,
        #245A9C,
        #6879BD
    );
    color: white;
    border-radius: 10px;
    border: none;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    min-height: 43px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(
        120deg,
        #173B70,
        #514F9E
    );
    color: white;
    transform: translateY(-1px);
}

/* INPUT */
.stTextInput input,
.stNumberInput input,
.stSelectbox div,
.stTextArea textarea {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    border-radius: 9px;
}

/* TABLE */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
}

/* TABLE FONT */
div[data-testid="stDataFrame"] * {
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}

/* INFORMATION BOX */
.info-box {
    background: rgba(255, 255, 255, 0.85);
    border-left: 5px solid #6879BD;
    padding: 18px 22px;
    border-radius: 12px;
    margin: 15px 0 25px 0;
    box-shadow: 0 4px 14px rgba(50, 70, 120, 0.05);
}

.info-box p {
    margin: 0;
    color: #344563;
    font-size: 14px;
    font-weight: 500;
    line-height: 1.8;
}

/* METRIC */
div[data-testid="stMetricLabel"] {
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] {
    font-weight: 800 !important;
    letter-spacing: -1px;
}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==================================================
# 4. SESSION STATE
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "scraping_event" not in st.session_state:
    st.session_state.scraping_event = threading.Event()

if "scraping_thread" not in st.session_state:
    st.session_state.scraping_thread = None

if "scraping_data" not in st.session_state:
    st.session_state.scraping_data = {
        "running": False,
        "finished": False,
        "stopped": False,
        "current": "",
        "progress": 0,
        "total": len(CHANNEL_URLS),
        "ditemukan": 0,
        "baru": 0,
        "duplikat": 0,
        "berhasil": [],
        "gagal": [],
    }


# ==================================================
# 5. IDENTIFIKASI KANAL DAN ID ARTIKEL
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

        path = urlparse(str(url)).path.lower()

        if "/edu/" in path:
            return "detikEdu"

        if "/properti/" in path:
            return "detikProperti"

        return "detikcom"

    except Exception:
        return "detikcom"


<<<<<<< HEAD
def show_login_page() -> None:
    _, col_center, _ = st.columns([1, 1.35, 1])
    with col_center:
        st.markdown(
            """
            <div class="hero-banner">
                <span class="badge-pill">WARTALENS • PORTAL BERITA</span>
                <h1>Masuk ke WartaLens</h1>
                <p>Akses koleksi artikel, pencarian topik, dan arsip berita terkini.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
=======
def extract_id_detik(url):
    match = re.search(r"d-\d+", str(url))
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef

    if match:
        return match.group(0)

<<<<<<< HEAD
        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Masukkan username")
                password = st.text_input("Password", type="password", placeholder="Masukkan password")
                submitted = st.form_submit_button("Masuk Dashboard", width="stretch")

            if submitted:
                if verify_login(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.success("Login berhasil! Mengarahkan ke halaman utama...")
                    st.rerun()
                else:
                    st.error("Username atau password tidak sesuai.")

            st.caption("Akun bawaan: **editor** / **wartalens123** atau **admin** / **admin123**")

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
                reg_submitted = st.form_submit_button("Buat Akun", width="stretch")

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
        st.markdown("### WartaLens")
        st.caption(f"Pengguna aktif: **{st.session_state.username}**")
        st.divider()
        st.markdown("**Navigasi Cepat**")
        st.markdown("- Sinkronisasi artikel terbaru\n- Filter kanal & kata kunci\n- Unduh arsip ke CSV")
        st.divider()
        if st.button("Keluar (Logout)", width="stretch"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    st.markdown(
        f"""
        <div class="hero-banner">
            <span class="badge-pill">WARTALENS • ARSIP & ANALITIK BERITA</span>
            <h1>WartaLens — Pusat Arsip & Berita</h1>
            <p>Kelola, cari, baca, dan ekspor koleksi artikel berita • User: <strong>{st.session_state.username}</strong></p>
=======
    return "Tidak tersedia"


# ==================================================
# 6. FUNGSI SCRAPING BACKGROUND
# ==================================================

def scraping_worker(limit, stop_event, data):

    data["running"] = True
    data["finished"] = False
    data["stopped"] = False

    for i, (nama_kanal, index_url) in enumerate(
        CHANNEL_URLS.items()
    ):

        if stop_event.is_set():
            data["stopped"] = True
            break

        data["current"] = nama_kanal

        try:

            summary = run_scraper(
                index_url=index_url,
                limit=int(limit),
                delay=1.0,
            )

            data["ditemukan"] += summary.get(
                "ditemukan", 0
            )

            data["baru"] += summary.get(
                "baru_tersimpan", 0
            )

            data["duplikat"] += summary.get(
                "duplikat_dilewati", 0
            )

            data["berhasil"].append(nama_kanal)

        except Exception as error:

            data["gagal"].append(
                f"{nama_kanal}: {error}"
            )

        data["progress"] = i + 1

    if stop_event.is_set():
        data["stopped"] = True

    data["running"] = False
    data["finished"] = True
    data["current"] = ""


# ==================================================
# 7. HALAMAN LOGIN
# ==================================================

def show_login_page():

    st.markdown(
        """
        <div class="hero">
            <h1>📰 DetikScrape</h1>
            <p>News Data Scraping Dashboard</p>
            <p>Kelompok 7 • Portal Pengelolaan Data Berita</p>
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef
        </div>
        """,
        unsafe_allow_html=True,
    )

<<<<<<< HEAD
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Sinkronisasi Artikel Baru")
    with st.form("scrape_form"):
        c1, c2, c3 = st.columns([5, 2, 2])
        with c1:
            index_url = st.text_input(
                "URL Indeks / Kanal Sumber",
                value="https://news.detik.com/indeks",
            )
        with c2:
            limit = st.number_input("Jumlah Artikel", min_value=1, max_value=20, value=3, step=1)
        with c3:
            st.write("")
            st.write("")
            run_btn = st.form_submit_button("Sinkronkan Berita", width="stretch")

    if run_btn:
        with st.spinner("Menyinkronkan artikel terbaru ke arsip database..."):
            summary = run_scraper(index_url=index_url.strip(), limit=int(limit), delay=1.0)
        st.success(
            f"Selesai! Ditemukan: **{summary['ditemukan']}** • "
            f"Baru tersimpan: **{summary['baru_tersimpan']}** • "
            f"Duplikat dilewati: **{summary['duplikat_dilewati']}** • "
            f"Total di arsip: **{summary['total_di_db']}**"
=======
    _, center, _ = st.columns([1, 1.2, 1])

    with center:

        st.subheader("Selamat Datang!")
        st.write("Silakan login untuk mengakses dashboard.")

        tab_login, tab_register = st.tabs(
            ["Login", "Daftar Akun"]
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef
        )

<<<<<<< HEAD
    articles = get_all_articles()
    if not articles:
        st.info("Belum ada artikel di arsip. Klik **Sinkronkan Berita** di atas untuk memuat artikel terbaru.")
        return
=======
        with tab_login:
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef

            with st.form("login_form"):

<<<<<<< HEAD
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Artikel Tersimpan", len(df))
    m2.metric("Jumlah Kanal", df["kanal"].nunique())
    m3.metric("Pembaruan Terakhir", str(df["scraped_at"].iloc[0]) if not df.empty else "-")

    st.write("")
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Filter & Tabel Arsip")

    f1, f2 = st.columns([3, 1.5])
    with f1:
        keyword = st.text_input("Cari judul atau isi artikel", placeholder="Ketik kata kunci...")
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
        width="stretch",
        hide_index=True,
    )

    csv_bytes = filtered_df.drop(columns=["kanal"], errors="ignore").to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Unduh Data Terfilter (CSV)",
        data=csv_bytes,
        file_name="wartalens_arsip_berita.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Pembaca Detail Artikel")
    if filtered_df.empty:
        st.warning("Tidak ada artikel yang cocok dengan filter pencarian.")
    else:
        for _, row in filtered_df.iterrows():
            with st.expander(f"[{row['id']}] [{row['kanal'].upper()}] {row['title']}"):
                st.markdown(
                    f'<div class="article-meta">Tanggal Tayang: <strong>{row["published_at"]}</strong> • '
                    f'Diarsipkan: <strong>{row["scraped_at"]}</strong></div>',
                    unsafe_allow_html=True,
=======
                username = st.text_input(
                    "Username",
                    placeholder="Masukkan username",
>>>>>>> 7308b6615ff58800aacbb575c3b0a98651ad51ef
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
                    st.error(
                        "Username atau password tidak sesuai."
                    )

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
                    st.error(
                        "Konfirmasi password tidak sama."
                    )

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
# 8. HALAMAN DASHBOARD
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

            if st.session_state.scraping_data["running"]:
                st.session_state.scraping_event.set()

            st.session_state.logged_in = False
            st.session_state.username = ""

            st.rerun()

        st.caption("Sumber data: Detik.com")
        st.caption("Kelompok 7")


    # AMBIL DATA DATABASE
    articles = get_all_articles()

    if articles:

        df = pd.DataFrame(articles)

        if "kanal" not in df.columns:
            df["kanal"] = df["url"].apply(extract_kanal)

        else:
            df["kanal"] = df["kanal"].fillna(
                df["url"].apply(extract_kanal)
            )

        if "url" in df.columns:
            df["id_artikel"] = df["url"].apply(
                extract_id_detik
            )

    else:

        df = pd.DataFrame(
            columns=[
                "id",
                "id_artikel",
                "kanal",
                "title",
                "published_at",
                "scraped_at",
                "url",
                "content",
            ]
        )


    # ==================================================
    # 9. DASHBOARD UTAMA
    # ==================================================

    if page == "Dashboard Utama":

        st.markdown(
            """
            <div class="hero">
                <h1>📰 DetikScrape</h1>
                <p>
                    Dashboard Pengumpulan dan Pemantauan
                    Data Berita Detik.com
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-title">Selamat Datang!</div>',
            unsafe_allow_html=True,
        )

        st.write(
            "DetikScrape merupakan sistem pengumpulan "
            "dan pengelolaan data berita dari Detik.com."
        )

        st.markdown(
            """
            <div class="info-box">
                <p>
                    <b>📌 Informasi Navigasi</b><br><br>
                    Untuk melihat seluruh berita yang telah dikumpulkan,
                    silakan buka menu <b>Data Berita</b> pada navigasi
                    di sebelah kiri. Kamu dapat mencari judul berita,
                    melihat detail, dan mengunduh data dalam format CSV.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        st.markdown(
            '<div class="section-title">Pengumpulan Berita</div>',
            unsafe_allow_html=True,
        )

        st.write(
            "Gunakan tombol berikut untuk menjalankan "
            "proses scraping berita terbaru."
        )

        st.caption(
            "Catatan: Proses ini menjalankan pengumpulan berita "
            "dari seluruh kanal secara otomatis. Tekan Stop Scraping "
            "jika ingin menghentikan proses."
        )

        limit = st.number_input(
            "Jumlah Berita per Kanal",
            min_value=1,
            max_value=100,
            value=10,
            step=1,
            disabled=st.session_state.scraping_data["running"],
        )

        col_start, col_stop = st.columns(2)

        with col_start:

            start_button = st.button(
                "🔄 Mulai Scraping",
                use_container_width=True,
                disabled=st.session_state.scraping_data["running"],
            )

        with col_stop:

            stop_button = st.button(
                "⛔ Stop Scraping",
                use_container_width=True,
                disabled=not st.session_state.scraping_data["running"],
            )

        if start_button:

            data = {
                "running": True,
                "finished": False,
                "stopped": False,
                "current": "",
                "progress": 0,
                "total": len(CHANNEL_URLS),
                "ditemukan": 0,
                "baru": 0,
                "duplikat": 0,
                "berhasil": [],
                "gagal": [],
            }

            stop_event = threading.Event()

            st.session_state.scraping_data = data
            st.session_state.scraping_event = stop_event

            worker = threading.Thread(
                target=scraping_worker,
                args=(int(limit), stop_event, data),
                daemon=True,
            )

            st.session_state.scraping_thread = worker

            worker.start()

            st.rerun()

        if stop_button:

            st.session_state.scraping_event.set()

            st.warning(
                "Permintaan Stop dikirim. Proses akan berhenti "
                "setelah kanal yang sedang dijalankan selesai."
            )

        # PROGRES SCRAPING
        @st.fragment(run_every="1s")
        def show_scraping_progress():

            data = st.session_state.scraping_data

            if data["running"]:

                st.markdown("---")
                st.subheader("Proses Scraping Berlangsung")

                st.write(
                    f"Sedang mengambil berita dari: "
                    f"**{data['current']}**"
                )

                progress_value = (
                    data["progress"] / data["total"]
                    if data["total"] else 0
                )

                st.progress(progress_value)

                st.write(
                    f"{data['progress']} dari "
                    f"{data['total']} kanal telah diproses."
                )

                st.info(
                    "Proses berjalan di background. "
                    "Kamu dapat menekan tombol Stop Scraping."
                )

            elif data["finished"]:

                st.markdown("---")
                st.subheader("Hasil Pengumpulan Berita")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Berita Ditemukan",
                    data["ditemukan"],
                )

                col2.metric(
                    "Berita Baru Tersimpan",
                    data["baru"],
                )

                col3.metric(
                    "Duplikat Dilewati",
                    data["duplikat"],
                )

                if data["stopped"]:

                    st.warning(
                        "Scraping telah dihentikan. "
                        "Data yang sudah tersimpan tetap ada."
                    )

                elif data["gagal"]:

                    st.warning(
                        "Scraping selesai, tetapi ada kanal "
                        "yang gagal diproses."
                    )

                else:

                    st.success(
                        "Scraping seluruh kanal berhasil diselesaikan!"
                    )

                if data["gagal"]:

                    with st.expander("Lihat kanal yang gagal"):

                        for pesan in data["gagal"]:
                            st.write(f"- {pesan}")

                if data["berhasil"]:

                    st.caption(
                        f"Kanal berhasil diproses: "
                        f"{len(data['berhasil'])}"
                    )

        show_scraping_progress()


    # ==================================================
    # 10. HALAMAN DATA BERITA
    # ==================================================

    elif page == "Data Berita":

        st.markdown(
            """
            <div class="hero">
                <h1>Data Berita</h1>
                <p>
                    Daftar berita yang berhasil dikumpulkan
                    dari berbagai kanal Detik.com
                </p>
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

            keyword = st.text_input(
                "Cari Judul Berita",
                placeholder="Masukkan kata kunci...",
            )

            filtered_df = df.copy()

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
                "id_artikel",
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

            display_df = filtered_df[
                available_columns
            ].copy()

            column_config = {
                "id_artikel": st.column_config.TextColumn(
                    "ID Artikel Detik"
                ),

                "kanal": st.column_config.TextColumn(
                    "Kanal"
                ),

                "title": st.column_config.TextColumn(
                    "Judul Berita",
                    width="large",
                ),

                "published_at": st.column_config.TextColumn(
                    "Waktu Publikasi"
                ),

                "scraped_at": st.column_config.TextColumn(
                    "Waktu Scraping"
                ),

                "url": st.column_config.LinkColumn(
                    "URL Berita",
                    display_text="Buka Artikel ↗",
                ),
            }

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config=column_config,
            )

            csv_data = display_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "📥 Unduh Data Berita (CSV)",
                data=csv_data,
                file_name="detikscrape_data.csv",
                mime="text/csv",
            )

            st.markdown(
                '<div class="section-title">Detail Berita</div>',
                unsafe_allow_html=True,
            )

            for _, row in filtered_df.iterrows():

                id_tampil = row.get(
                    "id_artikel",
                    row.get("id", "-"),
                )

                with st.expander(
                    f"{id_tampil} | {row['title']}"
                ):

                    st.write(
                        f"**Kanal:** {row['kanal']}"
                    )

                    st.write(
                        f"**Tanggal Publikasi:** "
                        f"{row['published_at']}"
                    )

                    st.write(
                        f"**Waktu Scraping:** "
                        f"{row['scraped_at']}"
                    )

                    st.markdown(
                        f"**URL:** [Buka Artikel]({row['url']})"
                    )

                    if "content" in row.index:
                        st.write(row["content"])


# ==================================================
# 11. MENJALANKAN APLIKASI
# ==================================================

if not st.session_state.logged_in:

    show_login_page()

else:

    show_dashboard_page()
