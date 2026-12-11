# Planning Atelier (Rust)

Application web légère en Rust (`axum` + persistance JSON atomique + front embarqué dans le binaire unique) conçue pour le **Laboratoire Tourage & Boulangerie** (~5 à 15 Mio de RAM sur VPS Debian 13).

## Fonctionnalités V1
1. **Planning Semaine** :
   - Alternance automatique **Rotation A / Rotation B** entre **Lucas** (35h, cuiseur principal) et **Adrien** (35h, production & remplaçant four), avec **Théau** & **Pascal** (40h, Lun–Ven `05h00 – 13h00`).
   - Moteur **semi-auto intelligent** : si Lucas est absent, Adrien bascule automatiquement au four (`04h00 – 11h00`). En double absence, une alerte critique propose en 1 clic de placer Théau ou Pascal au four (`04h00 – 12h00`).
   - Compteurs `35h` / `40h`, détection automatique 1er arrivé (04h00) / dernier parti pour **Octopus HACCP**, impression A4 paysage 1 page.
2. **Calendrier Mensuel** : repères colorés (`Nettoyage`, `Équipe / Prod`, `Fermeture`) éditables par jour + impression A4 paysage 1 page.
3. **Affiches Octopus & Plan de Nettoyage (PND)** : visualisation, édition des consignes et impression A4 portrait 1 page.
4. **API locale Hermes** : `/api/hermes/*` protégée par Bearer token pour consulter ou déclarer une absence depuis Telegram.

## Lancer en local (développement)
```bash
cd management/app_planning_rust
ADMIN_PASSWORD="mon-mot-de-passe-dev" \
SESSION_SECRET="cle-session-dev-super-longue-32-caracteres" \
HERMES_API_TOKEN="token-hermes-dev" \
cargo run
```
Puis ouvrir : `http://127.0.0.1:8085`

## Générer un hash Argon2id pour la production (`.env` sur VPS)
```bash
./target/release/planning-atelier --hash-password
```

## Tests automatisés
```bash
cd management/app_planning_rust
cargo test
```

## Déploiement sur le VPS (`planning.34-29-208-55.sslip.io`)
Voir :
- [deploy/deploy_vps.sh](deploy/deploy_vps.sh) (compilation Debian 13 via Docker pour ne pas solliciter les 964 Mio de RAM du VPS)
- [deploy/planning-atelier.service](deploy/planning-atelier.service)
- [deploy/Caddyfile.snippet](deploy/Caddyfile.snippet)
- [deploy/HERMES_INTEGRATION.md](deploy/HERMES_INTEGRATION.md)
