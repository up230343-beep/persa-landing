"""Genera el sitio estático del catálogo · index.html (productos ya en el HTML), /producto/<slug>.html,
sitemap.xml y robots.txt. Uso: python herramientas/build_sitio.py   (DOMINIO abajo)"""
import json, re, html, unicodedata
from pathlib import Path
DOM = "https://persa.mx"
S = Path(__file__).resolve().parent.parent / "sitio"
WA = "https://wa.me/524491705456?text="
src = (S / "productos.js").read_text(encoding="utf-8"); P = json.loads(src[src.index("=") + 1:].rstrip(";\n"))
PROPIOS = [
 {"n": "Tóner compatible 85A pack de 2 (CE285A)", "t": "toner", "m": "HP", "p": "CE285A", "r": "2,000 páginas c/u", "k": "HP LaserJet P1102w, P1005, P1006, P1505, M1132, M1212, M1217", "f": "img/compatible-85a-real.jpg", "propio": 1, "c": "Negro"},
 {"n": "Tóner compatible TN660", "t": "toner", "m": "Brother", "p": "TN660", "r": "2,600 páginas", "k": "Brother DCP-L2540DW, DCP-L2520DW, HL-L2360DW, HL-L2340DW, MFC-L2700DW, MFC-L2740DW", "f": "img/compatible-tn660.jpg", "propio": 1, "c": "Negro"},
 {"n": "Rollo térmico 80 x 80 mm PCM", "t": "rollo", "m": "", "p": "", "r": "", "k": "impresoras de tickets de 80 mm (punto de venta, comandas)", "f": "img/rollo-80x80.jpg", "med": "80 × 80 mm", "propio": 1, "tag": "ROLLO TÉRMICO"},
 {"n": "Rollo térmico 57 x 40 mm Nextep", "t": "rollo", "m": "", "p": "", "r": "", "k": "terminales bancarias y miniprinters de 58 mm", "f": "img/rollo-57x40.jpg", "med": "57 × 40 mm", "propio": 1, "tag": "ROLLO TÉRMICO"}]
def slug(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70]
e = html.escape
TODOS = PROPIOS + P
for x in TODOS:
    for k in ("n", "r"):
        if x.get(k): x[k] = re.sub(r"(P[aá]gs?|Paginas|Páginas)", "páginas", x[k], flags=re.I)
    x["s"] = slug(x["n"])
def wa(x): return WA + re.sub(r"%20", "%20", __import__("urllib.parse").parse.quote(f"Hola, me interesa {x['n']}{' (' + x['p'] + ')' if x['p'] and x['p'] not in x['n'] else ''}. ¿Qué precio tiene?"))
def card(x, pre=""):
    tag = x.get("tag") or ("COMPATIBLE · GARANTÍA 30 DÍAS" if x.get("propio") else "EN EXISTENCIA")
    kk = ", ".join(x["k"].split(", ")[:4]) if x["k"] else ""
    k = f'<span class="k">Para {e(kk)}</span>' if x["k"] else '<span class="k">Pregúntanos si le queda a tu equipo</span>'
    r = f'<span class="r">Rinde {e(x["r"].lower())}</span>' if x["r"] else ""
    vis = f'<span class="medida">{e(x["med"])}</span>' if x.get("med") else f'<img src="{pre}{x["f"]}" alt="{e(x["n"])}" loading="lazy" width="300" height="300">'
    return (f'<article class="p"><a class="f" href="{pre}producto/{x["s"]}.html">{vis}</a>'
            f'<div class="d"><span class="tag {"persa" if x.get("propio") else ""}">{tag}</span><a href="{pre}producto/{x["s"]}.html"><b>{e(x["n"])}</b></a>{k}{r}'
            f'<a class="wa" href="{wa(x)}">Pregunta el precio</a></div></article>')
NEG = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": DOM + "/#negocio", "name": "PERSA Comercializadora", "url": DOM + "/",
       "telephone": "+52 449 170 5456", "image": DOM + "/img/logo.png", "areaServed": {"@type": "City", "name": "Aguascalientes"},
       "address": {"@type": "PostalAddress", "addressLocality": "Aguascalientes", "addressRegion": "Ags.", "addressCountry": "MX"},
       "description": "Tóner, tinta y rollos térmicos con entrega a domicilio en la ciudad de Aguascalientes, de lunes a domingo."}
(S / "productos.js").write_text("window.PRODUCTOS=" + json.dumps(P, ensure_ascii=False) + ";", encoding="utf-8")
# ---------- index ----------
h = (S / "plantilla.html").read_text(encoding="utf-8")
h = re.sub(r"<title>.*?</title>", "<title>Tóner, tinta y rollos térmicos en Aguascalientes | PERSA</title>", h)
h = h.replace('<link rel="icon"', f'<link rel="canonical" href="{DOM}/">\n<meta property="og:type" content="website"><meta property="og:title" content="Tóner, tinta y rollos térmicos en Aguascalientes | PERSA"><meta property="og:description" content="Pide por WhatsApp. Envío gratis en la ciudad de Aguascalientes, de lunes a domingo, con factura."><meta property="og:image" content="{DOM}/img/portada.jpg"><meta property="og:locale" content="es_MX">\n<script type="application/ld+json">{json.dumps(NEG, ensure_ascii=False)}</script>\n<link rel="icon"', 1)
h = h.replace('<div class="grid" id="propios"></div>', '<div class="grid" id="propios">' + "".join(card(x) for x in PROPIOS) + "</div>")
h = h.replace('<div class="grid" id="grid"></div>', '<div class="grid" id="grid">' + "".join(card(x) for x in P[:24]) + "</div>")
lista = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/producto/{x['s']}.html", "name": x["n"]} for i, x in enumerate(TODOS)]}
h = h.replace("</body>", f'<script type="application/ld+json">{json.dumps(lista, ensure_ascii=False)}</script>\n</body>')
(S / "index.html").write_text(h, encoding="utf-8")
# ---------- fichas ----------
head = h[:h.index("<main")]
head = re.sub(r'<link rel="canonical"[^>]*>', "", head); head = re.sub(r"<meta property=.*?\n", "", head); head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', "", head, flags=re.S)
head = head.replace('href="estilos.css"', 'href="../estilos.css"').replace('src="img/', 'src="../img/').replace('href="img/', 'href="../img/').replace('href="./"', 'href="../"').replace('href="aviso', 'href="../aviso')
head = re.sub(r'<nav class="menu".*?</nav>', "", head, flags=re.S)
head = re.sub(r'<section class="hero">.*?</section>', "", head, flags=re.S)
head = head.replace('<form class="buscar" id="fb" role="search">', '<form class="buscar" role="search" action="../index.html">').replace('id="q" type="search"', 'name="q" type="search"')
pie = h[h.index("<footer"):h.index("<script src=")].replace('href="aviso', 'href="../aviso')
(S / "producto").mkdir(exist_ok=True)
CSSF = ".ficha{display:grid;gap:24px;background:#fff;border-radius:16px;padding:20px;margin:24px 0;border:1px solid var(--linea)}.ficha img{width:100%;max-width:460px;margin:auto;aspect-ratio:1;object-fit:contain}.ficha h1{font:800 30px/1.1 Outfit,I;margin:8px 0 12px}.ficha dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:16px 0}.ficha dt{color:var(--gris)}.ficha dd{margin:0}.ficha .btn{margin-top:8px}.migas{font-size:15px;color:var(--gris);margin-top:18px}.migas a{text-decoration:underline}@media(min-width:900px){.ficha{grid-template-columns:1fr 1fr;padding:36px}}"
TN = {"toner": "Tóner", "tinta": "Tinta y cartuchos", "rollo": "Rollos térmicos"}
for x in TODOS:
    tit = f"{x['n']} en Aguascalientes | PERSA"
    comp = ", ".join(x["k"].split(", ")[:3]) if x["k"] else ""
    desc = f"{x['n']}" + (f", para {comp}" if comp else "") + ". Envío gratis en Aguascalientes. Pide por WhatsApp."
    if len(desc) > 158: desc = f"{x['n']}. Envío gratis en Aguascalientes, de lunes a domingo. Pide por WhatsApp."
    prod = {"@context": "https://schema.org", "@type": "Product", "name": x["n"], "image": f"{DOM}/{x['f']}", "description": desc,
            **({"brand": {"@type": "Brand", "name": x["m"]}} if x["m"] and not x.get("propio") else {}), **({"mpn": x["p"]} if x["p"] else {})}
    dl = "".join(f"<dt>{a}</dt><dd>{e(b)}</dd>" for a, b in [("Marca", x["m"] if not x.get("propio") else "Compatible PERSA"), ("Número de parte", x["p"]), ("Color", x.get("c", "")), ("Rendimiento", x["r"]), ("Compatible con", x["k"])] if b)
    body = (f'<main class="w wrap"><nav class="migas"><a href="../">Inicio</a> › {TN.get(x["t"], "")} › {e(x["n"])}</nav>'
            f'<section class="ficha">' + (f'<div class="medida grande">{e(x["med"])}</div>' if x.get("med") else f'<img src="../{x["f"]}" alt="{e(x["n"])}" width="460" height="460">') + f'<div><span class="tag {"persa" if x.get("propio") else ""}">{"COMPATIBLE PERSA" if x.get("propio") else "EN EXISTENCIA EN AGUASCALIENTES"}</span>'
            f'<h1>{e(x["n"])}</h1><p>Envío gratis en la ciudad de Aguascalientes, de lunes a domingo, con factura. Pregúntanos el precio y te confirmamos que le queda a tu equipo.</p><dl>{dl}</dl>'
            f'<a class="btn wa" href="{wa(x)}">Pregunta el precio por WhatsApp</a></div></section>'
            f'<h2>También te puede servir</h2><div class="grid">' + "".join(card(y, "../").replace('href="../producto/', 'href="') for y in ([z for z in TODOS if z["t"] == x["t"] and z["m"] == x["m"] and z is not x and z.get("c","") == x.get("c","")] + [z for z in TODOS if z["t"] == x["t"] and z["m"] == x["m"] and z is not x and z.get("c","") != x.get("c","")])[:4]) + "</div></main>")
    hh = re.sub(r"<title>.*?</title>", f"<title>{e(tit)}</title>", head)
    hh = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc[:158])}">', hh)
    hh = hh.replace('<link rel="icon"', f'<link rel="canonical" href="{DOM}/producto/{x["s"]}.html">\n<script type="application/ld+json">{json.dumps(prod, ensure_ascii=False)}</script>\n<style>{CSSF}</style>\n<link rel="icon"', 1)
    hh = hh.replace('<html lang="es" class="js">', '<html lang="es">')
    (S / "producto" / f"{x['s']}.html").write_text(hh + body + pie + "</body></html>", encoding="utf-8")
# ---------- sitemap y robots ----------
urls = [DOM + "/"] + [f"{DOM}/producto/{x['s']}.html" for x in TODOS]
(S / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(S / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n", encoding="utf-8")
print("productos", len(TODOS), "fichas", len(list((S / "producto").glob("*.html"))))
