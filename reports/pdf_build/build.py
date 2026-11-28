import re, sys, html as H
import markdown
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import charts as C

ROOT = "/home/user/Portfolio_Math-o_g/reports"
SRC = f"{ROOT}/Marché art néoclassique sculptures toiles linge.md"
OUT = f"{ROOT}/pdf_build"

md = open(SRC, encoding="utf-8").read()
lines = md.split("\n")
title = lines[0].lstrip("# ").strip()
body_md = "\n".join(lines[1:])
html = markdown.markdown(body_md, extensions=["tables", "sane_lists"])

# --- French typography: never break between a number and its unit, nor inside « », nor before : ; ! ? ---
NB, NNB = "\u00a0", "\u202f"
UNITS = r"(?:%|€|\$|£|¥|M\$|Md\$|M€|Md€|k€|kg|g|ml|L|mm|cm|m|km|h|min|j|jours|mois|ans|an|semaines|pages|in|µm|°C|ex\.|exemplaires|pièces|annonces|images|fois|heures|couches|M|Md|HT|TTC)"
def typo(t):
    t = re.sub(r"(\d) (?=\d{3}\b)", r"\1" + NB, t)          # 2 000 -> 2 000
    t = re.sub(r"(\d)\s+(" + UNITS + r")(?=[\s.,;:)!?»/]|$)", r"\1" + NB + r"\2", t)
    t = re.sub(r"(\d)\s*[–-]\s*(\d)", lambda m: m.group(1) + "\u2011" + m.group(2) if False else m.group(0), t)
    t = re.sub(r"« ", "«" + NB, t)
    t = re.sub(r" »", NB + "»", t)
    t = re.sub(r" ([:;!?])", NB + r"\1", t)
    t = re.sub(r"(\d[\d\u202f,]*)–(\d)", "\\1\u2060–\u2060\\2", t)   # keep ranges like 70–80 together
    t = re.sub(r"\b(n°|art\.|p\.|Art\.) ", r"\1" + NB, t)
    return t
def typo_html(h):
    parts = re.split(r"(<[^>]+>)", h)
    return "".join(p if p.startswith("<") else typo(p) for p in parts)
html = typo_html(html)

def widen(m):
    t = m.group(0)
    n = t.split("</thead>")[0].count("<th")
    return t.replace("<table>", '<table class="wide">' if n >= 7 else "<table>", 1)
html = re.sub(r"<table>.*?</table>", widen, html, flags=re.S)

# reliability tags
def tag(m):
    w = m.group(1).lower()
    if "estimation" in w:
        cls, t = "t-est", "estimation"
    elif "non vérifi" in w:
        cls, t = "t-nv", "non vérifié"
    else:
        cls, t = "t-res", "résumé de recherche"
    return f'<span class="tag {cls}">{t}</span>'
html = re.sub(r'<em>\(?((?:résumés? de recherche|estimations?|non vérifiée?s?)[^<]{0,0})\)?</em>', tag, html, flags=re.I)
html = html.replace("<blockquote>", '<div class="box verd">').replace("</blockquote>", "</div>")
html = re.sub(r"<table>", '<table>', html)
# right-align numeric-looking cells lightly: leave as is

# ---------- split by headings ----------
parts = re.split(r"(?=<h[23]>)", html)
lead = re.sub(r'<div class="box verd">.*?</div>', "", parts[0], flags=re.S)
sections = parts[1:]

def htext(s):
    m = re.match(r"<h[23]>(.*?)</h[23]>", s, re.S)
    return re.sub("<.*?>", "", m.group(1)) if m else ""

IMG = "img/"
def photo(f, cap, cls=""):
    return f'<figure class="avoid {cls}"><img src="{IMG}{f}"><figcaption>{cap} · Illustration générée par IA (Higgsfield), non contractuelle.</figcaption></figure>'

# insertions at END of the section whose heading starts with key
END = {
 "Trois marchés de tailles": C.fig("Où se trouve l'argent de l'art", "Part des ventes mondiales d'art en 2025 (59,6 Md$, Art Basel/UBS 2026)",
        C.hbars([("États-Unis", 44, ""), ("Royaume-Uni", 18, ""), ("France", 8, ""), ("Reste du monde", 30, "")], unit=" %", maxv=55, label_w=120),
        "Les deux cibles prioritaires de Thierry concentrent plus de 60 % des dépenses mondiales d'art."),
 "Un canon d'une vingtaine": photo("cabinet.jpg", "Le cabinet du Grand Tour : intailles en plâtre encadrées, buste d'empereur, urne et gravure de ruines"),
 "Sûr, prudence, à éviter": C.rights_cards(),
 "Six collections": photo("adam.jpg", "Un salon dans le goût de Robert Adam : la paire de bustes sur la cheminée, le paysage de ruines au mur"),
 "Cinq personas chiffrés": C.persona_cards() + C.fig("Panier par commande selon le persona", "Estimation du rédacteur, en euros (1 £ ≈ 1,15 €)",
        C.hbars([("D. Décorateur (B2B)", 460, "≈ 5 % des commandes", C.INK2), ("B. Amateur américain", 215, "≈ 10 %", C.BL),
                 ("A. Esthète de maison de campagne", 170, "≈ 30 %", C.BR), ("E. Acheteur de cadeau", 63, "≈ 35 %", "#c98a00"),
                 ("C. Jeune « dark academia »", 50, "≈ 20 %", C.VE)], label_w=210, maxv=680, fmt=lambda v: f"≈ {v:g} €"),
        "Panier pondéré par la part des commandes : ≈ 125–130 €."),
 "Cinq matières, cinq perceptions": photo("matieres.jpg", "La même pièce en plâtre, en poudre de marbre et en bronze à froid"),
 "La matrice des prix observés": C.fig("Prix observés par matière, bustes de 15 à 40 cm", "Fourchettes relevées chez les artisans, marques et musées (résumés de recherche ; $, £ et € mélangés, ordre de grandeur)",
        C.range_ladder([("Résine imprimée 3D (Etsy)", 24, 125, C.INK3), ("Marbre reconstitué (marques)", 61, 180, C.BL),
                        ("Bronze à froid", 69, 310, C.BR), ("Plâtre (artisans et musées)", 75, 290, C.VE),
                        ("Bronze véritable (cire perdue)", 450, 650, C.INK2)],
                       0, 600, [0, 100, 200, 300, 400, 500, 600], band=(85, 129, "éditions ouvertes de Thierry")),
        "Bronze véritable : de 450 $ à plus de 5 000 $. Aucun prix de buste en Jesmonite n'a été trouvé."),
 "Panier moyen : environ": C.fig("Repères de panier moyen", "Montant moyen par commande, en euros (conversions approximatives)",
        C.hbars([("Etsy, toutes catégories (2025)", 47, "51 $", C.INK3), ("Accessoires de décoration (Meta)", 61, "66 $", C.INK3),
                 ("Articles pour la maison (Meta)", 120, "130 $", C.INK3), ("Panier pondéré des personas", 128, "estimation", C.BR),
                 ("Avec lots, paires et coffrets", 155, "objectif", C.BR)], label_w=210, maxv=190, fmt=lambda v: f"≈ {v:g} €")),
 "La grille de prix recommandée": C.fig("Prix recommandés par matière, buste de 25–30 cm", "Prix de référence en euros (vente UE) : édition ouverte → édition numérotée",
        C.dumbbell([("Résine imprimée", 69, None, C.INK3), ("Plâtre patiné", 92, 189, C.VE), ("Marbre reconstitué", 99, 179, C.BL),
                    ("Jesmonite", 109, 209, C.INK2), ("Bronze à froid", 119, 229, C.BR)], 50, 250, [50, 100, 150, 200, 250])),
 "Périodes et styles": photo("academia.jpg", "L'esthétique « bibliothèque ancienne » (dark academia) : le buste comme serre-livres"),
 "Le vrai risque de perception": '<div class="grid3">'
        '<div class="stat"><div class="n">86 %</div><div class="l">des consommateurs veulent que l\'usage de l\'IA soit déclaré (YouGov, source secondaire)</div></div>'
        '<div class="stat"><div class="n">22/10/2026</div><div class="l">Etsy impose la déclaration de l\'IA et interdit de la présenter comme « fait main »</div></div>'
        '<div class="stat"><div class="n">↓</div><div class="l">L\'étiquette « conçu par IA » réduit l\'intention d\'achat d\'objets d\'art (étude Springer, 2025)</div></div></div>'
        '<div class="box"><h4>Règle d\'or</h4><p>Déclarer l\'IA honnêtement, sans en faire l\'argument. Montrer ce qui est humain : le dessin, la retouche, le ponçage, la patine, le coulage.</p></div>',
 "Sculptures : verrouillé": C.fig("Sculptures de 20–30 cm : la bande de prix recommandée", "Fourchettes de prix relevées (résumés de recherche, en $ ou €, ordre de grandeur)",
        C.range_ladder([("Imports génériques", 17, 35, C.INK3), ("Déco de masse (Design Toscano…)", 35, 185, C.INK3),
                        ("Répliques muséales (Parastone, Met)", 35, 360, C.BL), ("Patrimoine officiel (Musée Rodin)", 225, 608, C.BL),
                        ("Éditions ouvertes coulées, Thierry", 85, 129, C.BR), ("Éditions numérotées, Thierry", 169, 269, C.BR), ("Pièces uniques / commandes", 350, 600, C.BR)],
                       0, 650, [0, 100, 200, 300, 400, 500, 600], band=(169, 269, "cœur de gamme recommandé"))),
 "Linge de table : les musées": C.fig("Linge de table : où se placer", "Prix relevés pour un lot ou une pièce (résumés de recherche)",
        C.range_ladder([("Torchons de musées", 6, 22, C.INK3), ("Etsy / POD (souvent polyester)", 7, 50, C.INK3),
                        ("Serviettes de musées (lot)", 30, 79, C.BL), ("Lin premium (S&B, Jacquard Français)", 22, 189, C.BL),
                        ("Lot de 4 serviettes lin, Thierry", 79, 99, C.VE), ("Nappe lin, Thierry", 139, 179, C.VE)],
                       0, 200, [0, 50, 100, 150, 200], band=(79, 99, "lot de 4 recommandé"))),
 "Toiles : un vide": C.fig("Toiles : le vide entre la toile plate et la copie peinte", "Prix relevés (résumés de recherche) ; fac-similés muséaux hors échelle (650 $ à 34 000 $)",
        C.range_ladder([("Toile plate grand public", 50, 135, C.INK3), ("« Texturé 3D » d'entrée (Etsy)", 49, 90, C.INK3),
                        ("Copies peintes à la main", 100, 450, C.BL), ("Verus Art (revendeurs)", 460, 700, C.BL),
                        ("Toile 50×70 + cartel, Thierry", 139, 169, C.BL), ("Toile retouchée main numérotée", 229, 290, C.BR)],
                       0, 500, [0, 100, 200, 300, 400, 500], band=(120, 250, "vide de prix à occuper"))),
 "Ce que la concurrence laisse libre": C.fig("Carte de positionnement", "Schéma de synthèse (inférence des chercheurs, pas une mesure)", C.positioning_map()),
 "Domaine public et": C.fig("Puis-je reproduire cette œuvre ?", "Arbre de décision simplifié, à compléter par un juriste pour les cas douteux", C.legal_tree()),
 "Sculptures : un flux": C.fig("De la feuille à la sculpture en neuf étapes", "Le flux de production recommandé", C.workflow()) + photo("process.jpg", "Dessin, impression brute, puis finition marbre : la même pièce à trois étapes"),
 "Toiles : impression à la demande": photo("toile.jpg", "Le relief « coup de pinceau » : ce que l'impression UV texturée ou le gel appliqué à la main doivent rendre visible"),
 "Linge de table : coton ou lin": photo("linge.jpg", "« La table à l'antique » : serviettes et sets en lin imprimés de gravures, buste en centre de table"),
 "Sécurité de l'atelier": photo("atelier.jpg", "Un garage organisé : imprimante, station de lavage, extraction vers l'extérieur, protections à portée de main"),
 "Le tableau de référence": C.fig("Ce que rapporte chaque produit", "Net estimé par pièce après cotisations, frais de plateforme, marketing et réserve casse (estimations)",
        C.hbars([("Pièce unique / commande", 285, "≈ 10 h", C.BR), ("Édition numérotée coulée", 88, "≈ 3 h", C.BR),
                 ("Toile retouchée main 60×80", 88, "≈ 1,5–2 h", C.BL), ("Coffret de 12 intailles", 62, "≈ 2 h", C.BR),
                 ("Toile POD 50×70", 44, "≈ 0,5 h", C.BL), ("Édition ouverte coulée", 38, "≈ 1,5–2,5 h", C.BR),
                 ("Lot 4 serviettes lin", 27, "≈ 0,5 h", C.VE), ("Pièce « Cadeau » 15–20 cm", 25, "≈ 1 h", C.BR),
                 ("Buste en résine imprimée", 22, "≈ 3–4 h, ≈ 6 €/h", C.INK3), ("Torchon", 4, "≈ 0,1 h", C.VE)],
                label_w=190, maxv=340, fmt=lambda v: f"≈ {v:g} €"),
        "Le temps indiqué est celui de Thierry par pièce. Les éditions numérotées et les coffrets d'intailles rapportent environ 30 € par heure ; la résine imprimée vendue telle quelle, environ 6 €."),
 "Une architecture de prix": photo("gamme.jpg", "Trois paliers : Cadeau (19–129 €), Collection (129–290 €), Atelier (279–600 € et plus)"),
 "Volume, carton et casse": C.fig("Le piège du poids volumétrique", "Même buste, deux cartons", C.volumetric()) +
        C.fig("Colissimo International 2026, colis de 2 kg", "Tarifs publics (résumé de recherche), hausse prévue au 1er janvier 2027",
              C.hbars([("UE et Suisse", 22.19, "", C.VE), ("Royaume-Uni", 26.19, "", C.BL), ("États-Unis (zone C)", 53.99, "", C.BR)], label_w=150, maxv=65, fmt=lambda v: f"{v:.2f} €".replace(".", ","))) +
        photo("emballage.jpg", "Double carton, calage sur mesure et certificat : l'emballage fait partie du produit"),
 "Les canaux en 2026": C.fig("Ce que prend chaque canal", "Commission sur une vente (ordre de grandeur, hors abonnements ; résumés de recherche)",
        C.hbars([("Shopify (paiement)", 3, "+ abonnement ≈ 29–39 $/mois", C.VE), ("Faire Direct (vos clients)", 0.4, "0 %", C.VE),
                 ("Etsy (sans pub externe)", 11, "≈ 10–12 %", C.BL), ("Amazon Handmade", 15, "", C.BL), ("Faire (nouveau client)", 15, "+ 10 $", C.BL),
                 ("Etsy avec Offsite Ads", 25, "jusqu'à ≈ 25 %", C.BR), ("Not On The High Street", 25, "+ 199 £ d'entrée", C.BR),
                 ("Saatchi, Artfinder, Singulart", 40, "30–50 %", C.BR)], label_w=190, maxv=55,
                fmt=lambda v: ("0 %" if v < 1 else f"{v:g} %"))),
 "Rôle, mode de production": C.fig("Une marque, trois gammes", "Rôle, mode de production, lancement et part du budget", C.three_lines()),
 "Trois budgets chiffrés": C.fig("Répartition des trois budgets", "Montants en euros (en partie estimés)", C.stacked_budget()),
 "Les scénarios chiffrés": C.fig("Scénario D : d'où viennent les ≈ 2 000 € nets", "Contribution nette mensuelle par type de vente, avant 180 € de frais fixes (estimations)", C.scenario_d(),
        "Les sculptures fournissent ≈ 70 % du revenu net pour ≈ 40 % du chiffre d'affaires."),
 "Le calendrier probable": C.fig("Feuille de route, décembre 2026 → 2028", "Calendrier indicatif par gamme", C.gantt()),
}

HERO = {
 "1.": ("salon.jpg", ""),
 "7.": ("cover.jpg", ""),
}

out = []
chap = 0
for s in sections:
    t = htext(s)
    if s.startswith("<h2>"):
        is_num = re.match(r"\d+\.", t)
        if is_num:
            chap += 1
            num, rest = t.split(".", 1)
            s = re.sub(r"<h2>.*?</h2>", f'<div class="kicker">Chapitre {num}</div><h2>{H.escape(rest.strip())}</h2>', s, count=1, flags=re.S)
            s = f'<section class="chapter">' + s
        else:
            s = f'<section class="chapter">' + s
        for k, (img, cap) in HERO.items():
            if t.startswith(k):
                s = s.replace("</h2>", f'</h2><img class="hero" src="{IMG}{img}">', 1)
        out.append("</section>" if chap > 1 or not is_num else "")
    for k, v in END.items():
        if t.startswith(k):
            s = s + v
    out.append(s)
out.append("</section>")
body = "".join(out)

# Table of contents from h2
toc_items = re.findall(r'<div class="kicker">Chapitre (\d+)</div><h2>(.*?)</h2>', body)
toc = '<div class="toc">' + "".join(f'<div><span class="n">{n}</span><span>{t}</span></div>' for n, t in toc_items) + \
      '<div><span class="n">✓</span><span>Points à vérifier avant de s\'engager</span></div><div><span class="n">✦</span><span>Conclusion</span></div></div>'

summary = f"""
<section>
<div class="kicker">Synthèse</div>
<h2>L'essentiel en une page</h2>
<div class="grid4" style="margin-bottom:5mm">
 <div class="stat"><div class="n">3 500 €</div><div class="l">budget de départ recommandé (fourchette 2 000–5 000 €)</div></div>
 <div class="stat"><div class="n">70–80 %</div><div class="l">du budget pour les sculptures, cœur de la marque</div></div>
 <div class="stat"><div class="n">≈ 125–155 €</div><div class="l">panier moyen visé par commande, lots compris <span class="tag t-est">estimation</span></div></div>
 <div class="stat"><div class="n">≈ 5 800 €</div><div class="l">de CA mensuel pour ≈ 2 100 € nets, en 18 à 36 mois <span class="tag t-est">estimation</span></div></div>
</div>
{C.three_lines()}
{lead}
</section>
<section class="chapter">
<div class="kicker">Sommaire</div>
<h2>Ce que contient ce rapport</h2>
{toc}
<div class="box" style="margin-top:8mm"><h4>Les trois mentions de fiabilité</h4>
<p><span class="tag t-res">résumé de recherche</span> chiffre lu dans un extrait de moteur de recherche, pas sur la page complète ·
<span class="tag t-est">estimation</span> calcul ou ordre de grandeur sans source directe ·
<span class="tag t-nv">non vérifié</span> règle connue, sans source lue pendant la recherche.</p>
<p>Les prix sont des relevés ponctuels (souvent en promotion) à revérifier. Les illustrations ont été générées par IA pour illustrer le propos ; ce ne sont pas des produits existants.</p></div>
</section>
"""

page = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>{H.escape(title)}</title>
<link rel="stylesheet" href="style.css"></head><body>
{summary}
{body}
</body></html>"""
page = typo_html(page)
open(f"{OUT}/body.html", "w", encoding="utf-8").write(page)

cover = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css">
<style>@page{{margin:0}} body{{margin:0}}
.cv{{width:210mm;height:297mm;position:relative;overflow:hidden;background:#15110d}}
.cv img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.92}}
.cv .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,7,.88) 0%,rgba(14,10,7,.45) 38%,rgba(14,10,7,0) 60%,rgba(14,10,7,.75) 100%)}}
.cv .t{{position:absolute;left:18mm;right:18mm;top:22mm;color:#fbf3e6}}
.cv .k{{font:600 8.5pt Inter;letter-spacing:.24em;text-transform:uppercase;color:#e0b27c}}
.cv h1{{font-family:'Cormorant Garamond',serif;color:#fff;font-size:40pt;line-height:1.02;margin:5mm 0 4mm;font-weight:600}}
.cv .s{{font-family:'Cormorant Garamond',serif;font-size:15pt;line-height:1.3;color:#efe3d2;max-width:140mm}}
.cv .b{{position:absolute;left:18mm;right:18mm;bottom:16mm;color:#efe3d2;font-size:9pt;display:flex;justify-content:space-between;border-top:1px solid rgba(239,227,210,.4);padding-top:3mm}}
</style></head><body><div class="cv"><img src="img/adam.jpg"><div class="shade"></div>
<div class="t"><div class="k">Étude de marché · Novembre 2026</div>
<h1>Le Grand Tour,<br>du buste<br>à la table</h1>
<div class="s">Le projet de Thierry : une maison d'objets néoclassiques (1760–1830) vendue au Royaume-Uni, aux États-Unis et en Europe. Sculptures, toiles, linge de table. Cible, panier moyen, prix par matière, concurrence, droit, production, plan de lancement.</div></div>
<div class="b"><span>{H.escape(title)}</span><span>Rapport de recherche</span></div></div></body></html>"""
open(f"{OUT}/cover.html", "w", encoding="utf-8").write(cover)
print("ok", chap, "chapters", len(body) // 1000, "k chars")
