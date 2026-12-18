"""KMS-style BB/U monitoring for POSYANDU AI.

IMPORTANT: The reference curves in this starter implementation are built from
WHO WFA birth-to-5-years published monthly table anchor values at 0, 12, 24,
36, 48 and 60 months, with linear interpolation between anchors. This is a
visual/educational prototype only. Do not use the interpolated curves or the
colour bands for clinical classification. Replace anchors with the complete
WHO monthly LMS/reference dataset and validate against Indonesian Ministry of
Health guidance before any real-world use.
"""

from datetime import date, datetime
import calendar

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database

# Official WHO Weight-for-age (WFA), birth to 5 years, selected exact anchor
# months from the WHO z-score tables. Values are kg at -3, -2, median, +2, +3 SD.
# Sources: WHO WFA boys and girls, birth to 5 years (links in source note below).
WHO_WFA_ANCHORS = {
    "L": {
        0:  (2.1, 2.5, 3.3, 4.4, 5.0),
        12: (6.9, 7.7, 9.6, 12.0, 13.3),
        24: (8.6, 9.7, 12.2, 15.3, 17.1),
        36: (10.0, 11.3, 14.3, 18.3, 20.7),
        48: (11.2, 12.7, 16.3, 21.2, 24.2),
        60: (12.4, 14.1, 18.3, 24.2, 27.9),
    },
    "P": {
        0:  (2.0, 2.4, 3.2, 4.2, 4.8),
        12: (6.3, 7.0, 8.9, 11.5, 13.1),
        24: (8.1, 9.0, 11.5, 14.8, 17.0),
        36: (9.6, 10.8, 13.9, 18.1, 20.9),
        48: (10.9, 12.3, 16.1, 21.5, 25.2),
        60: (12.1, 13.7, 18.2, 24.9, 29.5),
    },
}
WHO_REFERENCE_URLS = (
    "https://www.who.int/tools/child-growth-standards/standards/weight-for-age",
    "https://www.who.int/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/wfa-boys-0-5-zscores.pdf",
    "https://www.who.int/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/wfa-girls-0-5-zscores.pdf",
)


def age_in_months(birth_date: date, measured_on: date) -> float:
    """Completed-month age plus fraction, using calendar month lengths."""
    months = (measured_on.year - birth_date.year) * 12 + measured_on.month - birth_date.month
    if measured_on.day < birth_date.day:
        months -= 1
    anchor_year = birth_date.year + (birth_date.month - 1 + months) // 12
    anchor_month = (birth_date.month - 1 + months) % 12 + 1
    anchor_day = min(birth_date.day, calendar.monthrange(anchor_year, anchor_month)[1])
    anchor_date = date(anchor_year, anchor_month, anchor_day)
    days_in_month = calendar.monthrange(anchor_year, anchor_month)[1]
    fraction = (measured_on - anchor_date).days / days_in_month
    return max(0.0, months + fraction)


def _interpolate_reference(sex: str, month: float):
    anchors = WHO_WFA_ANCHORS[sex]
    month = max(0.0, min(60.0, month))
    lower = max(m for m in anchors if m <= month)
    upper = min(m for m in anchors if m >= month)
    if lower == upper:
        return anchors[lower]
    ratio = (month - lower) / (upper - lower)
    return tuple(a + (b - a) * ratio for a, b in zip(anchors[lower], anchors[upper]))


def _build_kms_chart(child, measurements):
    sex = child["sex"]
    sex_colors = {
        "L": {"median": "#60A5FA", "measurement": "#1D4ED8"},
        "P": {"median": "#F472B6", "measurement": "#DB2777"},
    }
    colors = sex_colors[sex]
    max_weight = max([m["weight_kg"] for m in measurements] + [30])
    max_ref = max(v[4] for v in WHO_WFA_ANCHORS[sex].values())
    y_max = max(30, int(max(max_weight, max_ref) + 2))
    x = [i / 2 for i in range(121)]  # smooth visual curve, 0–60 months
    refs = [_interpolate_reference(sex, m) for m in x]
    z_m3 = [r[0] for r in refs]
    z_m2 = [r[1] for r in refs]
    z_0 = [r[2] for r in refs]
    z_p2 = [r[3] for r in refs]
    z_p3 = [r[4] for r in refs]

    fig = go.Figure()
    # KMS-inspired bands. They are a visual adaptation, not official KMS zones.
    fig.add_trace(go.Scatter(x=x, y=[0] * len(x), mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=z_m3, mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(220,70,70,0.35)", name="Di bawah -3 SD", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=z_m2, mode="lines", line=dict(color="#D69E2E", width=1.5), fill="tonexty", fillcolor="rgba(245,190,60,0.45)", name="-3 s.d. -2 SD", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=z_p2, mode="lines", line=dict(color="#2F855A", width=1.8), fill="tonexty", fillcolor="rgba(70,170,90,0.28)", name="-2 s.d. +2 SD", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=z_p3, mode="lines", line=dict(color="#D69E2E", width=1.5), fill="tonexty", fillcolor="rgba(245,190,60,0.45)", name="+2 s.d. +3 SD", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=[y_max] * len(x), mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(220,70,70,0.18)", name="Di atas +3 SD", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=z_0, mode="lines", line=dict(color=colors["median"], width=2.2), name="Median (0 SD)", hovertemplate="Umur %{x:.1f} bulan<br>Median %{y:.1f} kg<extra></extra>"))

    if measurements:
        df = pd.DataFrame(measurements)
        df["measured_on"] = pd.to_datetime(df["measured_on"]).dt.date
        df["age_month"] = df["measured_on"].apply(lambda d: age_in_months(date.fromisoformat(child["birth_date"]), d))
        df = df[(df["age_month"] >= 0) & (df["age_month"] <= 60)]
        df = df.sort_values("measured_on")
        if not df.empty:
            fig.add_trace(go.Scatter(
                x=df["age_month"], y=df["weight_kg"], mode="lines+markers",
                line=dict(color=colors["measurement"], width=2),
                marker=dict(color=colors["measurement"], size=9, line=dict(color="white", width=1)),
                name="Hasil penimbangan",
                customdata=df["measured_on"].astype(str),
                hovertemplate="Umur %{x:.1f} bulan<br>BB %{y:.1f} kg<br>Tanggal %{customdata}<extra></extra>"
            ))

    fig.update_layout(
        title=f"KMS Digital – Berat Badan Menurut Umur ({'Laki-laki' if sex == 'L' else 'Perempuan'})",
        xaxis_title="Umur anak (bulan)", yaxis_title="Berat badan (kg)",
        xaxis=dict(range=[0, 60], dtick=1, showgrid=True, gridcolor="#D7D7D7", zeroline=False),
        yaxis=dict(range=[0, y_max], dtick=1, showgrid=True, gridcolor="#D7D7D7", zeroline=False),
        plot_bgcolor="white", paper_bgcolor="white", font=dict(color="#222"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=55, r=25, t=95, b=60), height=650,
        hovermode="closest",
    )
    # Year markers and age labels, similar to printed KMS grid.
    fig.update_xaxes(minor=dict(dtick=1, showgrid=True, gridcolor="#EEEEEE"))
    return fig


def _monthly_table(child, measurements):
    birth = date.fromisoformat(child["birth_date"])
    records = []
    for m in measurements:
        measured = date.fromisoformat(m["measured_on"][:10])
        age = age_in_months(birth, measured)
        if 0 <= age <= 60:
            records.append({"umur_bulan": int(age), "tanggal": measured, "bb": float(m["weight_kg"])})
    latest_by_month = {}
    for item in sorted(records, key=lambda x: x["tanggal"]):
        latest_by_month[item["umur_bulan"]] = item

    rows = []
    previous_weight = None
    previous_recorded_month = None
    for month in range(61):
        item = latest_by_month.get(month)
        weight = item["bb"] if item else None
        comparison_weight = previous_weight
        if weight is None:
            change = "—"
            date_text = "—"
            weight_text = "—"
        else:
            date_text = item["tanggal"].strftime("%d-%m-%Y")
            weight_text = f"{weight:.1f}"
            if previous_weight is None:
                change = "Pengukuran pertama"
            elif weight > previous_weight:
                change = f"Naik +{weight - previous_weight:.1f} kg"
            elif weight < previous_weight:
                change = f"Turun {weight - previous_weight:.1f} kg"
            else:
                change = "Tetap"
            previous_weight = weight
        if weight is None:
            status = "Belum ada pengukuran"
        elif comparison_weight is None:
            status = "Belum cukup data pembanding"
        elif previous_recorded_month != month - 1:
            status = "Belum dinilai: bulan pembanding tidak berurutan"
        elif weight > comparison_weight:
            status = "BB naik; lanjutkan pemantauan"
        elif weight < comparison_weight:
            status = "BB turun; diskusikan dengan kader/tenaga kesehatan"
        else:
            status = "BB tetap; diskusikan dengan kader/tenaga kesehatan"

        if weight is not None:
            previous_recorded_month = month
        rows.append({
            "Umur (bulan)": month,
            "Tanggal timbang": date_text,
            "BB (kg)": weight_text,
            "Perubahan dari bulan ukur sebelumnya": change,
            "Indikator pemantauan": status,
        })
    return pd.DataFrame(rows)


def render_growth(user):
    st.subheader("KMS Digital – Pemantauan Berat Badan Menurut Umur")
    children = database.list_children(user)
    if not children:
        st.info("Tambahkan data balita terlebih dahulu.")
        return

    child_options = {f'{c["full_name"]} — {c["birth_date"]}': c for c in children}
    selected_label = st.selectbox("Pilih balita", list(child_options), key="kms_child_select")
    child = child_options[selected_label]
    birth = date.fromisoformat(child["birth_date"])
    today = date.today()
    current_age = age_in_months(birth, today)
    sex_label = "Laki-laki" if child["sex"] == "L" else "Perempuan"

    st.markdown(f"**Nama:** {child['full_name']}  ·  **Jenis kelamin:** {sex_label}  ·  **Tanggal lahir:** {birth.strftime('%d-%m-%Y')}  ·  **Umur saat ini:** {current_age:.1f} bulan")
    if current_age < 0:
        st.error("Tanggal lahir berada setelah tanggal hari ini. Periksa data balita.")
        return
    if current_age > 60:
        st.warning("Usia anak sudah lebih dari 60 bulan. Grafik KMS digital ini dibatasi sampai 5 tahun.")

    if user["role"] == "kader":
        with st.expander("➕ Catat penimbangan bulanan", expanded=True):
            with st.form("measurement_form_kms"):
                measured_on = st.date_input("Tanggal penimbangan", value=today, min_value=birth, max_value=today)
                weight = st.number_input("Berat badan (kg)", min_value=0.1, max_value=99.9, value=8.0, step=0.1)
                height = st.number_input("Panjang/tinggi badan (cm)", min_value=20.0, max_value=199.9, value=70.0, step=0.1)
                position = st.selectbox("Posisi pengukuran panjang/tinggi", ["terlentang", "berdiri"])
                head = st.number_input("Lingkar kepala (cm, opsional; 0 jika tidak dicatat)", min_value=0.0, max_value=99.9, value=0.0, step=0.1)
                notes = st.text_area("Catatan kader")
                submitted = st.form_submit_button("Simpan pengukuran")
            if submitted:
                try:
                    database.add_measurement(child["id"], measured_on, weight, height, position,
                                             None if head == 0 else head, notes, user["id"])
                    st.success("Penimbangan berhasil disimpan.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal menyimpan pengukuran: {exc}")
    else:
        if current_age > 60:
            st.info("Pelaporan bulanan pada grafik ini tersedia untuk anak usia sampai 60 bulan.")
        else:
            st.markdown("### Laporan pertumbuhan bulanan")
            st.caption("Masukkan hasil ukur anak bulan ini. Laporan akan langsung muncul pada grafik dan riwayat; masukkan angka dari hasil pengukuran yang benar-benar dilakukan.")
            with st.form(f"parent_measurement_form_{child['id']}"):
                measured_on = st.date_input(
                    "Tanggal pengukuran", value=today, min_value=birth,
                    max_value=today, key=f"parent_measurement_date_{child['id']}"
                )
                weight = st.number_input(
                    "Berat badan (kg)", min_value=0.1, max_value=99.9,
                    value=None, step=0.1, format="%.1f",
                    key=f"parent_measurement_weight_{child['id']}"
                )
                height = st.number_input(
                    "Panjang/tinggi badan (cm)", min_value=20.0, max_value=199.9,
                    value=None, step=0.1, format="%.1f",
                    key=f"parent_measurement_height_{child['id']}"
                )
                position = st.selectbox(
                    "Cara mengukur panjang/tinggi",
                    ["terlentang", "berdiri"],
                    format_func=lambda value: "Berbaring (terlentang)" if value == "terlentang" else "Berdiri",
                    key=f"parent_measurement_position_{child['id']}"
                )
                head = st.number_input(
                    "Lingkar kepala (cm, opsional)", min_value=0.0, max_value=99.9,
                    value=None, step=0.1, format="%.1f",
                    key=f"parent_measurement_head_{child['id']}"
                )
                notes = st.text_area(
                    "Catatan (opsional)",
                    key=f"parent_measurement_notes_{child['id']}"
                )
                submitted = st.form_submit_button("Simpan laporan bulanan")
            if submitted:
                if weight is None or height is None:
                    st.error("Berat badan dan panjang/tinggi badan wajib diisi.")
                elif age_in_months(birth, measured_on) > 60:
                    st.error("Tanggal pengukuran harus berada pada rentang usia grafik, yaitu 0-60 bulan.")
                else:
                    try:
                        database.add_parent_measurement(
                            user["id"], child["id"], measured_on, weight, height,
                            position, None if head in (None, 0) else head, notes
                        )
                        st.success("Laporan bulanan berhasil disimpan dan ditambahkan ke grafik.")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
                    except Exception as exc:
                        st.error(f"Gagal menyimpan laporan: {exc}")

    measurements = database.list_measurements(child["id"])
    valid_measurements = []
    for row in measurements:
        d = date.fromisoformat(row["measured_on"][:10])
        if birth <= d <= today and age_in_months(birth, d) <= 60:
            valid_measurements.append(row)

    st.markdown("### Grafik KMS Digital 0–60 Bulan")
    st.plotly_chart(_build_kms_chart(child, valid_measurements), use_container_width=True)
    st.info("Grafik ini merupakan prototipe visual KMS berbasis referensi BB/U WHO. Zona warna hanya adaptasi visual. Kurva antara titik umur acuan diinterpolasi; jangan gunakan untuk menetapkan status gizi atau keputusan klinis. Implementasi final perlu memakai tabel referensi WHO bulanan lengkap dan validasi Kementerian Kesehatan.")

    st.markdown("### Tabel Pemantauan Bulanan")
    table = _monthly_table(child, valid_measurements)
    st.dataframe(table, use_container_width=True, hide_index=True, height=430)
    st.caption("Indikator pada tabel bukan penilaian anak sehat/tidak sehat. KMS resmi menggunakan kurva pertumbuhan atau kenaikan berat badan minimum; jika berat tetap atau turun, diskusikan hasilnya dengan kader atau tenaga kesehatan.")
    st.caption("Tabel menampilkan bulan umur 0–60. 'Perubahan' membandingkan penimbangan terakhir pada bulan umur yang tercatat dengan bulan umur tercatat sebelumnya; bukan penetapan status N/T resmi KMS.")

    if valid_measurements:
        df = pd.DataFrame(valid_measurements)
        df["Tanggal"] = pd.to_datetime(df["measured_on"]).dt.strftime("%d-%m-%Y")
        df = df.sort_values("measured_on", ascending=False)
        st.markdown("### Riwayat Pengukuran")
        st.dataframe(df[["Tanggal", "weight_kg", "height_cm", "measurement_position", "notes"]].rename(columns={
            "weight_kg": "BB (kg)", "height_cm": "PB/TB (cm)",
            "measurement_position": "Posisi ukur", "notes": "Catatan"
        }), use_container_width=True, hide_index=True)

    with st.expander("Sumber acuan dan batasan"):
        st.markdown("- WHO Child Growth Standards – Weight-for-age: " + WHO_REFERENCE_URLS[0])
        st.markdown("- WHO WFA boys, birth to 5 years: " + WHO_REFERENCE_URLS[1])
        st.markdown("- WHO WFA girls, birth to 5 years: " + WHO_REFERENCE_URLS[2])
        st.markdown("- Buku KIA Kementerian Kesehatan RI 2024 memuat KMS 0–2 tahun. Rentang 0–60 bulan pada prototipe ini memakai referensi WHO BB/U, bukan memperpanjang KMS cetak 0–24 bulan.")
