"""Tras el despliegue, indicar la clave pública y las URL absolutas modificadas."""
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

HOST = "persacomercializadora.com"
ROOT = f"https://{HOST}/"
SITE = Path(__file__).resolve().parents[1] / "sitio"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", required=True)
    parser.add_argument("urls", nargs="+")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9-]{8,128}", args.key):
        parser.error("Clave inválida")
    urls = list(dict.fromkeys(args.urls))
    sitemap = ElementTree.parse(SITE / "sitemap.xml")
    allowed = {item.text for item in sitemap.iterfind(".//{*}loc")}
    if len(urls) > 10000 or any(url not in allowed or not url.startswith(ROOT) for url in urls):
        parser.error("Indica hasta 10000 URL del sitemap de PERSA")
    location = f"{ROOT}{args.key}.txt"
    with urlopen(location, timeout=15) as response:
        if response.url != location or response.read(256).decode().strip() != args.key:
            parser.error("La clave publicada no coincide")
    payload = {"host": HOST, "key": args.key, "keyLocation": location, "urlList": urls}
    request = Request("https://api.indexnow.org/indexnow", json.dumps(payload).encode(),
                      {"Content-Type": "application/json; charset=utf-8"})
    with urlopen(request, timeout=20) as response:
        print("Respuesta de IndexNow", response.status, "URL enviadas", len(urls))


if __name__ == "__main__":
    main()
