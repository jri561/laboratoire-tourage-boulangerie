#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Synchronisation Google Drive Global pour le Laboratoire de Production.
Utilise la CLI officielle `gdrive` (connectée en OAuth2).

Synchronise :
1. Le Cahier d'Atelier complet (PDF) dans '01_A_IMPRIMER (Cahier & Affiches)'
2. Toutes les fiches individuelles d'atelier (PDFs 01 à 18) dans '02_FICHES_INDIVIDUELLES'
3. Les fiches opérateurs Markdown (00 à 18) dans '04_FICHES_OPERATEURS_MD'
4. Le catalogue Markdown dans '03_CATALOGUE_RECETTES' (option --all)
"""

import argparse
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# IDs Google Drive du laboratoire
FOLDER_RECETTE_ID = "17gF1hv2FQcARh8lEuiCVoaj-HS0dyHhH"
FOLDER_A_IMPRIMER_ID = "1BPX3UJTUmJE9hh-uQudk1i3p2A5O_z5m"
FOLDER_FICHES_INDIV_ID = "1GG8M8BQuF2a3m0-mIQcCJJkC8ZNbKS4K"
FOLDER_CATALOGUE_ID = "1O3NfrsfFmLdELDKYAXuCxTQKbHaoA-90"


def run_gdrive(args: list[str], retries: int = 3) -> dict | list:
    cmd = ["gdrive", "--json", *args]
    last_err = None
    for attempt in range(1, retries + 1):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            out = res.stdout.strip()
            if not out:
                return {}
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                for idx, ch in enumerate(out):
                    if ch in "{[":
                        try:
                            return json.loads(out[idx:])
                        except json.JSONDecodeError:
                            pass
                m = re.search(r'\(ID:\s*([^)]+)\)', out)
                return {"id": m.group(1).strip() if m else "?", "raw": out}
        last_err = (res.returncode, res.stderr.strip() or res.stdout.strip())
        if attempt < retries:
            time.sleep(2 * attempt)
    raise RuntimeError(f"Échec gdrive ({' '.join(args)}): code={last_err[0]} msg={last_err[1]}")


def list_folder_map(folder_id: str) -> dict[str, dict]:
    items = run_gdrive(["readonly", "ls", folder_id, "--max", "0"])
    if isinstance(items, dict) and "files" in items:
        items = items["files"]
    return {it["name"]: it for it in (items or []) if "name" in it}


def get_or_create_subfolder(parent_id: str, name: str) -> str:
    existing = list_folder_map(parent_id)
    if name in existing and existing[name].get("mimeType") == "application/vnd.google-apps.folder":
        return existing[name]["id"]
    created = run_gdrive(["mutate", "mkdir", name, "--parent", parent_id])
    fid = created.get("id") if isinstance(created, dict) else None
    if not fid or fid == "?":
        refreshed = list_folder_map(parent_id)
        fid = refreshed[name]["id"]
    print(f"  [DOSSIER CRÉÉ] {name} -> ID: {fid}")
    return fid


def is_already_synced(local_path: Path, remote_item: dict) -> bool:
    """Vérifie si le fichier distant a déjà exactement la même taille et une date >= au fichier local."""
    try:
        r_size = int(remote_item.get("size", -1))
        l_size = local_path.stat().st_size
        if r_size != l_size:
            return False
        r_time_str = remote_item.get("modifiedTime", "")
        if not r_time_str:
            return False
        r_dt = datetime.fromisoformat(r_time_str.replace("Z", "+00:00"))
        l_dt = datetime.fromtimestamp(local_path.stat().st_mtime, tz=timezone.utc)
        return r_dt >= l_dt
    except Exception:
        return False


def upload_or_update(local_path: Path, folder_id: str, existing_map: dict[str, dict], mime_type: str, force: bool = False):
    name = local_path.name
    size = local_path.stat().st_size
    if name in existing_map:
        item = existing_map[name]
        fid = item["id"]
        if not force and is_already_synced(local_path, item):
            print(f"  [OK]   {name} (déjà à jour, {size:,} octets)")
            return
        run_gdrive(["mutate", "update", fid, str(local_path), "--mime-type", mime_type])
        print(f"  [MÀJ]  {name} -> ID: {fid} ({size:,} octets)")
    else:
        created = run_gdrive(["mutate", "upload", str(local_path), "--parent", folder_id, "--mime-type", mime_type])
        fid = created.get("id", "?") if isinstance(created, dict) else "?"
        print(f"  [CRÉÉ] {name} -> ID: {fid} ({size:,} octets)")
    time.sleep(0.3)


def sync_all(include_catalogue: bool = False, force: bool = False):
    print("=== SYNCHRONISATION GOOGLE DRIVE (CLI gdrive) ===")

    # 1. Cahier Complet dans 01_A_IMPRIMER
    print("\n1. Cahier Complet (01_A_IMPRIMER)...")
    cahier_pdf = REPO_ROOT / "exports_pdf" / "Cahier_Recettes_Complet_Labo.pdf"
    if cahier_pdf.exists():
        aimprimer_map = list_folder_map(FOLDER_A_IMPRIMER_ID)
        upload_or_update(cahier_pdf, FOLDER_A_IMPRIMER_ID, aimprimer_map, "application/pdf", force=force)

    # 2. Toutes les fiches PDF individuelles (01 à 18 + 01_02)
    print("\n2. Fiches Individuelles PDF (02_FICHES_INDIVIDUELLES)...")
    indiv_map = list_folder_map(FOLDER_FICHES_INDIV_ID)
    exports_dir = REPO_ROOT / "exports_pdf"
    indiv_pdfs = sorted(p for p in exports_dir.glob("*.pdf") if p.name != "Cahier_Recettes_Complet_Labo.pdf")
    for p in indiv_pdfs:
        upload_or_update(p, FOLDER_FICHES_INDIV_ID, indiv_map, "application/pdf", force=force)

    # 3. Fiches Opérateurs Markdown (00 à 18)
    print("\n3. Fiches Opérateurs Markdown (04_FICHES_OPERATEURS_MD)...")
    ops_folder_id = get_or_create_subfolder(FOLDER_RECETTE_ID, "04_FICHES_OPERATEURS_MD")
    ops_map = list_folder_map(ops_folder_id)
    ops_dir = REPO_ROOT / "recettes" / "fiches_atelier_operateurs"
    for md in sorted(ops_dir.glob("*.md")):
        upload_or_update(md, ops_folder_id, ops_map, "text/markdown", force=force)

    # 4. Optionnel : Catalogue R&D Markdown
    if include_catalogue:
        print("\n4. Catalogue Markdown (03_CATALOGUE_RECETTES)...")
        cat_map = list_folder_map(FOLDER_CATALOGUE_ID)
        for md in sorted((REPO_ROOT / "recettes" / "catalogue").glob("*.md")):
            upload_or_update(md, FOLDER_CATALOGUE_ID, cat_map, "text/markdown", force=force)

    print("\n=== SYNCHRONISATION GOOGLE DRIVE TERMINÉE AVEC SUCCÈS ===")


def main():
    parser = argparse.ArgumentParser(description="Synchronisation Google Drive du Laboratoire")
    parser.add_argument("--all", action="store_true", help="Inclure aussi 03_CATALOGUE_RECETTES")
    parser.add_argument("--force", action="store_true", help="Forcer la ré-écriture même si taille/date identiques")
    args = parser.parse_args()
    sync_all(include_catalogue=args.all, force=args.force)


if __name__ == "__main__":
    main()
