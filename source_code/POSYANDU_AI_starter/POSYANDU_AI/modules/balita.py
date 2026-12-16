import streamlit as st
from datetime import date
import database

def render_children(user):
    st.subheader("Data Balita")
    if user["role"] == "kader":
        st.info("Kader dapat melihat daftar balita yang terdaftar pada prototipe ini.")
    else:
        st.info("Orang tua hanya dapat melihat dan mendaftarkan balita pada akun sendiri.")

    with st.form("child_form"):
        full_name = st.text_input("Nama balita")
        birth_date = st.date_input("Tanggal lahir", value=date.today())
        sex_label = st.selectbox("Jenis kelamin", ["Laki-laki", "Perempuan"])
        submitted = st.form_submit_button("Simpan data balita")

    if submitted:
        if not full_name.strip():
            st.error("Nama balita wajib diisi.")
        elif birth_date > date.today():
            st.error("Tanggal lahir tidak boleh di masa depan.")
        elif user["role"] != "orang_tua":
            st.warning("Pada versi awal, pendaftaran balita dilakukan melalui akun orang tua. Alur pendaftaran oleh kader perlu ditambahkan setelah verifikasi identitas/wali.")
        else:
            try:
                database.create_child(
                    user["id"], full_name, birth_date,
                    "L" if sex_label == "Laki-laki" else "P"
                )
                st.success("Data balita berhasil disimpan.")
                st.rerun()
            except Exception as exc:
                st.error(f"Gagal menyimpan data: {exc}")

    children = database.list_children(user)
    if children:
        st.dataframe(
            [{"Nama balita": c["full_name"],
              "Tanggal lahir": c["birth_date"],
              "Jenis kelamin": "Laki-laki" if c["sex"] == "L" else "Perempuan"}
             for c in children],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.caption("Belum ada data balita.")
