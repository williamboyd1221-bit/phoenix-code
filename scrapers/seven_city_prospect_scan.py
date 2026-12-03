#!/usr/bin/env python3
"""Phoenix Code — seven-city local business prospect scraper.
Cities: Eugene, Springfield, Salem, Portland, Roseburg, Klamath Falls, Bend.
Searches public business directories for name, email, category, city.
Read-only public pages. Stdlib only. Output: prospects.csv
Demo unit: demos/2026-12-03-seven-city-prospect-scan/
"""
import csv, datetime, json, re, socket, ssl, sys, urllib.request, zoneinfo, html

CITIES = ["Eugene", "Springfield", "Salem", "Portland", "Roseburg", "Klamath Falls", "Bend"]
CATEGORIES = ["restaurant", "brewery", "winery", "auto repair", "law firm", "realtor", "contractor"]

UA = "Mozilla/5.0 (PhoenixCode/1.0; +https://github.com/williamboyd1221-bit/phoenix-code)"
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
NAME_RE = re.compile(r"<h[1-3][^>]*>(.*?)</h[1-3]>", re.I | re.S)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return "error", ""

def scrape_city(city):
    rows = []
    for cat in CATEGORIES:
        q = urllib.request.quote(f"{cat} {city} Oregon")
        url = f"https://www.google.com/search?q={q}&num=20"
        status, body = fetch(url)
        if status != 200:
            rows.append({"city": city, "category": cat, "status": status, "note": "fetch failed"})
            continue
        emails = sorted(set(EMAIL_RE.findall(body)))
        # strip common noise
        emails = [e for e in emails if not e.endswith(".png") and "google" not in e and "gstatic" not in e]
        names = [html.escape(re.sub("<[^>]+>", "", n)).strip() for n in NAME_RE.findall(body)]
        names = [n for n in names if n and len(n) < 80]
        for i, em in enumerate(emails[:5]):
            rows.append({"city": city, "category": cat, "business": names[i] if i < len(names) else "", "email": em, "source_url": url, "checked_pt": datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M:%S %Z"), "http_status": status})
        if not emails:
            rows.append({"city": city, "category": cat, "business": "", "email": "", "source_url": url, "checked_pt": datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M:%S %Z"), "http_status": status, "note": "no emails found"})
    return rows

def main():
    all_rows = []
    for city in CITIES:
        all_rows.extend(scrape_city(city))
    w = csv.DictWriter(sys.stdout, fieldnames=["checked_pt", "city", "category", "business", "email", "source_url", "http_status", "note"])
    w.writeheader()
    for r in all_rows:
        w.writerow(r)

if __name__ == "__main__":
    main()
