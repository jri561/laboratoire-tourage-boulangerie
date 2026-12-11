#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur PDF « Atelier Épuré » — Cahier de Production & Fiches d'Atelier
Format A4 portrait strict (210 × 297 mm) en double-page face-à-face.
- Palette visuelle sobre par pôle
- Bandeaux de tableaux propres à chaque recette
- Sous-puces lisibles (retour à la ligne par élément), zebra striping léger, espaces insécables avant unités
"""

import os
import re
import html
import subprocess

BASE_DIR = "/home/toto/.gemini/antigravity/scratch/laboratoire-tourage-boulangerie"
FICHES_DIR = os.path.join(BASE_DIR, "recettes/fiches_atelier_operateurs")
EXPORT_DIR = os.path.join(BASE_DIR, "exports_pdf")

FICHE_THEMES = {
    "01": ("PÔLE 1 • PÂTE LEVÉE FEUILLETÉE", "#1e40af", "#eff6ff", "#bfdbfe"),
    "02": ("PÔLE 1 • PÂTE LEVÉE FEUILLETÉE", "#1e40af", "#eff6ff", "#bfdbfe"),
    "03": ("PÔLE 2 • PÂTES LEVÉES PAC", "#3730a3", "#eef2ff", "#c7d2fe"),
    "04": ("PÔLE 2 • PÂTES LEVÉES PAC", "#3730a3", "#eef2ff", "#c7d2fe"),
    "05": ("PÔLE 3 • SPÉCIALITÉ BRETONNE", "#b45309", "#fffbeb", "#fde68a"),
    "06": ("PÔLE 4 • FEUILLETAGE INVERSÉ", "#b45309", "#fffbeb", "#fde68a"),
    "07": ("PÔLE 4 • ÉPIPHANIE & GALETTES", "#b45309", "#fffbeb", "#fde68a"),
    "08": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "09": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "10": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "11": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "12": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "13": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
    "14": ("PÔLE 6 • CARROUSEL GIROCRÊPES", "#9a3412", "#fff7ed", "#fed7aa"),
    "15": ("PÔLE 6 • CARROUSEL GIROCRÊPES", "#9a3412", "#fff7ed", "#fed7aa"),
    "16": ("PÔLE 6 • TRAITEUR SALÉ", "#9a3412", "#fff7ed", "#fed7aa"),
    "17": ("PÔLE 6 • FINITIONS & CUISSONS", "#334155", "#f8fafc", "#cbd5e1"),
    "18": ("PÔLE 5 • BISCUITERIE & VOYAGE", "#15803d", "#f0fdf4", "#bbf7d0"),
}

CSS_BASE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

* {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
}

:root {
    --accent: #1e40af;
    --accent-bg: #eff6ff;
    --accent-bd: #bfdbfe;
}

body {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1c1917;
    background-color: #ffffff;
    font-size: 8.6pt;
    line-height: 1.32;
    margin: 0;
    padding: 0;
    font-variant-numeric: tabular-nums;
    font-feature-settings: "tnum" 1;
}

.page-sheet {
    width: 100%;
    height: 267mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    break-after: page;
    overflow: hidden;
}

.page-sheet:last-child {
    page-break-after: auto;
    break-after: auto;
}

.page-content {
    flex: 1 1 auto;
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-height: 0;
}

/* === EN-TÊTE SOBRE === */
.cu-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2.2px solid var(--accent);
    padding-bottom: 1.8mm;
    margin-bottom: 2mm;
}

.cu-head-left {
    display: flex;
    flex-direction: column;
    padding-right: 4mm;
}

.cu-kicker {
    font-size: 6.6pt;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 0.4mm;
}

.cu-title {
    font-size: 13.6pt;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.12;
    color: #0f172a;
    margin: 0;
}

.cu-sub {
    font-size: 7.7pt;
    color: #57534e;
    font-weight: 500;
    margin-top: 0.6mm;
}

.cu-pill {
    border: 1.5px solid var(--accent);
    color: var(--accent);
    background-color: var(--accent-bg);
    padding: 1.1mm 3.2mm;
    border-radius: 3px;
    font-weight: 800;
    font-size: 7.3pt;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    white-space: nowrap;
}

.cu-pill.filled {
    border-color: var(--accent);
    background-color: var(--accent);
    color: #ffffff;
}

.page-sheet.dense .cu-head {
    padding-bottom: 1.2mm;
    margin-bottom: 1.2mm;
}
.page-sheet.dense .cu-title { font-size: 12.6pt; }
.page-sheet.dense .cu-sub { font-size: 7.2pt; }

/* === MÉMO EXPRESS (TUILES HAUTES) === */
.memo-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2.2mm;
    margin: 0 0 2mm 0;
}

.m-card {
    background-color: #fafaf9;
    border: 1px solid #e7e5e4;
    border-top: 3px solid var(--accent);
    border-radius: 3px;
    padding: 1.6mm 2.4mm;
}

.m-v {
    font-size: 9.6pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
}

.m-l {
    font-size: 6.3pt;
    font-weight: 700;
    text-transform: uppercase;
    color: #78716c;
    margin-top: 0.4mm;
    letter-spacing: 0.03em;
}

.m-p {
    font-size: 6.9pt;
    color: #57534e;
    margin-top: 0.3mm;
    line-height: 1.22;
}

/* === TITRES DE SECTION === */
.sec-h {
    display: flex;
    align-items: baseline;
    gap: 2mm;
    border-bottom: 1.4px solid #cbd5e1;
    padding-bottom: 0.8mm;
    margin: 4px 0 2px 0;
}

.sec-t {
    font-size: 9pt;
    font-weight: 800;
    text-transform: uppercase;
    color: #0f172a;
    letter-spacing: 0.02em;
}

.page-sheet.dense .sec-h {
    margin: 2px 0 1px 0;
    padding-bottom: 0.6mm;
}
.page-sheet.dense .sec-t { font-size: 8.3pt; }

/* === TABLEAUX PLEINE LARGEUR === */
.data-table {
    width: 100%;
    border-collapse: collapse;
    margin: 1px 0 3px 0;
    font-size: 8.4pt;
    font-variant-numeric: tabular-nums;
}

.data-table th {
    text-align: left;
    font-size: 6.9pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: #44403c;
    border-bottom: 2px solid #1c1917;
    padding: 2.8px 5px;
}

.data-table th.num,
.data-table td.num {
    text-align: right;
    font-weight: 700;
    padding-right: 7px;
}

.data-table td.num {
    white-space: nowrap;
}

.data-table th.main-col {
    background-color: var(--accent-bg);
    color: var(--accent);
    font-size: 7.3pt;
}

.data-table td.main-col {
    background-color: var(--accent-bg);
    color: #0f172a;
    font-weight: 900;
    font-size: 9.8pt;
    padding-right: 7px;
}

.data-table td {
    padding: 2.8px 5px;
    border-bottom: 1px solid #ece8e1;
    color: #1c1917;
    vertical-align: middle;
}

/* Zebra striping doux pour suivre chaque ligne facilement à la balance */
.data-table tbody tr:not(.p-band):not(.row-subtotal):not(.row-total):nth-child(even) td:not(.main-col) {
    background-color: #fafaf9;
}

/* Bandeaux de blocs propres à chaque recette */
.data-table tr.p-band td {
    font-size: 6.9pt;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 3px 5px 1.8px 5px;
    color: var(--accent);
    background-color: var(--accent-bg);
    border-top: 1px solid var(--accent-bd);
    border-bottom: 1px solid var(--accent-bd);
}

.data-table tr.row-subtotal td {
    background-color: #f3f2ef;
    font-weight: 800;
    color: #1c1917;
    border-top: 1.5px solid #a8a29e;
    border-bottom: 1.5px solid #a8a29e;
}
.data-table tr.row-subtotal td.main-col {
    background-color: var(--accent-bg);
    color: var(--accent);
}

.data-table tr.row-total td {
    background-color: #1c1917;
    font-weight: 900;
    font-size: 8.8pt;
    color: #ffffff;
    border: none;
    padding: 3.5px 5px;
}
.data-table tr.row-total td.num {
    color: #e7e5e4;
}
.data-table tr.row-total td.main-col {
    background-color: var(--accent);
    color: #ffffff;
    font-size: 10.6pt;
}

/* Variantes densité */
.data-table.compact { font-size: 7.5pt; }
.data-table.compact th { font-size: 6.5pt; padding: 2px 4px; }
.data-table.compact td { padding: 1.9px 4px; }
.data-table.compact td.main-col { font-size: 8.8pt; }
.data-table.compact tr.p-band td { font-size: 6.5pt; padding: 2px 4px 1.2px 4px; }
.data-table.compact tr.row-total td { font-size: 8pt; }
.data-table.compact tr.row-total td.main-col { font-size: 9.2pt; }

.data-table.semi-compact {
    font-size: 7.4pt;
    line-height: 1.2;
    margin: 1.5px 0 2.5px 0;
}
.data-table.semi-compact th { font-size: 6.4pt; padding: 2.2px 4px; }
.data-table.semi-compact td { padding: 2.1px 4px; }
.data-table.semi-compact td.main-col { font-size: 8.4pt; }
.data-table.semi-compact tr.p-band td { font-size: 6.5pt; padding: 1.8px 4px; }
.data-table.semi-compact tr.row-total td { font-size: 7.8pt; padding: 2.5px 4px; }
.data-table.semi-compact tr.row-total td.main-col { font-size: 8.8pt; }

.data-table.ultra-compact {
    font-size: 6.8pt;
    line-height: 1.15;
    margin: 1px 0 2px 0;
}
.data-table.ultra-compact th { font-size: 6.1pt; padding: 1.6px 3.5px; }
.data-table.ultra-compact td { padding: 1.5px 3.5px; }
.data-table.ultra-compact td.main-col { font-size: 7.8pt; }
.data-table.ultra-compact tr.p-band td { font-size: 6.2pt; padding: 1.4px 4px; }
.data-table.ultra-compact tr.row-total td { font-size: 7.2pt; padding: 2.1px 3.5px; }
.data-table.ultra-compact tr.row-total td.main-col { font-size: 8.2pt; }

.data-table.wide { font-size: 7.2pt; }
.data-table.wide th { font-size: 6.3pt; padding: 2px 3.5px; }
.data-table.wide td { padding: 1.9px 3.5px; }
.data-table.wide th:first-child,
.data-table.wide td:first-child { width: 30%; }
.data-table.wide td.num { white-space: normal; }
.data-table.wide td.main-col { font-size: 8.2pt; }

.data-table.wide-text {
    width: 100%;
    font-size: 7.2pt;
}
.data-table.wide-text th:first-child,
.data-table.wide-text td:first-child {
    width: 26%;
}
.data-table.wide-text th,
.data-table.wide-text td,
.data-table.wide-text td.num {
    overflow-wrap: break-word;
    white-space: normal;
}

/* Tableau spécifique Barèmes de Cuisson (Fiche 17) : colonnes alignées à gauche, lisibilité maximale */
.data-table.cuisson-grid {
    font-size: 7pt;
    line-height: 1.2;
}
.data-table.cuisson-grid th,
.data-table.cuisson-grid td,
.data-table.cuisson-grid td.num {
    text-align: left !important;
    white-space: normal !important;
    padding: 2.4px 4.5px;
    background-color: transparent;
    font-size: 7pt;
    font-weight: 500;
}
.data-table.cuisson-grid th {
    font-size: 6.2pt;
    font-weight: 800;
}
.data-table.cuisson-grid td:first-child {
    font-weight: 700;
    color: #0f172a;
}
.data-table.cuisson-grid td:nth-child(3),
.data-table.cuisson-grid td:nth-child(5) {
    font-weight: 700;
    color: #0f172a;
}

/* Modes agrandis pour pages de pesée aérées */
.data-table.large-tbl { font-size: 9.8pt; margin: 3px 0 6px 0; }
.data-table.large-tbl th { font-size: 7.8pt; padding: 5px 6px; }
.data-table.large-tbl td { padding: 5.8px 6px; }
.data-table.large-tbl td.main-col { font-size: 12pt; }
.data-table.large-tbl tr.p-band td { font-size: 7.6pt; padding: 4.5px 6px 2.5px 6px; }
.data-table.large-tbl tr.row-total td { font-size: 10.2pt; padding: 6.5px 6px; }
.data-table.large-tbl tr.row-total td.main-col { font-size: 12.6pt; }

.data-table.xl-tbl { font-size: 11.4pt; margin: 6px 0 12px 0; }
.data-table.xl-tbl th { font-size: 8.6pt; padding: 8px 8px; }
.data-table.xl-tbl td { padding: 10px 8px; }
.data-table.xl-tbl td.main-col { font-size: 14.2pt; }
.data-table.xl-tbl tr.p-band td { font-size: 8.2pt; padding: 7px 8px 4px 8px; }
.data-table.xl-tbl tr.row-total td { font-size: 11.8pt; padding: 10px 8px; }
.data-table.xl-tbl tr.row-total td.main-col { font-size: 15pt; }

/* === LISTE D'ÉTAPES (PAGE DROITE) === */
.step-rows {
    display: flex;
    flex-direction: column;
    margin: 1px 0 3px 0;
}

.s-row {
    display: grid;
    grid-template-columns: 31mm 1fr;
    border-bottom: 1px solid #e7e5e4;
    padding: 1.8mm 0;
    background-color: #ffffff;
}

.s-row:last-child {
    border-bottom: none;
}

.s-left {
    padding-right: 3mm;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: flex-start;
}

.s-val {
    font-size: 8.9pt;
    font-weight: 800;
    color: var(--accent);
    line-height: 1.2;
}

.s-right {
    padding: 0;
    display: block;
    font-size: 8.3pt;
    color: #334155;
    line-height: 1.32;
}

.s-right strong.st {
    color: #0f172a;
    font-size: 8.7pt;
    display: block;
    margin-bottom: 0.4mm;
}

.step-sublist {
    margin: 1mm 0 0 3.5mm;
    padding: 0;
    list-style-type: disc;
}
.step-sublist li {
    margin-bottom: 0.6mm;
    line-height: 1.28;
}
.step-sublist li:last-child {
    margin-bottom: 0;
}

.page-sheet.dense .s-row {
    padding: 1.35mm 0;
}
.page-sheet.dense .s-right {
    font-size: 7.95pt;
    line-height: 1.26;
}
.page-sheet.dense .step-sublist li {
    margin-bottom: 0.45mm;
    line-height: 1.22;
}

/* === LISTES SOBRES & PARAGRAPHES === */
.clean-list {
    margin: 1px 0 2.5px 14px;
    padding: 0;
    font-size: 8.1pt;
    color: #1c1917;
}
.clean-list li { margin-bottom: 1.8px; }
.note-line {
    font-size: 7.9pt;
    color: #57534e;
    margin: 1px 0 2px 0;
}

/* === PASTILLE PÔLE AU SOMMAIRE === */
.toc-badge {
    display: inline-block;
    min-width: 6.5mm;
    text-align: center;
    padding: 0.5mm 1.5mm;
    border-radius: 3px;
    font-weight: 800;
    font-size: 7.8pt;
    color: #ffffff;
}

/* === ENCADRÉ RÈGLE D'OR / CRITIQUE === */
.alert-critical {
    background-color: #fef2f2;
    border: 1.5px solid #ef4444;
    border-left: 5px solid #dc2626;
    border-radius: 4px;
    color: #7f1d1d;
    font-size: 8pt;
    font-weight: 800;
    text-transform: uppercase;
    text-align: center;
    padding: 2mm 3.5mm;
    margin: 3px 0;
    letter-spacing: 0.02em;
}

/* === PIED DE PAGE DISCRET === */
.page-footer {
    border-top: 1px solid #e7e5e4;
    padding-top: 1.4mm;
    margin-top: 1.2mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.2pt;
    color: #78716c;
    font-weight: 700;
}
"""

CSS_BOOK_MARGINS = """
@page { size: A4 portrait; margin: 15mm 14mm 14mm 18mm; }
@page :first { margin: 15mm 14mm 14mm 18mm; }
@page :left { margin: 15mm 18mm 14mm 14mm; }
@page :right { margin: 15mm 14mm 14mm 18mm; }
"""

CSS_SHEET_MARGINS = """
@page { size: A4 portrait; margin: 15mm 14mm 14mm 18mm; }
@page :first { margin: 15mm 18mm 14mm 14mm; }
@page :left { margin: 15mm 18mm 14mm 14mm; }
@page :right { margin: 15mm 14mm 14mm 18mm; }
"""


def clean_inline(text: str) -> str:
    """Formate le Markdown inline et ajoute des espaces insécables devant les unités (jamais d'unité orpheline)."""
    text = html.escape(text)
    text = re.sub(r'\*\*\*(.*?)\*\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    text = re.sub(r'`(.*?)`', r'\1', text)
    text = text.replace('$\\rightarrow$', '→').replace('$\\ge$', '≥').replace('$\\le$', '≤').replace('$\\pm$', '±')
    text = re.sub(r'\$([^$]+)\$', r'\1', text)
    # Espaces insécables entre nombre et unité
    text = re.sub(r'(\d)\s+(°C|g\b|kg\b|mg\b|mm\b|cm\b|min\b|h\b|s\b|%|pcs\b|bar\b|jours?\b)', r'\1&#160;\2', text)
    return text


def is_numeric_cell(raw: str) -> bool:
    s = re.sub(r'[*`]', '', raw).strip()
    if re.match(r'^(\+?\s*[0-9]|~[0-9]|—|-|PM$)', s):
        return True
    if any(u in s for u in (' g', ' kg', ' pcs', ' p.', ' min', ' °C', ' mm', ' cm')):
        if re.search(r'\d', s) and len(s) < 28:
            return True
    return False


def phase_label_from_cell(raw: str) -> str:
    return re.sub(r'[*`]', '', raw).strip()


def render_table(table_lines: list[str], density_cls: str = "", scale_cls: str = "", extra_cls: str = "") -> str:
    if len(table_lines) < 2:
        return ""
    headers = [p.strip() for p in table_lines[0].strip('|').split('|')]
    rows = []
    for ln in table_lines[2:]:
        cells = [p.strip() for p in ln.strip('|').split('|')]
        if cells:
            rows.append(cells)

    has_phase_col = bool(headers and headers[0].strip().lower() in ('phase', 'étape', 'bloc'))
    use_group_bands = has_phase_col and len(headers) >= 3

    num_cols = set()
    if extra_cls != "cuisson-grid":
        for c_idx in range(len(headers)):
            h_low = headers[c_idx].strip().lower()
            if c_idx == 0 or (use_group_bands and c_idx == 1) or h_low in ('étape', 'phase', 'bloc'):
                continue
            matches = sum(1 for r in rows if c_idx < len(r) and is_numeric_cell(r[c_idx]))
            if rows and matches >= max(1, len(rows) // 2):
                num_cols.add(c_idx)

    main_num_col = min(num_cols) if num_cols else None

    classes = ["data-table"]
    if extra_cls:
        classes.append(extra_cls)
    elif density_cls:
        classes.append(density_cls)
    elif len(rows) > 15:
        classes.append("compact")
    elif scale_cls:
        classes.append(scale_cls)

    eff_cols = len(headers) - 1 if use_group_bands else len(headers)
    if not extra_cls:
        if eff_cols >= 5 and not scale_cls and not density_cls:
            classes.append("wide")
        if eff_cols >= 4 and any(len(c) > 35 for r in rows for c in r):
            classes.append("wide-text")

    out = [f'<table class="{" ".join(classes)}"><thead><tr>']
    start_c = 1 if use_group_bands else 0
    for c_idx in range(start_c, len(headers)):
        cls_parts = []
        if c_idx in num_cols:
            cls_parts.append("num")
        if c_idx == main_num_col:
            cls_parts.append("main-col")
        cls = f' class="{" ".join(cls_parts)}"' if cls_parts else ''
        out.append(f'<th{cls}>{clean_inline(headers[c_idx])}</th>')
    out.append('</tr></thead><tbody>')

    last_group = None
    colspan = len(headers) - start_c

    for r in rows:
        lbl_upper = (r[0] + " " + (r[1] if len(r) > 1 else "")).upper()
        tr_cls = ""
        if "SOUS-TOTAL" in lbl_upper or "SOUS-BLOC" in lbl_upper or "S-TOT" in r[0].upper():
            tr_cls = ' class="row-subtotal"'
        elif "TOTAL" in r[0].upper() or (use_group_bands and "TOTAL" in (r[1].upper() if len(r) > 1 else "") and r[0].strip().startswith("**")):
            tr_cls = ' class="row-total"'

        if use_group_bands and not tr_cls:
            grp = phase_label_from_cell(r[0])
            if grp and grp != last_group:
                out.append(f'<tr class="p-band"><td colspan="{colspan}">{html.escape(grp)}</td></tr>')
                last_group = grp

        out.append(f'<tr{tr_cls}>')
        for c_idx in range(start_c, len(headers)):
            val = r[c_idx] if c_idx < len(r) else ""
            cls_parts = []
            if c_idx in num_cols:
                cls_parts.append("num")
            if c_idx == main_num_col:
                cls_parts.append("main-col")
            cls = f' class="{" ".join(cls_parts)}"' if cls_parts else ''
            out.append(f'<td{cls}>{clean_inline(val)}</td>')
        out.append('</tr>')
    out.append('</tbody></table>')
    return "\n".join(out)


def render_kpi_from_table(table_lines: list[str]) -> str:
    rows = []
    for ln in table_lines[2:]:
        cells = [p.strip() for p in ln.strip('|').split('|')]
        if len(cells) >= 2:
            rows.append(cells)
    if not rows:
        return ""
    out = ['<div class="memo-strip">']
    for r in rows[:3]:
        lbl = clean_inline(r[0])
        val = clean_inline(r[1])
        prec = clean_inline(r[2]) if len(r) >= 3 and r[2].strip() else ""
        prec_html = f'<div class="m-p">{prec}</div>' if prec else ""
        out.append(f'<div class="m-card"><div class="m-v">{val}</div><div class="m-l">{lbl}</div>{prec_html}</div>')
    out.append('</div>')
    return "\n".join(out)


def extract_step_metric(stitle: str, sbody: str, num: str) -> tuple[str, str]:
    """Extrait le repère visuel de gauche (priorité absolue aux repères explicites `(...)` en fin de titre)."""
    m_explicit = re.search(r'\s*\(`([^`]+)`\)\s*$', stitle)
    if m_explicit:
        cue = m_explicit.group(1).strip()
        cleaned_title = stitle[:m_explicit.start()].strip()
        return cue, cleaned_title

    plain = re.sub(r'[*`]', '', sbody)

    m_hm = re.search(r'(\d+\s*h(?:\s*\d{2})?\s*(?:à|[–-])\s*\d+\s*h(?:\s*\d{2})?)', plain)
    if m_hm:
        val = re.sub(r'\s+', ' ', m_hm.group(1).strip()).replace(' à ', '–')
        return val, stitle

    m_dur = re.search(
        r'(?<![\d.,])(\d+(?:[.,]\d+)?(?:\s*(?:[–-]|à)\s*\d+(?:[.,]\d+)?)?\s*(?:min|sec|secondes|s\b|h\b))',
        plain,
    )
    if m_dur:
        val = re.sub(r'\s+', ' ', m_dur.group(1).strip()).replace(' à ', '–').replace('secondes', 's')
        if len(val) <= 18:
            return val, stitle

    m_temp_range = re.search(r'([-+]?\s*\d+(?:[.,]\d+)?)\s*°C\s*(?:à|[–-])\s*([-+]?\s*\d+(?:[.,]\d+)?)\s*°C', plain)
    if m_temp_range:
        t1 = m_temp_range.group(1).replace(' ', '')
        t2 = m_temp_range.group(2).replace(' ', '')
        return f"{t1}–{t2} °C", stitle
    m_temp = re.search(
        r'(?<![\d.,])([-+]?\s*\d+(?:[.,]\d+)?(?:\s*(?:[–-]|à)\s*[-+]?\s*\d+(?:[.,]\d+)?)?\s*°C)',
        plain,
    )
    if m_temp:
        val = re.sub(r'\s+', ' ', m_temp.group(1).strip()).replace('- ', '-').replace('+ ', '+').replace(' à ', '–')
        if len(val) <= 18:
            return val, stitle

    title_low = stitle.lower()
    body_low = plain.lower()
    cue_rules = [
        ("tour double", "Tour Double"),
        ("tour simple", "Tour Simple"),
        ("polyline", "Polyline"),
        ("couverture sous grille", "Sous grille"),
        ("corne huilée", "Corne huilée"),
        ("sillon", "Corne huilée"),
        ("vitesse maximum", "Vitesse max"),
        ("vitesse rapide", "Vitesse rapide"),
        ("1ʳᵉ vitesse", "Vitesse V1"),
        ("sans mousse", "Sans mousse"),
        ("sans décongélation", "Surgelés"),
        ("démoulage", "À chaud" if "à chaud" in body_low else "Démoulage"),
    ]
    for kw, cue in cue_rules:
        if kw in title_low or kw in body_low:
            return cue, stitle

    m_val = re.search(
        r'(?<![\d.,])(?<!\d )([-+]?\s*\d+(?:\s\d{3})*(?:[.,]\d+)?(?:\s*[–-]\s*[-+]?\s*\d+(?:\s\d{3})*(?:[.,]\d+)?)?\s*(?:mm|cm|g\b|kg|%))',
        plain,
    )
    if m_val:
        val = re.sub(r'\s+', ' ', m_val.group(1).strip()).replace('- ', '-').replace('+ ', '+')
        if len(val) <= 18:
            return val, stitle

    return f"Étape {num}", stitle


def render_page_body(md_block: str, is_right: bool, fiche_num: str = "") -> tuple[str, bool]:
    lines = md_block.strip().splitlines()

    total_tbl_rows = 0
    num_tables = 0
    max_cols = 0
    has_reperes = False
    in_reperes = False
    in_tbl = False
    for ln in lines:
        st = ln.strip()
        if st.startswith('### ') or st.startswith('#### '):
            in_reperes = "repères flash" in st.lower()
            if in_reperes:
                has_reperes = True
            in_tbl = False
        elif not in_reperes and st.startswith('|'):
            if not re.match(r'^\|\s*[-:]+', st):
                total_tbl_rows += 1
                max_cols = max(max_cols, len(st.strip('|').split('|')))
                if not in_tbl:
                    num_tables += 1
                    in_tbl = True
        else:
            in_tbl = False

    density_cls = ""
    if (total_tbl_rows > 30) or (total_tbl_rows >= 25 and num_tables >= 2) or (total_tbl_rows >= 24 and max_cols >= 7):
        density_cls = "ultra-compact"
    elif (total_tbl_rows >= 17 and max_cols >= 6) or (total_tbl_rows > 17) or (total_tbl_rows >= 15 and has_reperes):
        density_cls = "semi-compact"

    scale_cls = ""
    if not is_right and not density_cls and not has_reperes:
        if total_tbl_rows <= 9 and num_tables == 1:
            scale_cls = "xl-tbl"
        elif total_tbl_rows <= 15 and max_cols <= 5:
            scale_cls = "large-tbl"
    elif not is_right and not density_cls and has_reperes and total_tbl_rows <= 12:
        scale_cls = "large-tbl"

    blocks = []
    i = 0
    step_cards = []

    def flush_steps():
        nonlocal step_cards
        if step_cards:
            blocks.append('<div class="step-rows">' + "".join(step_cards) + '</div>')
            step_cards = []

    while i < len(lines):
        s = lines[i].strip()
        if not s or s == '---' or s.startswith('## PAGE '):
            i += 1
            continue

        if s.startswith('### ') or s.startswith('#### '):
            flush_steps()
            title = s.lstrip('#').strip()
            if "repères flash" in title.lower():
                j = i + 1
                while j < len(lines) and not lines[j].strip().startswith('|'):
                    j += 1
                kpi_tbl = []
                while j < len(lines) and lines[j].strip().startswith('|'):
                    kpi_tbl.append(lines[j].strip())
                    j += 1
                if kpi_tbl and density_cls != "ultra-compact":
                    blocks.append(render_kpi_from_table(kpi_tbl))
                i = j
                continue

            clean_t = re.sub(r'^\d+\.\s*', '', title)
            blocks.append(f'<div class="sec-h"><span class="sec-t">{clean_inline(clean_t)}</span></div>')
            i += 1
            continue

        if s.startswith('|'):
            flush_steps()
            tbl = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                tbl.append(lines[i].strip())
                i += 1
            extra_cls = "cuisson-grid" if (fiche_num == "17" and is_right) else ""
            blocks.append(render_table(tbl, density_cls=density_cls, scale_cls=scale_cls, extra_cls=extra_cls))
            continue

        # Cartes d'étapes numérotées avec sous-puces affichées en vraie liste aérée !
        m_step = re.match(r'^(\d+)\.\s+\*\*(.*?)\*\*\s*(.*)$', s)
        if m_step and is_right:
            num, stitle, sbody = m_step.groups()
            stitle = stitle.rstrip(':').strip()
            sbody = sbody.lstrip(':').strip()
            sub_bullets = []
            j = i + 1
            while j < len(lines) and (lines[j].startswith('   -') or lines[j].startswith('   *')):
                sub_bullets.append(lines[j].strip()[2:].strip())
                j += 1
            if sub_bullets:
                i = j
            else:
                i += 1
            full_for_metric = sbody + (" " + " ".join(sub_bullets) if sub_bullets else "")
            m_val, display_title = extract_step_metric(stitle, full_for_metric, num)
            val_style = ' style="font-size:7.6pt;"' if len(m_val) > 12 else ''
            left_step_html = f'<div class="s-left"><span class="s-val"{val_style}>{clean_inline(m_val)}</span></div>'
            body_html = clean_inline(sbody) if sbody else ""
            if sub_bullets:
                lis = "".join(f'<li>{clean_inline(b)}</li>' for b in sub_bullets)
                body_html += f'<ul class="step-sublist">{lis}</ul>'
            step_cards.append(
                f'<div class="s-row">'
                f'{left_step_html}'
                f'<div class="s-right"><strong class="st">{clean_inline(display_title)}</strong>{body_html}</div>'
                f'</div>'
            )
            continue

        if s.startswith('- ') or s.startswith('* '):
            flush_steps()
            items = []
            inline_alerts = []
            while i < len(lines) and (lines[i].strip().startswith('- ') or lines[i].strip().startswith('* ')):
                txt = lines[i].strip()[2:].strip()
                if is_right and "INTERDICTION ABSOLUE" in txt.upper():
                    inline_alerts.append(f'<div class="alert-critical">{clean_inline(txt)}</div>')
                else:
                    items.append(f'<li>{clean_inline(txt)}</li>')
                i += 1
            if items:
                blocks.append('<ul class="clean-list">' + "".join(items) + '</ul>')
            blocks.extend(inline_alerts)
            continue

        if s.startswith('> '):
            flush_steps()
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith('> '):
                q_lines.append(lines[i].strip()[2:].strip())
                i += 1
            q_text = " ".join(q_lines)
            if is_right or "INTERDIT" in q_text.upper() or "OURA" in q_text.upper():
                blocks.append(f'<div class="alert-critical">{clean_inline(q_text)}</div>')
            else:
                blocks.append(f'<p class="note-line">{clean_inline(q_text)}</p>')
            continue

        flush_steps()
        blocks.append(f'<p class="note-line">{clean_inline(s)}</p>')
        i += 1

    flush_steps()
    return "\n".join(blocks), bool(density_cls)


def parse_fiche_pages(md_path: str, page_start: int, total_pages: int) -> list[str]:
    text = open(md_path, encoding='utf-8').read()
    lines = text.splitlines()

    fiche_num = os.path.basename(md_path)[:2]
    pole_lbl, accent, accent_bg, accent_bd = FICHE_THEMES.get(
        fiche_num, ("ATELIER PRODUCTION", "#1e40af", "#eff6ff", "#bfdbfe")
    )
    theme_style = f'--accent:{accent};--accent-bg:{accent_bg};--accent-bd:{accent_bd};'

    title = ""
    meta = ""
    body_lines = []
    for idx, ln in enumerate(lines):
        if idx == 0 and ln.startswith('# '):
            title = ln[2:].strip()
        elif idx <= 2 and ln.startswith('**'):
            meta = ln.strip()
        else:
            body_lines.append(ln)

    body_text = "\n".join(body_lines)
    parts = body_text.split('<!-- PAGE_BREAK -->')
    left_md = parts[0] if len(parts) > 0 else ""
    right_md = parts[1] if len(parts) > 1 else ""

    left_html, left_dense = render_page_body(left_md, is_right=False, fiche_num=fiche_num)
    right_html, right_dense = render_page_body(right_md, is_right=True, fiche_num=fiche_num)

    # Pages droite avec sous-listes riches : mode dense léger pour garder une marge confortable
    if fiche_num in ("01", "03", "05", "06", "07"):
        right_dense = True

    section_label = title
    left_cls = "page-sheet dense" if left_dense else "page-sheet"
    right_cls = "page-sheet dense" if right_dense else "page-sheet"

    clean_meta_parts = [p.strip() for p in meta.split('|') if not re.match(r'^\*\*Codes?\s*:', p.strip(), re.I)]
    meta_html = f'<div class="cu-sub">{clean_inline(" | ".join(clean_meta_parts))}</div>' if clean_meta_parts else ''

    left_pill = "CALIBRES & GARNITURES" if fiche_num == "02" else ("DORURES & SIROPS" if fiche_num == "17" else "PESÉE")
    right_pill = "FAÇONNAGE & CUISSON" if fiche_num == "02" else ("BARÈMES DE CUISSON" if fiche_num == "17" else "FABRICATION")

    page_left = f"""
    <div class="{left_cls}" style="{theme_style}">
      <div class="page-content">
        <div class="cu-head">
          <div class="cu-head-left">
            <div class="cu-kicker">{html.escape(pole_lbl)}</div>
            <h1 class="cu-title">{clean_inline(title)}</h1>
            {meta_html}
          </div>
          <div class="cu-pill">{left_pill}</div>
        </div>
        {left_html}
      </div>
      <footer class="page-footer">
        <span>{clean_inline(section_label)}</span>
        <span>{page_start} / {total_pages}</span>
      </footer>
    </div>
    """

    page_right = f"""
    <div class="{right_cls}" style="{theme_style}">
      <div class="page-content">
        <div class="cu-head">
          <div class="cu-head-left">
            <div class="cu-kicker">{html.escape(pole_lbl)}</div>
            <h1 class="cu-title">{clean_inline(title)}</h1>
            {meta_html}
          </div>
          <div class="cu-pill filled">{right_pill}</div>
        </div>
        {right_html}
      </div>
      <footer class="page-footer">
        <span>{clean_inline(section_label)}</span>
        <span>{page_start + 1} / {total_pages}</span>
      </footer>
    </div>
    """
    return [page_left, page_right]


def build_sommaire_pages(total_pages: int) -> list[str]:
    toc_rows = [
        ("01", "#1e40af", "Pôle 1 • PLF", "Pâte Levée Feuilletée (Recette commune — V1 30 min)", "2 – 3"),
        ("02", "#1e40af", "Pôle 1 • PLF", "Façonnages, Calibres & Garnitures PLF (5 produits)", "4 – 5"),
        ("03", "#3730a3", "Pôle 2 • Pâtes Levées", "Pains Viennois Nature (280 g) & Chocolat (140 g)", "6 – 7"),
        ("04", "#3730a3", "Pôle 2 • Pâtes Levées", "Petite Brioche au Sucre (75 g)", "8 – 9"),
        ("05", "#b45309", "Pôle 3 • Breton", "Kouign-Amann (100 g · 400 g · 600 g)", "10 – 11"),
        ("06", "#b45309", "Pôle 4 • Feuilletage", "Feuilletage Inversé (48 couches) & Plaques Pâtisserie", "12 – 13"),
        ("07", "#b45309", "Pôle 4 • Épiphanie", "Galettes des Rois (Frangipane, Pommes, Poire-Nutolade)", "14 – 15"),
        ("08", "#15803d", "Pôle 5 • Biscuiterie", "Cookies Classique & Chocolat-Noisette (80 g)", "16 – 17"),
        ("09", "#15803d", "Pôle 5 • Biscuiterie", "Muffins Chocolat-Nutolade & Noisette (120 g)", "18 – 19"),
        ("10", "#15803d", "Pôle 5 • Biscuiterie", "Brownie Fondant Chocolat & Noix (35 parts)", "20 – 21"),
        ("11", "#15803d", "Pôle 5 • Biscuiterie", "Brookie en Cadres 56×36 (30 parts)", "22 – 23"),
        ("12", "#15803d", "Pôle 5 • Biscuiterie", "Cakes de Voyage (Citron Pavot & Marbré)", "24 – 25"),
        ("13", "#15803d", "Pôle 5 • Biscuiterie", "Gâteau Nantais & Glaçage Rhum (100 g · 450 g)", "26 – 27"),
        ("14", "#9a3412", "Pôle 6 • Girocrêpes", "Crêpes de Froment (Paquets de 6)", "28 – 29"),
        ("15", "#9a3412", "Pôle 6 • Girocrêpes", "Galettes de Blé Noir / Sarrasin (Paquets de 6)", "30 – 31"),
        ("16", "#9a3412", "Pôle 6 • Traiteur", "Quiches Traiteur (Lorraine, Chèvre-Épinards, Poireaux)", "32 – 33"),
        ("17", "#334155", "Pôle 6 • Finitions", "Dorures, Sirop 44° & Barèmes de Cuisson", "34 – 35"),
        ("18", "#15803d", "Pôle 5 • Biscuiterie", "Pain d'Épices (Lingots aluminium 280 g)", "36 – 37"),
    ]
    tr_html = "\n".join(
        f'<tr><td><span class="toc-badge" style="background-color:{col};">{num}</span></td>'
        f'<td>{html.escape(pole)}</td><td><strong>{html.escape(prod)}</strong></td>'
        f'<td class="num">{pages}</td></tr>'
        for num, col, pole, prod, pages in toc_rows
    )

    p1 = f"""
    <div class="page-sheet dense" style="--accent:#0f172a;--accent-bg:#f8fafc;--accent-bd:#cbd5e1;">
      <div class="page-content">
        <div class="cu-head">
          <div class="cu-head-left">
            <div class="cu-kicker">LABORATOIRE DE PRODUCTION • CLASSEUR OPÉRATEURS</div>
            <h1 class="cu-title">Sommaire des Recettes d'Atelier</h1>
            <div class="cu-sub">Cahier complet de production • Fiches 01 à 18 (Double-Page A4)</div>
          </div>
          <div class="cu-pill filled">PAGES 2 – {total_pages}</div>
        </div>

        <table class="data-table">
          <thead><tr><th>N°</th><th>Pôle</th><th>Recette</th><th class="num">Pages</th></tr></thead>
          <tbody>
            {tr_html}
          </tbody>
        </table>

        <div class="sec-h" style="margin-top:6px;"><span class="sec-t">Repères Communs d'Atelier</span></div>
        <div class="memo-strip" style="margin-top:3px;">
          <div class="m-card" style="border-top-color:#1e40af;">
            <div class="m-v">± 1 g / ± 5 g</div>
            <div class="m-l">Tolérances Balance</div>
            <div class="m-p">± 1 g : levure, sel, améliorants, levure chimique, gélatine · ± 5 g : farines, liquides, sucres, gras.</div>
          </div>
          <div class="m-card" style="border-top-color:#b45309;">
            <div class="m-v">OPAL · Debic 82 %</div>
            <div class="m-l">Matières Grasses Uniques</div>
            <div class="m-p">Même margarine OPAL sur toutes les recettes · Même beurre de tourage Debic 82 %.</div>
          </div>
          <div class="m-card" style="border-top-color:#15803d;">
            <div class="m-v">Laminoir &amp; Grand Four</div>
            <div class="m-l">Programmes Enregistrés</div>
            <div class="m-p">Tourage et abaisses enregistrés sur les programmes laminoir · Cuisson Pain d'Épices sur le grand four.</div>
          </div>
        </div>
      </div>
      <footer class="page-footer">
        <span>SOMMAIRE GÉNÉRAL — CAHIER D'ATELIER</span>
        <span>1 / {total_pages}</span>
      </footer>
    </div>
    """
    return [p1]


def compile_html_to_pdf(body_html: str, css_margins: str, out_name: str, title: str):
    full_html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>{CSS_BASE}\n{css_margins}</style>
</head>
<body>
{body_html}
</body>
</html>"""
    html_out = os.path.join(EXPORT_DIR, f"{out_name}.html")
    pdf_out = os.path.join(EXPORT_DIR, f"{out_name}.pdf")
    with open(html_out, "w", encoding="utf-8") as f:
        f.write(full_html)
    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out}",
        html_out,
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    if os.path.exists(pdf_out):
        print(f"  [PDF OK] {out_name}.pdf ({os.path.getsize(pdf_out):,} octets)")
    return pdf_out


def build_pdf():
    os.makedirs(EXPORT_DIR, exist_ok=True)
    print("=== GÉNÉRATION DES PDFS « ATELIER ÉPURÉ » ===")

    fiches_ordered = [
        ("01-recette-maitresse-plf-commune.md", "01_Recette_Maitresse_PLF_Commune", "Fiche 01 - PLF Commune"),
        ("02-annexe-faconnages-et-calibres-plf.md", "02_Annexe_Faconnages_Calibres_PLF", "Fiche 02 - Façonnages & Calibres PLF"),
        ("03-fiche-atelier-pain-viennois-nature-et-chocolat-pac.md", "03_Pain_Viennois_Nature_Chocolat_PAC", "Fiche 03 - Pains Viennois PAC"),
        ("04-fiche-atelier-petite-brioche-sucre-pac.md", "04_Petite_Brioche_Sucre_PAC", "Fiche 04 - Petite Brioche au Sucre PAC"),
        ("05-fiche-atelier-kouign-amann.md", "05_Kouign_Amann_Individuel_Partage", "Fiche 05 - Kouign-Amann"),
        ("06-fiche-atelier-feuilletage-inverse-universel.md", "06_Feuilletage_Inverse_Universel", "Fiche 06 - Feuilletage Inversé"),
        ("07-fiche-atelier-galettes-rois-epiphanie-gamme.md", "07_Galettes_Rois_Epiphanie_Gamme", "Fiche 07 - Galettes des Rois"),
        ("08-fiche-atelier-cookies-classique-noisette.md", "08_Cookies_Classique_Noisette", "Fiche 08 - Cookies 80 g"),
        ("09-fiche-atelier-muffins-gamme-atelier.md", "09_Muffins_Gamme_Atelier", "Fiche 09 - Muffins 120 g"),
        ("10-fiche-atelier-brownie-fondant-chocolat.md", "10_Brownie_Fondant_Noix", "Fiche 10 - Brownie"),
        ("11-fiche-atelier-brookie-cadres-60x40.md", "11_Brookie_Cadres_56x36", "Fiche 11 - Brookie"),
        ("12-fiche-atelier-cakes-de-voyage.md", "12_Cakes_de_Voyage_Mix", "Fiche 12 - Cakes de Voyage"),
        ("13-fiche-atelier-gateau-nantais.md", "13_Gateau_Nantais_OPAL", "Fiche 13 - Gâteau Nantais"),
        ("14-fiche-atelier-crepes-froment-girocrepes.md", "14_Crepes_Froment_Girocrepes", "Fiche 14 - Crêpes de Froment"),
        ("15-fiche-atelier-galettes-ble-noir-girocrepes.md", "15_Galettes_Ble_Noir_Girocrepes", "Fiche 15 - Galettes de Blé Noir"),
        ("16-fiche-atelier-quiches-traiteur.md", "16_Quiches_Traiteur", "Fiche 16 - Quiches Traiteur"),
        ("17-fiche-atelier-dorures-sirops-et-cuissons.md", "17_Dorures_Sirops_Et_Cuissons", "Fiche 17 - Dorures, Sirop & Cuissons"),
        ("18-fiche-atelier-pain-depices.md", "18_Pain_dEpices_Lingots_280g", "Fiche 18 - Pain d'Épices"),
    ]

    total_book_pages = 1 + 2 * len(fiches_ordered)  # 37 pages
    book_chunks = build_sommaire_pages(total_book_pages)
    cur_page = 2
    for md_name, _, _ in fiches_ordered:
        fpath = os.path.join(FICHES_DIR, md_name)
        book_chunks.extend(parse_fiche_pages(fpath, cur_page, total_book_pages))
        cur_page += 2

    book_html = "\n".join(book_chunks)
    compile_html_to_pdf(book_html, CSS_BOOK_MARGINS, "Cahier_Recettes_Complet_Labo", "Cahier de Production Atelier")

    for md_name, out_name, title in fiches_ordered:
        fpath = os.path.join(FICHES_DIR, md_name)
        pages = parse_fiche_pages(fpath, 1, 2)
        compile_html_to_pdf("\n".join(pages), CSS_SHEET_MARGINS, out_name, title)

    plf_pages = parse_fiche_pages(os.path.join(FICHES_DIR, "01-recette-maitresse-plf-commune.md"), 1, 4)
    plf_pages += parse_fiche_pages(os.path.join(FICHES_DIR, "02-annexe-faconnages-et-calibres-plf.md"), 3, 4)
    compile_html_to_pdf("\n".join(plf_pages), CSS_SHEET_MARGINS, "01_02_PLF_Commune_Et_Faconnages", "Fiches 01-02 - PLF Commune & Façonnages")

    print("=> Génération terminée avec succès.")


if __name__ == "__main__":
    build_pdf()
