# Journal d'Évolution & Versioning des Recettes (`CHANGELOG_RECETTES`)

Ce registre trace chaque évolution des recettes validées du laboratoire afin de pouvoir comparer les versions, retrouver une formule antérieure et comprendre le motif atelier de chaque ajustement.

## Convention de Versioning

* **Numérotation** : `vX.Y` (`X` = refonte majeure de procédé ou de matrice, `Y` = ajustement de formulation, dosage ou conduite machine).
* **Archives figées** : avant toute modification d'une recette de production, l'état précédent (fiches `.md` + exports `.pdf`) est copié dans `recettes/archives/historique_versions/<FAMILLE>_vX.Y_YYYY-MM-DD/` et dans `Archive/Historique_Versions/` sur Google Drive.
* **Tags Git** : chaque version publiée reçoit un tag annoté `recette-<famille>-vX.Y` (ex. `recette-plf-v3.0`, `recette-plf-v3.1`) pour permettre un diff exact sur GitHub.

---

## Correctifs Atelier — 2026-12-11 (Kouign-Amann `v2.1`, Pains Viennois `v3.3`, Crêpes & Galettes)

* **Archive avant modification** : [Viennois_Kouign_Crepes_2026-12-03_archive_2026-12-11/](archives/historique_versions/Viennois_Kouign_Crepes_2026-12-03_archive_2026-12-11/).

### `Kouign-Amann — v2.1` (2026-12-11) — 🟢 Active
* **Fichiers concernés** : `05-fiche-atelier-kouign-amann.md`, `kouign-amann-pac.md`, `INDEX_RECETTES.md`, `skills/maitre-tourrier-boulanger/SKILL.md`.
* **Changements exacts** :
  * **Farine détrempe** : passage de `100 % Farine T65 Tradition` à **`100 % Farine Gruau Rouge T45`** (`2 750 g` / bac, validé par essais fournil).
  * **Suppression définitive du beurre manié sucré** : retour à l'**ancienne méthode du portefeuille extemporané juste avant le tourage (à J)** — enfermer les `1 800 g` de sucre semoule + `20 g` de fleur de sel mélangés à sec au cœur de la plaque de beurre Debic 82 % (`2 000 g` à `12–14 °C`) sans jamais mélanger à la feuille.
* **Motif métier** : le mélange mécanique du sucre dans le beurre fait absorber l'eau libre du beurre (~16 % dans le Debic 82 %) par le sucre, rendant le beurre cassant et pâteux et détruisant le produit au laminage.

### `Pains Viennois Nature & Chocolat — v3.3` (2026-12-11) — 🟢 Active
* **Fichiers concernés** : `03-fiche-atelier-pain-viennois-nature-et-chocolat-pac.md`, `v-vie-01-pain-viennois-nature-pac.md`, `v-vie-02-pain-viennois-chocolat-pac.md`, `v-vie-01-bis-pain-viennois-huile-pac-essais.md`, `INDEX_RECETTES.md`.
* **Changements exacts** :
  * **Suppression totale de la pâte fermentée (`20 %` $\rightarrow$ `0 % PF`)** sur Nature (`280 g`), Chocolat (`140 g`) et essais huile.
  * **Recalibrage exact des pesées** à **`5 600 g` pile / bac** (`56 000 g` / 10 bacs, `112 000 g` / 20 bacs, `168 000 g` / 30 bacs) avec multiples linéaires exacts (`×1`, `×10`, `×20`, `×30`) et conservation de la charge pépites chocolat à `585 g` / bac (`14,6 g` / pièce).

### `Crêpes Froment (14) & Galettes Blé Noir (15)` (2026-12-11) — 🟢 Active
* **Fichiers concernés** : `14-fiche-atelier-crepes-froment-girocrepes.md`, `15-fiche-atelier-galettes-ble-noir-girocrepes.md`, `crepes-froment-girocrepes.md`, `galettes-ble-noir-girocrepes.md`.
* **Changements exacts** :
  * **Crêpes de Froment** : rétablissement complet des **8 paliers par pas de 2 kg** (`12, 25, 37, 50, 65, 75, 85, 100 paquets de 6` = `2 à 16 kg` de farine) en 2 tableaux lisibles sur la Page Gauche (en conservant la formule validée Eau 2 `950 g` / 2 kg et `10 min V. max + 5 min V1`).
  * **Galettes de Blé Noir** : ajout de tous les **10 paliers intermédiaires par pas de 1 kg de sarrasin / 5 paquets** (`5, 10, 15, 20, 25, 30, 35, 40, 45, 50 paquets de 6` = `1 à 10 kg` de blé noir) en 2 tableaux lisibles sur la Page Gauche.

---

## Gamme Viennoiserie PAC (`PLF` + `Viennoises` + `Brioches`)

### `PLF Commune — v3.3` (2026-12-01) — 🟢 Active
* **Tag Git** : `recette-plf-v3.3`
* **Fichiers concernés** :
  * Fiche opérateur : `01-recette-maitresse-plf-commune.md`
  * Catalogue R&D : `croissant-pac-excellence.md` (`V-PLF-01`) à `cruffin-atelier-pac.md` (`V-PLF-07`)
  * Scripts & Index : `scripts/calculateur_fournee.py`, `INDEX_RECETTES.md`
* **Changements exacts par rapport à la `v3.2`** :
  * **Levure fraîche *L'Hirondelle Or*** : `4,2 %` (`187 g`/bac) $\rightarrow$ **`5,0 %`** (`50 g`/1 000 g farine, **`222 g`/bac**, `2 220 g`/10 bacs, `4 440 g`/20 bacs).
  * **Recalibrage exact base farine** : `4 450 g` $\rightarrow$ **`4 430 g`/bac** (`44 300 g`/10 bacs, `88 600 g`/20 bacs) pour conserver exactement **`8 000 g` pile** de détrempe/bac (`180,6 %`, soit `10 000 g` pile touré avec `2 000 g` beurre).
  * **Chargement complet & Pétrissage Bongard 200 kg (cuve 300 L)** : tous les ingrédients de la détrempe mis dès le départ (y compris **margarine OPAL** passée en phase `[1]`, tout en conservant les strates anti-choc eau/sel au fond $\rightarrow$ farines $\rightarrow$ levure sur dôme de farine sèche) ; pétrissage **`25 min en 1ʳᵉ vitesse (V1)`** (sens normal de cuve, au lieu de `15 min V1 + 2–3 min V2`), arrêt sur pâte lisse et extensible, sortie **`20 °C à 21 °C`** à la sonde.
  * **Mise au froid rapide J-1** : division immédiate en bacs Paneo `8 000 g` (galette `3 cm`) et entrée en cellule flash `-35 °C` **en moins de 15 minutes après l'arrêt du pétrin**.
  * **Tout le reste inchangé** (tourage `1D + 1S`, abaisse `3,5 mm`, Croissomat SCM50, décongélation `+4 °C` + rampe `18 °C` + pousse `25–26 °C / 75 % HR` arrêt `75–80 %`, blocage PAC `-10 °C`, cuisson ventilation faible 5 min + ouras ouverts).
* **Motif métier** : Recalibrage mécanique validé sur le nouveau pétrin spirale **Bongard 200 kg** (25 min V1 supprime la ténacité/sous-pétrissage) couplé à une relance à 5,0 % de levure pour compenser la mortalité au cycle gel/décongélation.
* **Archive v3.2** : [PLF_v3.2_2026-12-01/](archives/historique_versions/PLF_v3.2_2026-12-01/).

### `Gamme Viennoiserie PAC — v3.2` (2026-11-29) — 📦 Archivée pour PLF (Active pour `Viennoises`/`Brioches`)
* **Tag Git** : `recette-plf-v3.2`
* **Fichiers concernés** :
  * Fiches opérateurs : `01-recette-maitresse-plf-commune.md`, `03-fiche-atelier-pain-viennois-nature-et-chocolat-pac.md`, `04-fiche-atelier-petite-brioche-sucre-pac.md`, `17-fiche-atelier-dorures-sirops-et-cuissons.md`
  * Catalogue R&D : `croissant-pac-excellence.md` (`V-PLF-01`) à `cruffin-atelier-pac.md` (`V-PLF-07`), `v-vie-01-pain-viennois-nature-pac.md`, `v-vie-02-pain-viennois-chocolat-pac.md`, `brioche-individuelle-sucre-pac.md`
  * Scripts & Index : `scripts/calculateur_fournee.py`, `INDEX_RECETTES.md`
* **Changements exacts par rapport à la `v3.1` (aucun changement de grammage)** :
  * **Pétrin 160–200 kg (anti-oubli + protection levure)** : tout peser dès le départ avec séparation physique en strates (eau froide/glace + sel au fond $\rightarrow$ farines par-dessus $\rightarrow$ levure fraîche *L'Hirondelle Or* émiettée tout en haut sur le dôme de farine sèche, à l'opposé du sel).
  * **Pointage Stock 1 (`V-VIE`, `V-BRI`)** : réduit à `5–10 min max` avant flash `-35 °C` (vs 20 min) pour préserver le tréhalose intracellulaire au gel (`15–20 min` uniquement en pousse directe).
  * **Chambre programmée (anti-condensation)** : après nuit de décongélation `+4 °C` (`8–12 h`), **rampe automatique 35–45 min vers `18 °C` sans vapeur (`60–65 % HR`)**, puis bascule à `25–26 °C / 75 % HR` (`26 °C / 75 % HR` en Viennoises/Brioches) ; arrêt strict de pousse relevé à **`75–80 %` du volume**.
  * **Cuisson directe congelée (`-18 °C`)** : démarrage en **ventilation faible (petite vitesse) pendant les 5 premières minutes** (après les 3 s de buée en PLF) puis ventilation normale (anti-*crust locking* / gain d'*ovenspring*).
* **Motif métier** : Optimisation du volume en viennoiserie PAC adaptée aux équipements réels (pétrin 160 kg, chambre programmée automatique sans manutention, four ventilé).
* **Références** : Guide expert [fermentation-et-volume-viennoiserie.md](../skills/maitre-tourrier-boulanger/references/fermentation-et-volume-viennoiserie.md) • Archive v3.1 [PAC_v3.1_2026-11-29/](archives/historique_versions/PAC_v3.1_2026-11-29/).

---

## Pâte Levée Feuilletée (PLF Commune : `01` + `V-PLF-01` à `V-PLF-07`)

### `PLF Commune — v3.1` (2026-11-29) — 📦 Archivée (remplacée par `v3.2`)
* **Tag Git** : `recette-plf-v3.1`
* **Snapshot archivé** : [recettes/archives/historique_versions/PAC_v3.1_2026-11-29/](archives/historique_versions/PAC_v3.1_2026-11-29/)
* **Fichiers concernés** :
  * `recettes/fiches_atelier_operateurs/01-recette-maitresse-plf-commune.md`
  * `recettes/catalogue/croissant-pac-excellence.md` (`V-PLF-01`)
  * `recettes/catalogue/pain-chocolat-equerre-pac.md` (`V-PLF-02`)
  * `recettes/catalogue/pain-raisins-escargot-pac.md` (`V-PLF-03`)
  * `recettes/catalogue/pain-suisse-chocolatine-pac.md` (`V-PLF-04`)
  * `recettes/catalogue/oranais-abricots-pac.md` (`V-PLF-05`)
  * `recettes/catalogue/cinnamon-roll-feuillete-pac.md` (`V-PLF-06`)
  * `recettes/catalogue/cruffin-atelier-pac.md` (`V-PLF-07`)
  * `scripts/calculateur_fournee.py`
* **Changements exacts par rapport à la `v3.0`** :
  * **Améliorant S500 Kimo Short** : `2,0 %` $\rightarrow$ **`3,0 %`** (`30 g`/1 000 g farine, **`134 g`/bac**, `1 340 g`/10 bacs, `2 680 g`/20 bacs).
  * **Pétrissage** : `5 min V1 + 4 min 30 V2` (arrêt au 1ᵉʳ décollement) $\rightarrow$ **`15 min V1 (margarine OPAL ajoutée en V1) + 2–3 min V2 max`**, arrêt sur **pâte lisse et extensible** (morceau qui s'étire sans rompre ; proscrire l'arrêt au décollement précoce). Sortie pétrin maintenue à **20–21 °C à la sonde**.
  * **Recalibrage masse bac Paneo** : base farine ajustée de `4 470 g` $\rightarrow$ **`4 450 g`/bac** pour conserver exactement **`8 000 g` pile** de détrempe/bac (`179,8 %`, soit `10 000 g` pile touré avec `2 000 g` beurre).
* **Motif métier** : Correction de la déchirure des croissants PAC à la pousse en étuve (25–26 °C). Restauration du couple historique éprouvé (« V1 long + Kimo ~3 % ») sur blend 70 % Gruau T45 / 30 % T65 Tradition pure Décret 93 (zéro E300 meunier).
* **Conformité fabricant (Puratos `4101033`)** : Le dosage à `3,0 %` est conforme à la fiche officielle Puratos *S500 Kimo Court* (`1 % à 3 %` du poids de farine), positionné en haut de plage pour couvrir la double congélation PAC sur farine T65 Décret 93 (zéro E300 meunier).
* **Références** : Fiche d'essai [essai-v-plf-01-dechirure-pousse-kimo-3pct.md](essais/essai-v-plf-01-dechirure-pousse-kimo-3pct.md) • Archive v3.0 [PLF_v3.0_2026-11-29/](archives/historique_versions/PLF_v3.0_2026-11-29/).

### `PLF Commune — v3.0` (2026-11-08 $\rightarrow$ 2026-11-29) — 📦 Archivée
* **Tag Git** : `recette-plf-v3.0`
* **Snapshot archivé** : [recettes/archives/historique_versions/PLF_v3.0_2026-11-29/](archives/historique_versions/PLF_v3.0_2026-11-29/)
* **Paramètres clés** : Base farine `4 470 g`/bac (`178,8 %`), Kimo Short `2,0 %` (`90 g`/bac), pétrissage court `5 min V1 + 4 min 30 V2` (margarine en V2, arrêt au 1ᵉʳ décollement).
* **Bilan atelier** : Remplacée par la `v3.1` suite à des déchirures observées à la pousse en étuve sur `V-PLF-01`.
