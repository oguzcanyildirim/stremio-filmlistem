#!/usr/bin/env python3
"""Turn lists/izlenecekler.txt into a static Stremio catalog addon under docs/.

Run:  python3 build.py
Anything also listed in lists/izlenenler.txt is left out, so marking a film as
watched only needs one line there.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
POSTER = "https://api.ratingposterdb.com/t0-free-rpdb/imdb/poster-default/{}.jpg"
LINE = re.compile(r"^(?P<name>.+?) \((?P<year>\d{4})\) (?P<rating>[\d.]+)(?P<series>\s+\[dizi\])?\s*\|\s*(?P<id>tt\d+)\s*$")
SECTION = re.compile(r"^#\s*==\s*(?P<code>[a-z0-9-]+):\s*(?P<title>.+?)\s*==\s*$")


def ids(path):
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = LINE.match(line.strip())
        if m:
            out.add(m["id"])
    return out


def sections(path, watched):
    result, current = [], None
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        s = SECTION.match(line)
        if s:
            current = {"code": s["code"], "title": s["title"], "items": []}
            result.append(current)
            continue
        if not line or line.startswith("#"):
            continue
        m = LINE.match(line)
        if not m:
            raise SystemExit(f"{path.name}:{n}: satır okunamadı: {raw!r}")
        if current is None:
            raise SystemExit(f"{path.name}:{n}: bölüm başlığından önce film var")
        if m["id"] in watched:
            continue
        current["items"].append({
            "id": m["id"],
            "type": "series" if m["series"] else "movie",
            "name": m["name"],
            "poster": POSTER.format(m["id"]),
            "releaseInfo": m["year"],
            "imdbRating": m["rating"],
        })
    return result


def main():
    watched = ids(ROOT / "lists" / "izlenenler.txt")
    secs = sections(ROOT / "lists" / "izlenecekler.txt", watched)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "catalog").mkdir(parents=True)
    (OUT / ".nojekyll").write_text("")
    catalogs, total = [], 0
    for sec in secs:
        for typ in ("movie", "series"):
            metas = [i for i in sec["items"] if i["type"] == typ]
            if not metas:
                continue
            cid = sec["code"]
            catalogs.append({"type": typ, "id": cid, "name": sec["title"]})
            d = OUT / "catalog" / typ
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{cid}.json").write_text(json.dumps({"metas": metas}, ensure_ascii=False, indent=1), encoding="utf-8")
            total += len(metas)
    manifest = {
        "id": "io.github.oguzcanyildirim.filmlistem",
        "version": "1.2.0",
        "name": "Film Listem",
        "description": "Kişisel izleme listesi: uzay, zaman yolculuğu, fantastik, savaş, destan, komedi ve cinayet çözme.",
        "resources": ["catalog"],
        "types": sorted({c["type"] for c in catalogs}),
        "catalogs": catalogs,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Film Listem</title>'
        '<p>Stremio eklentisi. Kurmak için: <a href="stremio://oguzcanyildirim.com/stremio-filmlistem/manifest.json">Stremio\'ya ekle</a></p>',
        encoding="utf-8")
    for c in catalogs:
        print(f'{c["type"]:7} {c["id"]:14} {c["name"]}')
    print(f"{len(catalogs)} katalog, {total} yapım, {len(watched)} izlenen dışarıda")


if __name__ == "__main__":
    main()
