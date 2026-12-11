#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests de validation formelle et arithmétique des correctifs atelier du 11/12/2026 :
- Kouign-Amann v2.1 : 100 % Gruau T45 + portefeuille beurre-sucre à J (zéro beurre manié).
- Crêpes Froment (Fiche 14) : 8 paliers complets (12 à 100 paquets / 2 à 16 kg).
- Galettes Blé Noir (Fiche 15) : 10 paliers complets (5 à 50 paquets / 1 à 10 kg).
- Pains Viennois v3.3 (Fiche 03 + catalogue) : zéro pâte fermentée, recalibrage exact 5 600 g / bac.
"""

import re
import unittest
from pathlib import Path

import pypdf

REPO_ROOT = Path(__file__).resolve().parent.parent
FICHES_DIR = REPO_ROOT / "recettes" / "fiches_atelier_operateurs"
CATALOGUE_DIR = REPO_ROOT / "recettes" / "catalogue"
EXPORT_DIR = REPO_ROOT / "exports_pdf"


def parse_grams(cell: str) -> int:
    clean = re.sub(r"[*`]", "", cell).strip()
    m = re.match(r"^(\d[\d\s]*)\s*g(?:\s+pile)?$", clean)
    if not m:
        raise ValueError(f"Impossible de parser la masse en grammes : {cell!r}")
    return int(m.group(1).replace(" ", "").replace("\u00a0", ""))


def extract_markdown_tables(text: str) -> list[list[list[str]]]:
    tables = []
    cur = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cur.append([c.strip() for c in s.strip("|").split("|")])
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    return tables


class TestCorrectifsAtelier202612(unittest.TestCase):
    def test_01_kouign_amann_100_gruau_et_portefeuille(self):
        atelier = (FICHES_DIR / "05-fiche-atelier-kouign-amann.md").read_text(encoding="utf-8")
        catalogue = (CATALOGUE_DIR / "kouign-amann-pac.md").read_text(encoding="utf-8")

        for name, txt in [("atelier", atelier), ("catalogue", catalogue)]:
            self.assertIn("Farine Gruau Rouge T45", txt, f"{name}: Farine Gruau Rouge T45 manquante")
            self.assertNotIn("Farine T65", txt, f"{name}: Farine T65 encore présente")
            self.assertNotIn("BLOC BEURRE MANIÉ SUCRÉ", txt, f"{name}: ancien bloc beurre manié encore présent")
            self.assertIn("portefeuille", txt.lower(), f"{name}: méthode portefeuille manquante")

        # Vérification arithmétique de la table de pesée de la fiche atelier 05
        tables = extract_markdown_tables(atelier.split("<!-- PAGE_BREAK -->")[0])
        pesee = tables[1]  # Table 0 = Repères Flash, Table 1 = Pesées
        data_rows = pesee[2:]
        for col_idx, (exp_det, exp_bloc, exp_tot) in [
            (2, (5000, 3820, 8820)),
            (3, (25000, 19100, 44100)),
            (4, (50000, 38200, 88200)),
        ]:
            det_sum = sum(parse_grams(r[col_idx]) for r in data_rows[:9])
            det_sub = parse_grams(data_rows[9][col_idx])
            bloc_sum = sum(parse_grams(r[col_idx]) for r in data_rows[10:13])
            bloc_sub = parse_grams(data_rows[13][col_idx])
            tot = parse_grams(data_rows[14][col_idx])
            self.assertEqual(det_sum, exp_det)
            self.assertEqual(det_sub, exp_det)
            self.assertEqual(bloc_sum, exp_bloc)
            self.assertEqual(bloc_sub, exp_bloc)
            self.assertEqual(tot, exp_tot)
            self.assertEqual(det_sum + bloc_sum, tot)

    def test_02_crepes_paliers_intermediaires_et_sommes(self):
        atelier = (FICHES_DIR / "14-fiche-atelier-crepes-froment-girocrepes.md").read_text(encoding="utf-8")
        catalogue = (CATALOGUE_DIR / "crepes-froment-girocrepes.md").read_text(encoding="utf-8")

        for palier in ["12 Paq.", "25 Paq.", "37 Paq.", "50 Paq.", "65 Paq.", "75 Paq.", "85 Paq.", "100 Paq."]:
            self.assertIn(palier, atelier, f"Palier crêpes manquant dans fiche 14 : {palier}")
        for palier in ["37 PQTS", "65 PQTS", "85 PQTS"]:
            self.assertIn(palier, catalogue, f"Palier crêpes manquant dans catalogue : {palier}")

        tables = extract_markdown_tables(atelier.split("<!-- PAGE_BREAK -->")[0])
        self.assertEqual(len(tables), 3, "Fiche 14 doit contenir 1 Repères Flash + 2 tableaux de pesées")
        for tbl_idx, mults in [(1, [1, 2, 3, 4]), (2, [5, 6, 7, 8])]:
            rows = tables[tbl_idx][2:]
            for offset, m in enumerate(mults):
                col_idx = 2 + offset
                p1 = sum(parse_grams(r[col_idx]) for r in rows[:6])
                sub1 = parse_grams(rows[6][col_idx])
                p2 = sum(parse_grams(r[col_idx]) for r in rows[7:9])
                tot = parse_grams(rows[9][col_idx])
                self.assertEqual(p1, 5880 * m)
                self.assertEqual(sub1, 5880 * m)
                self.assertEqual(p1 + p2, 7040 * m)
                self.assertEqual(tot, 7040 * m)

    def test_03_galettes_paliers_intermediaires_et_sommes(self):
        atelier = (FICHES_DIR / "15-fiche-atelier-galettes-ble-noir-girocrepes.md").read_text(encoding="utf-8")
        catalogue = (CATALOGUE_DIR / "galettes-ble-noir-girocrepes.md").read_text(encoding="utf-8")

        for palier in ["5 Paq.", "10 Paq.", "15 Paq.", "20 Paq.", "25 Paq.", "30 Paq.", "35 Paq.", "40 Paq.", "45 Paq.", "50 Paq."]:
            self.assertIn(palier, atelier, f"Palier galettes manquant dans fiche 15 : {palier}")
        for palier in ["5 PQTS", "15 PQTS", "25 PQTS", "35 PQTS", "45 PQTS"]:
            self.assertIn(palier, catalogue, f"Palier galettes manquant dans catalogue : {palier}")

        tables = extract_markdown_tables(atelier.split("<!-- PAGE_BREAK -->")[0])
        self.assertEqual(len(tables), 3, "Fiche 15 doit contenir 1 Repères Flash + 2 tableaux de pesées")
        for tbl_idx, kgs in [(1, [1, 2, 3, 4, 5]), (2, [6, 7, 8, 9, 10])]:
            rows = tables[tbl_idx][2:]
            for offset, kg in enumerate(kgs):
                col_idx = 2 + offset
                p1 = sum(parse_grams(r[col_idx]) for r in rows[:6])
                sub1 = parse_grams(rows[6][col_idx])
                eau2 = parse_grams(rows[7][col_idx])
                tot = parse_grams(rows[8][col_idx])
                self.assertEqual(p1, sub1)
                self.assertEqual(eau2, 500 * kg)
                self.assertEqual(p1 + eau2, tot)

    def test_04_viennois_zero_pate_fermentee_et_sommes(self):
        atelier = (FICHES_DIR / "03-fiche-atelier-pain-viennois-nature-et-chocolat-pac.md").read_text(encoding="utf-8")
        v01 = (CATALOGUE_DIR / "v-vie-01-pain-viennois-nature-pac.md").read_text(encoding="utf-8")
        v02 = (CATALOGUE_DIR / "v-vie-02-pain-viennois-chocolat-pac.md").read_text(encoding="utf-8")
        v_huile = (CATALOGUE_DIR / "v-vie-01-bis-pain-viennois-huile-pac-essais.md").read_text(encoding="utf-8")

        for name, txt in [("atelier 03", atelier), ("V-VIE-01", v01), ("V-VIE-02", v02), ("V-VIE-HUILE", v_huile)]:
            self.assertNotIn("PFV", txt, f"{name}: mention PFV résiduelle")
            for line in txt.splitlines():
                if line.strip().startswith("|"):
                    low = line.lower()
                    if "zéro pâte fermentée" not in low:
                        self.assertNotIn("pâte fermentée", low, f"{name}: ligne de tableau contient encore pâte fermentée : {line}")

        tables = extract_markdown_tables(atelier.split("<!-- PAGE_BREAK -->")[0])
        self.assertEqual(len(tables), 2, "Fiche 03 doit contenir 2 tableaux (Nature + Chocolat)")
        for tbl in tables:
            rows = tbl[2:]
            ing_rows = rows[:-1]
            tot_row = rows[-1]
            for col_idx, exp_tot in [(2, 5600), (3, 56000), (4, 112000), (5, 168000)]:
                s = sum(parse_grams(r[col_idx]) for r in ing_rows)
                t = parse_grams(tot_row[col_idx])
                self.assertEqual(s, exp_tot)
                self.assertEqual(t, exp_tot)

    def test_05_pdfs_compiles_pages_et_contenus(self):
        expected_pdfs = [
            ("03_Pain_Viennois_Nature_Chocolat_PAC.pdf", 2, ["1 934", "1 732", "Zéro pâte fermentée"]),
            ("05_Kouign_Amann_Individuel_Partage.pdf", 2, ["Farine Gruau Rouge T45", "Portefeuille"]),
            ("14_Crepes_Froment_Girocrepes.pdf", 2, ["37 PAQ.", "65 PAQ.", "85 PAQ."]),
            ("15_Galettes_Ble_Noir_Girocrepes.pdf", 2, ["5 PAQ.", "15 PAQ.", "25 PAQ.", "35 PAQ.", "45 PAQ.", "ALLERGÈNES"]),
            ("Cahier_Recettes_Complet_Labo.pdf", 37, ["Farine Gruau Rouge T45", "37 PAQ.", "45 PAQ."]),
        ]
        for fname, exp_pages, tokens in expected_pdfs:
            pdf_path = EXPORT_DIR / fname
            self.assertTrue(pdf_path.exists(), f"PDF manquant : {pdf_path}")
            reader = pypdf.PdfReader(str(pdf_path))
            self.assertEqual(len(reader.pages), exp_pages, f"{fname}: nombre de pages inattendu ({len(reader.pages)} != {exp_pages})")
            full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
            for tok in tokens:
                self.assertIn(tok.lower(), full_text.lower(), f"{fname}: texte attendu absent : {tok}")


if __name__ == "__main__":
    unittest.main()
