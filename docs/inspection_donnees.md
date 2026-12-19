# Inspection des données brutes

## Fichiers en double (même empreinte SHA-256)

- **Contenu identique** :
  - cout-de-construction-au-niveau-des-agglomerations-de-la-region-draa-tafilalet → `cout/cout_construction_07_marrakech_safi.csv`
  - cout-de-construction-au-niveau-des-agglomerations-de-la-region-marrakech-safi → `cout/cout_construction_07_marrakech_safi.csv`

## Détail par fichier

### `cout\cout_construction_02_oriental.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6144 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Oriental (en DH)`
- valeurs « Non disponible » : 1720
- `Agglomération` (8 valeurs) : Berkane | Bouarfa | Driouch | Guercif | Jerada | Nador | Oujda | Taourirt
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (19 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Oriental (en DH)` (numérique) : min 0.00 · médiane 289.86 · max 5866.04

### `cout\cout_construction_03_fes_meknes.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6552 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Fès-Meknès (en DH)`
- valeurs « Non disponible » : 382
- `Agglomération` (9 valeurs) : Ain Chkef | Azrou | El Hajeb | Fès | Grand Meknès | Missour | Sefrou | Taounate | Taza
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (12 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Coût de construction des agglomérations de la région Fès-Meknès (en DH)` (numérique) : min 0.00 · médiane 230.24 · max 5651.33

### `cout\cout_construction_04_rabat_sale_kenitra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **5824 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Rabat-Salé-Kénitra (en DH)`
- valeurs « Non disponible » : 1024
- `Agglomération` (7 valeurs) : Khémisset | Kénitra | Rabat | Salé | Sidi Kacem | Sidi Slimane | Témara
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Rabat-Salé-Kénitra (en DH)` (numérique) : min 7.57 · médiane 325.26 · max 7157.58

### `cout\cout_construction_05_beni_mellal_khenifra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **3640 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Béni Mellal-Khénifra (en DH)`
- valeurs « Non disponible » : 728
- `Agglomération` (5 valeurs) : Azilal | Béni Mellal | Fquih Ben Salah | Khouribga | Khénifra
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Coût de construction des agglomérations de la région Béni Mellal-Khénifra (en DH)` (numérique) : min 13.09 · médiane 271.12 · max 3366.26

### `cout\cout_construction_06_casablanca_settat.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6552 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Casablanca-Settat (en DH)`
- valeurs « Non disponible » : 720
- `Agglomération` (9 valeurs) : Benslimane | Berrechid | Casablanca | El Jadida | Mohammadia | Médiouna | Nouaceur | Settat | Sidi Bennour
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Coût de construction des agglomérations de la région Casablanca-Settat (en DH)` (numérique) : min 0.00 · médiane 321.76 · max 6488.59

### `cout\cout_construction_07_marrakech_safi.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6656 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Marrakech-Safi (en DH)`
- valeurs « Non disponible » : 1680
- `Agglomération` (8 valeurs) : Al Haouz | Ben Guérir | Chichaoua | El Kelaâ des Sraghna | Essaouira | Marrakech | Safi | Youssoufia
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Marrakech-Safi (en DH)` (numérique) : min 0.00 · médiane 309.67 · max 6537.39

### `cout\cout_construction_09_souss_massa.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **4992 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Souss-Massa (en DH)`
- valeurs « Non disponible » : 896
- `Agglomération` (6 valeurs) : Agadir | Biougra | Inzegane | Taroudant | Tata | Tiznit
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Souss-Massa (en DH)` (numérique) : min 8.70 · médiane 324.10 · max 4976.60

### `cout\cout_construction_10_guelmim_oued_noun.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **2912 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Guelmim-Oued Noun (en DH)`
- valeurs « Non disponible » : 1176
- `Agglomération` (4 valeurs) : Assa | Guelmim | Sidi Ifni | Tan Tan
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Coût de construction des agglomérations de la région Guelmim-Oued Noun (en DH)` (numérique) : min 9.00 · médiane 297.50 · max 4076.04

### `cout\cout_construction_11_laayoune_sakia_el_hamra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **3328 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Laâyoune-Sakia El Hamra (en DH)`
- valeurs « Non disponible » : 1400
- `Agglomération` (4 valeurs) : Boujdour | Es-Semara | Laâyoune | Tarfaya
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Laâyoune-Sakia El Hamra (en DH)` (numérique) : min 6.52 · médiane 334.96 · max 5635.34

### `cout\cout_construction_12_dakhla_oued_ed_dahab.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **1664 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Dakhla-Oued Ed-Dahab (en DH)`
- valeurs « Non disponible » : 176
- `Agglomération` (2 valeurs) : AOUSSERD | DAKHLA
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (12 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Dakhla-Oued Ed-Dahab (en DH)` (numérique) : min 0.00 · médiane 191.82 · max 5530.20

### `cout\cout_construction_regions.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **9504 lignes** × 6 colonnes
- colonnes : `Région`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction (en DH)`
- valeurs « Non disponible » : 712
- `Région` (12 valeurs) : Béni Mellal-Khénifra | Casablanca-Settat | Dakhla-Oued Ed-Dahab | Drâa-Tafilalet | Fès-Meknès | Guelmim-Oued Noun | Laâyoune-Sakia El Hamra | Marrakech-Safi | Oriental | Rabat-Salé-Kénitra | Souss-Massa | Tanger-Tétouan-Al Hoceïma
- `Type` (6 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Total Région | Total agglomération | Villa
- `Standing` (10 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Région | Total Villa | Total agglomération
- `Corps de métier` (23 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Standing | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Région | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction (en DH)` (numérique) : min 7.25 · médiane 339.89 · max 7157.58

### `indice\cout_construction_01_tanger_tetouan_al_hoceima.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6656 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Coût de construction des agglomérations de la région Tanger-Tétouan-Al Hoceïma (en DH)`
- valeurs « Non disponible » : 1728
- `Agglomération` (8 valeurs) : Al Hoceima | Chefchaouen | Fahs Anjra | Larache | M'Diq Fnideq | Ouezzane | Tanger | Tétouan
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Coût de construction des agglomérations de la région Tanger-Tétouan-Al Hoceïma (en DH)` (numérique) : min 9.00 · médiane 318.00 · max 6749.89

### `indice\indice__01_tanger_tetouan_al_hoceima.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6656 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Tanger-Tétouan-Al Hoceïma`
- valeurs « Non disponible » : 1728
- `Agglomération` (8 valeurs) : Al Hoceima | Chefchaouen | Fahs Anjra | Larache | M'Diq Fnideq | Ouezzane | Tanger | Tétouan
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Tanger-Tétouan-Al Hoceïma` (numérique) : min 85.71 · médiane 104.94 · max 143.62

### `indice\indice_cout05_beni_mellal_khenifra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **3640 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Béni Mellal-Khénifra`
- valeurs « Non disponible » : 728
- `Agglomération` (5 valeurs) : Azilal | Béni Mellal | Fquih Ben Salah | Khouribga | Khénifra
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Indice du coût de construction des agglomérations de la région Béni Mellal-Khénifra` (numérique) : min 61.98 · médiane 103.09 · max 310.55

### `indice\indice_cout_construction_02_oriental.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6144 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Oriental`
- valeurs « Non disponible » : 1856
- `Agglomération` (8 valeurs) : Berkane | Bouarfa | Driouch | Guercif | Jerada | Nador | Oujda | Taourirt
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (19 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Oriental` (numérique) : min 0.00 · médiane 104.97 · max 125.98

### `indice\indice_cout_construction_03_fes_meknes.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6552 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Fès-Meknès`
- valeurs « Non disponible » : 1056
- `Agglomération` (9 valeurs) : Ain Chkef | Azrou | El Hajeb | Fès | Grand Meknès | Missour | Sefrou | Taounate | Taza
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (12 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Indice du coût de construction des agglomérations de la région Fès-Meknès` (numérique) : min 0.00 · médiane 101.48 · max 704.80

### `indice\indice_cout_construction_04_rabat_sale_kenitra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **5824 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Rabat-Salé-Kénitra`
- valeurs « Non disponible » : 1024
- `Agglomération` (7 valeurs) : Khémisset | Kénitra | Rabat | Salé | Sidi Kacem | Sidi Slimane | Témara
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Rabat-Salé-Kénitra` (numérique) : min 49.55 · médiane 104.88 · max 222.53

### `indice\indice_cout_construction_06_casablanca_settat.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6552 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Casablanca-Settat`
- valeurs « Non disponible » : 720
- `Agglomération` (9 valeurs) : Benslimane | Berrechid | Casablanca | El Jadida | Mohammadia | Médiouna | Nouaceur | Settat | Sidi Bennour
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Indice du coût de construction des agglomérations de la région Casablanca-Settat` (numérique) : min 0.00 · médiane 102.18 · max 467.92

### `indice\indice_cout_construction_07_marrakech_safi.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **6656 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Marrakech-Safi`
- valeurs « Non disponible » : 1680
- `Agglomération` (8 valeurs) : Al Haouz | Ben Guérir | Chichaoua | El Kelaâ des Sraghna | Essaouira | Marrakech | Safi | Youssoufia
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Marrakech-Safi` (numérique) : min 0.00 · médiane 103.35 · max 1299.41

### `indice\indice_cout_construction_08_draa_tafilalet.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **4160 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Drâa-Tafilalet`
- valeurs « Non disponible » : 1408
- `Agglomération` (5 valeurs) : Errachidia | Midelt | Ouarzazate | Tinghir | Zagora
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Drâa-Tafilalet` (numérique) : min 26.72 · médiane 104.62 · max 1051.24

### `indice\indice_cout_construction_09_souss_massa.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **4992 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Souss-Massa`
- valeurs « Non disponible » : 896
- `Agglomération` (6 valeurs) : Agadir | Biougra | Inzegane | Taroudant | Tata | Tiznit
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Souss-Massa` (numérique) : min 22.46 · médiane 101.73 · max 735.61

### `indice\indice_cout_construction_10_guelmim_oued_noun.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **2912 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Guelmim-Oued Noun`
- valeurs « Non disponible » : 1176
- `Agglomération` (4 valeurs) : Assa | Guelmim | Sidi Ifni | Tan Tan
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Immeuble | Total Maison Marociane | Total Villa | Total agglomération
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Immeuble | Total Maison Marocaine | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2023 (7 valeurs)
- `Indice du coût de construction des agglomérations de la région Guelmim-Oued Noun` (numérique) : min 51.35 · médiane 102.37 · max 639.73

### `indice\indice_cout_construction_regions.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **9504 lignes** × 6 colonnes
- colonnes : `Région`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indices des coûts`
- valeurs « Non disponible » : 728
- `Région` (12 valeurs) : Béni Mellal-Khénifra | Casablanca-Settat | Dakhla-Oued Ed-Dahab | Drâa-Tafilalet | Fès-Meknès | Guelmim-Oued Noun | Laâyoune-Sakia El Hamra | Marrakech-Safi | Oriental | Rabat-Salé-Kénitra | Souss-Massa | Tanger-Tétouan-Al Hoceïma
- `Type` (6 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Total Région | Total agglomération | Villa
- `Standing` (10 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Région | Total Villa | Total agglomération
- `Corps de métier` (23 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Standing | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Région | Total Villa | Total agglomération
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indices des coûts` (numérique) : min 22.20 · médiane 103.16 · max 6749.89

### `indice\indice_cout_dakhla_oued_ed_dahab.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **1664 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Dakhla-Oued Ed-Dahab`
- valeurs « Non disponible » : 192
- `Agglomération` (2 valeurs) : AOUSSERD | DAKHLA
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (12 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Dakhla-Oued Ed-Dahab` (numérique) : min 0.00 · médiane 100.00 · max 168.42

### `indice\indice_cout_ion_11_laayoune_sakia_el_hamra.csv`
- encodage : `utf-8-sig` · séparateur : `;` · **3328 lignes** × 6 colonnes
- colonnes : `Agglomération`, `Type`, `Standing`, `Corps de métier`, `Année`, `Indice du coût de construction des agglomérations de la région Laâyoune-Sakia El Hamra`
- valeurs « Non disponible » : 1408
- `Agglomération` (4 valeurs) : Boujdour | Es-Semara | Laâyoune | Tarfaya
- `Type` (4 valeurs) : Immeuble | Maison Marocaine | Total Agglomération | Villa
- `Standing` (8 valeurs) : Economique | Haut Standing | Moyen Standing | Social | Total Agglomération | Total Immeuble | Total Maison Marociane | Total Villa
- `Corps de métier` (20 valeurs) : Autres travaux | Electricité | Gros œuvre | Menuiserie bois, aluminium ou fer | Peinture, plâtre et vitrerie | Plomberie et sanitaire | Revêtement des sols et murs | ST Immeuble Economique | ST Immeuble Haut Standing | ST Immeuble Moyen Standing | ST Immeuble Social | ST Maison Marocaine Moyen Standing | ST Maison Marocaine Économique | ST Villa Economique | ST Villa Haut Standing | ST Villa Moyen Standing | Total Agglomération | Total Immeuble | Total Maison Marocaine | Total Villa
- `Année` (années) : 2017 → 2024 (8 valeurs)
- `Indice du coût de construction des agglomérations de la région Laâyoune-Sakia El Hamra` (numérique) : min 45.20 · médiane 101.47 · max 373.26
