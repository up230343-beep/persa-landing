"""Genera el sitio estático del catálogo · index.html (productos ya en el HTML), /producto/<slug>.html,
sitemap.xml y robots.txt. Uso: python herramientas/build_sitio.py   (DOMINIO abajo)"""
import json, re, html, math, unicodedata
from pathlib import Path
from datetime import date
from urllib.parse import quote
import xml.etree.ElementTree as ET

GA4_ID = ""
# Contenedor de Google Tag Manager que dio Juan el 21-dic. GA4 se configura dentro del contenedor.
GTM_ID = "GTM-K8XGWTW5"
GOOGLE_VERIFICATION = ""
BING_VERIFICATION = ""
INDEXNOW_KEY = ""

def integraciones():
    tags = [f'<meta name="{name}" content="{html.escape(value)}">'
            for name, value in (("google-site-verification", GOOGLE_VERIFICATION),
                                ("msvalidate.01", BING_VERIFICATION)) if value]
    if GTM_ID:
        if not re.fullmatch(r"GTM-[A-Z0-9]+", GTM_ID):
            raise ValueError("Revisa el ID de Tag Manager")
        tags.append(f"""<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>""")
    if GA4_ID:
        if not re.fullmatch(r"G-[A-Z0-9]+", GA4_ID):
            raise ValueError("Revisa el ID de GA4")
        tags.append(f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', '{GA4_ID}', {{allow_google_signals:false, allow_ad_personalization_signals:false}});
document.addEventListener('click', event => {{
  if (event.target.closest('a[href^="https://wa.me/"]')) gtag('event', 'whatsapp_click');
}});
</script>""")
    return "\n".join(tags)

def canonical(url):
    return (f'<link rel="canonical" href="{url}">\n'
            f'<link rel="alternate" hreflang="es-MX" href="{url}">')

def schema(data):
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{payload}</script>'

DOM = "https://persacomercializadora.com"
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
TN = {"toner": "Tóner", "tinta": "Tinta", "rollo": "Rollos térmicos"}
def valor_precio(x):
    value = x.get("precio")
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0 else None
def precio(x):
    value = valor_precio(x)
    return f"${value:,.2f} MXN" if value is not None else ""
for x in TODOS:
    for k in ("n", "r"):
        if x.get(k): x[k] = re.sub(r"(P[aá]gs?|Paginas|Páginas)", "páginas", x[k], flags=re.I)
    x["s"] = slug(x["n"])
def wa(x): return WA + re.sub(r"%20", "%20", __import__("urllib.parse").parse.quote(f"Hola, me interesa {x['n']}{' (' + x['p'] + ')' if x['p'] and x['p'] not in x['n'] else ''}. ¿Qué precio tiene?"))
def card(x, pre=""):
    tag = x.get("tag") or ("Compatible PERSA" if x.get("propio") and x["t"] == "toner" else TN.get(x["t"], "Producto"))
    kk = ", ".join(x["k"].split(", ")[:4]) if x["k"] else ""
    k = f'<span class="k">Para {e(kk)}</span>' if x["k"] else '<span class="k">Pregúntanos si le queda a tu equipo</span>'
    r = f'<span class="r">Rinde {e(x["r"].lower())}</span>' if x["r"] else ""
    medida = f'<span class="r">Medida {e(x["med"])}</span>' if x.get("med") else ""
    vis = f'<img src="{pre}{x["f"]}" alt="{e(x.get("alt", x["n"]))}" loading="lazy" width="300" height="300">' if x.get("f") else f'<span class="medida">{e(x["med"])}</span>'
    monto = f'<strong class="precio">{precio(x)}</strong>' if precio(x) else ""
    return (f'<article class="p"><a class="f" href="{pre}producto/{x["s"]}.html">{vis}</a>'
            f'<div class="d"><span class="tag {"persa" if x.get("propio") and x["t"] == "toner" else ""}">{e(tag)}</span><a href="{pre}producto/{x["s"]}.html"><b>{e(x["n"])}</b></a>{k}{r}{medida}{monto}'
            f'<a class="wa" href="{wa(x)}">Cotizar por WhatsApp</a></div></article>')
NEG = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": DOM + "/#negocio", "name": "PERSA Comercializadora", "url": DOM + "/",
       "telephone": "+52 449 170 5456", "image": DOM + "/img/logo.png", "areaServed": {"@type": "City", "name": "Aguascalientes"},
       "address": {"@type": "PostalAddress", "addressLocality": "Aguascalientes", "addressRegion": "Ags.", "addressCountry": "MX"},
       "description": "Catálogo de tóner, tinta y rollos térmicos en Aguascalientes.",
       "sameAs": ["https://www.instagram.com/persa.comercializadora/"]}
(S / "productos.js").write_text("window.PRODUCTOS=" + json.dumps(P, ensure_ascii=False) + ";", encoding="utf-8")
# Conservar la fecha anterior cuando el HTML no cambió, incluso en un checkout nuevo.
mapa = S / "sitemap.xml"
fechas = {}
if mapa.exists():
    for entry in ET.parse(mapa).getroot():
        fechas[entry.findtext("{*}loc")] = entry.findtext("{*}lastmod")

def pagina(ruta, contenido, url):
    archivo = S / ruta
    if not archivo.exists() or archivo.read_text(encoding="utf-8") != contenido:
        archivo.write_text(contenido, encoding="utf-8")
        fechas[url] = date.today().isoformat()

# TODO confirmar URL oficiales y horarios antes de agregar sameAs y openingHours.
# ---------- index ----------
h = (S / "plantilla.html").read_text(encoding="utf-8")
h = h.replace("</head>", integraciones() + "</head>")
h = h.replace("__ENLACES__", "".join(
    f'<li><a href="producto/{x["s"]}.html">{e(x["n"])}</a></li>' for x in TODOS))
h = h.replace("const PROPIOS=__PROPIOS__;", "const PROPIOS=" + json.dumps(PROPIOS, ensure_ascii=False) + ";")
h = h.replace('<link rel="icon"', f'<link rel="canonical" href="{DOM}/">\n<meta property="og:type" content="website"><meta property="og:title" content="PERSA Comercializadora · Tóner, tinta y rollos térmicos en Aguascalientes"><meta property="og:description" content="Catálogo de consumibles. Encuentra productos por marca o modelo y cotiza por WhatsApp."><meta property="og:image" content="{DOM}/img/portada.jpg"><meta property="og:locale" content="es_MX">\n<script type="application/ld+json">{json.dumps(NEG, ensure_ascii=False)}</script>\n<link rel="icon"', 1)
h = h.replace('<div class="grid" id="propios"></div>', '<div class="grid" id="propios">' + "".join(card(x) for x in PROPIOS) + "</div>")
h = h.replace('<div class="grid" id="grid"></div>', '<div class="grid" id="grid">' + "".join(card(x) for x in TODOS[:24]) + "</div>")
lista = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/producto/{x['s']}.html", "name": x["n"]} for i, x in enumerate(TODOS)]}
h = h.replace("</body>", f'<script type="application/ld+json">{json.dumps(lista, ensure_ascii=False)}</script>\n</body>')
# Las preguntas se extraen del texto visible para mantener una sola fuente.
faq = h.split('id="preguntas">', 1)[1].split("</section>", 1)[0]
pares = re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", faq, re.S)
if not pares or len(pares) != faq.count("<details"):
    raise ValueError("Revisar el formato de las preguntas frecuentes")

def texto(fragmento):
    return html.unescape(re.sub(r"<[^>]+>", "", fragmento)).strip()

preguntas = {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": texto(q),
                             "acceptedAnswer": {"@type": "Answer", "text": texto(a)}}
                            for q, a in pares]}
h = h.replace("</body>", schema(preguntas) + "</body>")
h = h.replace(f'<link rel="canonical" href="{DOM}/">', canonical(DOM + "/"))
pagina("index.html", h, DOM + "/")
# ---------- fichas ----------
head = h[:h.index("<main")]
head = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>', "", head); head = re.sub(r"<meta property=.*?\n", "", head); head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', "", head, flags=re.S)
head = head.replace('href="estilos.css"', 'href="../estilos.css"').replace('src="img/', 'src="../img/').replace('href="img/', 'href="../img/').replace('href="./"', 'href="../"').replace('href="aviso', 'href="../aviso')
head = re.sub(r'<nav class="menu".*?</nav>', "", head, flags=re.S)
head = re.sub(r'<nav class="subnav".*?</nav>', "", head, flags=re.S)
head = re.sub(r'<section class="hero"[^>]*>.*?</section>', "", head, flags=re.S)
head = head.replace('<form class="buscar" id="fb" role="search">', '<form class="buscar" role="search" action="../index.html">').replace('id="q" type="search"', 'name="q" type="search"')
pie = h[h.index("<footer"):h.index("<script src=")].replace('href="aviso', 'href="../aviso')
(S / "producto").mkdir(exist_ok=True)
CSSF = ".ficha{display:grid;gap:24px;background:#fff;border-radius:16px;padding:20px;margin:24px 0;border:1px solid var(--linea)}.ficha img{width:100%;max-width:460px;margin:auto;aspect-ratio:1;object-fit:contain}.ficha h1{font:700 30px/1.1 Figtree,system-ui,sans-serif;margin:8px 0 12px}.ficha dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:16px 0}.ficha dt{color:var(--gris)}.ficha dd{margin:0}.ficha .btn{margin-top:8px}.migas{font-size:15px;color:var(--gris);margin-top:18px}.migas a{text-decoration:underline}@media(min-width:900px){.ficha{grid-template-columns:1fr 1fr;padding:36px}}"
GUIA = "rollos-termicos-aguascalientes.html"
url_guia = f"{DOM}/{GUIA}"
titulo_guia = "Rollos térmicos en Aguascalientes"
# Precios con IVA de la imagen de precios (06-dic, cobrados igual el 21-dic). Sin availability para no prometer existencias.
PRECIOS_ROLLOS = [("80x80", "Caja de 50 rollos", "1399"), ("80x80", "Paquete de 10 rollos", "299"),
                  ("57x40", "100 rollos", "749"), ("57x40", "Paquete de 10 rollos", "89")]
# El paquete de 6 se anuncia en redes y se vende igual (23-dic). Solo va en su ficha, la guía conserva los precios de su imagen.
PRECIOS_FICHA = PRECIOS_ROLLOS + [("80x80", "Paquete de 6 rollos", "189")]
def presentaciones(x):
    medida = x.get("med", "").replace(" mm", "").replace(" × ", "x")
    return sorted(((pres, int(v)) for m, pres, v in PRECIOS_FICHA if m == medida), key=lambda par: par[1])
for x in TODOS:
    tit = f"{x['n']} en Aguascalientes | PERSA Comercializadora"
    comp = ", ".join(x["k"].split(", ")[:3]) if x["k"] else ""
    desc = f"{x['n']}" + (f", compatible con {comp}" if comp else "") + ". Consulta detalles y cotiza por WhatsApp."
    if len(desc) > 158: desc = f"{x['n']}. Consulta detalles y cotiza por WhatsApp."
    pres = presentaciones(x)
    if pres:
        desc = f"{x['n']}. {pres[0][0]} en ${pres[0][1]:,} y {pres[-1][0].lower()} en ${pres[-1][1]:,}, con IVA. Pide por WhatsApp en Aguascalientes."
    prod = {"@context": "https://schema.org", "@type": "Product", "name": x["n"], "image": f"{DOM}/{x['f']}", "description": desc,
            **({"brand": {"@type": "Brand", "name": x["m"]}} if x["m"] and not x.get("propio") else {}), **({"mpn": x["p"]} if x["p"] else {}),
            **({"offers": {"@type": "Offer", "price": valor_precio(x), "priceCurrency": "MXN"}} if valor_precio(x) is not None else {})}
    url = f"{DOM}/producto/{x['s']}.html"
    prod["url"] = url
    if not x.get("f"):
        prod.pop("image", None)
    if pres:
        prod["offers"] = [{"@type": "Offer", "name": p, "price": str(v), "priceCurrency": "MXN", "url": url,
                           "seller": {"@id": DOM + "/#negocio"}} for p, v in pres]
    # Google marca error en un Product sin offers, review ni aggregateRating. Sin precio se describe solo la página.
    if "offers" not in prod:
        prod = {"@context": "https://schema.org", "@type": "WebPage", "name": x["n"], "description": desc,
                "url": url, "inLanguage": "es-MX", **({"image": prod["image"]} if "image" in prod else {})}
    migas = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Catálogo", "item": DOM + "/"},
                 {"@type": "ListItem", "position": 2, "name": x["n"], "item": url}]}
    marca = "Compatible PERSA" if x.get("propio") and x["t"] == "toner" else x["m"]
    dl = "".join(f"<dt>{a}</dt><dd>{e(b)}</dd>" for a, b in [("Marca", marca), ("Número de parte", x["p"]), ("Color", x.get("c", "")), ("Rendimiento", x["r"]), ("Medida", x.get("med", "")), ("Compatible con", x["k"])] if b)
    monto = f'<p class="precio">{precio(x)}</p>' if precio(x) else ""
    pedir = f'<a class="btn wa" href="{wa(x)}">Cotizar por WhatsApp</a>'
    if pres:
        monto = ('<table class="tabla-precios"><thead><tr><th>Presentación</th><th>Precio con IVA</th></tr></thead><tbody>'
                 + "".join(f"<tr><td>{e(p)}</td><td>${v:,}</td></tr>" for p, v in pres) + "</tbody></table>")
        pedir = f'<a class="btn wa" href="{WA + quote("Hola, quiero pedir " + x["n"] + ".")}">Pedir por WhatsApp</a>'
    imagen = f'<img src="../{x["f"]}" alt="{e(x["n"])}" width="460" height="460">' if x.get("f") else f'<div class="medida grande">{e(x["med"])}</div>'
    body = (f'<main class="w wrap" id="catalogo"><nav class="migas"><a href="../">Catálogo</a> › {e(x["n"])}</nav>'
            f'<section class="ficha">{imagen}<div><span class="tag {"persa" if x.get("propio") and x["t"] == "toner" else ""}">{e(x.get("tag") or ("Compatible PERSA" if x.get("propio") and x["t"] == "toner" else TN.get(x["t"], "Producto")))}</span>'
            f'<h1>{e(x["n"])}</h1>{monto}<dl>{dl}</dl>'
            f'{pedir}</div></section></main>')
    if x["t"] == "rollo":
        enlace = f'<p class="migas"><a href="../{GUIA}">Cómo elegir entre rollos de 57x40 y 80x80 mm</a></p>'
        body = body.replace("</div></section>", enlace + "</div></section>")
    hh = re.sub(r"<title>.*?</title>", f"<title>{e(tit)}</title>", head)
    hh = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc[:158])}">', hh)
    hh = hh.replace('<link rel="icon"', f'{canonical(url)}\n{schema(prod)}\n{schema(migas)}\n<style>{CSSF}</style>\n<link rel="icon"', 1)
    pagina(f"producto/{x['s']}.html", hh + body + pie + "</body></html>", url)

# ---------- guía de rollos ----------
tabla_precios = "".join(f"<tr><td>{m} mm</td><td>{e(pres)}</td><td>${int(v):,}</td></tr>" for m, pres, v in PRECIOS_ROLLOS)
productos_guia = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "item": {
        "@type": "Product", "name": f"Rollo térmico {m} mm · {pres.lower()}", "category": "Rollos térmicos",
        "image": f"{DOM}/img/rollo-{m}.jpg",
        "offers": {"@type": "Offer", "price": v, "priceCurrency": "MXN", "url": url_guia,
                   "seller": {"@id": DOM + "/#negocio"}}}}
    for i, (m, pres, v) in enumerate(PRECIOS_ROLLOS)]}
pagina_guia = {"@context": "https://schema.org", "@type": "WebPage", "name": titulo_guia, "url": url_guia,
               "inLanguage": "es-MX", "dateModified": "2026-12-22", "about": {"@id": DOM + "/#negocio"}}

# Juan 21-dic · en las tarjetas van las mismas fotos de las fichas, no fotos nuevas
tarjetas = [card(rollo) for rollo in PROPIOS if rollo["t"] == "rollo"]

faq_rollos = [
    ("¿Cómo mido un rollo si ya no tengo la etiqueta?",
     "Mide el ancho del papel de un borde al otro. Para conocer el diámetro exterior, mide de lado a lado por el centro de un rollo nuevo. Si el rollo ya está usado, consulta el diámetro máximo en el manual del equipo."),
    ("¿Todos los rollos de 57 mm caben en mi terminal?",
     "No siempre. Aunque el ancho coincida, el rollo puede ser demasiado grande para el compartimento. Para usar uno de 57x40 mm, revisa que tu terminal admita 40 mm de diámetro exterior."),
    ("¿Entregan rollos los domingos?",
     "Sí, entregamos a domicilio de lunes a domingo en la ciudad de Aguascalientes. Por WhatsApp acordamos la entrega contigo."),
    ("¿Puedo pedir factura por mis rollos?",
     "Sí, emitimos factura CFDI. Solicítala por WhatsApp al hacer tu pedido."),
]
faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq_rollos)
faq_datos = {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                            for q, a in faq_rollos]}
migas_guia = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Catálogo", "item": DOM + "/"},
    {"@type": "ListItem", "position": 2, "name": titulo_guia, "item": url_guia}]}
descripcion = "Elige rollos térmicos de 57x40 u 80x80 mm para tu terminal o miniprinter. Pide por WhatsApp con entrega a domicilio en Aguascalientes y factura CFDI."
cabecera = head.replace("../", "./")
cabecera = re.sub(r"<title>.*?</title>", f"<title>{titulo_guia} | PERSA Comercializadora</title>", cabecera)
cabecera = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{descripcion}">', cabecera)
og = (f'<meta property="og:type" content="website"><meta property="og:title" content="{titulo_guia} | PERSA">'
      f'<meta property="og:description" content="{descripcion}"><meta property="og:image" content="{DOM}/img/precios-rollos.jpg">'
      f'<meta property="og:url" content="{url_guia}"><meta property="og:locale" content="es_MX"><meta name="twitter:card" content="summary_large_image">')
cabecera = cabecera.replace("</head>", canonical(url_guia) + og + schema(NEG) + schema(pagina_guia) + schema(productos_guia)
                            + schema(migas_guia) + schema(faq_datos) + "</head>")
pedido = WA + quote("Hola, quiero pedir rollos térmicos. ¿Me ayudan a confirmar la medida para mi equipo?")
guia = f"""
<main class="w wrap guia-rollos" id="catalogo">
<nav class="migas"><a href="./">Catálogo</a> › {titulo_guia}</nav>
<section class="catalogo-intro">
<h1>{titulo_guia}</h1>
<p>En PERSA vendemos rollos térmicos de 57x40 y 80x80 mm para terminales de cobro y miniprinters de punto de venta. Entregamos a domicilio de lunes a domingo en la ciudad de Aguascalientes y emitimos factura CFDI. Haz tu pedido por WhatsApp al 449 170 5456.</p>
<a class="btn wa" href="{pedido}">Pedir rollos por WhatsApp</a>
<img class="precios-rollos" src="img/precios-rollos.jpg" alt="Precios de rollos térmicos con IVA. 80x80 caja de 50 rollos 1,399 pesos, 80x80 paquete de 10 a 299 pesos, 57x40 100 rollos a 749 pesos y 57x40 paquete de 10 a 89 pesos" width="1080" height="1080" fetchpriority="high">
</section>
<section class="faq">
<h2>¿Qué medida necesito, 57x40 u 80x80?</h2>
<p>Revisa la etiqueta del rollo anterior o el manual de tu equipo. El primer número indica el ancho del papel y el segundo, el diámetro exterior del rollo. Ambos se expresan en milímetros.</p>
<p><strong>57x40 mm</strong> suele ser la medida de las terminales bancarias y miniprinters portátiles.</p>
<p><strong>80x80 mm</strong> suele usarse en impresoras de tickets de mostrador.</p>
<p>Compara las dos medidas con las que admite tu terminal o impresora. Si tienes dudas, mándanos por WhatsApp una foto donde se vea el modelo de tu equipo.</p>
<div class="grid">{''.join(tarjetas)}</div>
</section>
<section class="faq"><h2>Precios</h2>
<table class="tabla-precios"><thead><tr><th>Medida</th><th>Presentación</th><th>Precio con IVA</th></tr></thead><tbody>{tabla_precios}</tbody></table>
</section>
<section class="faq"><h2>Cómo pedir y entrega</h2>
<p>Escríbenos por WhatsApp al 449 170 5456 con la medida, la cantidad de rollos y tu colonia. Acordamos contigo la entrega a domicilio de lunes a domingo en la ciudad de Aguascalientes. Si necesitas factura CFDI, avísanos al hacer el pedido.</p></section>
<section class="faq"><h2>Preguntas frecuentes</h2>{faq_html}</section>
<p class="actualizado">Actualizado el 22 de diciembre de 2026</p>
</main>"""
pagina(GUIA, cabecera + guia + pie.replace("../", "./") + "</body></html>", url_guia)

# ---------- sitemap y robots ----------
urls = [DOM + "/", url_guia] + [f"{DOM}/producto/{x['s']}.html" for x in TODOS]
def lastmod(url):
    return f"<lastmod>{fechas[url]}</lastmod>" if fechas.get(url) else ""

mapa.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc>{lastmod(u)}</url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
bots = ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Claude-SearchBot",
        "Claude-User", "Googlebot", "Bingbot", "*"]
robots = "".join(f"User-agent: {bot}\nAllow: /\n\n" for bot in bots)
(S / "robots.txt").write_text(robots + f"Sitemap: {DOM}/sitemap.xml\n", encoding="utf-8")
print("productos", len(TODOS), "fichas", len(list((S / "producto").glob("*.html"))))

(S / "404.html").write_text("""<!doctype html>
<html lang="es-MX"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Página no encontrada | PERSA Comercializadora</title>
<link rel="stylesheet" href="/estilos.css"></head>
<body><main class="w wrap"><section class="catalogo-intro">
<p class="eyebrow">PERSA Comercializadora · 404</p>
<h1>No encontramos esta página</h1>
<p>Busca tu consumible en el catálogo o mándanos el modelo por WhatsApp.</p>
<p><a class="btn" href="/">Volver al catálogo</a></p>
<p><a class="wa" href="https://wa.me/524491705456">Cotizar por WhatsApp</a></p>
</section></main></body></html>
""", encoding="utf-8")

llms = f"""# PERSA Comercializadora

> Proveedor de consumibles de impresión para negocios y oficinas en la ciudad de Aguascalientes, Ags., México. Sin local · venta por WhatsApp y entrega en el negocio de lunes a domingo.

- Productos · rollos térmicos 80x80 mm (caja de 50 y paquetes) y 57x40 mm (paquetes de 10 y de 100), tóner compatible HP y Brother con garantía de 30 días, tóner y tinta originales bajo pedido.
- Clientes · restaurantes, bares, tiendas, gasolineras, oficinas y despachos.
- Zona · ciudad de Aguascalientes, envío gratis dentro de la ciudad.
- Factura · CFDI.
- Facebook · Persa Comercializadora · Instagram · @persa.comercializadora

## Páginas
- [WhatsApp +52 449 170 5456](https://wa.me/524491705456)
- [Catálogo de consumibles]({DOM}/)
- [{titulo_guia}]({url_guia})
- [Preguntas frecuentes]({DOM}/#preguntas)
"""
for x in PROPIOS:
    llms += f"- [{x['n']}]({DOM}/producto/{x['s']}.html)\n"
(S / "llms.txt").write_text(llms, encoding="utf-8")

# La clave de IndexNow es pública. Nunca sobrescribir otro archivo de verificación.
if INDEXNOW_KEY:
    if not re.fullmatch(r"[a-zA-Z0-9-]{8,128}", INDEXNOW_KEY):
        raise ValueError("Clave IndexNow inválida")
    keyfile = S / f"{INDEXNOW_KEY}.txt"
    if keyfile.exists() and keyfile.read_text(encoding="utf-8").strip() != INDEXNOW_KEY:
        raise FileExistsError(keyfile)
    keyfile.write_text(INDEXNOW_KEY, encoding="utf-8")
