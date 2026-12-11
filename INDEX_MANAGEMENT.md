# Index Management & Exploitation Atelier

Ce tableau de bord centralise la gestion d'équipe (**Théau**, **Pascal**, **Lucas**, **Adrien**), les plannings en rotation, les rappels **Octopus HACCP** et les indications du **Plan de Nettoyage & Désinfection (PND)**.

---

## 1. Documents disponibles

| Catégorie | Fichier source (éditable) | PDF prêt à imprimer (`exports_pdf/management/`) | Format |
| :--- | :--- | :--- | :---: |
| **Config équipe & règles horaires** | [config_atelier.json](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/config_atelier.json) | — | JSON |
| **Planning Semaine 1 (Rotation A)** | [planning_semaine_modele.json](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/plannings/planning_semaine_modele.json) | `01_Planning_Hebdomadaire_Equipe.pdf` | A4 Paysage |
| **Planning vierge plastifiable** | [config_atelier.json](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/config_atelier.json) | `01b_Planning_Hebdomadaire_Vierge_Plastifiable.pdf` | A4 Paysage |
| **Planning Semaine 2 (Rotation B)** | [planning_semaine_2_rotation_b.json](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/plannings/planning_semaine_2_rotation_b.json) | `01c_Planning_Semaine_2_Rotation_B.pdf` | A4 Paysage |
| **Calendrier mensuel (Déc. 2026)** | [calendrier_mensuel_2026_12.json](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/plannings/calendrier_mensuel_2026_12.json) | `02_Calendrier_Mensuel_2026_12.pdf` | A4 Paysage |
| **Affiche Rappels Octopus** | [01_rappels_octopus_ouverture_fermeture.md](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/affiches/01_rappels_octopus_ouverture_fermeture.md) | `03_Affiche_Rappels_Octopus_Ouverture_Fermeture.pdf` | A4 Portrait |
| **Affiche Plan de Nettoyage** | [02_indications_plan_nettoyage.md](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/affiches/02_indications_plan_nettoyage.md) | `04_Affiche_Indications_Plan_Nettoyage.pdf` | A4 Portrait |

---

## 2. Règles d'organisation de l'équipe

- **Théau & Pascal (40h/sem)** : Lundi au Vendredi, `05h00 – 13h00` (8h/jour).
- **Lucas (35h/sem — cuiseur principal)** & **Adrien (35h/sem — production & remplaçant four)** tournent en alternance une semaine sur deux :
  - **Rotation A (Semaine 1)** : Lucas fait Lun–Ven au four (`04h00 – 11h00`) ; Adrien est en repos le lundi, fait Mar–Ven (`06h00 – 13h00`) et prend le four le samedi (`04h00 – 11h00`).
  - **Rotation B (Semaine 2)** : Lucas est en repos le lundi et fait Mar–Sam au four (`04h00 – 11h00`) ; Adrien prend le four le lundi (`04h00 – 11h00`), puis fait Mar–Ven (`06h00 – 13h00`).
- **Poste du four** : toujours `04h00 – 11h00` pour un contrat 35h (`7h/j`), et `04h00 – 12h00` si assuré par un contrat 40h (`8h/j`).

---

## 3. Guide express

### 1. Générer tous les PDF (plannings Rotation A & B, vierge, calendrier, affiches)
```bash
python3 scripts/generate_management_pdf.py --all --previews
```

### 2. Générer un nouveau mois
```bash
python3 scripts/generate_management_pdf.py --calendrier --mois 2027-01
```

### 3. Générer un planning spécifique
```bash
python3 scripts/generate_management_pdf.py --planning management/plannings/planning_semaine_2_rotation_b.json
```

---

## 4. Application Web Rust (Planning interactif + API Hermes)

L'application web légère en Rust se trouve dans [management/app_planning_rust/](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/app_planning_rust/README.md) :
- **3 onglets :** Planning Semaine (rotations A/B + bascule auto four + compteurs 35h/40h), Calendrier Mensuel, Affiches Octopus & PND imprimables A4 en 1 clic.
- **Kit déploiement VPS :** [deploy/deploy_vps.sh](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/app_planning_rust/deploy/deploy_vps.sh), [deploy/planning-atelier.service](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/app_planning_rust/deploy/planning-atelier.service), [deploy/Caddyfile.snippet](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/app_planning_rust/deploy/Caddyfile.snippet).
- **Branchement Hermes :** [deploy/HERMES_INTEGRATION.md](file:///home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie/management/app_planning_rust/deploy/HERMES_INTEGRATION.md).
