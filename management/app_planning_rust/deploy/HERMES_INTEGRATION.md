# Intégration locale avec Hermes Agent (VPS `34.29.208.55`)

L'application `planning-atelier` tourne sur le même VPS que `hermes-gateway.service` (`127.0.0.1:8085`).
Tous les endpoints `/api/hermes/*` exigent l'en-tête `Authorization: Bearer <HERMES_API_TOKEN>` (configuré dans `/opt/planning-atelier/.env`, vérifié en temps constant). Si `HERMES_API_TOKEN` est vide, les routes sont désactivées.

---

## 1. Consulter le planning complet d'une semaine (horaires, totaux, alertes, devoirs Octopus)

```bash
curl -sS \
  -H "Authorization: Bearer ${HERMES_API_TOKEN}" \
  http://127.0.0.1:8085/api/hermes/weeks/2026-W50
```

Réponse JSON :
- `week` : horaires jour par jour (`0` = Lundi … `6` = Dimanche) et rotation (`A` ou `B`)
- `summaries` : total d'heures par équipier vs contrat (`40h` / `35h`)
- `alerts` : alertes actives (notamment `four_non_couvert` avec `suggestions`)
- `octopus_duties` : qui ouvre à 04h00 et qui ferme chaque jour pour les relevés Octopus

---

## 2. Déclarer une absence (ex. « Lucas malade mardi » → Adrien bascule auto au four)

Index des jours : `0` = Lundi, `1` = Mardi, `2` = Mercredi, `3` = Jeudi, `4` = Vendredi, `5` = Samedi, `6` = Dimanche.
Statuts acceptés : `repos`, `conge`, `maladie`, `ferie`.

```bash
curl -sS -X POST \
  -H "Authorization: Bearer ${HERMES_API_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": "lucas",
    "day_indices": [1],
    "status": "maladie",
    "note": "Arrêt maladie"
  }' \
  http://127.0.0.1:8085/api/hermes/weeks/2026-W50/absence
```

Comportement automatique :
- Si **Adrien** travaille ce jour-là, il passe automatiquement sur `04h00 – 11h00` (`is_four: true`).
- Si **Adrien** est également absent, la réponse contient une alerte `four_non_couvert` avec les remplaçants possibles (`theau` ou `pascal` sur `04h00 – 12h00`).

---

## 3. Assigner un remplaçant au four (ex. double absence Lucas + Adrien)

```bash
curl -sS -X POST \
  -H "Authorization: Bearer ${HERMES_API_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "day_idx": 2,
    "member_id": "theau"
  }' \
  http://127.0.0.1:8085/api/hermes/weeks/2026-W50/assign-oven
```

L'application applique automatiquement l'horaire réglementaire du poste du four selon le contrat (`04h00 – 12h00` pour Théau ou Pascal en 40h ; `04h00 – 11h00` pour Adrien ou Lucas en 35h).
