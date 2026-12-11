import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "scripts"))

import generate_management_pdf as gmp  # noqa: E402


class TestManagementConfigAndGeneration(unittest.TestCase):
    def test_config_atelier_structure(self):
        cfg = gmp.load_config(gmp.DEFAULT_CONFIG_PATH)
        noms = [m["nom"] for m in cfg["equipe"]]
        contrats = [m["contrat_heures"] for m in cfg["equipe"]]
        self.assertEqual(noms, ["Théau", "Pascal", "Lucas", "Adrien"])
        self.assertEqual(contrats, [40, 40, 35, 35])

        for section in ("ouverture", "production", "fermeture"):
            self.assertIn(section, cfg["octopus_rappels"])
            self.assertTrue(cfg["octopus_rappels"][section]["actions"])

        for freq in ("quotidien", "hebdomadaire", "mensuel"):
            self.assertIn(freq, cfg["plan_nettoyage"]["frequences"])
            self.assertTrue(cfg["plan_nettoyage"]["frequences"][freq])

    def test_calcul_heures_hebdomadaires_rotations(self):
        self.assertEqual(gmp.parse_shift_hours("04h00 – 11h00"), 7.0)
        self.assertEqual(gmp.parse_shift_hours("05h00 – 13h00"), 8.0)
        self.assertEqual(gmp.parse_shift_hours("04h00 – 12h00"), 8.0)
        self.assertEqual(gmp.parse_shift_hours("REPOS"), 0.0)

        for path in (gmp.DEFAULT_PLANNING_PATH, gmp.DEFAULT_ROTATION_B_PATH):
            with self.subTest(planning=path.name):
                data = gmp.load_json_file(path, "Planning")
                horaires = data["horaires"]
                self.assertEqual(gmp.compute_weekly_hours(horaires["theau"]), 40.0)
                self.assertEqual(gmp.compute_weekly_hours(horaires["pascal"]), 40.0)
                self.assertEqual(gmp.compute_weekly_hours(horaires["lucas"]), 35.0)
                self.assertEqual(gmp.compute_weekly_hours(horaires["adrien"]), 35.0)

    def test_calendrier_calcul_et_rejet_formats_invalides(self):
        weeks_dec = gmp.build_month_weeks(2026, 12)
        self.assertEqual(weeks_dec[0][0], 0)
        self.assertEqual(weeks_dec[0][1], 1)  # 1er déc 2026 est un mardi
        self.assertEqual(sum(1 for w in weeks_dec for d in w if d > 0), 31)

        weeks_feb_2027 = gmp.build_month_weeks(2027, 2)
        self.assertEqual(sum(1 for w in weeks_feb_2027 for d in w if d > 0), 28)

        weeks_feb_2028 = gmp.build_month_weeks(2028, 2)
        self.assertEqual(sum(1 for w in weeks_feb_2028 for d in w if d > 0), 29)

        for invalid in ("2026-13", "2026-00", "abc", "2026/12", "26-12"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    gmp.parse_year_month(invalid)

    def test_echappement_html_contradictoire(self):
        cfg = copy.deepcopy(gmp.load_config(gmp.DEFAULT_CONFIG_PATH))
        cfg["equipe"][0]["nom"] = '<script>alert("xss")</script> & "test" \'ok\''
        planning = {
            "titre": "Test <img src=x onerror=alert(1)>",
            "periode": "Semaine test",
            "notes_semaine": "Note <script>bad()</script>",
            "rappel_octopus": "Rappel & test",
            "jours": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"],
            "horaires": {
                "theau": [{"horaire": "05h00 – 13h00", "note": "<b>tag</b> & 'quote'"}]
            },
        }
        rendered = gmp.render_planning_html(cfg, planning, blank=False)
        self.assertNotIn("<script>", rendered)
        self.assertNotIn("<img ", rendered)
        self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;", rendered)
        self.assertIn("&lt;b&gt;tag&lt;/b&gt; &amp; &#x27;quote&#x27;", rendered)

    def test_generation_end_to_end_tous_pdfs_une_page(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            rc = gmp.main(["--all", "--output-dir", str(out_dir)])
            self.assertEqual(rc, 0)

            expected_pdfs = [
                "01_Planning_Hebdomadaire_Equipe.pdf",
                "01b_Planning_Hebdomadaire_Vierge_Plastifiable.pdf",
                "01c_Planning_Semaine_2_Rotation_B.pdf",
                "02_Calendrier_Mensuel_2026_12.pdf",
                "03_Affiche_Rappels_Octopus_Ouverture_Fermeture.pdf",
                "04_Affiche_Indications_Plan_Nettoyage.pdf",
            ]
            for name in expected_pdfs:
                pdf_path = out_dir / name
                self.assertTrue(pdf_path.is_file(), f"PDF manquant : {name}")
                self.assertGreater(pdf_path.stat().st_size, 10_000, f"PDF trop petit : {name}")

                info = subprocess.run(
                    ["pdfinfo", str(pdf_path)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                pages_lines = [
                    line for line in info.stdout.splitlines() if line.startswith("Pages:")
                ]
                self.assertEqual(len(pages_lines), 1, f"Sortie pdfinfo inattendue pour {name}")
                page_count = int(pages_lines[0].split(":", 1)[1].strip())
                self.assertEqual(page_count, 1, f"{name} doit faire exactement 1 page (obtenu {page_count})")


if __name__ == "__main__":
    unittest.main()
