# Journal d'Évolution & Versioning des Recettes (`CHANGELOG_RECETTES`)

Ce registre trace chaque évolution des recettes validées du laboratoire afin de pouvoir comparer les versions, retrouver une formule antérieure et comprendre le motif atelier de chaque ajustement.

## Convention de Versioning

* **Numérotation** : `vX.Y` (`X` = refonte majeure de procédé ou de matrice, `Y` = ajustement de formulation, dosage ou conduite machine).
* **Archives figées** : avant toute modification d'une recette de production, l'état précédent (fiches `.md` + exports `.pdf`) est copié dans `recettes/archives/historique_versions/<FAMILLE>_vX.Y_YYYY-MM-DD/` et dans `Archive/Historique_Versions/` sur Google Drive.
* **Tags Git** : chaque version publiée reçoit un tag annoté `recette-<famille>-vX.Y` (ex. `recette-plf-v3.0`, `recette-plf-v3.1`) pour permettre un diff exact sur GitHub.

---

## Gamme Viennoiserie PAC (`PLF` + `Viennoises` + `Brioches`)

### `Gamme Viennoiserie PAC — v3.2` (2026-11-29) — 🟢 Active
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
