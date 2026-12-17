"""Antarmuka Streamlit Daily Reminder."""
from datetime import datetime, time
from zoneinfo import ZoneInfo

import streamlit as st

import logika

st.set_page_config(page_title="Daily Reminder", page_icon="📅", layout="wide")
st.markdown(
    "<style>[data-testid='stSidebar']{background:#56687a}"
    "[data-testid='stSidebar'] h2,[data-testid='stSidebar'] p{color:#fff}"
    "[data-testid='stSidebar'] button p{color:#263441}</style>",
    unsafe_allow_html=True,
)

awal = {"daftar": [], "halaman": "Dashboard", "edit": None,
        "profil": {"nama": "Alya", "email": "", "pengingat": True,
                   "ringkasan": True, "waktu": "10 menit sebelumnya"}}
for kunci, nilai in awal.items():
    if kunci not in st.session_state:
        st.session_state[kunci] = nilai

daftar = st.session_state.daftar
profil = st.session_state.profil
sekarang = datetime.now(ZoneInfo("Asia/Jakarta"))
hari_ini = logika.HARI[sekarang.weekday()]


def pindah(halaman, nomor=None):
    st.session_state.halaman = halaman
    st.session_state.edit = nomor


@st.dialog("Hapus kegiatan?")
def konfirmasi_hapus(kegiatan):
    st.write(f"{kegiatan.nama} akan dihapus dari jadwal.")
    if st.button("Hapus kegiatan"):
        daftar.remove(kegiatan)
        st.rerun()
    if st.button("Batal"):
        st.rerun()


def baris(k, awalan):
    """Satu baris kegiatan dengan tombol selesai, edit, dan hapus."""
    with st.container(border=True):
        info, selesai, ubah, hapus = st.columns([5, 2, 1, 1])
        info.write(f"**{k.nama}**")
        info.caption(f"{k.hari}, {k.jam}, {k.ulang}. {k.status()}")
        if selesai.button("Batal selesai" if k.selesai else "Selesai",
                          key=f"{awalan}s{k.nomor}"):
            k.selesai = not k.selesai
            st.rerun()
        ubah.button("Edit", key=f"{awalan}e{k.nomor}",
                    on_click=pindah, args=("Form", k.nomor))
        if hapus.button("Hapus", key=f"{awalan}h{k.nomor}"):
            konfirmasi_hapus(k)


def dashboard():
    with st.container(border=True):
        st.caption(f"{hari_ini}, {sekarang:%d-%m-%Y}")
        st.title(f"{logika.salam(sekarang.hour)}, {profil['nama']}!")
        st.write("Semoga harimu teratur dan menyenangkan.")
    agenda = logika.jadwal(daftar, hari_ini)
    selesai = logika.hitung_selesai(agenda)
    a, b, c = st.columns(3)
    a.metric("Total kegiatan", len(agenda))
    b.metric("Selesai", selesai)
    c.metric("Belum selesai", len(agenda) - selesai)
    belum = [k for k in agenda if not k.selesai and k.jam >= f"{sekarang:%H:%M}"]
    if belum and profil["pengingat"]:
        st.info(f"Berikutnya: {belum[0].nama} pukul {belum[0].jam}")
    st.subheader("Agenda hari ini")
    if not agenda:
        st.write("Belum ada kegiatan. Tambahkan lewat menu Semua Kegiatan.")
    for k in agenda:
        baris(k, "d")


def mingguan():
    st.title("Jadwal Mingguan")
    for awal_baris in (0, 4):
        kolom = st.columns(4)
        for kol, hari in zip(kolom, logika.HARI[awal_baris:awal_baris + 4]):
            with kol.container(border=True):
                st.write(f"**{hari}**")
                isi = logika.jadwal(daftar, hari)
                for k in isi:
                    st.write(f"{k.jam} {k.nama}")
                if not isi:
                    st.caption("Tidak ada kegiatan")


def semua():
    st.title("Semua Kegiatan")
    st.button("Tambah kegiatan", type="primary", on_click=pindah, args=("Form",))
    if not daftar:
        st.write("Belum ada kegiatan.")
    for k in daftar:
        baris(k, "a")


def formulir():
    nomor = st.session_state.edit
    k = logika.cari(daftar, nomor)
    st.title("Edit Kegiatan" if k else "Tambah Kegiatan")
    with st.form(f"form{nomor}"):
        nama = st.text_input("Nama kegiatan", k.nama if k else "")
        deskripsi = st.text_input("Deskripsi (opsional)", k.deskripsi if k else "")
        hari = st.selectbox("Hari kegiatan", logika.HARI,
                            logika.HARI.index(k.hari if k else hari_ini))
        jam = st.time_input("Jam kegiatan",
                            time.fromisoformat(k.jam) if k else time(8, 0))
        ulang = st.radio("Pengulangan", logika.ULANG,
                         logika.ULANG.index(k.ulang) if k else 0, horizontal=True)
        notif = st.toggle("Notifikasi", k.notifikasi if k else True)
        if st.form_submit_button("Simpan", type="primary"):
            try:
                data = (nama, deskripsi, hari, f"{jam:%H:%M}" if jam else "",
                        ulang, notif)
                logika.simpan(daftar, nomor, data)
                pindah("Semua Kegiatan")
                st.rerun()
            except ValueError as pesan:
                st.error(str(pesan))
    st.button("Batal", on_click=pindah, args=("Semua Kegiatan",))


def pengaturan():
    st.title("Pengaturan")
    kiri, kanan = st.columns(2)
    with kiri.container(border=True):
        st.subheader("Profil pengguna")
        profil["nama"] = st.text_input("Nama lengkap", profil["nama"])
        profil["email"] = st.text_input("Email", profil["email"])
    with kanan.container(border=True):
        st.subheader("Notifikasi")
        profil["pengingat"] = st.toggle("Pengingat kegiatan", profil["pengingat"])
        profil["ringkasan"] = st.toggle("Ringkasan harian", profil["ringkasan"])
        pilihan = ["5 menit sebelumnya", "10 menit sebelumnya", "30 menit sebelumnya"]
        profil["waktu"] = st.selectbox("Waktu pengingat bawaan", pilihan,
                                       pilihan.index(profil["waktu"]))


HALAMAN = {"Dashboard": dashboard, "Jadwal Mingguan": mingguan,
           "Semua Kegiatan": semua, "Pengaturan": pengaturan}
st.sidebar.header("Daily Reminder")
for judul in HALAMAN:
    st.sidebar.button(judul, on_click=pindah, args=(judul,), width="stretch")

HALAMAN.get(st.session_state.halaman, formulir)()
