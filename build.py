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


env.globals.update(S=S, purl=purl, media=media, asset_exists=asset_exists, webp_srcset=webp_srcset)

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": S["brand"], "url": S["base_url"],
       "email": S["company"]["email"], "telephone": S["company"]["phone"],
       "address": {"@type": "PostalAddress", "streetAddress": S["company"]["address"], "addressCountry": "TR"},
       "logo": S["base_url"].rstrip("/") + "/assets/icon-192.png", "sameAs": [S["company"]["instagram"]],
       "foundingDate": str(S["company"]["founded_brand"])}
if S.get("company_legal_name"):
    ORG["legalName"] = S["company_legal_name"]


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
                                                org_ld=ld(ORG, site_ld))
    write(home_url(lang), html); urls.append(home_url(lang))
    for i, prod in enumerate(S["products"], 1):
        P = L["products"][prod["key"]]
        html = env.get_template("product.html").render(**common, P=P, prod=prod, idx=i, title=P["title"], desc=P["desc"],
                                                       path=purl(lang, prod["key"]), alts={l: purl(l, prod["key"]) for l in LANGS},
                                                       is_product=True, og_img=P.get("hero_img") or prod.get("img") or None,
                                                       org_ld=ld(ORG, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                                                           {"@type": "ListItem", "position": 1, "name": L["ui"]["crumb_home"], "item": S["base_url"] + home_url(lang)},
                                                           {"@type": "ListItem", "position": 2, "name": L["nav"]["collections"], "item": S["base_url"] + home_url(lang) + "#products"},
                                                           {"@type": "ListItem", "position": 3, "name": P["name"], "item": S["base_url"] + purl(lang, prod["key"])}]}))
        write(purl(lang, prod["key"]), html); urls.append(purl(lang, prod["key"]))

with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    f.write("".join(f"<url><loc>{S['base_url']}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {S['base_url']}/sitemap.xml\n")
print(f"{len(urls)} sayfa → _site/")
