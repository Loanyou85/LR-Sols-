# LR Sols : site vitrine (maquette de démonstration)

Site statique (HTML, CSS et JavaScript, sans dépendance) de 18 pages :

| Page | Fichier |
|---|---|
| Accueil | `index.html` |
| Mes prestations | `prestations.html` |
| Mes réalisations (vue d'ensemble, 12 cartes) | `realisations.html` |
| 12 pages de réalisations | `realisations/parquet.html`, `lino`, `sols-souples`, `lvt`, `toile-de-verre`, `peinture`, `papier-peint`, `escaliers`, `concept-douche`, `ragreage`, `moquette`, `lames-pvc` |
| Contact | `contact.html` |
| Mentions légales et Politique de confidentialité | `mentions-legales.html`, `politique-confidentialite.html` |

Toutes les pages sont générées par `build.py` (Python 3, aucune installation) :

```bash
python3 build.py
```

## 1. Renseigner les informations du client

Tout ce qui manque apparaît sur le site sous la forme d'un repère encadré **[À COMPLÉTER]**.
On renseigne les informations **une seule fois**, en haut de `build.py` (bloc `CLIENT` : prénom et nom,
années d'expérience, téléphone, e-mail, adresse, horaires, SIRET, domaine), puis on relance `python3 build.py`.
Les champs propres aux mentions légales (assureur, hébergeur, médiateur…) se complètent directement dans `build.py`,
section « PAGES LÉGALES ».

## 2. Remplacer les photos

Les photos de démonstration proviennent d'Unsplash (libres de droits, liste complète dans `assets/img/CREDITS-PHOTOS.txt`).
Pour mettre les vraies photos de chantier :

- **Galeries** : `assets/img/<prestation>/<prestation>-01.jpg`, `-02.jpg`… (format 4:3 conseillé, environ 1400 × 1050 px, JPEG ≤ 300 Ko).
  Il suffit de remplacer les fichiers en gardant les mêmes noms.
- **Nombre de photos et textes alternatifs** : `assets/img/photos.json` (une ligne de description par photo).
  Pour ajouter une 10e, 11e ou 12e photo, ajouter le fichier `-10.jpg` et une ligne dans la liste, puis relancer `build.py`.
- La première photo de chaque prestation sert aussi de carte sur « Mes réalisations » et de fond du bandeau titre.

## 3. Hero de l'accueil

Faute de photo libre de droits assez profonde (pièce très longue en parquet, point de fuite central), le fond est une
**pièce en 3D dessinée en CSS** : sol en parquet de chêne qui défile très lentement vers le visiteur, murs blancs,
lumière au fond, zoom lent (1 → 1,08 en 20 s), parallaxe (désactivée sur mobile), vignettage bleu et léger flou des bords.

Pour utiliser une vraie photo : la déposer dans `assets/img/hero.jpg`, mettre `"hero_mode": "photo"` dans
`assets/img/photos.json` et relancer `build.py`. Les mêmes effets (parallaxe, zoom, vignettage, flou) s'appliquent à la photo.

## 4. Mise en ligne

- **Liens** : par défaut, les liens se terminent par `.html` : le site s'ouvre partout, même en double-cliquant sur `index.html`.
- **URL propres** (`/realisations/parquet`) : `python3 build.py --clean-urls`, puis hébergement Apache (OVH, o2switch, Ionos…)
  avec le fichier `.htaccess` fourni, ou Netlify / Cloudflare Pages (qui gèrent ces URL d'office).
- Renseigner le domaine définitif (`site_url`) : il sert aux balises canoniques, au `sitemap.xml` et au `robots.txt`.
- **Formulaire de contact** : dans la maquette, il vérifie les champs mais n'envoie rien. À brancher sur un service
  d'envoi (Formspree, Web3Forms, script PHP de l'hébergeur…) en ajoutant l'attribut `action` au formulaire `#devis`
  dans `build.py` et en retirant l'interception de l'envoi dans `assets/js/main.js`.

## Référencement et accessibilité (déjà en place)

- Balises `title` et `meta description` uniques par page (« … en Vendée | LR Sols »), un seul H1 par page.
- Données structurées `HomeAndConstructionBusiness` (LocalBusiness) sur chaque page, avec la zone d'intervention.
- Images en lazy-loading avec dimensions fixées, textes alternatifs descriptifs.
- Menu « Mes réalisations » utilisable au clavier (Entrée/Espace pour ouvrir, Échap pour fermer), lien d'évitement,
  focus visible, visionneuse photo au clavier (flèches et Échap) et au doigt (balayage), animations coupées
  si l'utilisateur a demandé à réduire les mouvements.
