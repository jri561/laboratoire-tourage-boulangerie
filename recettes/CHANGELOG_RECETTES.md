# Journal d'Évolution & Versioning des Recettes (`CHANGELOG_RECETTES`)

Ce registre trace chaque évolution des recettes validées du laboratoire afin de pouvoir comparer les versions, retrouver une formule antérieure et comprendre le motif atelier de chaque ajustement.

## Convention de Versioning

* **Numérotation** : `vX.Y` (`X` = refonte majeure de procédé ou de matrice, `Y` = ajustement de formulation, dosage ou conduite machine).
* **Archives figées** : avant toute modification d'une recette de production, l'état précédent (fiches `.md` + exports `.pdf`) est copié dans `recettes/archives/historique_versions/<FAMILLE>_vX.Y_YYYY-MM-DD/` et dans `Archive/Historique_Versions/` sur Google Drive.
* **Tags Git** : chaque version publiée reçoit un tag annoté `recette-<famille>-vX.Y` (ex. `recette-plf-v3.0`, `recette-plf-v3.1`) pour permettre un diff exact sur GitHub.

---

## Pâte Levée Feuilletée (PLF Commune : `01` + `V-PLF-01` à `V-PLF-07`)

### `PLF Commune — v3.1` (2026-11-29) — 🟢 Active
* **Tag Git** : `recette-plf-v3.1`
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
* **Note de vigilance** : Le dosage à `3,0 %` dépasse le plafond théorique de `2,5 %` documenté dans le référentiel R&D et ne s'applique qu'avec le pétrissage long en V1 (15 min). En cas de déchirure nette en surface (signe de sur-oxydation), redescendre à `2,5 %` en conservant la V1 de 15 min.
* **Références** : Fiche d'essai [essai-v-plf-01-dechirure-pousse-kimo-3pct.md](essais/essai-v-plf-01-dechirure-pousse-kimo-3pct.md) • Archive v3.0 [PLF_v3.0_2026-11-29/](archives/historique_versions/PLF_v3.0_2026-11-29/).

### `PLF Commune — v3.0` (2026-11-08 $\rightarrow$ 2026-11-29) — 📦 Archivée
* **Tag Git** : `recette-plf-v3.0`
* **Snapshot archivé** : [recettes/archives/historique_versions/PLF_v3.0_2026-11-29/](archives/historique_versions/PLF_v3.0_2026-11-29/)
* **Paramètres clés** : Base farine `4 470 g`/bac (`178,8 %`), Kimo Short `2,0 %` (`90 g`/bac), pétrissage court `5 min V1 + 4 min 30 V2` (margarine en V2, arrêt au 1ᵉʳ décollement).
* **Bilan atelier** : Remplacée par la `v3.1` suite à des déchirures observées à la pousse en étuve sur `V-PLF-01`.
