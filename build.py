"""Berke Tekstil · content/*.yml + src/templates → _site/"""
import json, os, shutil
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
S = yaml.safe_load(open(os.path.join(ROOT, "content", "site.yml"), encoding="utf-8"))
LANGS = {l: yaml.safe_load(open(os.path.join(ROOT, "content", f"{l}.yml"), encoding="utf-8")) for l in S["languages"]}
S["base_url"] = S["base_url"].rstrip("/")
# yalnızca yerel test için: FORM_ENDPOINT=http://localhost:8766/submit python3 build.py
if os.environ.get("FORM_ENDPOINT"):
    S["form_endpoint"] = os.environ["FORM_ENDPOINT"]


def home_url(lang):
    return "/" if lang == "tr" else f"/{lang}/"


def purl(lang, key):
    return home_url(lang) + LANGS[lang]["products"][key]["slug"] + "/"


def page_url(lang, key):
    return home_url(lang) + LANGS[lang]["pages"][key]["slug"] + "/"


def link(lang, target):
    """'#anchor' → homepage anchor; a page key → that page's URL."""
    if target.startswith("#"):
        return home_url(lang) + target
    return page_url(lang, target)


env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "src", "templates")), autoescape=select_autoescape(default=True))
def media(name):
    if not name:
        return None
    for ext, kind in (("mp4", "video"), ("jpg", "image")):
        if os.path.exists(os.path.join(ROOT, "assets", "media", f"{name}.{ext}")):
            poster = f"{name}-poster.jpg" if kind == "video" and os.path.exists(os.path.join(ROOT, "assets", "media", f"{name}-poster.jpg")) else None
            return {"kind": kind, "src": f"{name}.{ext}", "poster": poster}
    return None


_VAR = os.path.join(ROOT, "assets", "media", "variants.json")
VARIANTS = json.load(open(_VAR)) if os.path.exists(_VAR) else {}


def webp_srcset(rel):
    """'/assets/x-800.webp 800w, …' for a source listed in variants.json; '' otherwise."""
    v = VARIANTS.get(rel)
    return ", ".join(f"/assets/{f} {w}w" for f, w in v["webp"] if os.path.isfile(os.path.join(ROOT, "assets", f))) if v else ""


def asset_exists(rel):
    return bool(rel) and os.path.isfile(os.path.join(ROOT, "assets", rel))


env.globals.update(S=S, purl=purl, page_url=page_url, link=link, media=media, asset_exists=asset_exists, webp_srcset=webp_srcset)

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": S["brand"], "url": S["base_url"],
       "email": S["company"]["email"], "telephone": S["company"]["phone"],
       "address": {"@type": "PostalAddress", "streetAddress": S["company"]["address"], "addressCountry": "TR"},
       "logo": S["base_url"].rstrip("/") + "/assets/icon-192.png", "sameAs": [S["company"]["instagram"]],
       "foundingDate": str(S["company"]["founded_brand"]),
       "email": S["company"]["email"], "telephone": S["company"]["phone"].replace(" ", ""),
       "address": {"@type": "PostalAddress", "streetAddress": "Akçeşme Mah. 2608 Sk. No:5", "addressLocality": "Merkezefendi",
                   "addressRegion": "Denizli", "addressCountry": "TR"},
       "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "telephone": S["company"]["phone"].replace(" ", ""),
                         "email": S["company"]["email"], "availableLanguage": ["Turkish", "English"]}]}
if S.get("company_legal_name"):
    ORG["legalName"] = S["company_legal_name"]


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def crumbs(lang, L, trail):
    items = [{"@type": "ListItem", "position": 1, "name": L["ui"]["crumb_home"], "item": S["base_url"] + home_url(lang)}]
    for i, (name, url) in enumerate(trail, 2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": S["base_url"] + url})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def ld(*objs):
    return json.dumps(list(objs) if len(objs) > 1 else objs[0], ensure_ascii=False).replace("</", "<\\/")


def write(path, html):
    fp = os.path.join(OUT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(html)


shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
shutil.copy(os.path.join(ROOT, "assets", "favicon.ico"), os.path.join(OUT, "favicon.ico"))
urls = []
for lang, L in LANGS.items():
    common = dict(lang=lang, L=L, home=home_url(lang))
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": S["brand"], "url": S["base_url"] + home_url(lang), "inLanguage": lang}
    needs = "[]"
    html = env.get_template("home.html").render(**common, title=L["meta"]["home_title"], desc=L["meta"]["home_desc"],
                                                path=home_url(lang), alts={l: home_url(l) for l in LANGS},
                                                is_product=False, needs_json=needs, og_img=None,
                                                org_ld=ld(ORG, site_ld, faq_ld(L["faq"]["items"])))
    write(home_url(lang), html); urls.append(("home", None))
    for i, prod in enumerate(S["products"], 1):
        P = L["products"][prod["key"]]
        html = env.get_template("product.html").render(**common, P=P, prod=prod, idx=i, title=P["title"], desc=P["desc"],
                                                       path=purl(lang, prod["key"]), alts={l: purl(l, prod["key"]) for l in LANGS},
                                                       is_product=True, og_img=P.get("hero_img") or prod.get("img") or None,
                                                       org_ld=ld(ORG, crumbs(lang, L, [(L["nav"]["collections"], home_url(lang) + "#products"),
                                                                                        (P["name"], purl(lang, prod["key"]))])))
        write(purl(lang, prod["key"]), html); urls.append(("product", prod["key"]))
    for key in S.get("pages", []):
        G = L["pages"][key]
        objs = [ORG, crumbs(lang, L, [(G["name"], page_url(lang, key))])]
        if key != "sustainability":
            objs.append({"@context": "https://schema.org", "@type": "Service", "name": G["name"], "serviceType": G["h"], "description": G["desc"],
                         "provider": {"@type": "Organization", "name": S["brand"], "url": S["base_url"]}, "areaServed": ["TR", "EU"],
                         "url": S["base_url"] + page_url(lang, key), "inLanguage": lang})
        if G.get("faq"):
            objs.append(faq_ld(G["faq"]))
        html = env.get_template("page.html").render(**common, G=G, key=key, title=G["title"], desc=G["desc"],
                                                    path=page_url(lang, key), alts={l: page_url(l, key) for l in LANGS},
                                                    is_product=False, og_img=G.get("img"), org_ld=ld(*objs))
        write(page_url(lang, key), html); urls.append(("page", key))

def url_of(kind, key, lang):
    return home_url(lang) if kind == "home" else purl(lang, key) if kind == "product" else page_url(lang, key)


import datetime
today = datetime.date.today().isoformat()
seen, rows = set(), []
for kind, key in urls:
    if (kind, key) in seen:
        continue
    seen.add((kind, key))
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{S["base_url"]}{url_of(kind, key, l)}"/>' for l in LANGS)
    alt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{S["base_url"]}{url_of(kind, key, "en")}"/>'
    for l in LANGS:
        pri = "1.0" if kind == "home" else "0.8" if kind == "product" else "0.7"
        rows.append(f"<url><loc>{S['base_url']}{url_of(kind, key, l)}</loc><lastmod>{today}</lastmod><priority>{pri}</priority>{alt}</url>")
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    f.write("\n".join(rows) + "\n</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {S['base_url']}/sitemap.xml\n")
print(f"{len(urls)} sayfa → _site/")
