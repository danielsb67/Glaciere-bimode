# Glacière bi-mode

**Refroidisseur d'appoint 100 % imprimé en 3D (PETG), à bouteilles d'eau congelées.
Fonctionne avec un ventilateur PC 120 mm — et continue de refroidir sans électricité pendant les coupures.**

![Licence](https://img.shields.io/badge/licence-MIT-green) ![PETG](https://img.shields.io/badge/mati%C3%A8re-PETG-blue) ![Plateau](https://img.shields.io/badge/plateau-300%C3%97300%20mm-orange)

![Assemblage complet](docs/rendu_assemblage.png)

## Principe

Trois bouteilles congelées (Ø 100 × 320 mm) dans une colonne à double paroi. Un ventilateur
120 mm souffle l'air chaud de la pièce sur les bouteilles ; l'air refroidi ressort par
quatre buses orientables en bas.

* **Mode forcé** : ventilateur 2–5 W (12 V, tient des heures sur une powerbank USB-PD + câble trigger).
* **Mode passif** : ventilateur éteint, l'air froid — plus dense — draine tout seul par les buses
  basses pendant que l'air chaud entre par l'ouverture du ventilateur (thermosiphon inversé). **0 W.**

| Coupe de principe | Coupe diagonale (ports) |
|---|---|
| ![Coupe A](docs/coupe_A.png) | ![Coupe B](docs/coupe_B.png) |

## Caractéristiques

| | |
|---|---|
| Encombrement | Ø 276 × 420 mm (445 mm avec ventilateur) |
| Charge froide | 3 bouteilles ≈ 6 kg de glace ≈ **560 Wh** de froid |
| Puissance de refroidissement | ~100–250 W (décroissante), autonomie 3–5 h par charge |
| ΔT air sortant | −5 à −8 °C selon régime ventilateur |
| Consommation | 2–5 W (forcé) / 0 W (passif) |
| Section de sortie | 4 ports Ø 40 mm = 50 cm² |
| Isolation | double coque 2 mm + lame d'air 8 mm (limite la condensation externe) |
| Masse imprimée | ≈ 2,7 kg de PETG |

## Nomenclature (BOM)

| Qté | Élément | Remarque |
|---|---|---|
| ~2,7 kg | Filament PETG | 2 bobines |
| 1 | Ventilateur PC 120 × 25 mm, 12 V (PWM de préférence) | souffle **vers le bas** |
| 4 | Vis de ventilateur (autoformeuses fournies ou M4) | entraxe 105 mm |
| 6 | Bouteilles Ø ~100 × 320 mm | 3 en service + 3 au congélateur |
| 1 | Alimentation 12 V ou powerbank USB-PD + câble trigger 12 V | option coupure |
| — | Joint silicone ou mousse EPDM | optionnel, emboîtements |

## Impression

| Fichier | Qté | Masse | Notes |
|---|---|---|---|
| `stl/01_base.stl` | 1 | ~765 g | 6 couches pleines en fond (étanchéité du bac à condensats) |
| `stl/02_anneau_x2.stl` | **2** | ~708 g/pce | |
| `stl/03_couvercle_ventilo.stl` | 1 | ~455 g | grille intégrée |
| `stl/04_buse_45deg_x4.stl` | 4 | ~20 g/pce | face d'entrée sur le plateau |
| `stl/05_bouchon_port.stl` | 0–4 | ~27 g | pour fermer des ports |
| `stl/06_bouchon_drain.stl` | 1 | ~3 g | |

**Réglages PETG** : buse 240–250 °C, plateau 80 °C, couches 0,28 mm, 3 périmètres,
remplissage 15 % gyroïde, **aucun support** (perçages horizontaux en goutte d'eau).
`assemblage_complet.stl` sert uniquement à la visualisation.

Astuce canicule : imprimer d'abord `01_base` + un seul `02_anneau` + `03_couvercle` —
version courte utilisable immédiatement avec des glaçons ou 3 bouteilles de 50 cl debout.

## Assemblage

1. Visser le ventilateur sur le couvercle, flux orienté **vers le bas** (flèche sur la tranche du ventilateur).
2. Empiler : base → anneau → anneau → couvercle. Les lames coniques s'auto-centrent (jeu 0,3 mm).
   Option : cordon de silicone ou mousse EPDM dans les emboîtements.
3. Insérer les 4 buses dans les ports (rotation libre à 360° pour orienter le flux), le bouchon dans le drain.
4. Charger 3 bouteilles congelées par le haut (le couvercle se retire d'un geste), refermer.

## Utilisation

* **Forcé** : PWM 40–60 % — plus silencieux et air plus froid en sortie. À fond : plus de débit, ΔT moindre.
* **Coupure de courant** : ventilateur off (ou couvercle légèrement entrouvert), buses pointées vers le bas,
  l'appareil continue en drainage gravitaire (~15–30 W de froid). Powerbank + trigger 12 V pour garder le débit.
* **Rotation** : 2 jeux de bouteilles ; remplir à **~90 %** (la glace gonfle), congeler couchées si possible.
* **Condensats** : l'humidité de l'air condense sur les bouteilles et s'égoutte dans le bac ; vider par
  le drain (bouchon bas) toutes les quelques recharges.
* Diriger le flux **sur les personnes** (lit, bureau) : c'est là que l'effet est maximal.

## Performances et limites — honnêtement

La fusion de la glace stocke 334 kJ/kg (~93 Wh/kg). Trois bouteilles ≈ 560 Wh de froid : de quoi
tempérer **une zone d'1 à 2 m** (poste de travail, lit) pendant 3 à 5 h, pas de climatiser une pièce
(un climatiseur = 2 000 W+). Le froid est « produit » par votre congélateur (COP ≈ 1,5–2) : la glacière
est un *stockage* déplaçable, pas une machine frigorifique.

Pour faire baisser la pièce elle-même : extraction d'air nocturne fenêtre ouverte + occultation
réfléchissante le jour. Cet appareil complète, il ne remplace pas.

## Personnalisation

Le modèle est entièrement paramétrique — tout est dans le dictionnaire `PAR` de
[`generate_cooler.py`](generate_cooler.py) : nombre et diamètre de bouteilles, hauteurs,
épaisseurs, Ø des ports, taille du ventilateur…

```bash
pip install manifold3d trimesh
python generate_cooler.py     # régénère tous les STL dans ./stl
```

Le script vérifie automatiquement que les pièces tiennent sur le plateau et que les meshes
sont étanches (watertight).

## Arborescence

```
├── generate_cooler.py     # générateur paramétrique (manifold3d + trimesh)
├── stl/                   # pièces prêtes à trancher
├── docs/                  # coupes techniques et rendus
└── LICENSE                # MIT
```

---

## English summary

**Bi-mode ice cooler** — a fully 3D-printed (PETG) personal cooler running on frozen water
bottles (Ø 100 × 320 mm × 3, ≈ 560 Wh of cold). A 120 mm PC fan (2–5 W) blows room air over
the bottles; cooled air exits through four swiveling 45° nozzles. During power outages it
keeps working **passively**: dense cold air drains through the low nozzles by gravity
(reverse thermosiphon, 0 W). Double-wall insulated body, stackable sections that fit a
300 × 300 mm bed, drip tray with drain plug, no supports needed. Fully parametric
(`generate_cooler.py`, manifold3d + trimesh). Print settings: PETG 240–250 °C, 3 walls,
15 % gyroid. MIT license.

