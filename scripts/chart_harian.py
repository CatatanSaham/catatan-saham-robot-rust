"""Tambah candle harian terbaru ke repo data chart (catatan-saham-chart-rust).

Repo ini PUBLIK: skrip tidak menyimpan data dan hanya mencetak jumlah, bukan isi.
Sumber: data/harian/<YYYYMMDD>.json di repo publik Catatan Saham (baris 'rs':
[kode, sebelumnya, open, tinggi, rendah, tutup, volume, ...]).
Hasil: <chart>/shards/recent.json = {tanggal: {kode: [open, tinggi, rendah, tutup, volume, sebelumnya]}}.

Pakai: python chart_harian.py <folder repo chart> [--sumber <folder data repo publik>]
"""
import json, os, sys, urllib.request

BATAS_SHARD = "20261102"  # shard memuat sampai tanggal ini; recent.json mulai sesudahnya
RAW = "https://raw.githubusercontent.com/CatatanSaham/catatan-saham-publik/main/data/"


def ambil(sumber, rel):
    if sumber:
        p = os.path.join(sumber, rel)
        return json.load(open(p, encoding="utf8")) if os.path.exists(p) else None
    try:
        with urllib.request.urlopen(RAW + rel, timeout=60) as r:
            return json.load(r)
    except Exception:
        return None


def baris_rs(j):
    for v in (j.get("daily_files") or {}).values():
        if v and v.get("key") == "rs":
            r = v["rows"]
            return json.loads(r) if isinstance(r, str) else r
    return None


def main():
    chart = os.path.abspath(sys.argv[1])
    sumber = None
    if "--sumber" in sys.argv:
        sumber = os.path.abspath(sys.argv[sys.argv.index("--sumber") + 1])
    f = os.path.join(chart, "shards", "recent.json")
    recent = json.load(open(f, encoding="utf8")) if os.path.exists(f) else {}
    daftar = ambil(sumber, "harian/daftar.json")
    if not daftar:
        print("daftar tanggal tidak terbaca"); sys.exit(1)
    baru = 0
    for d in sorted(daftar.get("tanggal") or []):
        if d <= BATAS_SHARD or d in recent:
            continue
        j = ambil(sumber, f"harian/{d}.json")
        rs = baris_rs(j) if j else None
        if not rs:
            continue
        o = {}
        for x in rs:
            if x and x[0] and (x[5] or 0) > 0:
                o[x[0]] = [x[2] or 0, x[3] or 0, x[4] or 0, x[5], x[6] or 0, x[1] or 0]
        if len(o) < 300:  # data setengah jadi: jangan disimpan
            print(f"{d}: hanya {len(o)} emiten, dilewati")
            continue
        recent[d] = o
        baru += 1
        print(f"{d}: {len(o)} emiten")
    # Open yang diisi robot (open-isi.json), disalin apa adanya bila ada.
    isi = ambil(sumber, "open-isi.json")
    if isi and isi.get("d"):
        json.dump(isi, open(os.path.join(chart, "shards", "open-isi.json"), "w", encoding="utf8"),
                  separators=(",", ":"), ensure_ascii=False)
    json.dump(dict(sorted(recent.items())), open(f, "w", encoding="utf8"), separators=(",", ":"))
    print(f"tanggal baru: {baru}; total tanggal: {len(recent)}")


main()
