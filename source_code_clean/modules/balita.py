import streamlit as st
from datetime import date
import database

def render_children(user):
    st.subheader("Data Balita")
    if user["role"] == "kader":
        st.info("Kader dapat melihat daftar balita yang terdaftar pada prototipe ini.")
    else:
        st.info("Orang tua dapat mendaftarkan balita dan memperbarui informasi orang tua/wali pada akun sendiri.")
        with st.form("child_form"):
            full_name = st.text_input("Nama balita")
            birth_date = st.date_input("Tanggal lahir", value=date.today())
            sex_label = st.selectbox("Jenis kelamin", ["Laki-laki", "Perempuan"])
            st.markdown("**Informasi orang tua/wali**")
            guardian_name = st.text_input("Nama orang tua/wali", value=user["full_name"])
            guardian_relationship = st.selectbox(
                "Hubungan dengan balita",
                ["Orang tua/wali", "Ibu", "Ayah", "Wali lainnya"],
            )
            guardian_phone = st.text_input("Nomor HP/WhatsApp (opsional)")
            guardian_address = st.text_area("Alamat tempat tinggal (opsional)")
            submitted = st.form_submit_button("Simpan data balita")

        if submitted:
            if not full_name.strip():
                st.error("Nama balita wajib diisi.")
            elif not guardian_name.strip():
                st.error("Nama orang tua/wali wajib diisi.")
            elif birth_date > date.today():
                st.error("Tanggal lahir tidak boleh di masa depan.")
            else:
                try:
                    database.create_child(
                        user["id"], full_name, birth_date,
                        "L" if sex_label == "Laki-laki" else "P",
                        guardian_name, guardian_relationship, guardian_phone, guardian_address,
                    )
                    st.success("Data balita dan orang tua/wali berhasil disimpan.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal menyimpan data: {exc}")

    children = database.list_children(user)
    if children:
        st.dataframe(
            [{"Nama balita": c["full_name"],
              "Tanggal lahir": c["birth_date"],
              "Jenis kelamin": "Laki-laki" if c["sex"] == "L" else "Perempuan",
              "Nama orang tua/wali": c.get("guardian_name") or c.get("parent_name") or (user["full_name"] if user["role"] == "orang_tua" else ""),
              "Hubungan": c.get("guardian_relationship", ""),
              "No. HP/WhatsApp": c.get("guardian_phone", ""),
              "Alamat": c.get("guardian_address", "")}
             for c in children],
            use_container_width=True,
            hide_index=True
        )
        if user["role"] == "orang_tua":
            with st.expander("Perbarui informasi orang tua/wali"):
                child_options = {
                    f'{child["full_name"]} — {child["birth_date"]}': child
                    for child in children
                }
                selected_child = st.selectbox(
                    "Pilih balita", list(child_options), key="guardian_info_child"
                )
                child = child_options[selected_child]
                relationships = ["Orang tua/wali", "Ibu", "Ayah", "Wali lainnya"]
                current_relationship = child.get("guardian_relationship") or relationships[0]
                if current_relationship not in relationships:
                    relationships.append(current_relationship)
                with st.form(f"guardian_info_form_{child['id']}"):
                    guardian_name = st.text_input(
                        "Nama orang tua/wali",
                        value=child.get("guardian_name") or user["full_name"],
                    )
                    guardian_relationship = st.selectbox(
                        "Hubungan dengan balita", relationships,
                        index=relationships.index(current_relationship),
                    )
                    guardian_phone = st.text_input(
                        "Nomor HP/WhatsApp (opsional)",
                        value=child.get("guardian_phone", ""),
                    )
                    guardian_address = st.text_area(
                        "Alamat tempat tinggal (opsional)",
                        value=child.get("guardian_address", ""),
                    )
                    update_submitted = st.form_submit_button("Simpan informasi orang tua/wali")
                if update_submitted:
                    if not guardian_name.strip():
                        st.error("Nama orang tua/wali wajib diisi.")
                    else:
                        try:
                            database.update_child_guardian(
                                user["id"], child["id"], guardian_name,
                                guardian_relationship, guardian_phone, guardian_address,
                            )
                            st.success("Informasi orang tua/wali berhasil diperbarui.")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Gagal memperbarui informasi: {exc}")
    else:
        st.caption("Belum ada data balita.")
