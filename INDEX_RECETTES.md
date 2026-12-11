# Tableau de Bord & Cartographie de la Gamme — Laboratoire Tourage & Boulangerie
## Référentiel Général Homologué Production (38 Produits + Annexe Prestige)

> **Cadre de travail & Règle d'or :** L'ensemble des recettes historiques issues des archives (`recettes/archives/legacy/`) est sanctuarisé comme base de référence documentaire étalon. L'intégralité du catalogue (38 produits répartis sur les pôles de fabrication) a été auditée de zéro à la lumière des 37 traités scientifiques et manuels constructeurs (`docs/INDEX_GLOBAL_SOURCES_ET_RECHERCHE.md`), recalculée au standard boulanger strict (Base 1 000 g de farine / 100,0 % avec pourcentages meuniers et extrapolations cuves industrielles) et formalisée selon le gabarit officiel d'atelier en **Double-Page Vis-à-Vis** (Page Gauche : Poste de Pesée haute lisibilité / Page Droite : Poste Conduite Machine, Thermomécanique, Barèmes de Cuisson et HACCP).  
> **Suivi des évolutions & Versioning :** Chaque modification d'une recette homologuée est consignée dans [recettes/CHANGELOG_RECETTES.md](recettes/CHANGELOG_RECETTES.md) avec snapshot figé dans [recettes/archives/historique_versions/](recettes/archives/historique_versions/) et tags Git (`recette-<famille>-vX.Y`).

---

## Synthèse Générale d'Avancement du Catalogue

| Pôle de Fabrication | Nb Produits | Validés Production (`🟢`) | En Cours (`🔵`) | Statut d'Homologation |
| :--- | :---: | :---: | :---: | :---: |
| **1. Viennoiseries Feuilletées (PLF & Tourage)** | 10 | **10** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **2. Viennoiserie Générale & Pâtes Levées Riches** | 4 | **4** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **3. Biscuiterie, Cakes & Pâtisserie Nomade** | 10 | **10** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **4. Pâtisserie Boulangère Traditionnelle & Bases** | 6 | **6** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **5. Pôle Crêperie Industrielle (Girocrêpes) & Traiteur** | 5 | **5** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **6. Panification de Tradition Française** | 1 | **1** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **7. Référentiels d'Atelier & Documents Transverses** | 5 | **5** | 0 | 🟢 **100 % HOMOLOGUÉ R&D** |
| **ANNEXE PRESTIGE (Éditions Limitées Haute Pâtisserie)** | 1 | **1** | 0 | ⭐ **HOMOLOGUÉ PRESTIGE** |
| **TOTAL GÉNÉRAL DU LABORATOIRE** | **42** | **42** | **0** | 🟢 **CATALOGUE 100 % HOMOLOGUÉ** |

---

## 1. Viennoiseries Feuilletées & Pâtes Tourées (PLF & Tourage)

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `V-PLF-01` | **Croissant d'Excellence PAC** | 75 g | Poussé-Surgelé (PAC), 1D+1S (12 films), Croissomat SCM50 — **v3.3 (Levure 5 %, Kimo 3 %, V1 25 min Bongard 200 kg)** | [Fiche d'Atelier](recettes/catalogue/croissant-pac-excellence.md) | 🟢 Validé Production (v3.3) |
| `V-PLF-02` | **Pain au Chocolat Équerré PAC** | 85 g (75g pâte + 10g choco) | Poussé-Surgelé (PAC), Tourage 1D+1S unifié (12 films), Polyline, Guillotine équerre | [Fiche d'Atelier](recettes/catalogue/pain-chocolat-equerre-pac.md) | 🟢 Validé Production |
| `V-PLF-03` | **Pain aux Raisins (Escargot) PAC** | 90 g (55g pâte + 20g crème + 15g raisins) | Poussé-Surgelé (PAC), Raisins secs bruts anti-synérèse, Sirop 44° Brix sortie four | [Fiche d'Atelier](recettes/catalogue/pain-raisins-escargot-pac.md) | 🟢 Validé Production |
| `V-PLF-04` | **Pain Suisse (Chocolatines) PAC** | 120 g (70g pâte + 35g crème + 15g pépites) | Poussé-Surgelé (PAC), Bande 28 x 4,8 cm, Pliage manuel portefeuille | [Fiche d'Atelier](recettes/catalogue/pain-suisse-chocolatine-pac.md) | 🟢 Validé Production |
| `V-PLF-05` | **Oranais aux Abricots PAC** | 100 g (60g pâte + 25g crème + 15g abricots) | Poussé-Surgelé (PAC), Abricots oreillons post-pousse (anti-détrempe), Carrés 12x12 cm | [Fiche d'Atelier](recettes/catalogue/oranais-abricots-pac.md) | 🟢 Validé Production |
| `V-PLF-06` | **Cinnamon Roll Feuilleté PAC** | 75 g (55g pâte + 20g beurre-cannelle) | Roulage régulier, Marge nue 35 mm (anti-déroulement), Caissettes tulipes 90 mm | [Fiche d'Atelier](recettes/catalogue/cinnamon-roll-feuillete-pac.md) | 🟢 Validé Production |
| `V-PLF-07` | **Cruffin Atelier PAC** | 80 g de pâte tourée | Fente axiale & torsion tulipée, Moules hauts cannelés, Sucre vanillé de finition | [Fiche d'Atelier](recettes/catalogue/cruffin-atelier-pac.md) | 🟢 Validé Production |
| `V-KOU-01` | **Kouign-Amann Individuel (Roulé Spirale)** | 100 g | 100 % Gruau T45, 2 tours simples, portefeuille beurre-sucre à J (zéro beurre manié), moules silicone sous grille | [Dossier R&D](recettes/catalogue/kouign-amann-pac.md) • [Fiche 05](recettes/fiches_atelier_operateurs/05-fiche-atelier-kouign-amann.md) | 🟢 Validé Production (v2.1) |
| `V-KOU-02` | **Kouign-Amann Partage (4 & 6 pers)** | 400 g / 600 g | 100 % Gruau T45, portefeuille beurre-sucre à J, double pliage octogone, fleur de sel Guérande, sous grille | [Dossier R&D](recettes/catalogue/kouign-amann-pac.md) • [Fiche 05](recettes/fiches_atelier_operateurs/05-fiche-atelier-kouign-amann.md) | 🟢 Validé Production (v2.1) |
| `P-FEU-01` | **Feuilletage Inversé Universel (Manié)** | Bande 3,0 mm | Beurre manié extérieur, 1 tour simple + 2 tours doubles (48 films lipidiques), Rondo Compas | [Dossier R&D](recettes/catalogue/feuilletage-inverse-universel.md) • [Fiche 08](recettes/fiches_atelier_operateurs/08-fiche-atelier-feuilletage-inverse-universel.md) | 🟢 Validé Production |

---

## 2. Viennoiserie Générale & Pâtes Levées Riches

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `V-VIE-01` | **Pain Viennois Nature PAC** | 280 g cru (~266 g cuit) | **Zéro pâte fermentée (0 % PF) · Méthode Directe + Soft'r/Kimo (1,5%/1,5%)**, Bac 5 600 g (20×280 g), 30 bacs | [Fiche d'Atelier](recettes/catalogue/v-vie-01-pain-viennois-nature-pac.md) | 🟢 Validé Production (v3.3) |
| `V-VIE-02` | **Pain Viennois Pépites Chocolat PAC** | 140 g cru (~133 g cuit) | **Zéro pâte fermentée (0 % PF) · Méthode Directe + Soft'r/Kimo**, Bac 5 600 g (40×140 g), pépites 50% V1, 30 bacs | [Fiche d'Atelier](recettes/catalogue/v-vie-02-pain-viennois-chocolat-pac.md) | 🟢 Validé Production (v3.3) |
| `V-VIE-ESSAI` | **Pains Viennois à l'Huile (Essais R&D Filets)** | 280 g / 140 g cru | **Huile de Colza 12% + Filets Métal**, Bac 5 600 g, Alternative sans morceaux OPALE | [Dossier R&D Essais](recettes/catalogue/v-vie-01-bis-pain-viennois-huile-pac-essais.md) • [Fiche Essai Atelier](recettes/fiches_atelier_operateurs/fiche-essai-atelier-viennois-huile-pac.md) | 🔬 En Essai Atelier |
| `V-BRI-01` | **Petite Brioche Individuelle au Sucre PAC** | 75 g cru (~75 g fini) | **Huile de Colza + Soft'r/Kimo**, Bac 6 000 g (80 pcs 75g via 20x4), Dorure Bamix | [Fiche d'Atelier](recettes/catalogue/brioche-individuelle-sucre-pac.md) | 🟢 Validé Production |
| `V-BRI-02` | **Brioche Fine Artisanale / Nanterre** | 400 g cru (8 boules de 50 g) | **Pur Beurre 45% + Froid +4 °C**, Bac 4 000 g (10 pcs 400g), Format Nanterre / Tressée | [Fiche d'Atelier](recettes/catalogue/brioche-fine-nanterre.md) | 🟢 Validé Production |

---

## 3. Biscuiterie, Cakes & Pâtisserie Nomade

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `B-BRK-01` | **Brookie Cadres Inox 60x40 (56x36 cm)** | 115 g (30 parts) | Appareil brownie 2 260 g + cookie laminé 5,5 mm 1 200 g, Découpe sans chute 11,2x6,0 cm | [Fiche d'Atelier](recettes/catalogue/brookie-cadres-60x40.md) | 🟢 Validé Production |
| `B-BRW-01` | **Brownie Fondant Intense Chocolat (56x36 cm)** | 85 g (35 parts) | Chocolat 55% + huile colza + extrait Trablit, Coulage 3 000 g, Découpe carrés 8,0x7,2 cm | [Fiche d'Atelier](recettes/catalogue/brownie-fondant-chocolat.md) | 🟢 Validé Production |
| `B-CKI-01` | **Cookie Classique Chunks Chocolat Noir** | 80 g cru | Cassonade 68% / blanc 32%, Poudre à crème, Cuves 80 & 160 kg, Cuisson 165 °C | [Fiche d'Atelier](recettes/catalogue/cookies-classique-noisette.md) | 🟢 Validé Production |
| `B-CKI-02` | **Cookie Noisettes Grillées & Chunks Lait** | 80 g cru | Inclusions noisettes torréfiées 150 °C, Sablage court sans foisonner, Cœur moelleux | [Fiche d'Atelier](recettes/catalogue/cookies-classique-noisette.md) | 🟢 Validé Production |
| `B-CKI-03` | **Cookie Gourmet Cœur Nutolade** | ~105 g fini | Palet 80 g cuit + Technique pilon inox Ø 40 mm sortie four + 25 g Nutolade | [Fiche d'Atelier](recettes/catalogue/cookies-gourmets-fourres.md) | 🟢 Validé Production |
| `B-CKI-04` | **Cookie Gourmet Style Bueno (Crème Blanche)** | ~105 g fini | Palet 80 g cuit + Puits pilon + 25 g crème noisette lactée blanche + brisures gaufrées | [Fiche d'Atelier](recettes/catalogue/cookies-gourmets-fourres.md) | 🟢 Validé Production |
| `B-CKI-05` | **Cookie Gourmet Caramel Beurre Salé & Pécan** | ~105 g fini | Palet 80 g cuit + Puits pilon + 25 g caramel fleur de sel + noix de pécan torréfiées | [Fiche d'Atelier](recettes/catalogue/cookies-gourmets-fourres.md) | 🟢 Validé Production |
| `B-MUF-01` | **Muffins Tout Chocolat & Cœur Nutolade** | 120 g (115g + 20g cœur) | Caissettes tulipes, Choc thermique 205°C/165°C (Dôme Coffee Shop), Pilon à chaud | [Fiche d'Atelier](recettes/catalogue/muffins-gamme-atelier.md) | 🟢 Validé Production |
| `B-MUF-02` | **Muffins Noisette & Pâte à Tartiner** | 120 g (115g + 20g cœur) | Poudre de noisettes, Maturation froid +4 °C, Trimoline moelleux 7 jours, Pilon à chaud | [Fiche d'Atelier](recettes/catalogue/muffins-gamme-atelier.md) | 🟢 Validé Production |
| `B-CAK-01` | **Cakes de Voyage Format Atelier (3 kg)** | 3,06 kg cru (3,0 kg net) | Moules inox 50x10x10 cm, Citron d'Isigny / Marbré, Porte fermée 60 min, $a_w \le 0,75$ | [Fiche d'Atelier](recettes/catalogue/cakes-de-voyage.md) | 🟢 Validé Production |

---

## 4. Pâtisserie Boulangère Traditionnelle & Bases

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `P-FRA-01` | **Frangipane d'Atelier 80/20 & Galettes PAC** | Indiv & 4/6/8 pers | 80% amande / 20% Staufim, Liant T55, **Méthode Inserts Surgelés (-18 °C)**, Sirop 30°B à chaud | [Dossier R&D](recettes/catalogue/frangipane-galette-rois-pac.md) • [Fiche 09](recettes/fiches_atelier_operateurs/09-fiche-atelier-galettes-rois-epiphanie-gamme.md) | 🟢 Validé Production |
| `P-GAL-02` | **Galette Pommes du Four (Topfil Puratos)** | 4, 6 et 8 pers | Topfil Pommes, Éponge thermique semoule sur sole (anti-détrempe), 4 cheminées vapeur | [Dossier R&D](recettes/catalogue/galettes-rois-variations-pomme-poire-nutolade.md) • [Fiche 09](recettes/fiches_atelier_operateurs/09-fiche-atelier-galettes-rois-epiphanie-gamme.md) | 🟢 Validé Production |
| `P-GAL-03` | **Galette Trio Poire, Frangipane & Nutolade**| 4, 6 et 8 pers | Montage sandwich étagé (Nutolade fond -> Frangipane barrière -> Poires égouttées sommet) | [Dossier R&D](recettes/catalogue/galettes-rois-variations-pomme-poire-nutolade.md) • [Fiche 09](recettes/fiches_atelier_operateurs/09-fiche-atelier-galettes-rois-epiphanie-gamme.md) | 🟢 Validé Production |
| `P-NAN-01` | **Gâteau Nantais de Voyage Traditionnel** | Indiv 100g / Partage 450g | Sans crème pâtissière, Pur crémage amande/beurre/sucre glace, **Punchage sirop rhum chaud 21 j** | [Fiche d'Atelier](recettes/catalogue/gateau-nantais-traditionnel.md) | 🟢 Validé Production |
| `P-FLA-01` | **Flan Pâtissier Boulanger Vanille Bourbon** | Ø 18 cm x H 4,5 cm (900g) | Lait entier + crème 35%, Vanille Bourbon, Ébullition franche 2 min, Fond congelé -18 °C | [Fiche d'Atelier](recettes/catalogue/flan-patissier-boulanger-vanille.md) | 🟢 Validé Production |
| `P-INS-01` | **Production Industrielle Inserts (500 unités)** | Portions 45g et 60g | Crème pâtissière biphasique, Doseuse à piston petit débit 70%, Cellule flash -35 °C | [Fiche d'Atelier](recettes/catalogue/inserts-patisserie-atelier.md) | 🟢 Validé Production |

---

## 5. Pôle Crêperie Industrielle (Girocrêpes) & Traiteur Salé

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `C-CRP-01` | **Crêpes de Froment sur Carrousel Girocrêpes** | Ø 33 cm (~45 g) | Machine continue tambour 215 °C / 16 s, Frasage biphasique, Chinois étamine, Zéro repos | [Fiche d'Atelier](recettes/catalogue/crepes-froment-girocrepes.md) | 🟢 Validé Production |
| `C-GAL-01` | **Galettes Blé Noir sur Carrousel Girocrêpes** | Ø 33 cm (~45 g) | Machine continue tambour 230 °C / 32 s, 100% blé noir breton + 27,5% T55/œufs d'accroche | [Fiche d'Atelier](recettes/catalogue/galettes-ble-noir-girocrepes.md) | 🟢 Validé Production |
| `T-QCH-01` | **Quiche Lorraine Traiteur (Caisse 48 pcs)** | 140 g cru | Appareil 50% œufs / 50% crème 35%, Sel calibré strict à **4 g/kg**, Lardons fumés crus | [Fiche d'Atelier](recettes/catalogue/quiches-traiteur.md) | 🟢 Validé Production |
| `T-QCH-02` | **Quiche Chèvre & Épinards IQF (Caisse 48 pcs)**| 150 g cru | Appareil 50/50, Sel calibré strict à **8 g/kg**, Épinards IQF déposés congelés, Bûche chèvre | [Fiche d'Atelier](recettes/catalogue/quiches-traiteur.md) | 🟢 Validé Production |
| `T-QCH-03` | **Quiche Poireaux Fondants (Caisse 48 pcs)** | 160 g cru | Appareil 50/50, Sel calibré strict à **8 g/kg**, Poireaux IQF congelés, Emmental râpé | [Fiche d'Atelier](recettes/catalogue/quiches-traiteur.md) | 🟢 Validé Production |

---

## 6. Panification de Tradition Française

| Code | Produit & Déclinaison | Calibre / Format | Procédé / Spécificité Atelier | Fiche d'Atelier Double-Page | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `B-TRAD-01` | **Baguette de Tradition Française (Autolyse)**| 350 g cru (250 g cuit) | Décret 93, Autolyse 45–60 min, Hydratation 70%, Pointage bacs 18–24 h (+4 °C), Sole 250 °C | [Fiche d'Atelier](recettes/catalogue/baguette-tradition-autolyse.md) | 🟢 Validé Production |

---

## 7. Référentiels d'Atelier, Procédés Transverses & HACCP

| Code | Document / Procédure | Format | Description / Utilisation Poste | Fiche d'Atelier Référentiel | Statut de Validation |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `R-DOR-01` | **Référentiel Général Dorures d'Atelier** | Flacon / Pistolet | Dorure végétale pistolet 1,5 bar, Dorure spéciale Bamix (œufs/jaunes/crème/sel/sucre), Pinceau | [Fiche Référentiel](recettes/catalogue/dorures-et-sirops-referentiel.md) | 🟢 Validé Production |
| `R-SIR-01` | **Référentiel Sirop de Lustrage 44° Brix** | Bac / Pinceau | 800 g sucre / 1 000 g eau pure, Ébullition 1 min, Application froid (< 20 °C) sur produit brûlant | [Fiche Référentiel](recettes/catalogue/dorures-et-sirops-referentiel.md) | 🟢 Validé Production |
| `R-CUI-01` | **Registre Général des Cuissons & Ouras** | Tableau mural A2 | Synthèse des produits (températures soles/voûtes, buées, temps, ouras 4 min fin) | [Registre Général](recettes/catalogue/registre-general-cuissons-atelier.md) | 🟢 Validé Production |
| `R-RON-01` | **Réglages Mécaniques Lignes Rondo Polyline** | Tableau machine | Tête satellite Smartline PSS640 (3,5 mm), Tapis stress-free 60 s, Croissomat SCM50 (5-6 / 28-32 / 6h) | [Registre Général](recettes/catalogue/registre-general-cuissons-atelier.md) | 🟢 Validé Production |
| `QUAL-01` | **Fiche de Contrôle Qualité & Audit Atelier** | Check-list opérationnelle | Tolérances mesurables au fournil (T° pâte, T° beurre, abaisse, pousse 70-75%, cœur -10 °C) | [Fiche Qualité](docs/fiche-controle-qualite-atelier.md) | 🟢 Validé Production |
| `LOG-GAL-01`| **Protocole Logistique Galettes Cru Surgelé** | Guide d'Ingénierie & Fours | Fabrication décembre, flash -35 °C, stockage -18 °C, cuisson directe congelé vs décongelé | [Protocole Logistique](docs/PROTOCOLE_LOGISTIQUE_CRU_SURGELE_GALETTES_BOUTIQUES.md) | 🟢 Validé Production |

---

## 8. Annexe Prestige & Pièces d'Exception (Vitrines d'Appel & Événements)

> **Doctrine Atelier :** Ces recettes d'exception utilisent des matières premières nobles (beurre de baratte AOP Charentes-Poitou, vanille Bourbon de Madagascar, amandes brutes torréfiées). Elles sont vendues à prix premium (marge brute $\ge 75\text{ }\%$) et sont strictement isolées du catalogue principal de masse pour ne pas alourdir la conduite quotidienne des 3 touriers.

| Code | Produit & Déclinaison | Format | Spécificités Gastronomiques & R&D | Fiche Prestige |
| :--- | :--- | :---: | :--- | :---: |
| `PREST-GAL-01` | **Galette des Rois d'Exception (Vanille & Amande Torréfiée)** | 6 pers. (Ø 24 cm) | Beurre AOP Charentes-Poitou, amande brute torréfiée 150 °C, vanille Bourbon gousses, insert praliné feuillantine | [Fiche Annexe Prestige](recettes/catalogue/annexes_prestige/galette-rois-prestige-noisette-vanille.md) |
