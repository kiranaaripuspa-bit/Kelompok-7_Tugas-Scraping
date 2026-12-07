import re
import json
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
    page_title="DetikScrape Dashboard",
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

@import url(
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap'
);

/* ================================================
   WARNA DASAR
================================================ */

:root {
    --brand-blue: #245A9C;
    --brand-purple: #6879BD;
    --brand-dark: #173B70;
    --brand-violet: #8176C9;
}

/* ================================================
   FONT GLOBAL (jangan timpa ikon Material bawaan)
================================================ */

.stApp,
button,
input,
textarea,
select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont,
    'Segoe UI', sans-serif !important;
}

[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-icons {
    font-family: 'Material Symbols Rounded', 'Material Icons' !important;
}

/* ================================================
   TEMA TERANG
================================================ */

html[data-theme="light"] .stApp,
html[data-theme="light"] [data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #eef2ff 0%,
        #f5f3ff 45%,
        #eaf4ff 100%
    );
    color: #26354A;
}

html[data-theme="light"] section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #ffffff 0%,
        #f1f4ff 100%
    );
    border-right: 1px solid #dce4f0;
}

html[data-theme="light"] .stApp,
html[data-theme="light"] .stApp p,
html[data-theme="light"] .stApp label,
html[data-theme="light"] .stApp span,
html[data-theme="light"] .stApp li {
    color: #26354A;
}

html[data-theme="light"] h1,
html[data-theme="light"] h2,
html[data-theme="light"] h3,
html[data-theme="light"] h4 {
    color: #173B70;
}

/* ================================================
   TEMA GELAP
================================================ */

html[data-theme="dark"] .stApp,
html[data-theme="dark"] [data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #101827 0%,
        #17182b 50%,
        #142235 100%
    );
    color: #F1F5F9;
}

html[data-theme="dark"] section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #172033 0%,
        #1b2037 100%
    );
    border-right: 1px solid #34415b;
}

html[data-theme="dark"] .stApp,
html[data-theme="dark"] .stApp p,
html[data-theme="dark"] .stApp label,
html[data-theme="dark"] .stApp span,
html[data-theme="dark"] .stApp li,
html[data-theme="dark"] .stApp small {
    color: #E2E8F0;
}

html[data-theme="dark"] h1,
html[data-theme="dark"] h2,
html[data-theme="dark"] h3,
html[data-theme="dark"] h4 {
    color: #F1F5F9;
}

html[data-theme="dark"] .stMarkdown,
html[data-theme="dark"] .stMarkdown p,
html[data-theme="dark"] .stCaption {
    color: #CBD5E1;
}

/* ================================================
   SIDEBAR
================================================ */

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] a,
section[data-testid="stSidebar"] div {
    font-family: 'Inter', sans-serif;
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

html[data-theme="dark"] section[data-testid="stSidebar"] p,
html[data-theme="dark"] section[data-testid="stSidebar"] label,
html[data-theme="dark"] section[data-testid="stSidebar"] span {
    color: #E2E8F0 !important;
}

html[data-theme="light"] section[data-testid="stSidebar"] p,
html[data-theme="light"] section[data-testid="stSidebar"] label,
html[data-theme="light"] section[data-testid="stSidebar"] span {
    color: #334155 !important;
}

/* ================================================
   HERO
================================================ */

.hero {
    background: linear-gradient(
        120deg,
        #173B70 0%,
        #426DB5 55%,
        #8176C9 100%
    );
    padding: 35px;
    border-radius: 18px;
    color: white !important;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(42, 66, 125, 0.18);
}

.hero h1 {
    color: white !important;
    font-size: 38px !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
    margin-bottom: 8px;
}

.hero p {
    color: #F1F5FF !important;
    font-size: 14px !important;
    font-weight: 500 !important;
}

/* ================================================
   JUDUL BAGIAN
================================================ */

.section-title {
    color: #173B70;
    font-size: 22px;
    font-weight: 800 !important;
    letter-spacing: -0.7px;
    margin-top: 25px;
    margin-bottom: 15px;
}

html[data-theme="dark"] .section-title {
    color: #C7D2FE;
}

h1,
h2,
h3,
h4 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: -0.6px;
}

/* ================================================
   TOMBOL
================================================ */

.stButton > button {
    background: linear-gradient(120deg, #245A9C, #6879BD);
    color: #FFFFFF !important;
    border-radius: 10px;
    border: none;
    font-size: 14px !important;
    font-weight: 700 !important;
    min-height: 43px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(120deg, #173B70, #514F9E);
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

/* ================================================
   INPUT USERNAME, PASSWORD, SEARCH, DAN TEXTAREA
================================================ */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    border-radius: 9px;
    font-weight: 500 !important;
}

/* Tema terang */

html[data-theme="light"] .stTextInput input,
html[data-theme="light"] .stNumberInput input,
html[data-theme="light"] .stTextArea textarea,
html[data-theme="light"] [data-baseweb="input"] input,
html[data-theme="light"] [data-baseweb="textarea"] textarea {
    color: #172033 !important;
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    caret-color: #245A9C !important;
}

html[data-theme="light"] input::placeholder,
html[data-theme="light"] textarea::placeholder {
    color: #64748B !important;
    opacity: 1 !important;
}

/* Tema gelap */

html[data-theme="dark"] .stTextInput input,
html[data-theme="dark"] .stNumberInput input,
html[data-theme="dark"] .stTextArea textarea,
html[data-theme="dark"] [data-baseweb="input"] input,
html[data-theme="dark"] [data-baseweb="textarea"] textarea {
    color: #F8FAFC !important;
    background-color: #202B40 !important;
    border: 1px solid #52627D !important;
    caret-color: #C4B5FD !important;
}

html[data-theme="dark"] input::placeholder,
html[data-theme="dark"] textarea::placeholder {
    color: #B6C2D5 !important;
    opacity: 1 !important;
}

/* Autofill browser */

html[data-theme="dark"] input:-webkit-autofill,
html[data-theme="dark"] input:-webkit-autofill:hover,
html[data-theme="dark"] input:-webkit-autofill:focus {
    -webkit-text-fill-color: #F8FAFC !important;
    box-shadow: 0 0 0 1000px #202B40 inset !important;
}

html[data-theme="light"] input:-webkit-autofill,
html[data-theme="light"] input:-webkit-autofill:hover,
html[data-theme="light"] input:-webkit-autofill:focus {
    -webkit-text-fill-color: #172033 !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
}

/* ================================================
   SELECTBOX DAN RADIO
================================================ */

html[data-theme="dark"] [data-baseweb="select"] > div,
html[data-theme="dark"] [data-baseweb="popover"],
html[data-theme="dark"] [data-baseweb="menu"] {
    background-color: #202B40 !important;
    color: #F1F5F9 !important;
    border-color: #52627D !important;
}

html[data-theme="dark"] [data-baseweb="select"] span,
html[data-theme="dark"] [data-baseweb="menu"] li {
    color: #F1F5F9 !important;
}

html[data-theme="light"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172033 !important;
}

/* ================================================
   FORM LOGIN DAN REGISTER
================================================ */

[data-testid="stForm"] {
    border-radius: 14px;
    padding: 20px;
}

html[data-theme="light"] [data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.65);
    border: 1px solid #E2E8F0;
}

html[data-theme="dark"] [data-testid="stForm"] {
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid #3C4A63;
}

html[data-theme="dark"] [data-testid="stForm"] label {
    color: #F1F5F9 !important;
    font-weight: 600 !important;
}

html[data-theme="light"] [data-testid="stForm"] label {
    color: #334155 !important;
    font-weight: 600 !important;
}

/* ================================================
   TABEL
================================================ */

div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stDataFrame"] * {
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}

html[data-theme="dark"] div[data-testid="stDataFrame"] {
    border: 1px solid #3C4A63;
}

/* ================================================
   INFO BOX
================================================ */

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
    color: #344563 !important;
    font-size: 14px;
    font-weight: 500;
    line-height: 1.8;
}

html[data-theme="dark"] .info-box {
    background: #202B40;
    border-left-color: #A5B4FC;
    box-shadow: none;
}

html[data-theme="dark"] .info-box p {
    color: #E2E8F0 !important;
}

/* ================================================
   METRIC
================================================ */

div[data-testid="stMetricLabel"] {
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] {
    font-weight: 800 !important;
    letter-spacing: -1px;
}

html[data-theme="dark"] div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

html[data-theme="dark"] div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

/* ================================================
   KOMENTAR
================================================ */

.comment-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #8176C9;
    padding: 15px 18px;
    border-radius: 10px;
    margin-bottom: 12px;
}

.comment-author {
    color: #173B70 !important;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 5px;
}

.comment-body {
    color: #344563 !important;
    font-size: 14px;
    line-height: 1.7;
}

.comment-time {
    color: #64748B !important;
    font-size: 11px;
    margin-top: 8px;
}

html[data-theme="dark"] .comment-card {
    background: #202B40;
    border: 1px solid #3C4A63;
    border-left: 4px solid #A5B4FC;
}

html[data-theme="dark"] .comment-author {
    color: #C7D2FE !important;
}

html[data-theme="dark"] .comment-body {
    color: #F1F5F9 !important;
}

html[data-theme="dark"] .comment-time {
    color: #B6C2D5 !important;
}

/* ================================================
   EXPANDER
================================================ */

html[data-theme="dark"] [data-testid="stExpander"] {
    background: #1C293D;
    border: 1px solid #3C4A63;
    border-radius: 10px;
}

html[data-theme="dark"] [data-testid="stExpander"] summary,
html[data-theme="dark"] [data-testid="stExpander"] p {
    color: #E2E8F0 !important;
}

/* ================================================
   CAPTION DAN TEKS BANTUAN
================================================ */

html[data-theme="dark"] [data-testid="stCaptionContainer"] {
    color: #B6C2D5 !important;
}

html[data-theme="light"] [data-testid="stCaptionContainer"] {
    color: #64748B !important;
}

/* ================================================
   LINK
================================================ */

html[data-theme="dark"] a {
    color: #A5B4FC !important;
}

html[data-theme="light"] a {
    color: #245A9C !important;
}

/* ================================================
   PEMISAH
================================================ */

html[data-theme="dark"] hr {
    border-color: #3C4A63 !important;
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


def extract_id_detik(url):
    match = re.search(r"d-\d+", str(url))

    if match:
        return match.group(0)

    return "Tidak tersedia"


# ==================================================
# 6. MEMBACA DATA KOMENTAR
# ==================================================

def parse_comments(value):
    """
    Mengubah data komentar dari database menjadi list dictionary.
    Mendukung format JSON string maupun list dictionary.
    """

    if value is None:
        return []

    if isinstance(value, float) and pd.isna(value):
        return []

    if isinstance(value, str):
        value = value.strip()

        if not value or value in ["[]", "null", "None"]:
            return []

        try:
            value = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return []

    if isinstance(value, dict):
        value = value.get("comments") or value.get("items") or []

    if not isinstance(value, list):
        return []

    cleaned_comments = []

    for item in value:
        if not isinstance(item, dict):
            continue

        comment_text = (
            item.get("comment")
            or item.get("content")
            or item.get("body")
            or item.get("text")
            or ""
        )

        if not str(comment_text).strip():
            continue

        cleaned_comments.append({
            "author": str(
                item.get("author")
                or item.get("name")
                or item.get("username")
                or "Anonim"
            ),
            "comment": str(comment_text).strip(),
            "time": str(
                item.get("time")
                or item.get("created_at")
                or item.get("date")
                or "-"
            ),
        })

    return cleaned_comments


# ==================================================
# 7. FUNGSI SCRAPING BACKGROUND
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

            data["ditemukan"] += summary.get("ditemukan", 0)
            data["baru"] += summary.get("baru_tersimpan", 0)
            data["duplikat"] += summary.get("duplikat_dilewati", 0)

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
# 8. HALAMAN LOGIN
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
# 9. HALAMAN DASHBOARD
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
                "Data Komentar",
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

        if "comments_json" not in df.columns:
            df["comments_json"] = "[]"

        df["daftar_komentar"] = df["comments_json"].apply(
            parse_comments
        )

        df["jumlah_komentar"] = df["daftar_komentar"].apply(
            len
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
                "comments_json",
                "daftar_komentar",
                "jumlah_komentar",
            ]
        )

    # ==================================================
    # 10. DASHBOARD UTAMA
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
                    silakan buka menu <b>Data Berita</b>.
                    Untuk melihat komentar yang berhasil dikumpulkan,
                    buka menu <b>Data Komentar</b>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # RINGKASAN DATA
        jumlah_berita = len(df)

        jumlah_komentar = (
            int(df["jumlah_komentar"].sum())
            if not df.empty else 0
        )

        artikel_berkomentar = (
            int((df["jumlah_komentar"] > 0).sum())
            if not df.empty else 0
        )

        st.markdown(
            '<div class="section-title">Ringkasan Data</div>',
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Berita",
            jumlah_berita,
        )

        col2.metric(
            "Total Komentar",
            jumlah_komentar,
        )

        col3.metric(
            "Berita dengan Komentar",
            artikel_berkomentar,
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
            "Proses ini menjalankan pengumpulan berita "
            "dari seluruh kanal secara otomatis."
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
                    f"Progres kanal: **{data['progress']} dari "
                    f"{data['total']} kanal** selesai diproses "
                    f"(target: **{int(limit)} berita/kanal**)."
                )

                st.caption(
                    "Angka di atas menunjukkan progres kanal (1–11 kanal), "
                    "bukan jumlah berita. Setiap kanal mengambil maksimal "
                    f"{int(limit)} berita sesuai jumlah yang kamu atur."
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
    # 11. HALAMAN DATA BERITA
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
                key="search_berita",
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
                    f"{id_tampil} | {row.get('title', 'Tanpa Judul')}"
                ):

                    st.write(
                        f"**Kanal:** {row.get('kanal', '-')}"
                    )

                    st.write(
                        f"**Tanggal Publikasi:** "
                        f"{row.get('published_at', '-')}"
                    )

                    st.write(
                        f"**Waktu Scraping:** "
                        f"{row.get('scraped_at', '-')}"
                    )

                    st.markdown(
                        f"**URL:** [Buka Artikel]({row.get('url', '')})"
                    )

                    if "content" in row.index:
                        st.write(row["content"])

                    st.markdown("---")
                    st.subheader("💬 Komentar Berita")

                    comments = row.get("daftar_komentar", [])

                    st.write(
                        f"Jumlah komentar: **{len(comments)}**"
                    )

                    if comments:

                        for comment in comments:

                            st.markdown(
                                f"""
                                <div class="comment-card">
                                    <div class="comment-author">
                                        {comment['author']}
                                    </div>
                                    <div class="comment-body">
                                        {comment['comment']}
                                    </div>
                                    <div class="comment-time">
                                        {comment['time']}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                    else:

                        st.info(
                            "Belum ada komentar yang tersimpan "
                            "untuk berita ini."
                        )

    # ==================================================
    # 12. HALAMAN DATA KOMENTAR
    # ==================================================

    elif page == "Data Komentar":

        st.markdown(
            """
            <div class="hero">
                <h1>Data Komentar</h1>
                <p>
                    Kumpulan komentar dari artikel berita Detik.com
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if df.empty:

            st.info("Belum ada data berita di database.")

        else:

            # MENGGABUNGKAN KOMENTAR DARI SELURUH ARTIKEL
            comment_rows = []

            for _, row in df.iterrows():

                comments = row.get("daftar_komentar", [])

                for comment in comments:

                    comment_rows.append({
                        "id_artikel": row.get(
                            "id_artikel", "-"
                        ),
                        "kanal": row.get("kanal", "-"),
                        "judul_berita": row.get(
                            "title", "-"
                        ),
                        "author": comment.get(
                            "author", "Anonim"
                        ),
                        "comment": comment.get(
                            "comment", ""
                        ),
                        "time": comment.get(
                            "time", "-"
                        ),
                        "url": row.get("url", ""),
                    })

            comments_df = pd.DataFrame(comment_rows)

            total_comments = len(comments_df)

            st.markdown(
                '<div class="section-title">Ringkasan Komentar</div>',
                unsafe_allow_html=True,
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Komentar",
                total_comments,
            )

            col2.metric(
                "Artikel dengan Komentar",
                comments_df["id_artikel"].nunique()
                if not comments_df.empty else 0,
            )

            st.markdown("---")

            if comments_df.empty:

                st.info(
                    "Belum ada komentar yang berhasil dikumpulkan. "
                    "Jalankan scraping dan pastikan komentar tersimpan "
                    "di database."
                )

            else:

                st.markdown(
                    '<div class="section-title">Pencarian Komentar</div>',
                    unsafe_allow_html=True,
                )

                keyword = st.text_input(
                    "Cari isi komentar atau nama pengguna",
                    placeholder="Masukkan kata kunci...",
                    key="search_komentar",
                )

                filtered_comments = comments_df.copy()

                if keyword.strip():

                    mask = (
                        filtered_comments["comment"]
                        .astype(str)
                        .str.contains(
                            keyword.strip(),
                            case=False,
                            na=False,
                        )
                        |
                        filtered_comments["author"]
                        .astype(str)
                        .str.contains(
                            keyword.strip(),
                            case=False,
                            na=False,
                        )
                    )

                    filtered_comments = filtered_comments[mask]

                st.write(
                    f"Menampilkan **{len(filtered_comments)} komentar**"
                )

                # FILTER KANAL
                kanal_options = sorted(
                    filtered_comments["kanal"]
                    .dropna()
                    .unique()
                    .tolist()
                )

                selected_kanal = st.selectbox(
                    "Filter Kanal",
                    ["Semua Kanal"] + kanal_options,
                )

                if selected_kanal != "Semua Kanal":

                    filtered_comments = filtered_comments[
                        filtered_comments["kanal"] == selected_kanal
                    ]

                # TABEL KOMENTAR
                table_columns = [
                    "id_artikel",
                    "kanal",
                    "judul_berita",
                    "author",
                    "comment",
                    "time",
                    "url",
                ]

                st.dataframe(
                    filtered_comments[table_columns],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "id_artikel": st.column_config.TextColumn(
                            "ID Artikel"
                        ),
                        "kanal": st.column_config.TextColumn(
                            "Kanal"
                        ),
                        "judul_berita": st.column_config.TextColumn(
                            "Judul Berita",
                            width="large",
                        ),
                        "author": st.column_config.TextColumn(
                            "Nama Pengguna"
                        ),
                        "comment": st.column_config.TextColumn(
                            "Isi Komentar",
                            width="large",
                        ),
                        "time": st.column_config.TextColumn(
                            "Waktu Komentar"
                        ),
                        "url": st.column_config.LinkColumn(
                            "URL Berita",
                            display_text="Buka Artikel ↗",
                        ),
                    },
                )

                # DOWNLOAD KOMENTAR
                comment_csv = filtered_comments[
                    table_columns
                ].to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    "📥 Unduh Data Komentar (CSV)",
                    data=comment_csv,
                    file_name="detikscrape_data_komentar.csv",
                    mime="text/csv",
                )

                # DETAIL KOMENTAR
                st.markdown(
                    '<div class="section-title">Detail Komentar</div>',
                    unsafe_allow_html=True,
                )

                for _, comment in filtered_comments.iterrows():

                    with st.expander(
                        f"{comment['author']} | {comment['id_artikel']}"
                    ):

                        st.write(
                            f"**Judul Berita:** "
                            f"{comment['judul_berita']}"
                        )

                        st.write(
                            f"**Kanal:** {comment['kanal']}"
                        )

                        st.write(
                            f"**Nama Pengguna:** {comment['author']}"
                        )

                        st.write(
                            f"**Waktu Komentar:** {comment['time']}"
                        )

                        st.write(
                            f"**Isi Komentar:** {comment['comment']}"
                        )

                        st.markdown(
                            f"[Buka Artikel Asli]({comment['url']})"
                        )


# ==================================================
# 13. MENJALANKAN APLIKASI
# ==================================================

if not st.session_state.logged_in:

    show_login_page()

else:

    show_dashboard_page()