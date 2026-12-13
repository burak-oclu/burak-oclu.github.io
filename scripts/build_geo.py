"""Build discoverability files from canonical published pages; notify IndexNow after deploy."""
import hashlib
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

HOSTS = {"en": "www.burak.ie", "tr": "www.burak.name.tr"}
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
BOT = "BurakAcademicSite-Deployment/1.0"
def sha(data):
    return hashlib.sha256(data).hexdigest()

def key_for(host):
    # IndexNow keys are public domain-ownership challenge files, not credentials.
    return sha(("burak-academic-indexnow-v1:" + host).encode())[:32]

def fetch(url, payload=None):
    headers = {"User-Agent": BOT, "Accept": "*/*"}
    if payload is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    with urlopen(Request(url, data=payload, headers=headers), timeout=15) as response:
        return response.status, response.read()

def build(root):
    for lang, host in HOSTS.items():
        folder = root if lang == "en" else root / "tr"
        origin = "https://" + host
        sitemap = folder / ("sitemap.xml" if lang == "en" else "sitemap-full.xml")
        records = {}
        groups = {"profile": [], "research": [], "tools": [], "guides": [], "notes": []}
        for entry in ET.parse(sitemap).getroot().findall(NS + "url"):
            url = entry.findtext(NS + "loc", "")
            parsed = urlsplit(url)
            if parsed.scheme != "https" or parsed.netloc != host or parsed.query or parsed.fragment:
                continue
            if ".." in parsed.path.split("/"):
                continue
            path = folder / parsed.path.lstrip("/")
            if path.is_dir():
                path = path / "index.html"
            if not path.is_file() or path.suffix != ".html":
                continue
            raw = path.read_bytes()
            doc = BeautifulSoup(raw, "html.parser")
            canonical = doc.select_one('link[rel="canonical"]')
            robots = doc.select_one('meta[name="robots"]')
            if not canonical or canonical.get("href", "").rstrip("/") != url.rstrip("/"):
                continue
            if robots and "noindex" in robots.get("content", "").lower():
                continue
            h1 = doc.select_one("main h1") or doc.find("h1") or doc.title
            if not h1:
                continue
            title = " ".join(h1.get_text(" ", strip=True).split()).replace("[", "(").replace("]", ")")
            if parsed.path.startswith("/tools/"):
                group = "tools"
            elif parsed.path.startswith(("/knowledge/", "/bilgi-merkezi/")):
                group = "guides"
            elif parsed.path.startswith(("/insights/", "/arastirma-notlari/")):
                group = "notes"
            elif parsed.path.startswith(("/research/", "/publications/", "/arastirma/", "/yayinlar/")):
                group = "research"
            else:
                group = "profile"
            groups[group].append((title, url))
            records[url] = sha(raw)
        if not records or origin + "/" not in records:
            raise RuntimeError(f"No canonical homepage in {sitemap}")
        labels = ({"profile":"Academic profile and website", "research":"Research and publications", "tools":"Free online tools", "guides":"Knowledge Hub guides", "notes":"Research notes"} if lang == "en"
                  else {"profile":"Akademik profil ve web sitesi", "research":"Araştırma ve yayınlar", "tools":"Ücretsiz çevrimiçi araçlar", "guides":"Bilgi Merkezi rehberleri", "notes":"Araştırma notları"})
        lines = ["# Burak Öçlü", "", ("> Personal academic website of Burak Öçlü. Research areas include digital marketing, consumer behaviour, business information systems and videoconferencing fatigue." if lang == "en" else "> Burak Öçlü'nün kişisel akademik web sitesi. Araştırma alanları dijital pazarlama, tüketici davranışları, işletme bilgi sistemleri ve video konferans yorgunluğudur."), ""]
        for group, items in groups.items():
            if not items:
                continue
            lines += ["## " + labels[group], ""]
            lines += [f"- [{title}]({url})" for title, url in sorted(items, key=lambda x:x[1])]
            lines.append("")
        other = "tr" if lang == "en" else "en"
        lines += ["## " + ("Other language" if lang == "en" else "Diğer dil"), "", f"- [ {'Türkçe' if lang == 'en' else 'English'} ](https://{HOSTS[other]}/)", ""]
        (folder / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
        key = key_for(host)
        (folder / (key + ".txt")).write_text(key, encoding="utf-8")
        (folder / "geo-index.json").write_text(json.dumps(records, sort_keys=True, separators=(",",":")), encoding="utf-8")
        sitemap_name = "sitemap.xml" if lang == "en" else "sitemap-full.xml"
        (folder / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {origin}/{sitemap_name}\n", encoding="utf-8")
        print(f"{host}: {len(records)} indexable canonical HTML pages; llms.txt, robots.txt and IndexNow key built")

def notify(root, previous):
    failures = []
    for lang, host in HOSTS.items():
        folder = root if lang == "en" else root / "tr"
        origin = "https://" + host
        key = key_for(host)
        current = json.loads((folder / "geo-index.json").read_text())
        old_path = previous / (lang + ".json")
        old = json.loads(old_path.read_text()) if old_path.exists() and old_path.stat().st_size else {}
        changes = sorted(url for url in set(current) | set(old) if current.get(url) != old.get(url))
        if not changes:
            print(f"{host}: no changed canonical URLs")
            continue
        key_url = origin + "/" + key + ".txt"
        # Confirm both the published key and the actual new deployment before sending.
        for attempt in range(12):
            try:
                _, public_key = fetch(key_url)
                _, published = fetch(origin + "/geo-index.json")
                if public_key.decode().strip() == key and json.loads(published) == current:
                    break
            except (OSError, ValueError):
                pass
            if attempt < 11:
                time.sleep(15)
        else:
            failures.append(host + ": new deployment/key not yet publicly verified")
            continue
        try:
            for start in range(0, len(changes), 1000):
                batch = changes[start:start+1000]
                data = json.dumps({"host":host,"key":key,"keyLocation":key_url,"urlList":batch}).encode()
                status, _ = fetch("https://api.indexnow.org/indexnow", data)
                if status not in (200, 202):
                    raise RuntimeError(f"Unexpected IndexNow HTTP {status}")
                print(f"{host}: submitted {len(batch)} changed URLs, HTTP {status}")
        except (OSError, RuntimeError) as error:
            failures.append(f"{host}: {error}")
    if failures:
        raise SystemExit("; ".join(failures))

if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]))
    elif sys.argv[1] == "notify":
        notify(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise SystemExit("Expected build or notify")
