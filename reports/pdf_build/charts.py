"""Inline SVG charts and diagrams for the PDF (print, light mode).
Palette validated with the dataviz validator against #fbf8f3:
bronze #b0641f, verdigris #008f7a, blue #3f63b8."""

BR, VE, BL = "#b0641f", "#008f7a", "#3f63b8"
INK, INK2, INK3, RULE, CARD = "#1f1b16", "#5c544a", "#8a8174", "#e4dccf", "#f3ede3"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fig(title, sub, svg, cap=""):
    c = f'<figcaption>{cap}</figcaption>' if cap else ""
    return (f'<figure class="avoid"><div class="fig-title">{title}</div>'
            f'<div class="fig-sub">{sub}</div>{svg}{c}</figure>')


def hbars(rows, unit="", w=640, maxv=None, color=BR, label_w=170, fmt=None, bar_h=18, gap=10):
    """rows: (label, value, note) ; one series, direct-labelled values."""
    maxv = maxv or max(r[1] for r in rows) * 1.15
    h = len(rows) * (bar_h + gap) + 6
    pw = w - label_w - 60
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for i, r in enumerate(rows):
        lab, v = r[0], r[1]
        col = r[3] if len(r) > 3 and r[3] else color
        y = i * (bar_h + gap) + 3
        bw = max(2, v / maxv * pw)
        out.append(f'<text x="{label_w-8}" y="{y+bar_h*0.7}" text-anchor="end" font-size="11" fill="{INK}">{esc(lab)}</text>')
        out.append(f'<rect x="{label_w}" y="{y}" width="{bw:.1f}" height="{bar_h}" rx="3" fill="{col}"/>')
        txt = fmt(v) if fmt else f"{v:g}{unit}"
        note = f'  <tspan fill="{INK3}" font-size="9.5">{esc(r[2])}</tspan>' if len(r) > 2 and r[2] else ""
        out.append(f'<text x="{label_w+bw+6}" y="{y+bar_h*0.7}" font-size="11" font-weight="600" fill="{INK}">{esc(txt)}{note}</text>')
    out.append("</svg>")
    return "".join(out)


def range_ladder(rows, lo, hi, ticks, w=660, label_w=200, band=None, unit="€"):
    """rows: (label, min, max, color) price ranges on a log-free linear axis.
    band: (min, max, label) highlighted recommended zone."""
    rh, gap = 20, 9
    top = 26
    h = top + len(rows) * (rh + gap) + 24
    pw = w - label_w - 20
    X = lambda v: label_w + (min(max(v, lo), hi) - lo) / (hi - lo) * pw
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    if band:
        bx0, bx1 = X(band[0]), X(band[1])
        o.append(f'<rect x="{bx0:.1f}" y="{top-16}" width="{bx1-bx0:.1f}" height="{h-top-8}" fill="{VE}" opacity="0.12" rx="3"/>')
        o.append(f'<text x="{(bx0+bx1)/2:.1f}" y="{top-5}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#006b5b">{esc(band[2])}</text>')
    for t in ticks:
        x = X(t)
        o.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{h-20}" stroke="{RULE}" stroke-width="1"/>')
        o.append(f'<text x="{x:.1f}" y="{h-6}" text-anchor="middle" font-size="9.5" fill="{INK3}">{t:g}{unit}</text>')
    for i, (lab, a, b, col) in enumerate(rows):
        y = top + i * (rh + gap)
        x0, x1 = X(a), X(b)
        o.append(f'<text x="{label_w-8}" y="{y+rh*0.68}" text-anchor="end" font-size="10.5" fill="{INK}">{esc(lab)}</text>')
        o.append(f'<rect x="{x0:.1f}" y="{y+3}" width="{max(x1-x0,5):.1f}" height="{rh-6}" rx="4" fill="{col}"/>')
        tx = f"{a:g}–{b:g}{unit}" if b != a else f"{a:g}{unit}"
        if b > hi:
            tx += " et +"
        anchor_x = x1 + 5
        if anchor_x > w - 60:
            o.append(f'<text x="{x0-5:.1f}" y="{y+rh*0.68}" text-anchor="end" font-size="9.5" fill="{INK2}">{tx}</text>')
        else:
            o.append(f'<text x="{anchor_x:.1f}" y="{y+rh*0.68}" font-size="9.5" fill="{INK2}">{tx}</text>')
    o.append("</svg>")
    return "".join(o)


def stacked_budget():
    data = [("Budget serré", [1630, 50, 80, 240]),
            ("Budget médian (recommandé)", [2400, 200, 350, 550]),
            ("Budget complet", [3300, 300, 500, 900])]
    cols = [BR, BL, VE, "#c9bfae"]
    names = ["Sculptures", "Toiles", "Linge de table", "Transversal (photo, site, lancement)"]
    w, lw, bh, gap = 660, 175, 26, 16
    pw = w - lw - 70
    h = len(data) * (bh + gap) + 40
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for i, (lab, vals) in enumerate(data):
        y = i * (bh + gap) + 4
        x = lw
        o.append(f'<text x="{lw-8}" y="{y+bh*0.66}" text-anchor="end" font-size="11" fill="{INK}" font-weight="{600 if "recommandé" in lab else 400}">{lab}</text>')
        for j, v in enumerate(vals):
            ww = v / 5000 * pw
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{max(ww-2,1):.1f}" height="{bh}" rx="3" fill="{cols[j]}"/>')
            if ww > 46:
                o.append(f'<text x="{x+ww/2-1:.1f}" y="{y+bh*0.66}" text-anchor="middle" font-size="9.5" fill="#fff" font-weight="600">{v:,}'.replace(",", " ") + " €</text>")
            x += ww
        o.append(f'<text x="{x+6:.1f}" y="{y+bh*0.66}" font-size="11" font-weight="700" fill="{INK}">≈ {sum(vals):,} €</text>'.replace(",", " "))
    ly = h - 14
    lx = lw
    for c, n in zip(cols, names):
        o.append(f'<rect x="{lx}" y="{ly-9}" width="10" height="10" rx="2" fill="{c}"/>')
        o.append(f'<text x="{lx+14}" y="{ly}" font-size="9.5" fill="{INK2}">{n}</text>')
        lx += 14 + len(n) * 5.6 + 16
    o.append("</svg>")
    return "".join(o)


def scenario_d():
    parts = [("6 éditions numérotées (199 €)", 528, BR),
             ("10 éditions ouvertes coulées (99 €)", 380, BR),
             ("1 commande sur mesure (450 €)", 285, BR),
             ("4 coffrets de 12 intailles (149 €)", 248, BR),
             ("6 pièces « Cadeau » (59 €)", 150, BR),
             ("8 toiles en impression à la demande", 352, BL),
             ("2 toiles retouchées main", 176, BL),
             ("6 lots de serviettes en lin", 162, VE)]
    return hbars([(p[0], p[1], "", p[2]) for p in parts], w=660, label_w=230,
                 fmt=lambda v: f"{v:g} € nets", maxv=640)


def gantt():
    months = ["déc", "jan", "fév", "mar", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc", "2028"]
    rows = [
        ("Sculptures", [(0, 3, "Apprentissage, prototypes", BR), (3, 6, "Etsy + 1re édition", BR), (6, 10, "Moulage complet", BR), (10, 13, "1er vrai Noël", BR), (13, 14, "", BR)]),
        ("Toiles", [(3, 6, "POD Gelato/Prodigi", BL), (6, 10, "Série retouchée", BL), (10, 14, "Focus États-Unis", BL)]),
        ("Linge de table", [(0, 3, "Choix des motifs", "#9fd3c8"), (3, 6, "Échantillons POD", VE), (6, 10, "Série France", VE), (10, 14, "Coffrets", VE)]),
        ("Commercial", [(0, 3, "Instagram, TikTok", "#b8b0a3"), (3, 6, "Fêtes des Mères", "#b8b0a3"), (6, 10, "Site, Faire, boutiques", "#b8b0a3"), (10, 14, "Coffrets, salons", "#b8b0a3")]),
    ]
    w, lw, rh, gap, top = 680, 110, 26, 10, 22
    n = len(months)
    cw = (w - lw - 4) / n
    h = top + len(rows) * (rh + gap) + 6
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for i, m in enumerate(months):
        x = lw + i * cw
        o.append(f'<text x="{x+cw/2:.1f}" y="13" text-anchor="middle" font-size="9" fill="{INK3}">{m}</text>')
        o.append(f'<line x1="{x:.1f}" y1="{top-4}" x2="{x:.1f}" y2="{h-4}" stroke="{RULE}"/>')
    o.append(f'<text x="{lw+cw*0.5:.1f}" y="{top-11}" font-size="0">.</text>')
    for r, (lab, segs) in enumerate(rows):
        y = top + r * (rh + gap)
        o.append(f'<text x="{lw-8}" y="{y+rh*0.66}" text-anchor="end" font-size="10.5" font-weight="600" fill="{INK}">{lab}</text>')
        for a, b, t, c in segs:
            x0 = lw + a * cw + 1
            ww = (b - a) * cw - 2
            o.append(f'<rect x="{x0:.1f}" y="{y}" width="{ww:.1f}" height="{rh}" rx="4" fill="{c}"/>')
            if t:
                o.append(f'<text x="{x0+5:.1f}" y="{y+rh*0.64}" font-size="8.6" fill="#fff" font-weight="600">{esc(t)}</text>')
    o.append("</svg>")
    return "".join(o)


def workflow():
    steps = [("1", "Dessin", "face, profil, ¾"), ("2", "IA → 3D", "Meshy, Tripo"), ("3", "Retouche 3D", "Nomad, Blender"),
             ("4", "Découpe", "évider, supports"), ("5", "Impression", "résine, 4–6 h"), ("6", "Lavage + UV", "alcool, cuisson"),
             ("7", "Ponçage", "apprêt"), ("8", "Moule", "silicone"), ("9", "Coulage", "marbre, bronze")]
    w, h = 680, 190
    o = [f'<svg viewBox="-6 -4 {w+12} {h+4}" width="100%" role="img">']
    bw, bh = 66, 62
    gx = (w - 9 * bw) / 8
    for i, (n, t, s) in enumerate(steps):
        x = i * (bw + gx)
        y = 20 if i % 2 == 0 else 96
        col = BL if i < 4 else (BR if i < 7 else VE)
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="#fff" stroke="{col}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{x+bw/2:.1f}" cy="{y}" r="10" fill="{col}"/>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{y+4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{n}</text>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{y+30}" text-anchor="middle" font-size="9.6" font-weight="600" fill="{INK}">{esc(t)}</text>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{y+46}" text-anchor="middle" font-size="8.2" fill="{INK2}">{esc(s)}</text>')
        if i < 8:
            nx = (i + 1) * (bw + gx)
            ny = 96 if i % 2 == 0 else 20
            x1, y1 = x + bw, y + bh / 2
            x2, y2 = nx, ny + bh / 2
            o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2-3:.1f}" y2="{y2:.1f}" stroke="{INK3}" stroke-width="1.2" marker-end="url(#ar)"/>')
    o.insert(1, f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK3}"/></marker></defs>')
    leg = [(BL, "Numérique (ordinateur, tablette)"), (BR, "Impression et finition"), (VE, "Moulage et coulage à froid : dès qu'un modèle se vend")]
    lx = 0
    for c, t in leg:
        o.append(f'<rect x="{lx}" y="{h-12}" width="10" height="10" rx="2" fill="{c}"/><text x="{lx+14}" y="{h-3}" font-size="9.5" fill="{INK2}">{t}</text>')
        lx += 14 + len(t) * 5.3 + 22
    o.append("</svg>")
    return "".join(o)


def positioning_map():
    w, h = 660, 330
    L, T, R, B = 70, 20, 20, 50
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">',
         f'<defs><marker id="ax" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>',
         f'<line x1="{L}" y1="{h-B}" x2="{w-R}" y2="{h-B}" stroke="{INK2}" marker-end="url(#ax)"/>',
         f'<line x1="{L}" y1="{h-B}" x2="{L}" y2="{T}" stroke="{INK2}" marker-end="url(#ax)"/>',
         f'<text x="{(w)/2}" y="{h-14}" text-anchor="middle" font-size="10.5" fill="{INK2}">Prix d\'une pièce →  (≈ 20 €  …  ≈ 600 € et plus)</text>',
         f'<text x="18" y="{(h-B+T)/2}" text-anchor="middle" font-size="10.5" fill="{INK2}" transform="rotate(-90 18 {(h-B+T)/2})">Signature, récit, légitimité →</text>']
    pts = [(0.08, 0.10, "Imports génériques", "17–35 $", INK3),
           (0.22, 0.22, "POD / Etsy générique", "Van Gogh, Klimt", INK3),
           (0.33, 0.38, "Déco de masse", "Design Toscano, Veronese", INK3),
           (0.55, 0.62, "Répliques muséales", "Parastone, Met Store", BL),
           (0.80, 0.90, "Patrimoine officiel / luxe", "Musée Rodin, Fornasetti, Frette", BL)]
    pw, ph = w - L - R - 20, h - B - T - 20
    for x, y, t, s, c in pts:
        cx, cy = L + 10 + x * pw, h - B - 10 - y * ph
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{c}" stroke="#fbf8f3" stroke-width="2"/>')
        o.append(f'<text x="{cx+12:.1f}" y="{cy-1:.1f}" font-size="10" font-weight="600" fill="{INK}">{esc(t)}</text>')
        o.append(f'<text x="{cx+12:.1f}" y="{cy+11:.1f}" font-size="8.8" fill="{INK2}">{esc(s)}</text>')
    # Thierry zone
    cx, cy = L + 10 + 0.50 * pw, h - B - 10 - 0.80 * ph
    o.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="92" ry="34" fill="{BR}" opacity="0.14" stroke="{BR}" stroke-dasharray="4 3"/>')
    o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{BR}" stroke="#fbf8f3" stroke-width="2"/>')
    o.append(f'<text x="{cx:.1f}" y="{cy-14:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#7c4514">Place libre : la marque de Thierry</text>')
    o.append(f'<text x="{cx:.1f}" y="{cy+20:.1f}" text-anchor="middle" font-size="9" fill="#7c4514">univers coordonnés, signés, numérotés · 40–300 €</text>')
    o.append("</svg>")
    return "".join(o)


def legal_tree():
    w, h = 680, 316
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">',
         f'<defs><marker id="lt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK3}"/></marker></defs>']

    def box(x, y, bw, bh, t1, t2, col, fill="#fff"):
        o.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="7" fill="{fill}" stroke="{col}" stroke-width="1.6"/>')
        o.append(f'<text x="{x+bw/2}" y="{y+bh/2-3}" text-anchor="middle" font-size="10" font-weight="600" fill="{INK}">{esc(t1)}</text>')
        if t2:
            o.append(f'<text x="{x+bw/2}" y="{y+bh/2+11}" text-anchor="middle" font-size="8.6" fill="{INK2}">{esc(t2)}</text>')

    def arr(x1, y1, x2, y2, lab=""):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK3}" stroke-width="1.2" marker-end="url(#lt)"/>')
        if lab:
            o.append(f'<text x="{(x1+x2)/2+4}" y="{(y1+y2)/2-3}" font-size="9" font-weight="600" fill="{INK2}">{lab}</text>')
    RED = "#b3261e"
    qy = [10, 85, 160]
    qs = [("L'artiste est-il mort depuis plus de 70 ans ?", "domaine public des droits d'exploitation"),
          ("L'original est-il dans un musée d'État italien ?", "David, Botticelli, Léonard, Uffizi…"),
          ("D'où vient l'image ou le fichier 3D ?", "")]
    for (t1, t2), y in zip(qs, qy):
        box(150, y, 300, 50, t1, t2, INK2, CARD)
    box(500, 10, 170, 50, "Interdit sans licence", "Picasso, Giacometti, Brancusi…", RED, "#fbefed")
    arr(450, 35, 500, 35, "Non")
    arr(300, 60, 300, 85, "Oui")
    box(500, 85, 170, 50, "À éviter", "licence et redevance exigées", RED, "#fbefed")
    arr(450, 110, 500, 110, "Oui")
    arr(300, 135, 300, 160, "Non")
    box(10, 240, 200, 50, "Open access CC0", "Met, Rijksmuseum, NGA, Paris Musées", VE, "#e8f5f1")
    box(240, 240, 200, 50, "Scan 3D sous licence", "vérifier : CC BY-NC interdit la vente", "#c98a00", "#fdf4e0")
    box(470, 240, 200, 50, "Votre propre modèle", "dessin + IA + retouche", VE, "#e8f5f1")
    arr(260, 210, 110, 240)
    arr(300, 210, 340, 240)
    arr(340, 210, 570, 240)
    o.append(f'<text x="340" y="232" font-size="0">.</text>')
    o.append(f'<text x="10" y="310" font-size="9.5" font-weight="700" fill="{VE}">Dans tous les cas : graver « Reproduction d\'après … » sous le socle, et l\'écrire sur la fiche et la facture (décret Marcus).</text>')
    o.append("</svg>")
    return "".join(o)


def three_lines():
    """Diagram: one brand, three product lines."""
    w, h = 680, 220
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    o.append(f'<rect x="220" y="6" width="240" height="54" rx="27" fill="{INK}"/>')
    o.append(f'<text x="340" y="30" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" font-family="Cormorant Garamond, serif">Une marque, des « univers »</text>')
    o.append(f'<text x="340" y="47" text-anchor="middle" font-size="9" fill="#e9dfd0">XVIIIe français · Table à l\'antique · Cabinet hollandais</text>')
    cards = [(20, BR, "Sculptures", "Cœur de la marque", ["Tirages coulés par Thierry", "70–80 % du budget", "Mois 1", "45 € → 600 €"]),
             (250, BL, "Toiles", "Le mur des univers", ["Impression à la demande", "5–8 % du budget", "Mois 3–4", "69 € → 290 €"]),
             (480, VE, "Linge de table", "Panier et coffrets", ["POD, puis série France", "8–12 % du budget", "Test mois 6", "19 € → 179 €"])]
    for x, c, t, s, lines in cards:
        o.append(f'<line x1="340" y1="60" x2="{x+90}" y2="88" stroke="{c}" stroke-width="1.6"/>')
        o.append(f'<rect x="{x}" y="88" width="180" height="124" rx="8" fill="#fff" stroke="{c}" stroke-width="1.8"/>')
        o.append(f'<rect x="{x}" y="88" width="180" height="30" rx="8" fill="{c}"/><rect x="{x}" y="108" width="180" height="10" fill="{c}"/>')
        o.append(f'<text x="{x+90}" y="108" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">{t}</text>')
        o.append(f'<text x="{x+90}" y="134" text-anchor="middle" font-size="9.5" font-style="italic" fill="{INK2}">{s}</text>')
        for k, l in enumerate(lines):
            o.append(f'<text x="{x+90}" y="{152+k*15}" text-anchor="middle" font-size="9.8" fill="{INK}" font-weight="{600 if k==3 else 400}">{esc(l)}</text>')
    o.append("</svg>")
    return "".join(o)


def volumetric():
    w, h = 680, 150
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']

    def cube(x, y, s, col, lab, sub):
        d = s * 0.35
        o.append(f'<polygon points="{x},{y+d} {x+s},{y+d} {x+s},{y+d+s*0.75} {x},{y+d+s*0.75}" fill="{col}" opacity="0.85"/>')
        o.append(f'<polygon points="{x},{y+d} {x+d},{y} {x+s+d},{y} {x+s},{y+d}" fill="{col}" opacity="0.55"/>')
        o.append(f'<polygon points="{x+s},{y+d} {x+s+d},{y} {x+s+d},{y+s*0.75} {x+s},{y+d+s*0.75}" fill="{col}" opacity="0.7"/>')
        o.append(f'<text x="{x+s+d+14}" y="{y+30}" font-size="12" font-weight="700" fill="{INK}">{lab}</text>')
        o.append(f'<text x="{x+s+d+14}" y="{y+48}" font-size="9.8" fill="{INK2}">{sub}</text>')
    cube(20, 22, 100, BR, "35 × 25 × 25 cm", "pèse 1,5 kg → facturé 4,4 kg")
    cube(370, 40, 76, VE, "30 × 20 × 20 cm", "facturé 2,4 kg : ≈ moitié moins")
    o.append(f'<text x="20" y="{h-6}" font-size="9.5" fill="{INK2}">Poids volumétrique = longueur × largeur × hauteur (cm) ÷ 5 000. Le transporteur facture le plus élevé des deux poids : un carton ajusté fait économiser plus qu\'une remise.</text>')
    o.append("</svg>")
    return "".join(o)


def dumbbell(rows, lo, hi, ticks, w=660, label_w=170, unit=" €"):
    """rows: (label, open_price, numbered_price or None, color)."""
    rh, top = 30, 26
    h = top + len(rows) * rh + 52
    pw = w - label_w - 30
    X = lambda v: label_w + (v - lo) / (hi - lo) * pw
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for t in ticks:
        x = X(t)
        o.append(f'<line x1="{x:.1f}" y1="{top-6}" x2="{x:.1f}" y2="{h-48}" stroke="{RULE}"/>')
        o.append(f'<text x="{x:.1f}" y="{h-34}" text-anchor="middle" font-size="9.5" fill="{INK3}">{t:g}{unit}</text>')
    for i, (lab, a, b, col) in enumerate(rows):
        y = top + i * rh + 8
        o.append(f'<text x="{label_w-10}" y="{y+4}" text-anchor="end" font-size="10.5" fill="{INK}">{esc(lab)}</text>')
        if b:
            o.append(f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="{col}" stroke-width="3" opacity=".45"/>')
        o.append(f'<circle cx="{X(a):.1f}" cy="{y}" r="6" fill="#fff" stroke="{col}" stroke-width="2.4"/>')
        o.append(f'<text x="{X(a):.1f}" y="{y-10}" text-anchor="middle" font-size="9.5" fill="{INK2}">{a:g} €</text>')
        if b:
            o.append(f'<circle cx="{X(b):.1f}" cy="{y}" r="7" fill="{col}" stroke="#fff" stroke-width="2"/>')
            o.append(f'<text x="{X(b):.1f}" y="{y-10}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{INK}">{b:g} €</text>')
        else:
            o.append(f'<text x="{X(a)+12:.1f}" y="{y+4}" font-size="9.5" fill="{INK3}">jamais numérotée</text>')
    ly = h - 4
    o.append(f'<circle cx="{label_w}" cy="{ly-4}" r="5" fill="#fff" stroke="{INK2}" stroke-width="2"/><text x="{label_w+10}" y="{ly}" font-size="9.5" fill="{INK2}">Édition ouverte</text>')
    o.append(f'<circle cx="{label_w+120}" cy="{ly-4}" r="5.5" fill="{INK2}"/><text x="{label_w+130}" y="{ly}" font-size="9.5" fill="{INK2}">Édition numérotée (≤ 30, certificat, coffret)</text>')
    o.append("</svg>")
    return "".join(o)


def persona_cards():
    P = [("A", "L'esthète de maison de campagne", "Royaume-Uni · 45–70 ans", "80–250 £", "≈ 170 €", "≈ 30 %", BR),
         ("B", "L'amateur de « maison classique »", "États-Unis · 40–65 ans", "150–400 $", "≈ 215 €", "≈ 10 %", BL),
         ("C", "Le jeune « dark academia »", "18–30 ans · étudiant, locataire", "25–70 £", "≈ 50 €", "≈ 20 %", VE),
         ("D", "Le décorateur (B2B)", "≈ 20 000 au Royaume-Uni", "200–800 £", "≈ 460 €", "≈ 5 % (15–20 % du CA)", INK2),
         ("E", "L'acheteur de cadeau", "tout âge · diplôme, professeur, lettré", "30–90 £", "≈ 63 €", "≈ 35 %", "#c98a00")]
    cards = []
    for l, t, s, b, m, part, c in P:
        cards.append(f'<div style="border:1.5px solid {c};border-radius:3mm;padding:3mm;break-inside:avoid;background:#fff">'
                     f'<div style="display:flex;gap:2.5mm;align-items:center"><div style="width:8mm;height:8mm;border-radius:50%;background:{c};color:#fff;font:700 11pt Inter;display:flex;align-items:center;justify-content:center">{l}</div>'
                     f'<div style="font:600 8.6pt Inter;line-height:1.2">{t}</div></div>'
                     f'<div style="font-size:7.6pt;color:{INK2};margin:1.5mm 0 2mm">{s}</div>'
                     f'<div style="font-family:Cormorant Garamond,serif;font-size:17pt;font-weight:700;line-height:1">{m}</div>'
                     f'<div style="font-size:7.4pt;color:{INK2}">par commande ({b})</div>'
                     f'<div style="font-size:7.4pt;margin-top:1.5mm"><b>Part des commandes :</b> {part}</div></div>')
    return '<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:2.5mm;margin:4mm 0">' + "".join(cards) + "</div>"


def rights_cards():
    cols = [("Sûr", VE, "#e8f5f1", ["Thorvaldsens Museum (photos CC0, usage commercial autorisé)", "Met et Getty (open access CC0)", "Œuvres d'après l'antique conservées hors d'Italie, modélisées par Thierry"]),
            ("Prudence", "#c98a00", "#fdf4e0", ["Louvre, British Museum, Soane : photos réservées à l'usage non commercial", "Vatican : droits d'image revendiqués, règles 3D inconnues", "Scans 3D sous licence CC BY-NC (vente interdite)"]),
            ("À éviter", "#b3261e", "#fbefed", ["Œuvres des musées de l'État italien (Hercule Farnèse, Vénus de Médicis…)", "Artistes morts il y a moins de 70 ans", "Noms de musées dans le nom du produit"])]
    out = []
    for t, c, bg, items in cols:
        li = "".join(f"<li>{i}</li>" for i in items)
        out.append(f'<div style="background:{bg};border-top:4px solid {c};border-radius:2mm;padding:3mm 3.5mm;break-inside:avoid"><div style="font:700 10pt Inter;color:{c};margin-bottom:1.5mm">{t}</div><ul style="font-size:8pt;margin:0;padding-left:4mm">{li}</ul></div>')
    return '<div class="grid3" style="margin:4mm 0">' + "".join(out) + "</div>"
