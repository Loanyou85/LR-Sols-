#!/usr/bin/env python3
"""
Générateur du site vitrine LR Sols (HTML statique, aucune dépendance).

    python3 build.py              -> liens en ".html" (ouvrable en local, hébergement simple)
    python3 build.py --clean-urls -> liens du type /realisations/parquet (Apache + .htaccess, Netlify…)

Les coordonnées du client se renseignent UNE SEULE FOIS dans le bloc CLIENT ci-dessous,
puis on relance le script : toutes les pages sont régénérées.
Les photos : assets/img/<prestation>/<prestation>-01.jpg, -02.jpg… (voir README.md).
"""
import json, os, sys, html
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
CLEAN = '--clean-urls' in sys.argv

# ---------------------------------------------------------------------------
# CLIENT — à compléter (laisser "" tant que l'information n'est pas connue :
# le site affiche alors un repère [À COMPLÉTER] bien visible)
# ---------------------------------------------------------------------------
CLIENT = {
    'prenom_nom': '',          # ex. "Prénom Nom"
    'experience': '',          # ex. "15 ans"
    'tel_affiche': '',         # ex. "06 12 34 56 78"
    'tel_lien': '',            # ex. "+33612345678"
    'email': '',               # ex. "contact@lr-sols.fr"
    'adresse': '',             # ex. "12 rue …"
    'cp_ville': '',            # ex. "85000 La Roche-sur-Yon"
    'horaires': '',            # ex. "Du lundi au vendredi, 8h – 18h"
    'siret': '',
    'site_url': 'https://www.votre-domaine.fr',  # [À COMPLÉTER] domaine définitif
}
TODO = '[À COMPLÉTER]'
VILLES = ['La Roche-sur-Yon', "Les Sables-d'Olonne", 'Challans', 'Les Herbiers', 'Montaigu', 'Fontenay-le-Comte']
YEAR = 2026

def esc(s): return html.escape(s, quote=True)
def todo(label=''):
    t = TODO if not label else f'{TODO} {label}'
    return f'<span class="todo">{esc(t)}</span>'
def val(key, label=''):
    v = CLIENT.get(key, '')
    return esc(v) if v else todo(label)
def addr():
    """Adresse sur deux lignes ; une seule étiquette tant que rien n'est renseigné."""
    a, c = CLIENT.get('adresse', ''), CLIENT.get('cp_ville', '')
    if not a and not c: return todo('adresse complète')
    return f"{val('adresse', 'adresse')}<br>{val('cp_ville', 'code postal et ville')}"
def raw(key): return CLIENT.get(key, '') or TODO

# ---------------------------------------------------------------------------
# Prestations / réalisations (ordre du menu)
# ---------------------------------------------------------------------------
CATS = [
    dict(slug='parquet', name='Parquet', h1='Pose de parquet en Vendée',
         title='Pose de parquet en Vendée | LR Sols',
         desc="Pose de parquet massif, contrecollé et stratifié en Vendée : pose collée, clouée ou flottante, point de Hongrie, finitions. Devis gratuit avec LR Sols.",
         card="Massif, contrecollé ou stratifié, à l'anglaise ou en motifs.",
         intro="Massif, contrecollé ou stratifié, posé à l'anglaise, à bâtons rompus ou en point de Hongrie : un parquet ne pardonne pas l'approximation. Avant chaque pose, je contrôle l'humidité et la planéité du support, je choisis le bon mode de pose (collé, cloué ou flottant) et je soigne les jonctions, les seuils et les plinthes. Le résultat : un sol chaleureux, stable et durable, qui valorise durablement votre intérieur."),
    dict(slug='lino', name='Lino', h1='Pose de lino en Vendée',
         title='Pose de lino en Vendée | LR Sols',
         desc="Pose de lino et revêtements vinyles en lés en Vendée : cuisines, salles de bain, pièces de vie. Découpes précises, joints soudés. LR Sols, devis gratuit.",
         card="Revêtement en lés, économique, étanche et facile à vivre.",
         intro="Le lino reste l'une des solutions les plus pratiques pour une cuisine, une salle de bain, une buanderie ou une chambre d'enfant : il est doux sous le pied, facile d'entretien et disponible dans des centaines de décors. Je le pose en lés, collé sur un support préparé, avec des découpes ajustées au millimètre autour des huisseries et des joints soudés lorsque la pièce l'exige."),
    dict(slug='sols-souples', name='Sols souples', h1='Pose de sols souples en Vendée',
         title='Pose de sols souples en Vendée | LR Sols',
         desc="Sols souples PVC, linoléum naturel, caoutchouc et dalles en Vendée pour particuliers, commerces, cabinets et ERP. Pose soignée et soudure à chaud par LR Sols.",
         card="PVC, linoléum naturel, caoutchouc : pour l'habitat et les pros.",
         intro="Les sols souples regroupent le PVC en lés ou en dalles, le linoléum naturel, le caoutchouc et les revêtements acoustiques. Ils équipent aussi bien les logements que les commerces, cabinets médicaux, écoles ou bureaux. Remontées en plinthe, soudure à chaud, traitement des seuils : chaque détail compte pour obtenir un sol hygiénique, résistant au trafic et agréable à l'usage."),
    dict(slug='lvt', name='LVT', h1='Pose de LVT en Vendée',
         title='Pose de sol LVT en Vendée | LR Sols',
         desc="Pose de LVT (lames et dalles vinyles haut de gamme) en Vendée : rendu bois ou pierre, résistance, confort acoustique. Pose collée ou clipsée par LR Sols.",
         card="Lames et dalles vinyles au rendu bois ou pierre très réaliste.",
         intro="Les LVT (Luxury Vinyl Tiles) offrent l'aspect d'un parquet ou d'une pierre naturelle avec la robustesse et la résistance à l'eau d'un vinyle. Collées sur un ragréage parfaitement lisse ou clipsées sur sous-couche, elles conviennent à toutes les pièces, y compris les cuisines et les salles d'eau. Je vous conseille sur le choix de la gamme, du sens de pose et des finitions."),
    dict(slug='toile-de-verre', name='Toile de verre', h1='Pose de toile de verre en Vendée',
         title='Pose de toile de verre en Vendée | LR Sols',
         desc="Pose de toile de verre en Vendée pour renforcer et rénover murs et plafonds : masque les microfissures, finition peinte durable. LR Sols, devis gratuit.",
         card="Renforce les murs, masque les défauts, prête à peindre.",
         intro="La toile de verre est la meilleure alliée des murs fatigués : elle arme le support, masque les microfissures et offre une surface très résistante aux chocs et aux lessivages. Lisse, à maille ou à motifs (chevrons, losanges), elle se pose collée puis se peint dans la teinte de votre choix. Une solution idéale pour les couloirs, les pièces de vie et les locaux professionnels."),
    dict(slug='peinture', name='Peinture', h1='Travaux de peinture en Vendée',
         title='Travaux de peinture intérieure en Vendée | LR Sols',
         desc="Peinture intérieure en Vendée : murs, plafonds et boiseries. Préparation des supports, enduits, ponçage et finitions mat, velours ou satin par LR Sols.",
         card="Murs, plafonds et boiseries, de la préparation à la finition.",
         intro="Une belle peinture commence bien avant le premier coup de rouleau. Rebouchage, enduit, ponçage, impression : je prépare chaque support avec le même soin qu'un sol avant la pose. Murs, plafonds, portes et boiseries reçoivent ensuite une finition mate, velours ou satinée adaptée à l'usage de la pièce, pour un rendu net et uniforme."),
    dict(slug='papier-peint', name='Papier peint', h1='Pose de papier peint en Vendée',
         title='Pose de papier peint en Vendée | LR Sols',
         desc="Pose de papier peint intissé, vinyle et panoramique en Vendée. Raccords parfaits, préparation des murs, pose soignée par LR Sols. Devis gratuit.",
         card="Intissé, vinyle ou panoramique, raccords impeccables.",
         intro="Intissé, vinyle, papier traditionnel ou panoramique grand format : le papier peint apporte du caractère à une pièce en un temps record, à condition que la pose soit irréprochable. Murs préparés et lissés, lés d'aplomb, raccords de motifs parfaitement alignés, découpes nettes autour des prises et des huisseries : je m'occupe de tout, du mur d'accent à la pièce complète."),
    dict(slug='escaliers', name='Escaliers', h1="Rénovation et habillage d'escaliers en Vendée",
         title="Rénovation d'escaliers en Vendée | LR Sols",
         desc="Habillage et rénovation d'escaliers en Vendée : parquet, moquette, LVT ou sol souple, nez de marche et finitions sur mesure. LR Sols, devis gratuit.",
         card="Habillage des marches en bois, moquette, LVT ou sol souple.",
         intro="Un escalier usé, bruyant ou démodé peut retrouver une seconde jeunesse sans être remplacé. J'habille vos marches et contremarches en parquet, en LVT, en moquette ou en sol souple, avec des nez de marche adaptés pour la sécurité et la durabilité. Un travail sur mesure, marche par marche, pour un escalier assorti au reste de votre intérieur."),
    dict(slug='concept-douche', name='Concept douche', h1='Concept douche et panneaux muraux PVC en Vendée',
         title='Concept douche, panneaux muraux en Vendée | LR Sols',
         desc="Rénovation de douche en Vendée avec panneaux muraux PVC étanches : sans joints, pose rapide sur l'existant, entretien facile. LR Sols, devis gratuit.",
         card="Panneaux muraux étanches, sans joints, posés sur l'existant.",
         intro="Le concept douche remplace la faïence par de grands panneaux muraux étanches, en PVC ou en composite, posés directement sur l'ancien carrelage ou sur un support sain. Pas de joints à entretenir, pas de longs travaux : votre douche est transformée en un à deux jours. De nombreux décors sont disponibles, du blanc uni aux effets marbre, béton ou bois."),
    dict(slug='ragreage', name='Ragréage', h1='Ragréage de sols en Vendée',
         title='Ragréage de sol en Vendée | LR Sols',
         desc="Ragréage et préparation des sols en Vendée avant pose de parquet, LVT, lino ou moquette : primaire, enduit autolissant ou fibré. LR Sols, devis gratuit.",
         card="La préparation indispensable pour un sol parfaitement plan.",
         intro="Le ragréage est l'étape invisible qui fait toute la différence. Sur une chape, un carrelage ancien ou un plancher, j'applique un primaire d'accrochage puis un enduit de lissage autolissant ou fibré pour obtenir un support plan, lisse et sain. C'est la garantie d'une pose de sol souple, de LVT ou de parquet collé sans défaut visible et sans décollement dans le temps."),
    dict(slug='moquette', name='Moquette', h1='Pose de moquette en Vendée',
         title='Pose de moquette en Vendée | LR Sols',
         desc="Pose de moquette en Vendée : chambres, bureaux, escaliers. Moquette tendue ou collée, en lés ou en dalles, confort et isolation phonique. LR Sols, devis gratuit.",
         card="Chaleur, confort et silence pour les chambres et bureaux.",
         intro="Rien ne vaut une moquette pour la chaleur et le confort acoustique d'une chambre, d'un bureau ou d'un escalier. Bouclée, velours, en lés ou en dalles, je la pose collée ou tendue sur thibaude selon la qualité choisie, avec des raccords discrets et des finitions soignées en bordure. Une solution douce et isolante, aujourd'hui disponible en coloris très actuels."),
    dict(slug='lames-pvc', name='Lames PVC', h1='Pose de lames PVC en Vendée',
         title='Pose de lames PVC en Vendée | LR Sols',
         desc="Pose de lames PVC clipsables ou à coller en Vendée : imitation bois, résistantes à l'eau, idéales en rénovation sur carrelage. LR Sols, devis gratuit.",
         card="Lames vinyles clipsables ou collées, résistantes à l'eau.",
         intro="Les lames PVC, clipsables ou à coller, sont une solution de rénovation rapide et économique : elles se posent souvent directement sur un carrelage existant, résistent à l'eau et imitent avec réalisme le bois ou la pierre. Elles conviennent aussi bien aux pièces de vie qu'aux cuisines, salles d'eau et locations saisonnières, très présentes sur le littoral vendéen."),
]
BYSLUG = {c['slug']: c for c in CATS}

# ---------------------------------------------------------------------------
# Photos (assets/img/photos.json : textes alternatifs, nombre de photos)
# ---------------------------------------------------------------------------
PHOTOS = {}
pj = os.path.join(ROOT, 'assets', 'img', 'photos.json')
if os.path.exists(pj):
    with open(pj, encoding='utf-8') as f: PHOTOS = json.load(f)

def gallery(slug):
    alts = PHOTOS.get(slug) or [f"Réalisation {BYSLUG[slug]['name'].lower()} n°{i}" for i in range(1, 10)]
    return [(f'assets/img/{slug}/{slug}-{i:02d}.jpg', a) for i, a in enumerate(alts, 1)]
def photo(slug, n):  # (chemin, alt)
    return gallery(slug)[n - 1]
HERO = PHOTOS.get('hero', {'file': 'assets/img/hero.jpg', 'alt': "Longue pièce vide au parquet de chêne clair, en perspective jusqu'à une fenêtre lumineuse"})
HERO_MODE = PHOTOS.get('hero_mode', 'photo')  # "photo" ou "3d"

# ---------------------------------------------------------------------------
# Icônes (SVG en ligne)
# ---------------------------------------------------------------------------
ICONS = {
    'tel': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    'pin': '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'map': '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14"/>',
    'chev': '<path d="M6 9l6 6 6-6"/>',
    'down': '<path d="M12 5v14M5 12l7 7 7-7"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'level': '<path d="M3 17h18M5 17V9h14v8"/><circle cx="12" cy="13" r="1.6"/><path d="M8 13h1.5M14.5 13H16"/>',
    'trowel': '<path d="M14 4l6 6-8 8H6v-6z"/><path d="M6 18l-3 3"/>',
    'roll': '<rect x="3" y="4" width="14" height="6" rx="1.5"/><path d="M17 7h3v5h-8v3"/><rect x="10.5" y="15" width="3" height="6" rx="1"/>',
    'planks': '<rect x="3" y="4" width="18" height="16" rx="1.5"/><path d="M3 9.3h18M3 14.6h18M10 4v5.3M15 9.3v5.3M8 14.6V20"/>',
    'carpet': '<path d="M4 5h16v14H4z"/><path d="M4 9h16M4 13h16M4 17h16" stroke-dasharray="1.5 2.5"/>',
    'brush': '<path d="M18 3l3 3-9 9-3-3z"/><path d="M9 12c-3 0-5 2-5 5 0 1.5-1 2.5-2 3 4 1 9 0 9-5"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'wall': '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 9h18M3 14h18M9 4v5M15 9v5M9 14v6"/>',
    'stairs': '<path d="M3 20h5v-4h4v-4h4V8h5"/>',
    'drop': '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
}
def ic(name, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'

# ---------------------------------------------------------------------------
# Gabarit commun
# ---------------------------------------------------------------------------
def href(page, cur_depth, anchor=''):
    """page : 'index', 'prestations', 'realisations/parquet'…"""
    if CLEAN:
        u = '/' if page == 'index' else '/' + page
    else:
        u = '../' * cur_depth + page + '.html'
    return u + anchor
def asset(path, depth): return ('/' if CLEAN else '../' * depth) + path
def canon(page): return CLIENT['site_url'].rstrip('/') + ('/' if page == 'index' else '/' + page)

def tel_href(): return 'tel:' + (CLIENT['tel_lien'] or '+33000000000')
def tel_text(): return val('tel_affiche', 'téléphone')

def jsonld():
    data = {
        '@context': 'https://schema.org',
        '@type': 'HomeAndConstructionBusiness',
        'name': 'LR Sols',
        'description': "Artisan solier-moquettiste et parqueteur en Vendée : pose de parquet, sols souples, LVT, lino, moquette, ragréage, revêtements muraux et peinture.",
        'url': CLIENT['site_url'],
        'telephone': CLIENT['tel_lien'] or TODO,
        'email': CLIENT['email'] or TODO,
        'image': canon('index').rstrip('/') + '/assets/img/hero.jpg',
        'address': {'@type': 'PostalAddress', 'streetAddress': CLIENT['adresse'] or TODO,
                    'addressLocality': CLIENT['cp_ville'] or TODO, 'addressRegion': 'Vendée', 'addressCountry': 'FR'},
        'areaServed': [{'@type': 'AdministrativeArea', 'name': 'Vendée (85)'}] + [{'@type': 'City', 'name': v} for v in VILLES],
        'priceRange': '€€',
        'openingHours': CLIENT['horaires'] or TODO,
        'knowsAbout': [c['name'] for c in CATS],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'

def header(active, depth, cur_slug=None):
    items = []
    def li(page, label, key):
        cur = ' aria-current="page"' if active == key else ''
        return f'<li><a class="nav-link" href="{href(page, depth)}"{cur}>{label}</a></li>'
    mega_links = ''.join(
        f'<li><a href="{href("realisations/" + c["slug"], depth)}"{" aria-current=\"page\"" if c["slug"] == cur_slug else ""}>{c["name"]}</a></li>'
        for c in CATS)
    cur_r = ' current' if active == 'realisations' else ''
    return f'''<a class="skip" href="#main">Aller au contenu</a>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="logo" href="{href('index', depth)}" aria-label="LR Sols, retour à l'accueil">
      <span class="logo-t">LR SOLS</span><span class="logo-s">Solier · Moquettiste · Parqueteur</span>
    </a>
    <a class="hdr-tel" href="{tel_href()}" aria-label="Appeler LR Sols">{ic('tel')}<span>Appeler</span></a>
    <button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Ouvrir le menu"><span class="burger-i"></span></button>
    <nav id="nav" class="nav" aria-label="Navigation principale">
      <ul>
        {li('index', 'Accueil', 'index')}
        {li('prestations', 'Mes prestations', 'prestations')}
        <li class="has-mega">
          <button class="mega-btn{cur_r}" type="button" aria-expanded="false" aria-controls="mega">Mes réalisations {ic('chev', 'chev')}</button>
          <div id="mega" class="mega">
            <div class="mega-clip"><div class="mega-inner">
              <ul class="mega-list">{mega_links}</ul>
              <a class="mega-all" href="{href('realisations', depth)}">Toutes mes réalisations</a>
            </div></div>
          </div>
        </li>
        {li('contact', 'Contact', 'contact')}
      </ul>
    </nav>
  </div>
</header>'''

def footer(depth):
    return f'''<footer class="ftr on-dark">
  <div class="wrap ftr-grid">
    <div>
      <a class="logo" href="{href('index', depth)}"><span class="logo-t">LR SOLS</span><span class="logo-s">Solier · Moquettiste · Parqueteur</span></a>
      <p>LR Sols, artisan solier-moquettiste et parqueteur en Vendée.</p>
    </div>
    <div>
      <h2>Coordonnées</h2>
      <address>
        <span class="ftr-line">{ic('pin')}<span>{addr()}</span></span>
        <span class="ftr-line">{ic('tel')}<a href="{tel_href()}">{tel_text()}</a></span>
        <span class="ftr-line">{ic('mail')}{('<a href="mailto:' + esc(CLIENT['email']) + '">' + esc(CLIENT['email']) + '</a>') if CLIENT['email'] else todo('e-mail')}</span>
      </address>
    </div>
    <div>
      <h2>Navigation</h2>
      <ul>
        <li><a href="{href('index', depth)}">Accueil</a></li>
        <li><a href="{href('prestations', depth)}">Mes prestations</a></li>
        <li><a href="{href('realisations', depth)}">Mes réalisations</a></li>
        <li><a href="{href('contact', depth)}">Contact</a></li>
      </ul>
    </div>
    <div>
      <h2>Zone d'intervention</h2>
      <ul>{''.join(f'<li>{esc(v)}</li>' for v in VILLES)}<li>Toute la Vendée (85) et alentours</li></ul>
    </div>
  </div>
  <div class="wrap ftr-bottom">
    <span>© {YEAR} LR Sols - Tous droits réservés</span>
    <ul><li><a href="{href('mentions-legales', depth)}">Mentions légales</a></li><li><a href="{href('politique-confidentialite', depth)}">Politique de confidentialité</a></li></ul>
  </div>
</footer>'''

def cta(depth, title='Un projet de sol en Vendée ? Demandez votre devis gratuit',
        text="Parlez-moi de votre projet : je me déplace pour prendre les mesures, contrôler vos supports et vous remettre un devis clair et détaillé."):
    return f'''<section class="cta on-dark" aria-labelledby="cta-t">
  <div class="wrap cta-in reveal">
    <div><h2 id="cta-t">{title}</h2><p>{text}</p></div>
    <div class="cta-actions">
      <a class="btn btn-white" href="{href('contact', depth)}">Me contacter {ic('arrow')}</a>
      <a class="cta-tel" href="{tel_href()}">{ic('tel')}{tel_text()}</a>
    </div>
  </div>
</section>'''

SEARCH_META = ("Site vitrine d'un artisan solier-moquettiste et parqueteur : présentation, prestations, galeries de réalisations "
               "par type de revêtement et formulaire de demande de devis. Mise en page sobre en bleu foncé et blanc, grandes photos de sols.")

def page(path, title, desc, body, active, depth=0, cur_slug=None, extra_head='', end_scripts=''):
    page_id = path[:-5] if path.endswith('.html') else path
    body = body.replace(' ?', '\u00a0?').replace(' :', '\u00a0:').replace(' !', '\u00a0!')
    out = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="{esc(SEARCH_META)}">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon(page_id)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="LR Sols">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta name="theme-color" content="#0F2340">
<link rel="icon" href="{asset('assets/img/favicon.svg', depth)}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&amp;family=Open+Sans:wght@400;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset('assets/css/style.css', depth)}">
<script>document.documentElement.classList.add('js')</script>
{extra_head}{jsonld()}
</head>
<body>
{header(active, depth, cur_slug)}
<main id="main" tabindex="-1">
{body}
</main>
{footer(depth)}
<script src="{asset('assets/js/main.js', depth)}" defer></script>
{end_scripts}</body>
</html>
'''
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f: f.write(out)
    PAGES.append(page_id)

PAGES = []

def img(path, alt, depth, w=1200, h=900, cls='', lazy=True, sizes=''):
    l = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{asset(path, depth)}" alt="{esc(alt)}" width="{w}" height="{h}"{l} decoding="async">'

def banner(h1, text, depth, crumbs, bg=None, extra=''):
    trail = ''.join(f'<li><a href="{href(p, depth)}">{esc(l)}</a></li>' if p else f'<li aria-current="page">{esc(l)}</li>' for p, l in crumbs)
    bgimg = f'<div class="banner-bg" aria-hidden="true">{img(bg, "", depth, lazy=False)}</div>' if bg else ''
    return f'''<section class="banner on-dark">
  {bgimg}
  <div class="wrap">
    <nav class="crumbs" aria-label="Fil d'Ariane"><ol>{trail}</ol></nav>
    <h1>{h1}</h1>
    {f'<p>{text}</p>' if text else ''}
    {extra}
  </div>
</section>'''

DEMO = '<p class="demo-note">Photos de démonstration libres de droits, à remplacer par les photos de chantier de LR Sols <span class="todo">[À COMPLÉTER]</span>.</p>'

# ---------------------------------------------------------------------------
# ACCUEIL
# ---------------------------------------------------------------------------
def build_home():
    d = 0
    p_pres = photo('parquet', 2)
    sol = [('parquet', 1, 'Parquet'), ('lvt', 1, 'Sol LVT'), ('moquette', 1, 'Moquette')]
    mur = [('papier-peint', 1, 'Papier peint'), ('toile-de-verre', 1, 'Toile de verre'), ('peinture', 1, 'Peinture')]
    def mosaic(items):
        return '<div class="mosaic">' + ''.join(
            f'<figure class="reveal d{i}">{img(photo(s, n)[0], photo(s, n)[1], d)}<figcaption>{lab}</figcaption></figure>'
            for i, (s, n, lab) in enumerate(items)) + '</div>'
    steps = [
        ('level', 'Diagnostic et préparation des supports', "Contrôle de l'humidité, de la planéité et de la solidité. Dépose des anciens revêtements, ponçage, rebouchage : rien n'est laissé au hasard."),
        ('trowel', 'Ragréage', "Primaire d'accrochage puis enduit autolissant ou fibré : le support devient parfaitement plan, condition d'une pose réussie et durable."),
        ('roll', 'Pose de sols souples', "Lino, PVC en lés ou en dalles, LVT, linoléum naturel, caoutchouc : découpes ajustées, collage maîtrisé, joints soudés à chaud."),
        ('carpet', 'Pose de moquette', "En lés ou en dalles, collée ou tendue sur thibaude, pour des chambres, bureaux et escaliers chaleureux et silencieux."),
        ('planks', 'Pose de parquet', "Massif, contrecollé ou stratifié ; pose collée, clouée ou flottante ; à l'anglaise, en point de Hongrie ou à bâtons rompus."),
        ('check', 'Finitions', "Plinthes, barres de seuil, nez de marche, remontées en plinthe : les détails qui signent un travail d'artisan et un chantier rendu propre."),
    ]
    steps_html = ''.join(f'<li class="step reveal d{i % 3}"><div class="step-ic">{ic(icn)}</div><h3>{t}</h3><p>{tx}</p></li>' for i, (icn, t, tx) in enumerate(steps))
    hero_img = '' if HERO_MODE == '3d' else f'<img src="{asset(HERO["file"], d)}" alt="{esc(HERO["alt"])}" width="1920" height="1280" fetchpriority="high" decoding="async">'
    body = f'''<section class="hero on-dark" aria-labelledby="hero-t">
  <div class="hero-bg" data-mode="{HERO_MODE}"><div class="hero-zoom">{hero_img}</div></div>
  <div class="hero-blur" aria-hidden="true"></div>
  <div class="hero-vignette" aria-hidden="true"></div>
  <div class="hero-content">
    <h1 id="hero-t">Le savoir-faire d'un artisan solier-moquettiste en Vendée</h1>
    <p class="hero-sub">Parquet, sols souples, moquette et revêtements muraux : une pose soignée, du support jusqu'à la dernière plinthe.</p>
    <a class="btn btn-white" href="#presentation">Découvrir</a>
  </div>
  <a class="hero-arrow" href="#presentation" aria-label="Faire défiler vers la présentation">{ic('down')}</a>
</section>

<section class="sec" id="presentation" aria-labelledby="pres-t">
  <div class="wrap split">
    <div class="reveal">
      <span class="kicker">Présentation</span>
      <h2 id="pres-t">Un artisan passionné par les beaux sols</h2>
      <p>Je m'appelle {val('prenom_nom', 'prénom et nom')} et je suis le fondateur de LR Sols. Solier-moquettiste et parqueteur depuis {val('experience', "nombre d'années")}, j'ai appris le métier sur le terrain, au contact de chantiers très variés : maisons individuelles, appartements, commerces et locaux professionnels.</p>
      <p>Ce qui me plaît dans ce métier, c'est la transformation. Un sol bien choisi et bien posé change complètement l'atmosphère d'une pièce. Pour y parvenir, je ne fais aucun compromis sur la préparation des supports ni sur les finitions : une plinthe bien ajustée, un seuil discret, une jonction invisible.</p>
      <p>Basé en Vendée, j'interviens à La Roche-sur-Yon, aux Sables-d'Olonne, à Challans, aux Herbiers, à Montaigu, à Fontenay-le-Comte et dans tout le département. Je suis votre interlocuteur unique, du premier rendez-vous à la réception du chantier.</p>
      <ul class="facts">
        <li><strong>{val('experience', 'années')}</strong>d'expérience</li>
        <li><strong>Vendée (85)</strong>et alentours</li>
        <li><strong>Devis gratuit</strong>après visite</li>
      </ul>
    </div>
    <div class="photo reveal d1">{img(p_pres[0], p_pres[1], d, 1200, 1500)}</div>
  </div>
</section>

<section class="sec sec-alt" aria-labelledby="metier-t">
  <div class="wrap">
    <div class="sec-head center reveal">
      <span class="kicker">Le métier</span>
      <h2 id="metier-t">Le métier de solier-moquettiste</h2>
      <p class="lead">Le solier-moquettiste pose les revêtements de sol souples et textiles, et, de plus en plus souvent, le parquet. Son travail commence bien avant la pose : c'est de la qualité du support que dépend la tenue du sol pendant des années.</p>
    </div>
    <ul class="steps">{steps_html}</ul>
  </div>
</section>

<section class="sec" aria-labelledby="sol-t">
  <div class="wrap split">
    <div class="reveal">
      <span class="kicker">Revêtements de sol</span>
      <h2 id="sol-t">Des sols choisis pour votre façon de vivre</h2>
      <p>Chaleur et authenticité d'un parquet en chêne, résistance et facilité d'entretien d'un sol LVT ou d'un lino, confort feutré d'une moquette : chaque pièce a ses contraintes et chaque famille ses habitudes.</p>
      <p>Je vous aide à choisir le revêtement le plus adapté à l'usage, au trafic, à la présence d'eau ou d'un chauffage au sol, puis je le pose dans les règles de l'art.</p>
      <ul class="checks"><li>Parquet massif, contrecollé et stratifié</li><li>LVT, lames PVC, lino et sols souples</li><li>Moquette, escaliers et ragréage</li></ul>
      <a class="btn btn-blue" href="{href('prestations', d, '#sols')}">En savoir plus {ic('arrow')}</a>
    </div>
    {mosaic(sol)}
  </div>
</section>

<section class="sec sec-alt" aria-labelledby="mur-t">
  <div class="wrap split rev">
    <div class="reveal">
      <span class="kicker">Revêtements muraux et peinture</span>
      <h2 id="mur-t">Des murs assortis à vos nouveaux sols</h2>
      <p>Pour un résultat cohérent du sol au plafond, je prends aussi en charge vos murs : papier peint intissé ou panoramique, toile de verre pour renforcer et rénover, peinture des murs, plafonds et boiseries.</p>
      <p>Dans la salle de bain, le concept douche remplace la faïence par de grands panneaux étanches, sans joints, posés en un à deux jours.</p>
      <ul class="checks"><li>Papier peint et panoramiques</li><li>Toile de verre à peindre</li><li>Peinture intérieure et concept douche</li></ul>
      <a class="btn btn-blue" href="{href('prestations', d, '#murs')}">En savoir plus {ic('arrow')}</a>
    </div>
    {mosaic(mur)}
  </div>
</section>

{cta(d)}'''
    page('index.html', 'Solier-moquettiste et parqueteur en Vendée | LR Sols',
         "LR Sols, artisan solier-moquettiste et parqueteur en Vendée : pose de parquet, LVT, lino, moquette, sols souples, ragréage, papier peint et peinture. Devis gratuit.",
         body, 'index', d,
         extra_head=f'<link rel="preload" as="image" href="{asset(HERO["file"], d)}">\n' if HERO_MODE != '3d' else '')

# ---------------------------------------------------------------------------
# MES PRESTATIONS
# ---------------------------------------------------------------------------
def build_prestations():
    d = 0
    th = [photo('parquet', 3), photo('lvt', 2), photo('sols-souples', 1)]
    thumbs = ''.join(f'<li class="reveal d{i}"><a class="g-item" href="{asset(p, d)}" data-lb="sols">{img(p, a, d, 800, 800)}</a></li>' for i, (p, a) in enumerate(th))
    subs = [
        ('Papier peint', 'papier-peint', 2, "Intissé, vinyle, papier traditionnel ou panoramique : je prépare et lisse les murs, trace un aplomb parfait puis pose chaque lé en respectant les raccords. Idéal pour créer un mur d'accent dans un séjour ou donner du caractère à une chambre."),
        ('Toile de verre', 'toile-de-verre', 3, "Collée puis peinte, la toile de verre arme les murs et plafonds, masque les microfissures et résiste aux chocs comme aux lessivages répétés. Une finition robuste pour les couloirs, les pièces très fréquentées et les locaux professionnels."),
        ('Concept douche (panneaux PVC)', 'concept-douche', 1, "Les panneaux muraux étanches en PVC ou composite remplacent la faïence de votre douche, sans joints à entretenir. Posés directement sur l'existant, ils transforment une salle d'eau en un à deux jours, avec des décors unis, marbre, béton ou bois."),
    ]
    subs_html = ''.join(f'''<div class="sub{' rev' if i % 2 else ''}">
      <div class="reveal"><h3>{t}</h3><p>{tx}</p><a href="{href('realisations/' + s, d)}">Voir mes réalisations : {t.split(' (')[0].lower()} {ic('arrow')}</a></div>
      <div class="photo reveal d1">{img(photo(s, n)[0], photo(s, n)[1], d)}</div>
    </div>''' for i, (t, s, n, tx) in enumerate(subs))
    pe = [photo('peinture', 2), photo('peinture', 3)]
    toc = '<div class="toc"><a href="#sols">Revêtements de sol</a><a href="#murs">Revêtements muraux</a><a href="#peinture">Peinture</a></div>'
    body = f'''{banner('Pose de revêtements de sol et muraux en Vendée',
        "Du ragréage à la dernière couche de peinture, LR Sols prend en charge l'ensemble de vos revêtements intérieurs, pour les particuliers comme pour les professionnels.",
        d, [('index', 'Accueil'), (None, 'Mes prestations')], bg=photo('parquet', 4)[0], extra=toc)}

<section class="sec" id="sols" aria-labelledby="sols-t">
  <div class="wrap">
    <div class="prose reveal">
      <h2 id="sols-t">Pose de revêtements de sol</h2>
      <p>Parquet massif ou contrecollé, stratifié, LVT, lames PVC, lino, sols souples techniques ou moquette : je pose tous les types de revêtements de sol, en neuf comme en rénovation. Chaque chantier débute par un diagnostic du support (humidité, planéité, cohésion) et, si nécessaire, par un ragréage pour obtenir une base parfaitement saine.</p>
      <p>Je vous conseille ensuite sur le revêtement le plus adapté à votre pièce, à votre budget et à votre mode de vie : compatibilité avec un plancher chauffant, résistance à l'eau dans une cuisine ou une salle de bain, confort acoustique à l'étage, robustesse face au passage dans un commerce. Les finitions (plinthes, seuils, nez de marche) font partie intégrante de la prestation.</p>
      <p><a href="{href('realisations', d)}">Voir toutes mes réalisations de sols {ic('arrow')}</a></p>
    </div>
    <ul class="thumbs">{thumbs}</ul>
  </div>
</section>

<section class="sec sec-alt" id="murs" aria-labelledby="murs-t">
  <div class="wrap">
    <div class="prose reveal">
      <h2 id="murs-t">Pose de revêtements muraux</h2>
      <p>Pour une rénovation complète et cohérente, je m'occupe aussi de vos murs. Préparation, rebouchage et lissage précèdent toujours la pose, afin d'obtenir un rendu net et durable, quel que soit le revêtement choisi.</p>
    </div>
    {subs_html}
  </div>
</section>

<section class="sec" id="peinture" aria-labelledby="pe-t">
  <div class="wrap">
    <div class="prose reveal">
      <h2 id="pe-t">Travaux de peinture</h2>
      <p>Murs, plafonds, portes et boiseries : je réalise vos travaux de peinture intérieure avec la même exigence que la pose de vos sols. Protection soignée du mobilier et des sols, rebouchage, enduit, ponçage et sous-couche, puis deux couches de finition mate, velours ou satinée selon la pièce. Des peintures de qualité professionnelle, faiblement émissives, pour un intérieur sain et un résultat qui dure.</p>
      <p><a href="{href('realisations/peinture', d)}">Voir mes réalisations en peinture {ic('arrow')}</a></p>
    </div>
    <div class="duo">{''.join(f'<div class="photo wide reveal d{i}">{img(p, a, d)}</div>' for i, (p, a) in enumerate(pe))}</div>
  </div>
</section>

{cta(d, 'Un projet de rénovation en Vendée ?', "Sol, murs ou peinture : décrivez-moi votre projet, je vous recontacte rapidement pour convenir d'une visite et d'un devis gratuit.")}'''
    page('prestations.html', 'Pose de revêtements de sol et muraux en Vendée | LR Sols',
         "Prestations de LR Sols en Vendée : pose de parquet, LVT, lino, sols souples et moquette, papier peint, toile de verre, concept douche et travaux de peinture.",
         body, 'prestations', d)

# ---------------------------------------------------------------------------
# MES RÉALISATIONS (page d'ensemble + 12 pages)
# ---------------------------------------------------------------------------
def build_realisations():
    d = 0
    cards = ''.join(f'''<li class="reveal d{i % 4}"><a class="card" href="{href('realisations/' + c['slug'], d)}">
      <div class="card-img">{img(photo(c['slug'], 1)[0], photo(c['slug'], 1)[1], d, 1200, 900)}</div>
      <div class="card-body"><h2>{c['name']} {ic('arrow')}</h2><p>{c['card']}</p></div></a></li>''' for i, c in enumerate(CATS))
    body = f'''{banner('Mes réalisations en Vendée',
        "Parquet, sols souples, moquette, escaliers, murs et douches : découvrez en images des exemples de chantiers, classés par type de prestation.",
        d, [('index', 'Accueil'), (None, 'Mes réalisations')], bg=photo('parquet', 5)[0])}
<section class="sec sec-alt" aria-label="Catégories de réalisations">
  <div class="wrap">
    <ul class="cards">{cards}</ul>
    {DEMO}
  </div>
</section>
{cta(d)}'''
    page('realisations.html', 'Mes réalisations : sols et murs en Vendée | LR Sols',
         "Galerie des réalisations de LR Sols en Vendée : parquet, lino, sols souples, LVT, moquette, escaliers, ragréage, papier peint, toile de verre, peinture et concept douche.",
         body, 'realisations', d)

    pin = ic('pin')
    cities = '<ul class="cities" aria-label="Villes d\'intervention">' + ''.join(f'<li>{pin}{esc(v)}</li>' for v in VILLES) + '</ul>'
    for c in CATS:
        d = 1
        g = gallery(c['slug'])
        items = ''.join(f'<li class="reveal d{i % 3}"><a class="g-item" href="{asset(p, d)}" data-lb="g">{img(p, a, d)}</a></li>' for i, (p, a) in enumerate(g))
        others = ''.join(f'<li><a href="{href("realisations/" + o["slug"], d)}">{o["name"]}</a></li>' for o in CATS if o is not c)
        body = f'''{banner(c['h1'], '', d, [('index', 'Accueil'), ('realisations', 'Mes réalisations'), (None, c['name'])], bg=g[0][0], extra=cities)}
<section class="sec" aria-labelledby="g-t">
  <div class="wrap">
    <div class="prose reveal">
      <h2 id="g-t" class="sr">Présentation et galerie : {c['name'].lower()}</h2>
      <p class="lead">{c['intro']}</p>
    </div>
    <ul class="gallery" aria-label="Galerie photos : {esc(c['name'].lower())}">{items}</ul>
    {DEMO}
    <p style="margin-top:32px"><a class="btn btn-blue" href="{href('contact', d)}">Demander un devis {ic('arrow')}</a></p>
  </div>
</section>
<section class="sec sec-alt" aria-labelledby="o-t" style="padding:56px 0">
  <div class="wrap"><h2 id="o-t" style="font-size:1.3rem">Mes autres réalisations</h2><ul class="chips">{others}</ul></div>
</section>
{cta(d)}'''
        page(f'realisations/{c["slug"]}.html', c['title'], c['desc'], body, 'realisations', d, cur_slug=c['slug'])

# ---------------------------------------------------------------------------
# CONTACT
# ---------------------------------------------------------------------------
HOT = r'''<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>
'''

def build_contact():
    d = 0
    def f(id_, label, typ='text', req=True, ac='', extra='', hint=''):
        r = ' required' if req else ''
        star = ' <span class="req" aria-hidden="true">*</span>' if req else ' <span style="font-weight:400">(facultatif)</span>'
        a = f' autocomplete="{ac}"' if ac else ''
        h = f'<p class="hint" id="{id_}-h">{hint}</p>' if hint else ''
        db = f' aria-describedby="{id_}-h"' if hint else ''
        return f'<div class="field"><label for="{id_}">{label}{star}</label><input id="{id_}" name="{id_}" type="{typ}"{a}{r}{db}{extra}>{h}<p class="msg">Merci de renseigner ce champ correctement.</p></div>'
    opts = ''.join(f'<option>{esc(c["name"])}</option>' for c in CATS) + '<option>Autre / plusieurs prestations</option>'
    mail = (f'<a href="mailto:{esc(CLIENT["email"])}">{esc(CLIENT["email"])}</a>') if CLIENT['email'] else todo('e-mail')
    body = f'''{banner('Contactez LR Sols', "Un projet de parquet, de sol souple, de moquette ou de rénovation murale en Vendée ? Remplissez le formulaire : je vous recontacte rapidement pour fixer un rendez-vous et établir votre devis gratuit.",
        d, [('index', 'Accueil'), (None, 'Contact')])}
<section class="sec sec-alt">
  <div class="wrap">
    <div class="contact-grid">
      <form class="form reveal" id="devis" novalidate aria-labelledby="form-t">
        <h2 id="form-t" style="font-size:1.5rem">Demande de devis</h2>
        <p class="hint" style="margin:-.4em 0 22px">Les champs marqués d'un astérisque (*) sont obligatoires.</p>
        <div class="form-row two">{f('nom', 'Nom', ac='family-name')}{f('prenom', 'Prénom', ac='given-name')}</div>
        <div class="form-row two">{f('telephone', 'Téléphone', 'tel', ac='tel', extra=' inputmode="tel" pattern="[0-9 +.()-]{10,}"')}{f('email', 'E-mail', 'email', ac='email')}</div>
        <div class="form-row two">{f('commune', 'Commune du chantier', ac='address-level2', hint='Ex. : La Roche-sur-Yon, Challans…')}{f('surface', 'Surface approximative (m²)', 'number', req=False, extra=' min="1" step="1" inputmode="numeric"')}</div>
        <div class="form-row"><div class="field"><label for="travaux">Type de travaux <span class="req" aria-hidden="true">*</span></label>
          <select id="travaux" name="travaux" required><option value="">Choisissez une prestation</option>{opts}</select><p class="msg">Merci de choisir un type de travaux.</p></div></div>
        <div class="form-row"><div class="field"><label for="message">Votre message <span class="req" aria-hidden="true">*</span></label>
          <textarea id="message" name="message" required placeholder="Décrivez votre projet : pièces concernées, revêtement actuel, délais souhaités…"></textarea><p class="msg">Merci de décrire votre projet en quelques mots.</p></div></div>
        <label class="consent"><input type="checkbox" id="rgpd" name="rgpd" required>
          <span>J'accepte que les informations saisies soient utilisées par LR Sols pour me recontacter au sujet de ma demande de devis. Elles ne seront ni cédées ni utilisées à d'autres fins. Voir la <a href="{href('politique-confidentialite', d)}">politique de confidentialité</a>. <span class="req" aria-hidden="true">*</span></span></label>
        <button class="btn btn-blue" type="submit">Envoyer ma demande {ic('arrow')}</button>
        <div class="form-ok" id="form-ok" tabindex="-1" role="status"><strong>Merci, votre demande est bien complète.</strong><br>Maquette de démonstration : l'envoi réel des messages sera activé lors de la mise en ligne {todo("adresse de réception des demandes")}.</div>
      </form>
      <aside class="info on-dark reveal d1" aria-labelledby="info-t">
        <h2 id="info-t">LR Sols</h2>
        <dl>
          <div><dt>{ic('tel')}Téléphone</dt><dd><a href="{tel_href()}">{tel_text()}</a></dd></div>
          <div><dt>{ic('mail')}E-mail</dt><dd>{mail}</dd></div>
          <div><dt>{ic('pin')}Adresse</dt><dd>{addr()}</dd></div>
          <div><dt>{ic('map')}Zone d'intervention</dt><dd>Vendée (85) et alentours : {', '.join(VILLES)}…</dd></div>
          <div><dt>{ic('clock')}Horaires</dt><dd>{val('horaires', 'horaires')}</dd></div>
        </dl>
      </aside>
    </div>
    <div class="map reveal">
      <iframe title="Carte de la Vendée, zone d'intervention de LR Sols" src="https://www.google.com/maps?q=Vend%C3%A9e,%20France&amp;z=9&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
    <p class="demo-note"><a href="https://www.google.com/maps/place/Vend%C3%A9e" rel="noopener">Voir la Vendée sur Google Maps {ic('arrow')}</a></p>
  </div>
</section>'''
    page('contact.html', 'Contact et devis gratuit en Vendée | LR Sols',
         "Contactez LR Sols, solier-moquettiste et parqueteur en Vendée, pour un devis gratuit : parquet, sols souples, LVT, moquette, murs et peinture.",
         body, 'contact', d, end_scripts=HOT)

# ---------------------------------------------------------------------------
# PAGES LÉGALES
# ---------------------------------------------------------------------------
def build_legal():
    d = 0
    T = todo
    body = f'''{banner('Mentions légales', '', d, [('index', 'Accueil'), (None, 'Mentions légales')])}
<section class="sec"><div class="wrap legal">
  <h2>Éditeur du site</h2>
  <p>Raison sociale : LR Sols — forme juridique : {T()}<br>Dirigeant et responsable de la publication : {val('prenom_nom', 'prénom et nom')}<br>
  Adresse : {val('adresse')} {val('cp_ville')}<br>Téléphone : {tel_text()} — E-mail : {val('email')}<br>
  SIRET : {val('siret')} — RCS / RM : {T()}<br>N° de TVA intracommunautaire : {T()}</p>
  <h2>Assurance professionnelle</h2>
  <p>Assurance responsabilité civile professionnelle et décennale : {T('nom et adresse de l’assureur, n° de contrat, couverture géographique')}</p>
  <h2>Hébergement</h2>
  <p>Hébergeur : {T('nom, adresse et téléphone de l’hébergeur')}</p>
  <h2>Propriété intellectuelle</h2>
  <p>L'ensemble des contenus de ce site (textes, logo, mise en page) est la propriété de LR Sols, sauf mention contraire. Toute reproduction, totale ou partielle, sans autorisation écrite préalable est interdite. Les photographies de démonstration proviennent de banques d'images libres de droits (Unsplash) et seront remplacées par les photos de chantier de LR Sols.</p>
  <h2>Responsabilité</h2>
  <p>LR Sols s'efforce de fournir des informations exactes et à jour, mais ne saurait être tenu responsable d'erreurs, d'omissions ou de l'indisponibilité temporaire du site. Les liens vers des sites tiers n'engagent pas la responsabilité de LR Sols.</p>
  <h2>Médiation de la consommation</h2>
  <p>Conformément au Code de la consommation, le client peut recourir gratuitement à un médiateur de la consommation : {T('nom et coordonnées du médiateur')}</p>
  <h2>Crédits</h2>
  <p>Conception du site : {T()}. Photographies de démonstration : Unsplash (licence Unsplash).</p>
</div></section>'''
    page('mentions-legales.html', 'Mentions légales | LR Sols, solier-moquettiste en Vendée',
         "Mentions légales du site de LR Sols, artisan solier-moquettiste et parqueteur en Vendée : éditeur, hébergeur, assurance et propriété intellectuelle.",
         body, '', d)

    body = f'''{banner('Politique de confidentialité', '', d, [('index', 'Accueil'), (None, 'Politique de confidentialité')])}
<section class="sec"><div class="wrap legal">
  <p>Cette politique explique comment LR Sols collecte et utilise les données personnelles transmises via ce site, conformément au Règlement général sur la protection des données (RGPD) et à la loi Informatique et Libertés.</p>
  <h2>Responsable du traitement</h2>
  <p>LR Sols, représenté par {val('prenom_nom', 'prénom et nom')} — {val('adresse')} {val('cp_ville')} — {val('email')}</p>
  <h2>Données collectées</h2>
  <p>Via le formulaire de contact : nom, prénom, téléphone, adresse e-mail, commune du chantier, type de travaux, surface approximative et contenu du message. Aucune donnée n'est collectée à votre insu.</p>
  <h2>Finalité et base légale</h2>
  <p>Ces données servent uniquement à répondre à votre demande, à vous recontacter et à établir un devis. Le traitement repose sur votre consentement, exprimé en cochant la case prévue à cet effet, et sur les mesures précontractuelles prises à votre demande.</p>
  <h2>Destinataires</h2>
  <p>Les données sont destinées exclusivement à LR Sols. Elles ne sont ni vendues, ni louées, ni cédées à des tiers. Prestataire technique d'envoi des formulaires et d'hébergement : {T()}</p>
  <h2>Durée de conservation</h2>
  <p>Les demandes sans suite sont conservées au maximum {T('durée, ex. 3 ans')} à compter du dernier contact. Les données des clients sont conservées pendant la durée nécessaire à la relation commerciale puis selon les obligations légales.</p>
  <h2>Vos droits</h2>
  <p>Vous disposez d'un droit d'accès, de rectification, d'effacement, de limitation, d'opposition et de portabilité de vos données, ainsi que du droit de retirer votre consentement à tout moment. Pour les exercer, écrivez à {val('email')}. Vous pouvez également introduire une réclamation auprès de la CNIL (www.cnil.fr).</p>
  <h2>Cookies</h2>
  <p>Ce site n'utilise pas de cookies publicitaires ni de mesure d'audience. La carte Google Maps intégrée à la page Contact peut déposer des cookies propres à Google lorsqu'elle est affichée. {T('outil de mesure d’audience éventuel et bandeau de consentement')}</p>
  <p><em>Dernière mise à jour : {T('date')}</em></p>
</div></section>'''
    page('politique-confidentialite.html', 'Politique de confidentialité | LR Sols, Vendée',
         "Politique de confidentialité de LR Sols, artisan solier-moquettiste en Vendée : données collectées par le formulaire de devis, finalités, durée de conservation et droits RGPD.",
         body, '', d)

def build_extras():
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for p in PAGES: f.write(f'  <url><loc>{canon(p)}</loc></url>\n')
        f.write('</urlset>\n')
    with open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(f'User-agent: *\nAllow: /\nSitemap: {CLIENT["site_url"].rstrip("/")}/sitemap.xml\n')

if __name__ == '__main__':
    build_home(); build_prestations(); build_realisations(); build_contact(); build_legal(); build_extras()
    print(f'{len(PAGES)} pages générées ({"URL propres" if CLEAN else "liens .html"}).')
