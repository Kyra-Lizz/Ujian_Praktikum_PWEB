import secrets
from datetime import date

import pymysql
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from config import DB_CONFIG

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
JENIS = ("pemasukan", "pengeluaran")


def query(sql, params=(), one=False):
    conn = pymysql.connect(**DB_CONFIG, charset="utf8mb4", autocommit=True,
                           cursorclass=pymysql.cursors.DictCursor)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone() if one else cur.fetchall()
    finally:
        conn.close()


@app.template_filter("rupiah")
def rupiah(nilai):
    teks = f"{abs(int(nilai or 0)):,}".replace(",", ".")
    return ("-" if (nilai or 0) < 0 else "") + "Rp" + teks


@app.context_processor
def token():
    session.setdefault("token", secrets.token_hex(16))
    return {"token": session["token"]}


@app.before_request
def cek_token():
    if request.method == "POST" and request.form.get("token") != session.get("token"):
        abort(400)


def ambil_filter():
    """Menyusun kondisi WHERE dari pencarian dan filter di URL."""
    f = {k: request.args.get(k, "").strip() for k in ("cari", "jenis", "kategori", "dari", "sampai")}
    syarat, nilai = ["1=1"], []
    if f["cari"]:
        syarat.append("t.keterangan LIKE %s")
        nilai.append(f"%{f['cari']}%")
    for kunci, kondisi in (("jenis", "k.jenis = %s"), ("kategori", "k.id = %s"),
                           ("dari", "t.tanggal >= %s"), ("sampai", "t.tanggal <= %s")):
        if f[kunci]:
            syarat.append(kondisi)
            nilai.append(f[kunci])
    return f, " AND ".join(syarat), nilai


DASAR = "FROM transaksi t JOIN kategori k ON k.id = t.kategori_id"


def daftar(where="1=1", nilai=(), batas=""):
    return query(f"SELECT t.*, k.nama, k.jenis {DASAR} WHERE {where} "
                 f"ORDER BY t.tanggal DESC, t.id DESC {batas}", nilai)


def ringkasan(where="1=1", nilai=()):
    r = query(f"""SELECT COUNT(*) AS jumlah,
        COALESCE(SUM(IF(k.jenis='pemasukan', t.jumlah, 0)), 0) AS masuk,
        COALESCE(SUM(IF(k.jenis='pengeluaran', t.jumlah, 0)), 0) AS keluar
        {DASAR} WHERE {where}""", nilai, one=True)
    r["saldo"] = r["masuk"] - r["keluar"]
    return r


def grafik(where="1=1", nilai=()):
    baris = query(f"""SELECT DATE_FORMAT(t.tanggal, '%%Y-%%m') AS bulan,
        SUM(IF(k.jenis='pemasukan', t.jumlah, 0)) AS masuk,
        SUM(IF(k.jenis='pengeluaran', t.jumlah, 0)) AS keluar
        {DASAR} WHERE {where} GROUP BY bulan ORDER BY bulan""", tuple(nilai))
    return {"label": [b["bulan"] for b in baris],
            "masuk": [int(b["masuk"]) for b in baris],
            "keluar": [int(b["keluar"]) for b in baris]}


def semua_kategori():
    return query("SELECT * FROM kategori ORDER BY jenis, nama")


@app.route("/")
def dashboard():
    return render_template("dashboard.html", r=ringkasan(), data=daftar(batas="LIMIT 5"), g=grafik())


@app.route("/transaksi")
def transaksi():
    f, where, nilai = ambil_filter()
    return render_template("transaksi.html", data=daftar(where, nilai), f=f, kategori=semua_kategori())


@app.route("/transaksi/tambah", methods=["GET", "POST"])
@app.route("/transaksi/<int:id>/edit", methods=["GET", "POST"])
def form_transaksi(id=None):
    t = {"tanggal": date.today(), "kategori_id": "", "jumlah": "", "keterangan": ""}
    if id:
        t = query("SELECT * FROM transaksi WHERE id=%s", (id,), one=True) or abort(404)
    if request.method == "POST":
        t = request.form
        try:
            tanggal = date.fromisoformat(t["tanggal"])
            jumlah = int(t["jumlah"])
            kategori_id = int(t["kategori_id"])
            keterangan = t["keterangan"].strip()[:255]
            if not 0 < jumlah < 10**15:
                raise ValueError
            if not query("SELECT id FROM kategori WHERE id=%s", (kategori_id,), one=True):
                raise ValueError
        except ValueError:
            flash("Periksa lagi tanggal, kategori, dan jumlah (harus lebih dari 0).", "gagal")
        else:
            isi = (tanggal, kategori_id, jumlah, keterangan)
            if id:
                query("UPDATE transaksi SET tanggal=%s, kategori_id=%s, jumlah=%s, keterangan=%s WHERE id=%s", isi + (id,))
            else:
                query("INSERT INTO transaksi (tanggal, kategori_id, jumlah, keterangan) VALUES (%s,%s,%s,%s)", isi)
            flash("Transaksi tersimpan.", "sukses")
            return redirect(url_for("transaksi"))
    return render_template("form.html", t=t, id=id, kategori=semua_kategori())


@app.post("/transaksi/<int:id>/hapus")
def hapus_transaksi(id):
    query("DELETE FROM transaksi WHERE id=%s", (id,))
    flash("Transaksi dihapus.", "sukses")
    return redirect(url_for("transaksi"))


@app.route("/kategori", methods=["GET", "POST"])
def kategori():
    edit_id = request.args.get("edit", type=int)
    edit = query("SELECT * FROM kategori WHERE id=%s", (edit_id,), one=True) if edit_id else None
    if request.method == "POST":
        nama = request.form.get("nama", "").strip()[:50]
        jenis = request.form.get("jenis")
        dipakai = edit and query("SELECT id FROM transaksi WHERE kategori_id=%s LIMIT 1", (edit_id,), one=True)
        if not nama or jenis not in JENIS:
            flash("Isi nama dan jenis kategori.", "gagal")
        elif dipakai and jenis != edit["jenis"]:
            flash("Jenis tidak bisa diubah karena kategori sudah dipakai.", "gagal")
        else:
            try:
                if edit:
                    query("UPDATE kategori SET nama=%s, jenis=%s WHERE id=%s", (nama, jenis, edit_id))
                else:
                    query("INSERT INTO kategori (nama, jenis) VALUES (%s,%s)", (nama, jenis))
                flash("Kategori tersimpan.", "sukses")
                return redirect(url_for("kategori"))
            except pymysql.IntegrityError:
                flash("Nama kategori sudah ada.", "gagal")
    return render_template("kategori.html", data=semua_kategori(), edit=edit)


@app.post("/kategori/<int:id>/hapus")
def hapus_kategori(id):
    try:
        query("DELETE FROM kategori WHERE id=%s", (id,))
        flash("Kategori dihapus.", "sukses")
    except pymysql.IntegrityError:
        flash("Kategori masih dipakai transaksi, jadi tidak bisa dihapus.", "gagal")
    return redirect(url_for("kategori"))


@app.route("/laporan")
def laporan():
    f, where, nilai = ambil_filter()
    return render_template("laporan.html", f=f, r=ringkasan(where, nilai),
                           data=daftar(where, nilai), g=grafik(where, nilai))


if __name__ == "__main__":
    app.run(debug=True)
