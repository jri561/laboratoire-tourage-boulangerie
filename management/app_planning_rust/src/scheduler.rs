use crate::models::{
    AlertKind, AtelierConfig, BackupSuggestion, DayShift, MemberHoursSummary, OctopusDayDuty,
    RotationKind, ShiftStatus, WeekAlert, WeekPlan, WeekViewResponse,
};
use chrono::{Datelike, Duration, NaiveDate, Weekday};
use std::collections::BTreeMap;

const DAY_NAMES_FR: [&str; 7] = [
    "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche",
];

const SHORT_DAY_FR: [&str; 7] = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"];

pub fn parse_week_id(week_id: &str) -> Result<(i32, u32), String> {
    let parts: Vec<&str> = week_id.trim().split("-W").collect();
    if parts.len() != 2 {
        return Err(format!(
            "Identifiant de semaine invalide '{week_id}'. Format attendu : YYYY-Www (ex. 2026-W50)."
        ));
    }
    let year: i32 = parts[0]
        .parse()
        .map_err(|_| format!("Année invalide dans '{week_id}'."))?;
    let week: u32 = parts[1]
        .parse()
        .map_err(|_| format!("Numéro de semaine invalide dans '{week_id}'."))?;
    if NaiveDate::from_isoywd_opt(year, week, Weekday::Mon).is_none() {
        return Err(format!(
            "Semaine ISO inexistante : '{week_id}' (vérifiez le nombre de semaines de l'année {year})."
        ));
    }
    Ok((year, week))
}

pub fn format_week_id(iso_year: i32, iso_week: u32) -> String {
    format!("{iso_year:04}-W{iso_week:02}")
}

pub fn default_rotation_for_week(iso_week: u32, odd_week_is_a: bool) -> RotationKind {
    let is_odd = iso_week % 2 == 1;
    if is_odd == odd_week_is_a {
        RotationKind::A
    } else {
        RotationKind::B
    }
}

pub fn parse_start_end_minutes(horaire: &str) -> Option<(u32, u32)> {
    let cleaned = horaire.trim();
    if cleaned.is_empty() || cleaned.eq_ignore_ascii_case("REPOS") {
        return None;
    }
    let sep = if cleaned.contains('–') {
        '–'
    } else if cleaned.contains('—') {
        '—'
    } else if cleaned.contains('-') {
        '-'
    } else {
        return None;
    };
    let mut parts = cleaned.splitn(2, sep);
    let left = parts.next()?.trim();
    let right = parts.next()?.trim();
    let start = parse_hhmm(left)?;
    let end = parse_hhmm(right)?;
    if end <= start {
        return None;
    }
    Some((start, end))
}

fn parse_hhmm(token: &str) -> Option<u32> {
    let lower = token.to_ascii_lowercase().replace(':', "h");
    let mut parts = lower.splitn(2, 'h');
    let h_str = parts.next()?.trim();
    let m_str = parts.next().unwrap_or("").trim();
    let h: u32 = h_str.parse().ok()?;
    let m: u32 = if m_str.is_empty() {
        0
    } else {
        m_str.parse().ok()?
    };
    if h > 23 || m > 59 {
        return None;
    }
    Some(h * 60 + m)
}

pub fn parse_shift_hours(horaire: &str) -> f64 {
    match parse_start_end_minutes(horaire) {
        Some((start, end)) => (end - start) as f64 / 60.0,
        None => 0.0,
    }
}

pub fn format_hours(hours: f64) -> String {
    let total_minutes = (hours * 60.0).round() as u32;
    let h = total_minutes / 60;
    let m = total_minutes % 60;
    if m == 0 {
        format!("{h}h")
    } else {
        format!("{h}h{m:02}")
    }
}

fn work_shift(horaire: &str, is_four: bool, note: &str) -> DayShift {
    DayShift {
        status: ShiftStatus::Travail,
        horaire: horaire.to_string(),
        is_four,
        auto_replacement: false,
        note: note.to_string(),
    }
}

fn rest_shift() -> DayShift {
    DayShift {
        status: ShiftStatus::Repos,
        horaire: String::new(),
        is_four: false,
        auto_replacement: false,
        note: String::new(),
    }
}

pub fn generate_default_week(
    iso_year: i32,
    iso_week: u32,
    rotation: RotationKind,
    config: &AtelierConfig,
) -> WeekPlan {
    let monday = NaiveDate::from_isoywd_opt(iso_year, iso_week, Weekday::Mon)
        .expect("ISO week validated before generate_default_week");

    let mut dates = Vec::with_capacity(7);
    let mut day_labels = Vec::with_capacity(7);
    for (i, short_day) in SHORT_DAY_FR.iter().enumerate() {
        let d = monday + Duration::days(i as i64);
        dates.push(d.format("%Y-%m-%d").to_string());
        day_labels.push(format!("{} {:02}/{:02}", short_day, d.day(), d.month()));
    }

    let r = &config.regles_horaires;
    let mut horaires: BTreeMap<String, Vec<DayShift>> = BTreeMap::new();

    for member in &config.equipe {
        let days = match member.id.as_str() {
            "theau" | "pascal" => {
                let mut v = Vec::with_capacity(7);
                for day_idx in 0..7 {
                    if day_idx < 5 {
                        v.push(work_shift(&r.standard_40h, false, ""));
                    } else {
                        v.push(rest_shift());
                    }
                }
                v
            }
            "lucas" => match rotation {
                RotationKind::A => vec![
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    rest_shift(),
                    rest_shift(),
                ],
                RotationKind::B => vec![
                    rest_shift(),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.four_35h, true, "Four • Ouv. + Ferm. Octopus"),
                    rest_shift(),
                ],
            },
            "adrien" => match rotation {
                RotationKind::A => vec![
                    rest_shift(),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.four_35h, true, "Four • Ouv. + Ferm. Octopus"),
                    rest_shift(),
                ],
                RotationKind::B => vec![
                    work_shift(&r.four_35h, true, "Four • Ouverture Octopus"),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    work_shift(&r.standard_35h, false, ""),
                    rest_shift(),
                    rest_shift(),
                ],
            },
            _ => {
                let default_h = if member.contrat_heures >= 40 {
                    &r.standard_40h
                } else {
                    &r.standard_35h
                };
                (0..7)
                    .map(|idx| {
                        if idx < 5 {
                            work_shift(default_h, false, "")
                        } else {
                            rest_shift()
                        }
                    })
                    .collect()
            }
        };
        horaires.insert(member.id.clone(), days);
    }

    let notes_semaine = match rotation {
        RotationKind::A => "Rotation A : Lucas Lun–Ven (Four 04h–11h) • Adrien Mar–Sam (Four samedi). Théau & Pascal Lun–Ven 05h–13h.".to_string(),
        RotationKind::B => "Rotation B : Adrien Lun–Ven (Four lundi) • Lucas Mar–Sam (Four 04h–11h). Théau & Pascal Lun–Ven 05h–13h.".to_string(),
    };

    WeekPlan {
        week_id: format_week_id(iso_year, iso_week),
        iso_year,
        iso_week,
        rotation,
        dates,
        day_labels,
        notes_semaine,
        horaires,
    }
}

/// Règle semi-automatique intelligente sur un jour donné (0=Lundi .. 6=Dimanche) :
/// - Si Lucas est absent un jour ouvré (Lun–Sam, non férié) et qu'Adrien travaille ce jour-là,
///   Adrien bascule automatiquement au poste du four (04h00 – 11h00).
/// - Si Lucas revient au poste du four un jour de semaine (Mar–Ven) et qu'Adrien était en
///   remplacement automatique, Adrien repasse sur 06h00 – 13h00.
pub fn apply_smart_oven_rule(week: &mut WeekPlan, day_idx: usize, config: &AtelierConfig) {
    if day_idx >= 6 {
        return;
    }

    // Si toute l'équipe est en Férié sur ce jour, ne rien basculer
    let any_ferie_all = !week.horaires.is_empty()
        && week
            .horaires
            .values()
            .all(|days| days.get(day_idx).map(|d| d.status == ShiftStatus::Ferie).unwrap_or(false));
    if any_ferie_all {
        return;
    }

    let lucas_shift = week
        .horaires
        .get("lucas")
        .and_then(|d| d.get(day_idx))
        .cloned();
    let adrien_shift = week
        .horaires
        .get("adrien")
        .and_then(|d| d.get(day_idx))
        .cloned();

    let (Some(lucas), Some(adrien)) = (lucas_shift, adrien_shift) else {
        return;
    };

    let any_other_four = week.horaires.iter().any(|(id, days)| {
        id != "lucas"
            && id != "adrien"
            && days
                .get(day_idx)
                .map(|d| d.status.is_working() && d.is_four)
                .unwrap_or(false)
    });

    if lucas.status.is_absence() && lucas.status != ShiftStatus::Ferie {
        // Lucas est absent : si Adrien travaille (et personne d'autre ne tient déjà le four),
        // Adrien bascule automatiquement au four (04h00 – 11h00).
        if adrien.status.is_working() && !adrien.is_four && !any_other_four {
            if let Some(adrien_days) = week.horaires.get_mut("adrien") {
                if let Some(slot) = adrien_days.get_mut(day_idx) {
                    slot.horaire = config.regles_horaires.four_35h.clone();
                    slot.is_four = true;
                    slot.auto_replacement = true;
                    slot.note = if day_idx == 5 {
                        "Four • Ouv. + Ferm. Octopus".to_string()
                    } else {
                        "Four • Rempl. Lucas (Ouv. Octopus)".to_string()
                    };
                }
            }
        }
    } else if lucas.status.is_working() && lucas.is_four {
        // Lucas est présent au four : si Adrien était en remplacement auto, il revient sur 06h00 – 13h00.
        if adrien.status.is_working() && adrien.auto_replacement {
            if let Some(adrien_days) = week.horaires.get_mut("adrien") {
                if let Some(slot) = adrien_days.get_mut(day_idx) {
                    slot.horaire = config.regles_horaires.standard_35h.clone();
                    slot.is_four = false;
                    slot.auto_replacement = false;
                    slot.note = String::new();
                }
            }
        }
    }
}

/// Action 1-clic pour assigner un équipier au poste du four un jour donné.
/// Respecte automatiquement la règle contrat : 04h00–11h00 en 35h, 04h00–12h00 en 40h.
pub fn assign_oven_backup(
    week: &mut WeekPlan,
    day_idx: usize,
    member_id: &str,
    config: &AtelierConfig,
) -> Result<(), String> {
    if day_idx >= 7 {
        return Err("Index de jour invalide (attendu 0..6).".to_string());
    }
    let member = config
        .equipe
        .iter()
        .find(|m| m.id == member_id)
        .ok_or_else(|| format!("Équipier inconnu : '{member_id}'."))?;

    let horaire_four = if member.contrat_heures >= 40 {
        config.regles_horaires.four_40h.clone()
    } else {
        config.regles_horaires.four_35h.clone()
    };

    let days = week
        .horaires
        .entry(member_id.to_string())
        .or_insert_with(|| (0..7).map(|_| rest_shift()).collect());
    while days.len() < 7 {
        days.push(rest_shift());
    }

    let note = if day_idx == 5 {
        "Four • Ouv. + Ferm. Octopus".to_string()
    } else {
        "Four • Rempl. (Ouv. Octopus)".to_string()
    };

    days[day_idx] = DayShift {
        status: ShiftStatus::Travail,
        horaire: horaire_four,
        is_four: true,
        auto_replacement: false,
        note,
    };

    Ok(())
}

pub fn evaluate_week(week: &WeekPlan, config: &AtelierConfig) -> WeekViewResponse {
    let mut alerts: Vec<WeekAlert> = Vec::new();
    let mut octopus_duties: Vec<OctopusDayDuty> = Vec::with_capacity(7);

    // 1. Contrôle journalier du poste du four + détection 1er arrivé / dernier parti (Octopus)
    for (day_idx, day_name) in DAY_NAMES_FR.iter().enumerate() {
        let mut working_today: Vec<(&str, &str, u32, u32, bool)> = Vec::new();
        let mut ferie_count = 0usize;

        for member in &config.equipe {
            if let Some(shift) = week.horaires.get(&member.id).and_then(|d| d.get(day_idx)) {
                if shift.status == ShiftStatus::Ferie {
                    ferie_count += 1;
                }
                if shift.status.is_working() {
                    let (start, end) =
                        parse_start_end_minutes(&shift.horaire).unwrap_or((360, 780));
                    let acts_as_four = shift.is_four || start <= 240;
                    working_today.push((&member.id, &member.nom, start, end, acts_as_four));
                }
            }
        }

        let is_day_closed = day_idx == 6 || ferie_count == config.equipe.len();

        if !is_day_closed {
            let oven_workers: Vec<&str> = working_today
                .iter()
                .filter(|w| w.4)
                .map(|w| w.1)
                .collect();

            if oven_workers.is_empty() {
                // Suggérer en priorité Adrien (s'il est en repos), puis Théau, puis Pascal
                let mut suggestions = Vec::new();
                for candidate_id in ["adrien", "theau", "pascal", "lucas"] {
                    if let Some(m) = config.equipe.iter().find(|e| e.id == candidate_id) {
                        let status = week
                            .horaires
                            .get(candidate_id)
                            .and_then(|d| d.get(day_idx))
                            .map(|s| s.status)
                            .unwrap_or(ShiftStatus::Repos);
                        if !matches!(status, ShiftStatus::Conge | ShiftStatus::Maladie | ShiftStatus::Ferie) {
                            let horaire_four = if m.contrat_heures >= 40 {
                                config.regles_horaires.four_40h.clone()
                            } else {
                                config.regles_horaires.four_35h.clone()
                            };
                            suggestions.push(BackupSuggestion {
                                member_id: m.id.clone(),
                                member_nom: m.nom.clone(),
                                horaire_four,
                            });
                        }
                    }
                }

                alerts.push(WeekAlert {
                    kind: AlertKind::FourNonCouvert,
                    severity: "critical".to_string(),
                    day_idx: Some(day_idx),
                    member_id: None,
                    message: format!(
                        "{day_name} : poste du four (04h00) non couvert ! Assignez un remplaçant en 1 clic."
                    ),
                    suggestions,
                });
            } else if oven_workers.len() > 1 {
                alerts.push(WeekAlert {
                    kind: AlertKind::DoubleFour,
                    severity: "warning".to_string(),
                    day_idx: Some(day_idx),
                    member_id: None,
                    message: format!(
                        "{day_name} : plusieurs équipiers au four ({}).",
                        oven_workers.join(", ")
                    ),
                    suggestions: Vec::new(),
                });
            }
        }

        // 1er arrivé / dernier parti pour Octopus
        if working_today.is_empty() {
            octopus_duties.push(OctopusDayDuty {
                day_idx,
                day_label: week
                    .day_labels
                    .get(day_idx)
                    .cloned()
                    .unwrap_or_else(|| (*day_name).to_string()),
                ouverture: Vec::new(),
                fermeture: Vec::new(),
                is_closed: true,
            });
        } else {
            let min_start = working_today.iter().map(|w| w.2).min().unwrap_or(0);
            let max_end = working_today.iter().map(|w| w.3).max().unwrap_or(0);
            let ouverture = working_today
                .iter()
                .filter(|w| w.2 == min_start)
                .map(|w| w.1.to_string())
                .collect();
            let fermeture = working_today
                .iter()
                .filter(|w| w.3 == max_end)
                .map(|w| w.1.to_string())
                .collect();

            octopus_duties.push(OctopusDayDuty {
                day_idx,
                day_label: week
                    .day_labels
                    .get(day_idx)
                    .cloned()
                    .unwrap_or_else(|| (*day_name).to_string()),
                ouverture,
                fermeture,
                is_closed: false,
            });
        }
    }

    // 2. Totaux d'heures par équipier et contrôle contrats
    let mut summaries = Vec::with_capacity(config.equipe.len());
    for member in &config.equipe {
        let days = week.horaires.get(&member.id);
        let mut worked = 0.0f64;
        let mut absence_days = 0usize;

        if let Some(list) = days {
            for shift in list.iter().take(7) {
                if shift.status.is_working() {
                    worked += parse_shift_hours(&shift.horaire);
                } else if matches!(
                    shift.status,
                    ShiftStatus::Conge | ShiftStatus::Maladie | ShiftStatus::Ferie
                ) {
                    absence_days += 1;
                }
            }
        }

        let target = member.contrat_heures as f64;
        let diff = (worked - target).abs();
        let status = if diff < 0.01 {
            "ok".to_string()
        } else if absence_days > 0 && worked < target {
            "absence".to_string()
        } else {
            alerts.push(WeekAlert {
                kind: AlertKind::EcartContrat,
                severity: "warning".to_string(),
                day_idx: None,
                member_id: Some(member.id.clone()),
                message: format!(
                    "{} : {} planifiées (contrat {}h).",
                    member.nom,
                    format_hours(worked),
                    member.contrat_heures
                ),
                suggestions: Vec::new(),
            });
            "diff".to_string()
        };

        summaries.push(MemberHoursSummary {
            member_id: member.id.clone(),
            member_nom: member.nom.clone(),
            contrat_heures: member.contrat_heures,
            worked_hours: worked,
            worked_formatted: format_hours(worked),
            absence_days,
            status,
        });
    }

    WeekViewResponse {
        week: week.clone(),
        summaries,
        alerts,
        octopus_duties,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::models::{
        OctopusRappels, OctopusSection, PlanNettoyage, PndFrequences, ReglesHoraires, TeamMember,
    };

    fn sample_config() -> AtelierConfig {
        AtelierConfig {
            atelier_nom: "Test Labo".to_string(),
            sous_titre: String::new(),
            equipe: vec![
                TeamMember {
                    id: "theau".to_string(),
                    nom: "Théau".to_string(),
                    contrat_heures: 40,
                    role: "Responsable".to_string(),
                    couleur_badge: "#0f172a".to_string(),
                },
                TeamMember {
                    id: "pascal".to_string(),
                    nom: "Pascal".to_string(),
                    contrat_heures: 40,
                    role: "Production".to_string(),
                    couleur_badge: "#2563eb".to_string(),
                },
                TeamMember {
                    id: "lucas".to_string(),
                    nom: "Lucas".to_string(),
                    contrat_heures: 35,
                    role: "Cuiseur".to_string(),
                    couleur_badge: "#0f766e".to_string(),
                },
                TeamMember {
                    id: "adrien".to_string(),
                    nom: "Adrien".to_string(),
                    contrat_heures: 35,
                    role: "Remplaçant".to_string(),
                    couleur_badge: "#b45309".to_string(),
                },
            ],
            regles_horaires: ReglesHoraires::default(),
            odd_week_is_a: true,
            octopus_rappels: OctopusRappels {
                ouverture: OctopusSection {
                    titre: "Ouv".into(),
                    sous_titre: "".into(),
                    couleur: "#2563eb".into(),
                    actions: vec![],
                },
                production: OctopusSection {
                    titre: "Prod".into(),
                    sous_titre: "".into(),
                    couleur: "#0f766e".into(),
                    actions: vec![],
                },
                fermeture: OctopusSection {
                    titre: "Ferm".into(),
                    sous_titre: "".into(),
                    couleur: "#b45309".into(),
                    actions: vec![],
                },
            },
            plan_nettoyage: PlanNettoyage {
                etapes_methode: vec![],
                frequences: PndFrequences {
                    quotidien: vec![],
                    hebdomadaire: vec![],
                    mensuel: vec![],
                },
                regles_securite: vec![],
            },
        }
    }

    #[test]
    fn test_rotations_a_et_b_contrats_et_zero_alerte() {
        let cfg = sample_config();
        for rot in [RotationKind::A, RotationKind::B] {
            let week = generate_default_week(2026, 50, rot, &cfg);
            let view = evaluate_week(&week, &cfg);
            assert!(
                view.alerts.is_empty(),
                "Rotation {:?} ne devrait avoir aucune alerte : {:?}",
                rot,
                view.alerts
            );
            let hours: Vec<f64> = view.summaries.iter().map(|s| s.worked_hours).collect();
            assert_eq!(hours, vec![40.0, 40.0, 35.0, 35.0]);
        }
    }

    #[test]
    fn test_lucas_malade_adrien_bascule_auto_puis_revient() {
        let cfg = sample_config();
        let mut week = generate_default_week(2026, 50, RotationKind::A, &cfg);

        // Mardi (index 1) : Lucas est malade
        week.horaires.get_mut("lucas").unwrap()[1] = DayShift {
            status: ShiftStatus::Maladie,
            horaire: String::new(),
            is_four: false,
            auto_replacement: false,
            note: "Maladie".to_string(),
        };
        apply_smart_oven_rule(&mut week, 1, &cfg);

        let adrien_mardi = &week.horaires["adrien"][1];
        assert!(adrien_mardi.is_four);
        assert!(adrien_mardi.auto_replacement);
        assert_eq!(adrien_mardi.horaire, "04h00 – 11h00");

        let view = evaluate_week(&week, &cfg);
        assert!(
            !view.alerts.iter().any(|a| matches!(a.kind, AlertKind::FourNonCouvert)),
            "Le four doit être couvert par Adrien"
        );

        // Lucas revient au travail mardi
        week.horaires.get_mut("lucas").unwrap()[1] =
            work_shift("04h00 – 11h00", true, "Four • Ouverture Octopus");
        apply_smart_oven_rule(&mut week, 1, &cfg);

        let adrien_retour = &week.horaires["adrien"][1];
        assert!(!adrien_retour.is_four);
        assert!(!adrien_retour.auto_replacement);
        assert_eq!(adrien_retour.horaire, "06h00 – 13h00");
    }

    #[test]
    fn test_double_absence_alerte_puis_assignation_theau_40h() {
        let cfg = sample_config();
        let mut week = generate_default_week(2026, 50, RotationKind::A, &cfg);

        // Mercredi (index 2) : Lucas et Adrien en congé tous les deux
        for id in ["lucas", "adrien"] {
            week.horaires.get_mut(id).unwrap()[2] = DayShift {
                status: ShiftStatus::Conge,
                horaire: String::new(),
                is_four: false,
                auto_replacement: false,
                note: "CP".to_string(),
            };
        }
        apply_smart_oven_rule(&mut week, 2, &cfg);

        let view_alert = evaluate_week(&week, &cfg);
        let critical = view_alert
            .alerts
            .iter()
            .find(|a| matches!(a.kind, AlertKind::FourNonCouvert) && a.day_idx == Some(2))
            .expect("Une alerte FourNonCouvert doit être déclenchée le mercredi");
        assert!(critical.suggestions.iter().any(|s| s.member_id == "theau" && s.horaire_four == "04h00 – 12h00"));

        // Bouton 1-clic : on assigne Théau au four
        assign_oven_backup(&mut week, 2, "theau", &cfg).unwrap();
        let theau_mer = &week.horaires["theau"][2];
        assert_eq!(theau_mer.horaire, "04h00 – 12h00");
        assert!(theau_mer.is_four);

        let view_ok = evaluate_week(&week, &cfg);
        assert!(!view_ok.alerts.iter().any(|a| matches!(a.kind, AlertKind::FourNonCouvert)));
        let theau_sum = view_ok.summaries.iter().find(|s| s.member_id == "theau").unwrap();
        assert_eq!(theau_sum.worked_hours, 40.0);
    }

    #[test]
    fn test_jour_ferie_aucune_alerte_four() {
        let cfg = sample_config();
        let mut week = generate_default_week(2026, 52, RotationKind::B, &cfg);
        // Vendredi 25 déc (index 4) férié pour tous
        for days in week.horaires.values_mut() {
            days[4] = DayShift {
                status: ShiftStatus::Ferie,
                horaire: String::new(),
                is_four: false,
                auto_replacement: false,
                note: "Noël".to_string(),
            };
        }
        let view = evaluate_week(&week, &cfg);
        assert!(!view.alerts.iter().any(|a| matches!(a.kind, AlertKind::FourNonCouvert)));
    }
}
