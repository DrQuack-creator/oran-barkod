#!/usr/bin/env python3
"""
football-data.co.uk uzerinden 2010'dan gunumuze 18 ligin mac ve 1X2 oran
verilerini indirir, sikistirir ve data/matches.gz + data/meta.json dosyalarini gunceller.
Harici kutuphane gerektirmez (sadece Python standart kutuphanesi).
"""
import csv
import datetime
import gzip
import io
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

UA = "Mozilla/5.0 (compatible; OranBarkodUpdater/1.0)"

LEAGUES = {
    "E0": "İngiltere Premier Lig",
    "E1": "İngiltere Championship",
    "E2": "İngiltere League One",
    "E3": "İngiltere League Two",
    "T1": "Türkiye Süper Lig",
    "SP1": "İspanya La Liga",
    "SP2": "İspanya Segunda",
    "I1": "İtalya Serie A",
    "I2": "İtalya Serie B",
    "D1": "Almanya Bundesliga",
    "D2": "Almanya 2. Bundesliga",
    "F1": "Fransa Ligue 1",
    "F2": "Fransa Ligue 2",
    "P1": "Portekiz Primeira Liga",
    "N1": "Hollanda Eredivisie",
    "B1": "Belçika Pro League",
    "G1": "Yunanistan Süper Lig",
    "SC0": "İskoçya Premiership",
}

ODDS_KEYS = [
    ("B365H", "B365D", "B365A"),
    ("AvgH", "AvgD", "AvgA"),
    ("PSH", "PSD", "PSA"),
    ("BWH", "BWD", "BWA"),
    ("WHH", "WHD", "WHA"),
    ("IWH", "IWD", "IWA"),
    ("MaxH", "MaxD", "MaxA"),
]


def get_season_codes(start_year=2009):
    now = datetime.datetime.now(datetime.timezone.utc)
    # Yeni sezon genelde Agustos'ta baslar
    latest_start = now.year if now.month >= 7 else now.year - 1
    codes = []
    for y in range(start_year, latest_start + 1):
        codes.append(f"{y % 100:02d}{(y + 1) % 100:02d}")
    return codes


def fetch_csv(season, code):
    url = f"https://www.football-data.co.uk/mmz4281/{season}/{code}.csv"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
            return season, code, raw.decode("utf-8-sig", errors="replace")
    except Exception:
        return season, code, None


def parse_date(s):
    s = (s or "").strip()
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", s)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 1900 if y >= 70 else 2000
        return f"{y:04d}-{mo:02d}-{d:02d}", y
    m2 = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", s)
    if m2:
        y, mo, d = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}", y
    return None, None


def main():
    seasons = get_season_codes(2009)
    tasks = [(s, c) for s in seasons for c in LEAGUES]
    results = []

    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(fetch_csv, s, c) for s, c in tasks]
        for f in as_completed(futs):
            results.append(f.result())

    matches = []
    seen = set()

    for season, code, text in results:
        if not text or "HomeTeam" not in text[:500]:
            continue
        reader = csv.DictReader(io.StringIO(text))
        league_name = LEAGUES[code]
        for row in reader:
            home = (row.get("HomeTeam") or "").strip()
            away = (row.get("AwayTeam") or "").strip()
            if not home or not away:
                continue
            date_str, year = parse_date(row.get("Date"))
            if not date_str or year < 2010:
                continue
            try:
                fthg = int(float(row.get("FTHG", "")))
                ftag = int(float(row.get("FTAG", "")))
            except Exception:
                continue
            try:
                hthg = int(float(row.get("HTHG", "")))
                htag = int(float(row.get("HTAG", "")))
            except Exception:
                hthg, htag = -1, -1

            o1 = oX = o2 = None
            for k1, kX, k2 in ODDS_KEYS:
                try:
                    v1 = float(row.get(k1, "") or 0)
                    vX = float(row.get(kX, "") or 0)
                    v2 = float(row.get(k2, "") or 0)
                    if v1 > 1.0 and vX > 1.0 and v2 > 1.0:
                        o1, oX, o2 = v1, vX, v2
                        break
                except Exception:
                    continue
            if o1 is None:
                continue

            key = (date_str, home, away)
            if key in seen:
                continue
            seen.add(key)
            matches.append((
                date_str, year, league_name, home, away,
                fthg, ftag, hthg, htag,
                int(round(o1 * 100)), int(round(oX * 100)), int(round(o2 * 100))
            ))

    if len(matches) < 10000:
        raise RuntimeError(f"Beklenenden az mac indirildi ({len(matches)}), guncelleme iptal edildi.")

    matches.sort(key=lambda x: x[0], reverse=True)
    league_list = sorted(list({m[2] for m in matches}))
    league_idx = {l: i for i, l in enumerate(league_list)}
    team_list = sorted(list({m[3] for m in matches} | {m[4] for m in matches}))
    team_idx = {t: i for i, t in enumerate(team_list)}

    cols = {
        "L": league_list,
        "T": team_list,
        "d": [], "l": [], "h": [], "a": [],
        "hg": [], "ag": [], "hhg": [], "hag": [],
        "o1": [], "oX": [], "o2": []
    }
    for date_str, year, lg, h, a, fthg, ftag, hthg, htag, o1, oX, o2 in matches:
        yymmdd = int(date_str[2:4] + date_str[5:7] + date_str[8:10])
        cols["d"].append(yymmdd)
        cols["l"].append(league_idx[lg])
        cols["h"].append(team_idx[h])
        cols["a"].append(team_idx[a])
        cols["hg"].append(fthg)
        cols["ag"].append(ftag)
        cols["hhg"].append(hthg)
        cols["hag"].append(htag)
        cols["o1"].append(o1)
        cols["oX"].append(oX)
        cols["o2"].append(o2)

    os.makedirs("data", exist_ok=True)
    raw_json = json.dumps(cols, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with gzip.open("data/matches.gz", "wb", compresslevel=9) as f:
        f.write(raw_json)

    meta = {
        "count": len(matches),
        "leagues": len(league_list),
        "min_year": min(m[1] for m in matches),
        "max_year": max(m[1] for m in matches),
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
    }
    with open("data/meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"Guncellendi: {meta}")


if __name__ == "__main__":
    main()
