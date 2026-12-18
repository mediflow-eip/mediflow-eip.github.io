"""Génère les pages d'actualités du site à partir de actualites/articles.json.

    python outils/actus.py

Pour chaque article : actualites/<slug>/index.html (lien à partager sur LinkedIn)
et actualites/<slug>/apercu.png (image de l'aperçu LinkedIn).
Met aussi à jour la liste actualites/index.html et les 3 cartes de la page d'accueil
(entre <!--ACTUS--> et <!--/ACTUS--> dans index.html).

Options :
  --racine DOSSIER     dossier du site (par défaut : le dossier parent de outils/)
  --prototype CHEMIN   lien du prototype depuis la racine (par défaut : prototype/)
  --site URL           adresse publique (par défaut : https://mediflow-eip.github.io)
"""
import argparse, html, json, os, re, sys

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août',
        'septembre', 'octobre', 'novembre', 'décembre']
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect x='2' y='2' "
        "width='28' height='28' rx='9' fill='%235EEAD4'/%3E%3Cpath d='M8 19c3-6 6-6 8-2s5 4 8-2' fill='none' "
        "stroke='%230B2523' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E")
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="2" y="2" width="28" height="28" rx="9" fill="#5EEAD4"/>'
        '<path d="M8 19c3-6 6-6 8-2s5 4 8-2" fill="none" stroke="#0B2523" stroke-width="2.6" stroke-linecap="round"/></svg>')
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600..800'
         '&family=Atkinson+Hyperlegible+Next:wght@400;600;700&family=Atkinson+Hyperlegible+Mono:wght@400;600&display=swap">')
E = html.escape


def date_fr(iso):
    a, m, j = iso.split('-')
    return f'{int(j)} {MOIS[int(m) - 1]} {a}'


def lien(href, vers_racine, proto):
    if href == '@prototype':
        return vers_racine + proto
    if href.startswith('#'):
        return vers_racine + href
    return href


def entete(vers_racine, titre, desc, url, image, type_og):
    img = f'<meta property="og:image" content="{E(image)}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:image" content="{E(image)}">\n' if image else ''
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(titre)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="{type_og}">
<meta property="og:site_name" content="Mediflow">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{E(titre)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
{img}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#041311">
<link rel="icon" href="{ICON}">
{FONTS}
<link rel="stylesheet" href="{vers_racine}actualites/actus.css">
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{vers_racine}">{LOGO}Mediflow</a>
  <nav aria-label="Site"><a href="{vers_racine}actualites/">Actualités</a><a href="{vers_racine}#contact">Contact</a></nav>
</div></header>
'''


def newsletter():
    return '''<section class="news-box" aria-labelledby="h-nl">
  <div>
    <h2 id="h-nl">Recevoir les nouvelles de Mediflow</h2>
    <p>Un mail quand il y a du nouveau, pas plus d'un par mois. Désinscription en répondant simplement au mail.</p>
  </div>
  <form class="nl" data-form="newsletter" novalidate>
    <label class="sr" for="nl-mail">Votre adresse mail</label>
    <input id="nl-mail" type="email" name="email" placeholder="votre@adresse.fr" autocomplete="email" required>
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button type="submit">S'inscrire</button>
    <p class="msg" role="status" aria-live="polite"></p>
  </form>
</section>
'''


def pied(vers_racine):
    return f'''<footer><div class="wrap">
  <a class="brand" href="{vers_racine}">{LOGO}Mediflow</a>
  <span>Projet EIP · Epitech · 2026–2027</span>
</div></footer>
<script src="{vers_racine}actualites/actus.js"></script>
</body>
</html>
'''


def carte(a, href, h='h3'):
    return (f'<a class="actu-card" href="{href}"><span class="actu-meta"><span class="actu-tag">{E(a["tag"])}</span>'
            f'<time datetime="{a["date"]}">{date_fr(a["date"])}</time></span><{h}>{E(a["titre"])}</{h}>'
            f'<p>{E(a["resume"])}</p><span class="actu-more">Lire l\'article <svg viewBox="0 0 24 24" aria-hidden="true">'
            f'<path d="M5 12h14m-5-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span></a>')


def bloc(p):
    """Un paragraphe, ou un intertitre : « ## Titre », ou une ligne courte numérotée « 1. Titre » sans point final."""
    if p.startswith('## '):
        return f'  <h2>{E(p[3:].strip())}</h2>'
    if re.match(r'^\d+\.\s', p) and len(p) <= 70 and not p.rstrip().endswith(('.', '!', '?', ':')):
        return f'  <h2>{E(p)}</h2>'
    return f'  <p>{E(p)}</p>'


def page_article(a, site, proto, image):
    vr = '../../'
    url = f'{site}/actualites/{a["slug"]}/'
    paras = '\n'.join(bloc(p) for p in a['paragraphes'])
    cta = ''
    if a.get('lien'):
        cta = f'  <p class="cta"><a class="btn" href="{E(lien(a["lien"]["href"], vr, proto))}">{E(a["lien"]["texte"])}</a></p>\n'
    partage = 'https://www.linkedin.com/sharing/share-offsite/?url=' + E(url.replace(':', '%3A').replace('/', '%2F'))
    return (entete(vr, a['titre'] + ' · Mediflow', a['resume'], url, image, 'article') + f'''<main class="wrap art">
  <a class="back" href="../">← Toutes les actualités</a>
  <span class="actu-meta"><span class="actu-tag">{E(a["tag"])}</span><time datetime="{a["date"]}">{date_fr(a["date"])}</time></span>
  <h1>{E(a["titre"])}</h1>
  <p class="chapo">{E(a["resume"])}</p>
{paras}
{cta}  <div class="share">
    <span>Partager</span>
    <a href="{partage}" target="_blank" rel="noopener">LinkedIn</a>
    <button type="button" data-copy="{E(url)}">Copier le lien</button>
  </div>
''' + newsletter() + '</main>\n' + pied(vr))


def page_liste(arts, site):
    vr = '../'
    cartes = '\n'.join('    ' + carte(a, f'{a["slug"]}/', 'h2') for a in arts)
    return (entete(vr, 'Actualités · Mediflow', 'Les dernières nouvelles du projet Mediflow.', f'{site}/actualites/', '', 'website') + f'''<main class="wrap liste">
  <span class="kicker">Actualités</span>
  <h1>Les nouvelles de Mediflow</h1>
  <div class="actu-grid">
{cartes}
  </div>
''' + newsletter() + '</main>\n' + pied(vr))


def image_apercu(a, chemin):
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
    except ImportError:
        print('  (Pillow absent : pas d\'image d\'aperçu pour', a['slug'] + ')')
        return False
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), (4, 19, 17))
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((620, -260, 1380, 420), fill=(20, 120, 108))
    d.ellipse((-300, 380, 420, 900), fill=(48, 22, 74))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    im = Image.blend(im, glow, .55)
    d = ImageDraw.Draw(im)

    def police(noms, taille):
        for n in noms:
            for base in ('C:/Windows/Fonts/', '/usr/share/fonts/truetype/dejavu/', '/Library/Fonts/', '/System/Library/Fonts/Supplemental/'):
                try:
                    return ImageFont.truetype(base + n, taille)
                except OSError:
                    pass
        return ImageFont.load_default(taille)
    gras = ['segoeuib.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf']
    normal = ['segoeui.ttf', 'arial.ttf', 'DejaVuSans.ttf', 'Arial.ttf']
    # logo
    d.rounded_rectangle((80, 72, 136, 128), 18, fill=(94, 234, 212))
    d.line([(96, 108), (104, 96), (112, 94), (118, 104), (124, 110), (132, 98)], fill=(11, 37, 35), width=5, joint='curve')
    d.text((156, 100), 'Mediflow', font=police(gras, 40), fill=(234, 246, 244), anchor='lm')
    # étiquette
    f_tag = police(gras, 26)
    t = a['tag'].upper() + '  ·  ' + date_fr(a['date'])
    tw = d.textlength(t, font=f_tag)
    d.rounded_rectangle((80, 190, 80 + tw + 44, 238), 24, fill=(14, 52, 47))
    d.text((102, 214), t, font=f_tag, fill=(153, 246, 228), anchor='lm')
    # titre sur 3 lignes max
    for taille in (68, 62, 56, 50):
        f = police(gras, taille)
        mots, lignes, cur = a['titre'].split(), [], ''
        for m in mots:
            essai = (cur + ' ' + m).strip()
            if d.textlength(essai, font=f) <= W - 160:
                cur = essai
            else:
                lignes.append(cur); cur = m
        lignes.append(cur)
        if len(lignes) <= 3:
            break
    y = 280
    for l in lignes[:3]:
        d.text((80, y), l, font=f, fill=(255, 255, 255))
        y += int(taille * 1.12)
    d.text((80, H - 70), 'mediflow-eip.github.io/actualites', font=police(normal, 26), fill=(163, 191, 187), anchor='lm')
    im.save(chemin, optimize=True)
    return True


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser()
    p.add_argument('--racine', default=os.path.dirname(ici))
    p.add_argument('--prototype', default='prototype/')
    p.add_argument('--site', default='https://mediflow-eip.github.io')
    o = p.parse_args()
    site = o.site.rstrip('/')
    dossier = os.path.join(o.racine, 'actualites')
    with open(os.path.join(dossier, 'articles.json'), encoding='utf-8') as fh:
        arts = json.load(fh)
    arts.sort(key=lambda a: a['date'], reverse=True)
    vus = set()
    for a in arts:
        assert re.fullmatch(r'[a-z0-9-]+', a['slug']), 'slug invalide : ' + a['slug']
        assert a['slug'] not in vus, 'slug en double : ' + a['slug']
        vus.add(a['slug'])
        d = os.path.join(dossier, a['slug'])
        os.makedirs(d, exist_ok=True)
        img = f'{site}/actualites/{a["slug"]}/apercu.png' if image_apercu(a, os.path.join(d, 'apercu.png')) else ''
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(page_article(a, site, o.prototype, img))
        print('article :', f'{site}/actualites/{a["slug"]}/')
    with open(os.path.join(dossier, 'index.html'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page_liste(arts, site))
    accueil = os.path.join(o.racine, 'index.html')
    if os.path.exists(accueil):
        s = open(accueil, encoding='utf-8').read()
        if '<!--ACTUS-->' in s:
            cartes = '\n'.join('        ' + carte(a, f'actualites/{a["slug"]}/') for a in arts[:3])
            s = re.sub(r'<!--ACTUS-->.*?<!--/ACTUS-->', lambda m: '<!--ACTUS-->\n' + cartes + '\n        <!--/ACTUS-->', s, flags=re.S)
            open(accueil, 'w', encoding='utf-8', newline='\n').write(s)
            print('accueil : 3 cartes mises à jour')
    print(len(arts), 'articles générés')


if __name__ == '__main__':
    sys.exit(main())
