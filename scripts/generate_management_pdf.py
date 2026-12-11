#!/usr/bin/env python3
"""Générateur des plannings, calendriers et affiches management/HACCP (Octopus & PND).

Produit des documents HTML et PDF strictement calibrés sur 1 page A4 (paysage pour
les plannings/calendriers, portrait pour les affiches murales) à partir des fichiers
JSON situés dans ``management/``.
"""

from __future__ import annotations

import argparse
import calendar
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
MANAGEMENT_DIR = BASE_DIR / "management"
DEFAULT_CONFIG_PATH = MANAGEMENT_DIR / "config_atelier.json"
DEFAULT_PLANNING_PATH = MANAGEMENT_DIR / "plannings" / "planning_semaine_modele.json"
DEFAULT_ROTATION_B_PATH = MANAGEMENT_DIR / "plannings" / "planning_semaine_2_rotation_b.json"
DEFAULT_OUTPUT_DIR = BASE_DIR / "exports_pdf" / "management"

MOIS_FR = {
    1: "JANVIER",
    2: "FÉVRIER",
    3: "MARS",
    4: "AVRIL",
    5: "MAI",
    6: "JUIN",
    7: "JUILLET",
    8: "AOÛT",
    9: "SEPTEMBRE",
    10: "OCTOBRE",
    11: "NOVEMBRE",
    12: "DÉCEMBRE",
}

JOURS_SEMAINE_COMPLETS = [
    "Lundi",
    "Mardi",
    "Mercredi",
    "Jeudi",
    "Vendredi",
    "Samedi",
    "Dimanche",
]

FREQUENCE_META = [
    ("quotidien", "QUOTIDIEN", "Chaque fin de production", "#2563eb"),
    ("hebdomadaire", "HEBDOMADAIRE", "1 fois par semaine", "#0f766e"),
    ("mensuel", "MENSUEL", "1 fois par mois", "#b45309"),
]

EVENT_STYLES = {
    "nettoyage": ("#dcfce7", "#166534", "#86efac"),
    "equipe": ("#dbeafe", "#1e40af", "#93c5fd"),
    "ferme": ("#fee2e2", "#991b1b", "#fca5a5"),
    "default": ("#f1f5f9", "#334155", "#cbd5e1"),
}

COMMON_CSS = """
@page {
  size: __PAGE_SIZE__;
  margin: 0;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

html, body {
  margin: 0;
  padding: 0;
  background: #ffffff;
  color: #0f172a;
  font-family: 'Inter', 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
  font-variant-numeric: tabular-nums;
  -webkit-font-smoothing: antialiased;
}

.page {
  width: __PAGE_WIDTH__;
  height: __PAGE_HEIGHT__;
  padding: 11mm 12mm 10mm 12mm;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: #ffffff;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #0f172a;
  color: #ffffff;
  padding: 4mm 5.5mm;
  border-radius: 5px;
  gap: 5mm;
}

.topbar-title {
  font-size: 16pt;
  font-weight: 800;
  letter-spacing: -0.3px;
  line-height: 1.15;
}

.topbar-sub {
  font-size: 9pt;
  color: #cbd5e1;
  margin-top: 1mm;
  font-weight: 500;
}

.topbar-badge {
  background: #2563eb;
  color: #ffffff;
  font-size: 8.5pt;
  font-weight: 700;
  padding: 1.8mm 3.5mm;
  border-radius: 4px;
  white-space: nowrap;
  flex-shrink: 0;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}

.footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid #cbd5e1;
  padding-top: 2.2mm;
  font-size: 7.8pt;
  color: #475569;
  font-weight: 600;
}
"""


def esc(value: Any) -> str:
    """Échappe systématiquement toute chaîne injectée en HTML."""
    return html.escape("" if value is None else str(value), quote=True)


def parse_year_month(mois_str: str) -> tuple[int, int]:
    """Valide un mois au format strict YYYY-MM et retourne (année, mois)."""
    if not isinstance(mois_str, str) or not re.fullmatch(r"\d{4}-\d{2}", mois_str.strip()):
        raise ValueError(f"Format de mois invalide '{mois_str}'. Format attendu : YYYY-MM (ex. 2026-12).")
    year_s, month_s = mois_str.strip().split("-")
    year, month = int(year_s), int(month_s)
    if not (1 <= month <= 12):
        raise ValueError(f"Mois hors plage '{mois_str}'. Le mois doit être compris entre 01 et 12.")
    return year, month


def load_json_file(path: Path, label: str) -> dict[str, Any]:
    """Charge un fichier JSON avec erreur explicite en français."""
    if not path.is_file():
        raise FileNotFoundError(f"{label} introuvable : {path}")
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label} contient un JSON invalide ({path}) : {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{label} doit être un objet JSON ({path}).")
    return data


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Charge et valide la structure minimale de config_atelier.json."""
    config = load_json_file(config_path, "Configuration d'atelier")
    required_keys = ("atelier_nom", "equipe", "octopus_rappels", "plan_nettoyage")
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Clé obligatoire manquante '{key}' dans {config_path}.")
    if not isinstance(config["equipe"], list) or not config["equipe"]:
        raise ValueError(f"'equipe' doit être une liste non vide dans {config_path}.")
    for member in config["equipe"]:
        if not isinstance(member, dict) or not member.get("id") or not member.get("nom"):
            raise ValueError(f"Chaque membre d'équipe doit contenir 'id' et 'nom' dans {config_path}.")
    return config


def build_month_weeks(year: int, month: int) -> list[list[int]]:
    """Retourne les semaines du mois (lundi=0 à dimanche=6, 0 pour les jours hors mois)."""
    cal = calendar.Calendar(firstweekday=0)
    return cal.monthdayscalendar(year, month)


def wrap_html_document(title: str, page_size: str, page_w: str, page_h: str, extra_css: str, body_html: str) -> str:
    """Enveloppe le corps HTML dans un document autonome avec CSS calibré."""
    base_css = (
        COMMON_CSS.replace("__PAGE_SIZE__", page_size)
        .replace("__PAGE_WIDTH__", page_w)
        .replace("__PAGE_HEIGHT__", page_h)
    )
    return (
        f"<!DOCTYPE html><html lang=\"fr\"><head><meta charset=\"utf-8\">"
        f"<title>{esc(title)}</title>"
        f"<style>{base_css}\n{extra_css}</style></head>"
        f"<body>{body_html}</body></html>"
    )


def parse_shift_hours(horaire: str) -> float:
    """Calcule la durée en heures d'un créneau de type '04h00 – 11h00' ou '05h00-13h00'."""
    if not horaire or horaire.strip().upper() == "REPOS":
        return 0.0
    m = re.match(
        r"^\s*(\d{1,2})\s*[hH:]\s*(\d{0,2})\s*[–—-]\s*(\d{1,2})\s*[hH:]\s*(\d{0,2})\s*$",
        horaire.strip(),
    )
    if not m:
        return 0.0
    h1, m1, h2, m2 = int(m.group(1)), int(m.group(2) or 0), int(m.group(3)), int(m.group(4) or 0)
    start_min = h1 * 60 + m1
    end_min = h2 * 60 + m2
    if end_min <= start_min:
        return 0.0
    return (end_min - start_min) / 60.0


def format_hours(total: float) -> str:
    """Formate un total d'heures proprement (ex. 35h ou 37h30)."""
    whole = int(total)
    minutes = round((total - whole) * 60)
    if minutes == 60:
        whole += 1
        minutes = 0
    if minutes == 0:
        return f"{whole}h"
    return f"{whole}h{minutes:02d}"


def compute_weekly_hours(entries: list[dict[str, str]]) -> float:
    """Additionne les heures hebdomadaires d'un équipier."""
    return sum(parse_shift_hours(str(e.get("horaire", ""))) for e in entries)


def render_planning_html(
    config: dict[str, Any],
    planning: dict[str, Any] | None = None,
    blank: bool = False,
) -> str:
    """Génère le HTML du planning hebdomadaire (rempli ou vierge plastifiable)."""
    equipe = config["equipe"]
    atelier_nom = config.get("atelier_nom", "Laboratoire Tourage & Boulangerie")

    if blank or planning is None:
        titre = "PLANNING HEBDOMADAIRE D'ÉQUIPE — MODÈLE PLASTIFIABLE"
        periode = "Semaine N° ______  •  Du ____ / ____ / 20____  au  ____ / ____ / 20____"
        badge = "MODÈLE VIERGE A4"
        jours = JOURS_SEMAINE_COMPLETS
        notes_semaine = "Inscrire les horaires de chaque membre et entourer : [1er arrivé 04h00 (Four) = Relevé T° Octopus] / [Dernier = Relevé T° départ + clôture]."
        rappel_octopus = "Ouverture (04h00 Four) : T° Froid sur Octopus  •  Production : Lots & DLC sur Octopus  •  Fermeture : T° Départ + Nettoyage"
        horaires_map: dict[str, list[dict[str, str]]] = {}
    else:
        titre = planning.get("titre", "PLANNING ÉQUIPE HEBDOMADAIRE")
        periode = planning.get("periode", "")
        badge = "ÉQUIPE • HORAIRES"
        jours = planning.get("jours", JOURS_SEMAINE_COMPLETS)
        notes_semaine = planning.get("notes_semaine", "")
        rappel_octopus = planning.get(
            "rappel_octopus",
            "Ouverture (04h00 Four) = Relevé T° froid | Production = Traçabilité lots & DLC | Fermeture = Relevé T° départ + clôture tâches",
        )
        horaires_map = planning.get("horaires", {})

    th_jours = "".join(f"<th>{esc(j)}</th>" for j in jours)

    rows_html = []
    for member in equipe:
        m_id = member["id"]
        m_nom = member["nom"]
        m_contrat = member.get("contrat_heures")
        contrat_html = (
            f'<span class="member-contract">{esc(f"{m_contrat}h/sem")}</span>'
            if m_contrat
            else ""
        )
        m_color = member.get("couleur_badge", "#0f172a")
        entries = horaires_map.get(m_id, [])

        cells = []
        for idx in range(len(jours)):
            if blank:
                cells.append(
                    '<td class="cell-blank">'
                    '<div class="blank-line">____h____ – ____h____</div>'
                    '<div class="blank-sub">Note : ______________</div>'
                    "</td>"
                )
            else:
                entry = entries[idx] if idx < len(entries) else {}
                horaire = str(entry.get("horaire", "")).strip()
                note = str(entry.get("note", "")).strip()
                is_repos = horaire.upper() == "REPOS" or horaire == ""
                if is_repos:
                    horaire_display = horaire or "—"
                    cells.append(
                        f'<td class="cell-repos"><div class="shift-repos">{esc(horaire_display)}</div></td>'
                    )
                else:
                    note_class = "shift-note shift-four" if "four" in note.lower() else "shift-note"
                    note_html = f'<div class="{note_class}">{esc(note)}</div>' if note else ""
                    cells.append(
                        f'<td class="cell-work"><div class="shift-time">{esc(horaire)}</div>{note_html}</td>'
                    )

        if blank:
            total_cell = '<td class="cell-total"><span class="total-blank">____ h</span></td>'
        else:
            total_h = compute_weekly_hours(entries[: len(jours)])
            total_cell = f'<td class="cell-total"><span class="total-val">{esc(format_hours(total_h))}</span></td>'

        rows_html.append(
            f"""
            <tr>
              <td class="member-col">
                <div class="member-pill" style="border-left: 4px solid {esc(m_color)};">
                  <span class="member-name">{esc(m_nom)}</span>
                  {contrat_html}
                </div>
              </td>
              {"".join(cells)}
              {total_cell}
            </tr>
            """
        )

    extra_css = """
    .planning-wrap {
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      margin: 4mm 0 3mm 0;
      gap: 3.5mm;
    }

    .planning-table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      border: 1.5px solid #0f172a;
    }

    .planning-table th {
      background: #1e293b;
      color: #ffffff;
      font-size: 9pt;
      font-weight: 700;
      text-transform: uppercase;
      padding: 2.5mm 1.5mm;
      border: 1px solid #334155;
      text-align: center;
    }

    .planning-table th.col-member {
      width: 34mm;
      text-align: left;
      padding-left: 3.5mm;
    }

    .planning-table th.col-total {
      width: 18mm;
    }

    .planning-table td {
      border: 1px solid #cbd5e1;
      padding: 2.2mm 1.5mm;
      vertical-align: middle;
      text-align: center;
      height: 25mm;
    }

    .member-col {
      background: #f8fafc;
      text-align: left !important;
      padding: 2.2mm 2.2mm !important;
    }

    .member-pill {
      padding: 2mm 2.3mm;
      background: #ffffff;
      border-radius: 4px;
      border-top: 1px solid #e2e8f0;
      border-right: 1px solid #e2e8f0;
      border-bottom: 1px solid #e2e8f0;
    }

    .member-name {
      font-size: 11pt;
      font-weight: 800;
      color: #0f172a;
      display: block;
      line-height: 1.15;
    }

    .member-contract {
      display: block;
      margin-top: 0.8mm;
      font-size: 7.5pt;
      font-weight: 700;
      color: #475569;
    }

    .cell-work {
      background: #ffffff;
    }

    .shift-time {
      font-size: 9.8pt;
      font-weight: 800;
      color: #0f172a;
      line-height: 1.25;
      white-space: nowrap;
    }

    .shift-note {
      margin-top: 1.5mm;
      display: inline-block;
      background: #eff6ff;
      color: #1d4ed8;
      border: 1px solid #bfdbfe;
      border-radius: 3px;
      font-size: 7pt;
      font-weight: 700;
      padding: 0.7mm 1.4mm;
      line-height: 1.2;
    }

    .shift-four {
      background: #fef3c7;
      color: #92400e;
      border-color: #fcd34d;
    }

    .cell-repos {
      background: #f1f5f9;
    }

    .shift-repos {
      font-size: 8.8pt;
      font-weight: 700;
      color: #64748b;
      letter-spacing: 0.4px;
    }

    .cell-total {
      background: #f8fafc;
    }

    .total-val {
      font-size: 10.5pt;
      font-weight: 800;
      color: #0f172a;
    }

    .total-blank {
      font-size: 8.8pt;
      font-weight: 700;
      color: #94a3b8;
    }

    .cell-blank {
      background: #ffffff;
    }

    .blank-line {
      font-size: 8.5pt;
      font-weight: 600;
      color: #94a3b8;
      margin-bottom: 3mm;
    }

    .blank-sub {
      font-size: 7.2pt;
      color: #94a3b8;
    }

    .bottom-grid {
      display: grid;
      grid-template-columns: 1fr 1.25fr;
      gap: 4mm;
    }

    .info-box {
      border: 1.5px solid #cbd5e1;
      border-radius: 5px;
      padding: 3mm 4mm;
      background: #f8fafc;
    }

    .info-box.octopus {
      border-color: #2563eb;
      background: #eff6ff;
    }

    .info-title {
      font-size: 8.5pt;
      font-weight: 800;
      text-transform: uppercase;
      color: #0f172a;
      margin-bottom: 1.2mm;
      letter-spacing: 0.3px;
    }

    .info-box.octopus .info-title {
      color: #1e40af;
    }

    .info-text {
      font-size: 8.6pt;
      line-height: 1.38;
      color: #1e293b;
      font-weight: 500;
    }
    """

    body = f"""
    <div class="page">
      <div class="topbar">
        <div>
          <div class="topbar-title">{esc(titre)}</div>
          <div class="topbar-sub">{esc(atelier_nom)} • {esc(periode)}</div>
        </div>
        <div class="topbar-badge">{esc(badge)}</div>
      </div>

      <div class="planning-wrap">
        <table class="planning-table">
          <thead>
            <tr>
              <th class="col-member">Équipier</th>
              {th_jours}
              <th class="col-total">Total</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>

        <div class="bottom-grid">
          <div class="info-box">
            <div class="info-title">Consignes & Organisation de la semaine</div>
            <div class="info-text">{esc(notes_semaine)}</div>
          </div>
          <div class="info-box octopus">
            <div class="info-title">Rappel Traçabilité & Relevés — Application Octopus</div>
            <div class="info-text">{esc(rappel_octopus)}</div>
          </div>
        </div>
      </div>

      <div class="footer">
        <span>Équipe : {", ".join(esc(m["nom"]) for m in equipe)}</span>
        <span>Poste du four toujours 04h00–11h00 (35h) / 04h00–12h00 (40h) • Format A4 Paysage</span>
      </div>
    </div>
    """
    return wrap_html_document(titre, "A4 landscape", "297mm", "210mm", extra_css, body)


def render_calendrier_html(
    config: dict[str, Any],
    year: int,
    month: int,
    cal_data: dict[str, Any] | None = None,
) -> str:
    """Génère le HTML du calendrier mensuel d'atelier sur 1 page A4 paysage."""
    cal_data = cal_data or {}
    atelier_nom = config.get("atelier_nom", "Laboratoire Tourage & Boulangerie")
    equipe = config["equipe"]
    mois_nom = MOIS_FR[month]
    titre = cal_data.get("titre", f"CALENDRIER ATELIER — {mois_nom} {year}")
    objectifs = cal_data.get("objectifs_mois") or [
        "Ouverture (1er arrivé) : relevés de températures sur Octopus HACCP.",
        "En production : saisie traçabilité lots & DLC sur Octopus.",
        "Fermeture (dernier parti) : relevés T° départ + validation nettoyage sur Octopus.",
    ]
    evenements = cal_data.get("evenements", {})

    weeks = build_month_weeks(year, month)
    nb_weeks = len(weeks)
    row_height_mm = 22.5 if nb_weeks == 6 else 27.0

    rows_html = []
    for week in weeks:
        cells = []
        for col_idx, day in enumerate(week):
            if day == 0:
                cells.append('<td class="day-empty"></td>')
            else:
                day_events = evenements.get(str(day), [])
                events_html = []
                for ev in day_events:
                    ev_type = ev.get("type", "default")
                    bg, fg, border = EVENT_STYLES.get(ev_type, EVENT_STYLES["default"])
                    events_html.append(
                        f'<div class="ev-chip" style="background:{bg};color:{fg};border-color:{border};">'
                        f'{esc(ev.get("texte", ""))}</div>'
                    )
                is_weekend = col_idx >= 5
                td_class = "day-cell day-weekend" if is_weekend else "day-cell"
                cells.append(
                    f'<td class="{td_class}">'
                    f'<div class="day-num">{day}</div>'
                    f'<div class="day-events">{"".join(events_html)}</div>'
                    f"</td>"
                )
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    objectifs_html = " • ".join(esc(o) for o in objectifs)
    th_days = "".join(f"<th>{esc(j)}</th>" for j in JOURS_SEMAINE_COMPLETS)

    extra_css = f"""
    .cal-wrap {{
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      margin: 3.5mm 0 2.5mm 0;
      gap: 2.8mm;
    }}

    .cal-table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      border: 1.5px solid #0f172a;
    }}

    .cal-table th {{
      background: #1e293b;
      color: #ffffff;
      font-size: 8.8pt;
      font-weight: 700;
      text-transform: uppercase;
      padding: 2mm 2mm;
      border: 1px solid #334155;
      text-align: center;
    }}

    .cal-table td {{
      border: 1px solid #cbd5e1;
      vertical-align: top;
      padding: 1.5mm 1.8mm;
      height: {row_height_mm}mm;
    }}

    .day-empty {{
      background: #f8fafc;
    }}

    .day-cell {{
      background: #ffffff;
    }}

    .day-weekend {{
      background: #f8fafc;
    }}

    .day-num {{
      font-size: 9.5pt;
      font-weight: 800;
      color: #0f172a;
      margin-bottom: 1mm;
    }}

    .day-events {{
      display: flex;
      flex-direction: column;
      gap: 0.9mm;
    }}

    .ev-chip {{
      font-size: 7.2pt;
      font-weight: 700;
      line-height: 1.2;
      padding: 0.8mm 1.3mm;
      border-radius: 3px;
      border: 1px solid transparent;
    }}

    .cal-legend-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 4mm;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 4px;
      padding: 2mm 3.5mm;
    }}

    .cal-obj {{
      font-size: 7.9pt;
      color: #1e293b;
      font-weight: 600;
      line-height: 1.3;
    }}

    .legend-chips {{
      display: flex;
      gap: 2mm;
      flex-shrink: 0;
    }}

    .leg-item {{
      font-size: 7.2pt;
      font-weight: 700;
      padding: 0.8mm 2mm;
      border-radius: 3px;
      border: 1px solid;
      white-space: nowrap;
    }}
    """

    body = f"""
    <div class="page">
      <div class="topbar">
        <div>
          <div class="topbar-title">{esc(titre)}</div>
          <div class="topbar-sub">{esc(atelier_nom)} • Vue mensuelle d'équipe & planification nettoyage</div>
        </div>
        <div class="topbar-badge">{esc(f"{year:04d}-{month:02d}")}</div>
      </div>

      <div class="cal-wrap">
        <table class="cal-table">
          <thead>
            <tr>{th_days}</tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>

        <div class="cal-legend-bar">
          <div class="cal-obj"><strong>Repères du mois :</strong> {objectifs_html}</div>
          <div class="legend-chips">
            <span class="leg-item" style="background:#dcfce7;color:#166534;border-color:#86efac;">Nettoyage</span>
            <span class="leg-item" style="background:#dbeafe;color:#1e40af;border-color:#93c5fd;">Équipe / Prod</span>
            <span class="leg-item" style="background:#fee2e2;color:#991b1b;border-color:#fca5a5;">Fermeture</span>
          </div>
        </div>
      </div>

      <div class="footer">
        <span>Équipe : {", ".join(esc(m["nom"]) for m in equipe)}</span>
        <span>Traçabilité & relevés gérés sur Octopus HACCP • Format A4 Paysage</span>
      </div>
    </div>
    """
    return wrap_html_document(titre, "A4 landscape", "297mm", "210mm", extra_css, body)


def render_affiche_octopus_html(config: dict[str, Any]) -> str:
    """Génère l'affiche murale de rappels Octopus HACCP (Ouverture / Production / Fermeture)."""
    atelier_nom = config.get("atelier_nom", "Laboratoire Tourage & Boulangerie")
    equipe = config["equipe"]
    rappels = config["octopus_rappels"]

    cards_html = []
    for idx, key in enumerate(("ouverture", "production", "fermeture"), start=1):
        bloc = rappels.get(key, {})
        couleur = bloc.get("couleur", "#0f172a")
        titre = bloc.get("titre", key.upper())
        sous_titre = bloc.get("sous_titre", "")
        actions = bloc.get("actions", [])
        actions_li = "".join(
            f'<li><span class="chk">☐</span><span>{esc(act)}</span></li>'
            for act in actions
        )
        cards_html.append(
            f"""
            <div class="octo-card" style="border-left: 6px solid {esc(couleur)};">
              <div class="octo-head">
                <div class="octo-step" style="background:{esc(couleur)};">{idx}</div>
                <div class="octo-titles">
                  <div class="octo-title">{esc(titre)}</div>
                  <div class="octo-sub" style="color:{esc(couleur)};">{esc(sous_titre)}</div>
                </div>
                <div class="octo-tag" style="border-color:{esc(couleur)};color:{esc(couleur)};">APPLICATION OCTOPUS</div>
              </div>
              <ul class="octo-list">
                {actions_li}
              </ul>
            </div>
            """
        )

    badges_equipe = "".join(
        f'<span class="team-chip" style="border-color:{esc(m.get("couleur_badge", "#0f172a"))};">'
        f'<span class="dot" style="background:{esc(m.get("couleur_badge", "#0f172a"))};"></span>'
        f'{esc(m["nom"])}</span>'
        for m in equipe
    )

    extra_css = """
    .octo-wrap {
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      margin: 4.5mm 0 3.5mm 0;
      gap: 4.2mm;
    }

    .octo-banner {
      background: #f8fafc;
      border: 1.5px solid #cbd5e1;
      border-radius: 5px;
      padding: 3mm 4mm;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 4mm;
    }

    .octo-banner-text {
      font-size: 9.5pt;
      font-weight: 700;
      color: #0f172a;
      line-height: 1.35;
    }

    .team-row {
      display: flex;
      gap: 2mm;
      flex-wrap: wrap;
      justify-content: flex-end;
    }

    .team-chip {
      display: inline-flex;
      align-items: center;
      gap: 1.5mm;
      background: #ffffff;
      border: 1.5px solid #cbd5e1;
      border-radius: 999px;
      padding: 1mm 2.6mm;
      font-size: 8.3pt;
      font-weight: 700;
      color: #0f172a;
    }

    .dot {
      width: 2.3mm;
      height: 2.3mm;
      border-radius: 50%;
      display: inline-block;
    }

    .octo-card {
      border: 1.5px solid #cbd5e1;
      border-radius: 6px;
      padding: 4.2mm 5mm;
      background: #ffffff;
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }

    .octo-head {
      display: flex;
      align-items: center;
      gap: 3.5mm;
      margin-bottom: 3mm;
      padding-bottom: 2.2mm;
      border-bottom: 1px solid #e2e8f0;
    }

    .octo-step {
      width: 9mm;
      height: 9mm;
      border-radius: 5px;
      color: #ffffff;
      font-size: 13pt;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .octo-titles {
      flex: 1;
    }

    .octo-title {
      font-size: 13pt;
      font-weight: 800;
      color: #0f172a;
      line-height: 1.15;
    }

    .octo-sub {
      font-size: 9.2pt;
      font-weight: 800;
      letter-spacing: 0.5px;
      text-transform: uppercase;
      margin-top: 0.6mm;
    }

    .octo-tag {
      font-size: 7.8pt;
      font-weight: 800;
      border: 1.5px solid;
      border-radius: 4px;
      padding: 1mm 2.5mm;
      white-space: nowrap;
    }

    .octo-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 2.2mm;
    }

    .octo-list li {
      display: flex;
      align-items: flex-start;
      gap: 2.5mm;
      font-size: 10.2pt;
      line-height: 1.38;
      font-weight: 600;
      color: #1e293b;
    }

    .chk {
      font-size: 12pt;
      line-height: 1.1;
      color: #475569;
      flex-shrink: 0;
    }
    """

    body = f"""
    <div class="page">
      <div class="topbar">
        <div>
          <div class="topbar-title">RAPPELS TRAÇABILITÉ & TEMPÉRATURES</div>
          <div class="topbar-sub">{esc(atelier_nom)} • Fiche réflexe équipe — Application Octopus HACCP</div>
        </div>
        <div class="topbar-badge">AFFICHE MURALE</div>
      </div>

      <div class="octo-wrap">
        <div class="octo-banner">
          <div class="octo-banner-text">
            Le <strong>1er arrivé (poste du four à 04h00)</strong> fait les relevés d'ouverture,
            le <strong>dernier parti</strong> fait les relevés et la clôture de fin de journée sur <strong>Octopus</strong>.
          </div>
          <div class="team-row">{badges_equipe}</div>
        </div>

        {"".join(cards_html)}
      </div>

      <div class="footer">
        <span>Toute la traçabilité (lots, DLC, températures, PND) est enregistrée dans Octopus HACCP</span>
        <span>Affiche Atelier • Format A4 Portrait</span>
      </div>
    </div>
    """
    return wrap_html_document(
        "Rappels Traçabilité & Températures Octopus",
        "A4 portrait",
        "210mm",
        "297mm",
        extra_css,
        body,
    )


def render_affiche_nettoyage_html(config: dict[str, Any]) -> str:
    """Génère l'affiche murale des indications du Plan de Nettoyage & Désinfection (PND)."""
    atelier_nom = config.get("atelier_nom", "Laboratoire Tourage & Boulangerie")
    pnd = config["plan_nettoyage"]
    etapes = pnd.get("etapes_methode", [])
    frequences = pnd.get("frequences", {})
    regles = pnd.get("regles_securite", [])

    etapes_html = "".join(
        f'<div class="step-pill">{esc(step)}</div>' for step in etapes
    )

    sections_html = []
    for key, label, sous_label, color in FREQUENCE_META:
        items = frequences.get(key, [])
        rows = "".join(
            f"""
            <tr>
              <td class="col-zone">{esc(item.get("zone", ""))}</td>
              <td class="col-ind">{esc(item.get("indications", ""))}</td>
              <td class="col-vig">{esc(item.get("point_vigilance", ""))}</td>
            </tr>
            """
            for item in items
        )
        sections_html.append(
            f"""
            <div class="pnd-section">
              <div class="pnd-sec-head" style="background:{color};">
                <span>{esc(label)}</span>
                <span class="pnd-sec-sub">{esc(sous_label)}</span>
              </div>
              <table class="pnd-table">
                <thead>
                  <tr>
                    <th style="width:28%;">Zone / Équipement</th>
                    <th style="width:42%;">Indications opératoires</th>
                    <th style="width:30%;">Point de vigilance</th>
                  </tr>
                </thead>
                <tbody>{rows}</tbody>
              </table>
            </div>
            """
        )

    regles_html = "".join(f"<li>{esc(r)}</li>" for r in regles)

    extra_css = """
    .pnd-wrap {
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      margin: 3.5mm 0 2.5mm 0;
      gap: 3mm;
    }

    .steps-bar {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 1.8mm;
    }

    .step-pill {
      background: #f1f5f9;
      border: 1px solid #cbd5e1;
      border-top: 3px solid #0f172a;
      border-radius: 4px;
      padding: 1.6mm 1.8mm;
      font-size: 7.4pt;
      font-weight: 800;
      color: #0f172a;
      text-align: center;
      line-height: 1.2;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .pnd-section {
      border: 1.2px solid #cbd5e1;
      border-radius: 5px;
      overflow: hidden;
    }

    .pnd-sec-head {
      color: #ffffff;
      padding: 1.6mm 3.5mm;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 9.2pt;
      font-weight: 800;
      letter-spacing: 0.3px;
    }

    .pnd-sec-sub {
      font-size: 7.8pt;
      font-weight: 600;
      opacity: 0.95;
    }

    .pnd-table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }

    .pnd-table th {
      background: #f8fafc;
      color: #475569;
      font-size: 7.1pt;
      font-weight: 800;
      text-transform: uppercase;
      text-align: left;
      padding: 1.3mm 2.2mm;
      border-bottom: 1px solid #cbd5e1;
    }

    .pnd-table td {
      font-size: 7.7pt;
      line-height: 1.28;
      padding: 1.4mm 2.2mm;
      border-bottom: 1px solid #e2e8f0;
      vertical-align: top;
      color: #1e293b;
    }

    .pnd-table tr:last-child td {
      border-bottom: none;
    }

    .col-zone {
      font-weight: 800;
      color: #0f172a !important;
    }

    .col-vig {
      color: #991b1b !important;
      font-weight: 600;
      background: #fffafa;
    }

    .sec-box {
      background: #fef2f2;
      border: 1.5px solid #fca5a5;
      border-radius: 5px;
      padding: 2.3mm 3.5mm;
    }

    .sec-title {
      font-size: 8.2pt;
      font-weight: 800;
      color: #991b1b;
      text-transform: uppercase;
      margin-bottom: 1mm;
    }

    .sec-list {
      padding-left: 4mm;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1mm 5mm;
    }

    .sec-list li {
      font-size: 7.5pt;
      line-height: 1.25;
      color: #7f1d1d;
      font-weight: 600;
    }
    """

    body = f"""
    <div class="page">
      <div class="topbar">
        <div>
          <div class="topbar-title">PLAN DE NETTOYAGE & DÉSINFECTION</div>
          <div class="topbar-sub">{esc(atelier_nom)} • Indications par fréquence & points de vigilance</div>
        </div>
        <div class="topbar-badge" style="background:#0f766e;">VALIDATION OCTOPUS</div>
      </div>

      <div class="pnd-wrap">
        <div class="steps-bar">{etapes_html}</div>
        {"".join(sections_html)}
        <div class="sec-box">
          <div class="sec-title">Sécurité chimique, EPI & validation Octopus</div>
          <ul class="sec-list">{regles_html}</ul>
        </div>
      </div>

      <div class="footer">
        <span>Respecter les dosages et temps de contact des fiches produits • Validation dans Octopus HACCP</span>
        <span>Affiche Atelier • Format A4 Portrait</span>
      </div>
    </div>
    """
    return wrap_html_document(
        "Plan de Nettoyage et Désinfection",
        "A4 portrait",
        "210mm",
        "297mm",
        extra_css,
        body,
    )


def find_chrome_binary() -> str:
    """Trouve le binaire Chrome/Chromium disponible pour l'impression headless."""
    for candidate in ("google-chrome", "chromium", "chromium-browser"):
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    raise RuntimeError(
        "Aucun navigateur headless trouvé ('google-chrome' ou 'chromium' absent du PATH)."
    )


def html_to_pdf(html_content: str, out_html: Path, out_pdf: Path, chrome_bin: str) -> None:
    """Écrit le HTML puis génère le PDF via Chrome headless."""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_content, encoding="utf-8")

    cmd = [
        chrome_bin,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_pdf}",
        out_html.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not out_pdf.is_file():
        raise RuntimeError(
            f"Échec de génération PDF ({out_pdf.name}) : {res.stderr or res.stdout}"
        )


def generate_png_preview(pdf_path: Path, previews_dir: Path) -> Path | None:
    """Génère un aperçu PNG de la page 1 avec pdftoppm si disponible."""
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        return None
    previews_dir.mkdir(parents=True, exist_ok=True)
    prefix = previews_dir / pdf_path.stem
    res = subprocess.run(
        [pdftoppm, "-png", "-r", "150", "-singlefile", str(pdf_path), str(prefix)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Échec pdftoppm sur {pdf_path.name} : {res.stderr}")
    return Path(f"{prefix}.png")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Génère les plannings, calendriers et affiches management/Octopus/PND en PDF."
    )
    parser.add_argument("--all", action="store_true", help="Génère l'ensemble des documents (défaut).")
    parser.add_argument(
        "--planning",
        nargs="?",
        const=str(DEFAULT_PLANNING_PATH),
        metavar="CHEMIN_JSON",
        help="Génère le planning hebdomadaire (rempli + vierge plastifiable).",
    )
    parser.add_argument(
        "--calendrier",
        action="store_true",
        help="Génère le calendrier mensuel pour le mois indiqué par --mois.",
    )
    parser.add_argument(
        "--mois",
        default="2026-12",
        help="Mois du calendrier au format YYYY-MM (défaut : 2026-12).",
    )
    parser.add_argument(
        "--affiches",
        action="store_true",
        help="Génère les affiches murales Octopus et Plan de Nettoyage.",
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG_PATH),
        help="Chemin vers config_atelier.json.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Dossier de sortie des HTML et PDF générés.",
    )
    parser.add_argument(
        "--previews",
        action="store_true",
        help="Génère également les aperçus PNG dans <output-dir>/previews/.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    run_all = args.all or (args.planning is None and not args.calendrier and not args.affiches)
    do_planning = run_all or (args.planning is not None)
    do_calendrier = run_all or args.calendrier
    do_affiches = run_all or args.affiches

    try:
        config = load_config(Path(args.config))
        year, month = parse_year_month(args.mois)
        chrome_bin = find_chrome_binary()
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"[ERREUR] {exc}", file=sys.stderr)
        return 1

    output_dir = Path(args.output_dir)
    previews_dir = output_dir / "previews"
    generated_pdfs: list[Path] = []

    try:
        if do_planning:
            planning_path = Path(args.planning) if args.planning else DEFAULT_PLANNING_PATH
            planning_data = load_json_file(planning_path, "Planning hebdomadaire")

            targets = [
                (
                    "01_Planning_Hebdomadaire_Equipe",
                    render_planning_html(config, planning_data, blank=False),
                ),
                (
                    "01b_Planning_Hebdomadaire_Vierge_Plastifiable",
                    render_planning_html(config, None, blank=True),
                ),
            ]
            if DEFAULT_ROTATION_B_PATH.is_file() and planning_path == DEFAULT_PLANNING_PATH:
                rotation_b_data = load_json_file(DEFAULT_ROTATION_B_PATH, "Planning Rotation B")
                targets.append(
                    (
                        "01c_Planning_Semaine_2_Rotation_B",
                        render_planning_html(config, rotation_b_data, blank=False),
                    )
                )
            for stem, doc_html in targets:
                pdf_path = output_dir / f"{stem}.pdf"
                html_to_pdf(doc_html, output_dir / f"{stem}.html", pdf_path, chrome_bin)
                generated_pdfs.append(pdf_path)

        if do_calendrier:
            cal_json_path = MANAGEMENT_DIR / "plannings" / f"calendrier_mensuel_{year:04d}_{month:02d}.json"
            cal_data = (
                load_json_file(cal_json_path, "Calendrier mensuel")
                if cal_json_path.is_file()
                else {}
            )
            stem = f"02_Calendrier_Mensuel_{year:04d}_{month:02d}"
            pdf_path = output_dir / f"{stem}.pdf"
            doc_html = render_calendrier_html(config, year, month, cal_data)
            html_to_pdf(doc_html, output_dir / f"{stem}.html", pdf_path, chrome_bin)
            generated_pdfs.append(pdf_path)

        if do_affiches:
            targets = [
                (
                    "03_Affiche_Rappels_Octopus_Ouverture_Fermeture",
                    render_affiche_octopus_html(config),
                ),
                (
                    "04_Affiche_Indications_Plan_Nettoyage",
                    render_affiche_nettoyage_html(config),
                ),
            ]
            for stem, doc_html in targets:
                pdf_path = output_dir / f"{stem}.pdf"
                html_to_pdf(doc_html, output_dir / f"{stem}.html", pdf_path, chrome_bin)
                generated_pdfs.append(pdf_path)

        for pdf_path in generated_pdfs:
            print(f"[OK] {pdf_path} ({pdf_path.stat().st_size:,} octets)")
            if args.previews:
                preview_path = generate_png_preview(pdf_path, previews_dir)
                if preview_path:
                    print(f"     Aperçu : {preview_path}")
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"[ERREUR] {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
