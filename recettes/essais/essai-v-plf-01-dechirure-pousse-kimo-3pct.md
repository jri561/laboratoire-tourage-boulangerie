# Fiche d'Essai Labo — Croissant PAC d'Excellence (V-PLF-01)

* **Date** : `___ / ___ / 2026` — **Responsable** : `_____________`
* **Produit** : Croissant PAC 75 g — fiche de référence : `recettes/catalogue/croissant-pac-excellence.md` (v3.0-BLINDAGE)
* **Objectif visé** : Corriger la **déchirure des croissants à la pousse** (étuve 25–26 °C)
* **Hypothèse de travail** : La v3.0 a raccourci le pétrissage (5 min V1 + 4 min 30 V2, arrêt au 1ᵉʳ décollement) ET abaissé le Kimo Short à 2,0 %, alors que l'ancienne fiche PLF archivée (`recettes/archives/legacy/Cahier_Recettes_Atelier/_sources_html/06_PLF_Pret_A_Cuire_PAC.html`) dosait **~2,9 %** et fonctionnait avec un long pétrissage en V1. Deux variables ont changé en même temps : réseau possiblement sous-développé (décollement précoce sur pâte froide/raide à 45 % d'hydratation) + oxydation réduite. L'essai restaure un couple « pétrissage long + oxydation forte ».

---

## ⚠️ Avertissement préalable (références du labo)

* `skills/maitre-tourrier-boulanger/references/science-formulation-pac.md:49` : à **3 %** d'améliorant, « l'excès d'oxydant sature le réseau, le gluten perd son allongement (L), devient rigide et cassant → **déchirure des spires sous l'action du gaz en étuve** ».
* `skills/maitre-tourrier-boulanger/references/diagnostic-defauts.md` §2.B : sur-oxydation (> 2,5 % d'acide ascorbique) = cause de déchirement.
* `skills/maitre-tourrier-boulanger/references/materiel-lignes.md:112` : éclatement de la peau en étuve = sur-oxydation (P/L > 0,80) → vérifier Kimo à 2,0 %.
* **Lecture** : 3,0 % n'est tenable que si le réseau est **déjà bien développé par un pétrissage long et doux** (régime V1), comme dans l'ancienne recette. Avec le pétrissage court de la v3.0, 3,0 % est le prédicteur documenté de la déchirure. L'essai isole ce couple.

---

## 1. Paramètres modifiés (Essai vs Témoin v3.0)

| Paramètre | Témoin (v3.0) | **ESSAI** |
|---|---|---|
| **Améliorant S500 Kimo Short** | 2,0 % | **3,0 %** |
| **Pétrissage** | 5 min V1 + 4 min 30 V2, arrêt au 1ᵉʳ décollement | **15 min V1 + 2–3 min V2 max** (margarine en V1), arrêt quand pâte lisse et morceau qui s'étire sans rompre (PAS au décollement précoce) |
| Température sortie cuve | 20–21 °C | **20–21 °C (sonde obligatoire)**, glace selon `scripts/calculateur_fournee.py` |
| Mix farine | 70 % Gruau T45 / 30 % T65 Décret 93 | inchangé |
| Hydratation | 45 % eau glacée + 0,8 % vinaigre 8° | inchangé (**TH réelle = 45,7 %**, marge 2,3 pts sous le seuil 48 % d'eau libre) |
| Levure Or / Sel / Trimoline / Lait / Margarine / Vinaigre | 4,2 / 2,0 / 3,5 / 4,0 / 8,5 / 0,8 % | inchangés |
| Tourage, façonnage SCM50, pousse (25–26 °C, 75–80 % HR, arrêt 70–75 %), double congélation, cuisson | v3.0 | inchangés |

### Pesée Kimo Short à 3,0 % (tolérance ±1 g pile)

| Base farine | 1 000 g | 1 bac (4 470 g) | 10 bacs (44 700 g) | 20 bacs (89 400 g) |
|---|---:|---:|---:|---:|
| **Kimo Short 3,0 %** | **30 g** | **134 g** | **1 341 g** | **2 682 g** |
| (témoin 2,0 %) | (20 g) | (90 g) | (900 g) | (1 800 g) |

---

## 2. Conduite de l'essai

1. **Témoin** : 1 bac en v3.0 stricte (2,0 %, 5 + 4 min 30) — référence de comparaison.
2. **Essai** : 1 bac au protocole ci-dessus (3,0 %, 15 min V1 + 2–3 min V2). Noter la température de sortie à la sonde.
3. Même flash (-35 °C, 30–35 min), même nuit (0/+1,5 °C), même tourage 1D+1S, même façonnage.
4. Pousse en étuve avec le témoin, arrêt à 70–75 % pour les deux.

## 3. Grille d'observation & notation

| Critère | Témoin v3.0 | Essai 3,0 % |
|---|---|---|
| Température sortie pétrin (sonde) | ____ °C | ____ °C |
| Aspect pâte en sortie (souple / nerveuse / cassante) | | |
| **Déchirure à la pousse** (oui/non + localisation : surface nette = sur-oxydation ; irrégulière/fragile = sous-développé ; entre feuillets = beurre) | | |
| Volume à l'arrêt de pousse (70–75 %) | | |
| Tenue au 2ᵉ blocage PAC (sonde -10 °C à cœur) | | |
| Alvéolage en coupe après cuisson directe | | |
| Ovenspring / tenue au ressuage | | |
| Goût / texture mie (J0 chaud, J+1 froid) | | |

## 4. Interprétation

* Si l'essai **supprime la déchirure** avec réseau souple → le couple « V1 long + 3,0 % » est validé → proposer le passage de la fiche catalogue en v3.1 (à discuter, la v3.0 est marquée « Standard Validé »).
* Si la déchirure **reste nette en surface** → sur-oxydation confirmée ( conforme doc : 3 % trop haut) → redescendre à **2,5 %** en gardant le V1 long.
* Si la déchirure **reste irrégulière/fragile** → sous-développement confirmé → allonger la V1 (jusqu'à 30 min comme l'ancien régime) avant de toucher au Kimo.

## 5. Verdict final

[ ] VALIDÉ EN PRODUCTION  [ ] RETOUR À 2,5 %  [ ] V1 À ALLONGER  [ ] AUTRE : ____________

* **Observations libres** : ______________________________________________
