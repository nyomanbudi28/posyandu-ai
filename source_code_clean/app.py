import streamlit as st
import database
from modules.chatbot import ask_posyandu, render_book_page
from modules.balita import render_children
from modules.growth import render_growth

st.set_page_config(page_title="POSYANDU AI", page_icon="🏥", layout="wide")
database.init_db()


@st.dialog("Halaman asli Buku KIA", width="large")
def show_book_page(page_number):
    st.caption(f"Buku KIA 2024 · halaman PDF {page_number}")
    try:
        st.image(render_book_page(page_number), width="stretch")
    except Exception as exc:
        st.error(f"Halaman buku tidak dapat ditampilkan: {exc}")

def create_demo_accounts():
    """Create demo accounts once; change these passwords before any deployment."""
    with database.get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        database.create_user("Kader Demo", "kader_demo", "KaderDemo!2026", "kader")
        database.create_user("Orang Tua Demo", "ortu_demo", "OrtuDemo!2026", "orang_tua")

create_demo_accounts()

st.title("🏥 POSYANDU AI")
st.caption("Prototipe edukasi dan pencatatan pelayanan Posyandu berbasis AI lokal")

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.subheader("Masuk ke POSYANDU AI")
    st.warning("Akun ini hanya untuk demonstrasi lokal. Ganti kata sandi sebelum digunakan dengan data nyata.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Masuk")
    if submitted:
        user = database.authenticate(username, password)
        if user:
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Username atau password salah.")
    with st.expander("Akun demo"):
        st.write("Kader: `kader_demo` / `KaderDemo!2026`")
        st.write("Orang tua: `ortu_demo` / `OrtuDemo!2026`")
    st.stop()

user = st.session_state.user
with st.sidebar:
    st.success(f"Masuk sebagai: {user['full_name']}")
    st.write(f"Peran: **{user['role']}**")
    if st.button("Keluar"):
        st.session_state.user = None
        st.session_state.messages = []
        st.rerun()

if user["role"] == "kader":
    tabs = st.tabs(["Dashboard", "Data Balita", "Pengukuran", "Chatbot AI"])
else:
    tabs = st.tabs(["Beranda", "Data Balita", "Pertumbuhan", "Chatbot AI"])

with tabs[0]:
    if user["role"] == "kader":
        st.subheader("Dashboard Kader")
        children = database.list_children(user)
        st.metric("Jumlah balita terdaftar", len(children))
        st.write("Gunakan menu Data Balita untuk melihat data dan menu Pengukuran untuk mencatat hasil pengukuran.")
    else:
        st.subheader("Beranda Orang Tua")
        st.write("Pantau informasi balita dan gunakan chatbot untuk edukasi kesehatan.")

with tabs[1]:
    render_children(user)

with tabs[2]:
    render_growth(user)

with tabs[3]:
    st.subheader("Chatbot Edukasi POSYANDU AI")
    st.info("Ajukan pertanyaan seputar ibu dan anak. Sumber Buku KIA yang relevan menyediakan tombol untuk membuka halaman PDF aslinya.")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    def render_sources(message_index, sources):
        for source_index, source in enumerate(sources):
            page_number = source.get("page")
            st.caption(f"Sumber: {source.get('document', 'Buku KIA')} · halaman PDF {page_number}")
            if st.button(
                f"Lihat halaman asli {page_number}",
                key=f"book_page_{message_index}_{source_index}",
            ):
                show_book_page(page_number)

    for message_index, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            for source_index, source in enumerate(msg.get("sources", [])):
                page_number = source.get("page")
                st.caption(f"Sumber: {source.get('document', 'Buku KIA')} · halaman PDF {page_number}")
                if st.button(
                    f"📖 Lihat halaman asli {page_number}",
                    key=f"book_page_{message_index}_{source_index}",
                ):
                    show_book_page(page_number)
    prompt = st.chat_input("Tanyakan tentang Posyandu, gizi, ASI, MPASI, atau imunisasi...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("POSYANDU AI sedang menyiapkan jawaban..."):
                try:
                    answer, sources = ask_posyandu(prompt)
                    st.markdown(answer)
                    assistant_message_index = len(st.session_state.messages)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    })
                    render_sources(assistant_message_index, sources)
                except Exception as exc:
                    st.error(f"Chatbot gagal memproses pertanyaan. Periksa Ollama, indeks Buku KIA, metadata, dan model embedding: {exc}")

st.caption("Prototipe akademik. Bukan alat diagnosis atau pengganti tenaga kesehatan.")
