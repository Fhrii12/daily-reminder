"""Logika Daily Reminder (tanpa Streamlit)."""

HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
ULANG = ("Sekali", "Harian", "Mingguan")


class Kegiatan:
    """Satu kegiatan yang dijadwalkan pada hari dan jam tertentu."""

    def __init__(self, nomor, nama, deskripsi, hari, jam, ulang, notifikasi):
        self.nomor = nomor
        self.nama = nama
        self.deskripsi = deskripsi
        self.hari = hari
        self.jam = jam  # teks "HH:MM"
        self.ulang = ulang
        self.notifikasi = notifikasi
        self.selesai = False

    def ada_pada(self, hari):
        return self.hari == hari

    def status(self):
        return "Selesai" if self.selesai else "Akan datang"


class KegiatanHarian(Kegiatan):
    """Kegiatan yang muncul setiap hari."""

    def ada_pada(self, hari):
        return True


def buat_kegiatan(nomor, nama, deskripsi, hari, jam, ulang, notifikasi):
    """Memvalidasi input lalu membuat objek kegiatan."""
    nama = nama.strip()
    if not nama:
        raise ValueError("Nama kegiatan tidak boleh kosong.")
    if hari not in HARI or ulang not in ULANG:
        raise ValueError("Pilih hari dan pengulangan.")
    if not jam:
        raise ValueError("Jam kegiatan harus diisi.")
    jenis = KegiatanHarian if ulang == "Harian" else Kegiatan
    return jenis(nomor, nama, deskripsi.strip(), hari, jam, ulang, notifikasi)


def nomor_baru(daftar):
    nomor = 1
    for k in daftar:
        nomor = max(nomor, k.nomor + 1)
    return nomor


def cari(daftar, nomor):
    for k in daftar:
        if k.nomor == nomor:
            return k
    return None


def simpan(daftar, nomor, data):
    """Menambah kegiatan (nomor None) atau mengganti yang sudah ada."""
    if nomor is None:
        daftar.append(buat_kegiatan(nomor_baru(daftar), *data))
        return
    lama = cari(daftar, nomor)
    baru = buat_kegiatan(nomor, *data)
    baru.selesai = lama.selesai
    daftar[daftar.index(lama)] = baru


def jadwal(daftar, hari):
    """Kegiatan pada satu hari, diurutkan menurut jam."""
    hasil = [k for k in daftar if k.ada_pada(hari)]
    return sorted(hasil, key=lambda k: k.jam)


def hitung_selesai(daftar, indeks=0):
    """Rekursif: menghitung kegiatan yang sudah selesai."""
    if indeks == len(daftar):
        return 0
    return int(daftar[indeks].selesai) + hitung_selesai(daftar, indeks + 1)


def salam(jam):
    if jam < 11:
        return "Selamat pagi"
    elif jam < 15:
        return "Selamat siang"
    elif jam < 18:
        return "Selamat sore"
    return "Selamat malam"
