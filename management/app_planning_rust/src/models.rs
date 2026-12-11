use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AtelierConfig {
    pub atelier_nom: String,
    #[serde(default)]
    pub sous_titre: String,
    pub equipe: Vec<TeamMember>,
    #[serde(default)]
    pub regles_horaires: ReglesHoraires,
    #[serde(default = "default_odd_week_is_a")]
    pub odd_week_is_a: bool,
    pub octopus_rappels: OctopusRappels,
    pub plan_nettoyage: PlanNettoyage,
}

fn default_odd_week_is_a() -> bool {
    true
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TeamMember {
    pub id: String,
    pub nom: String,
    #[serde(default = "default_contract_hours")]
    pub contrat_heures: u32,
    #[serde(default)]
    pub role: String,
    #[serde(default = "default_badge_color")]
    pub couleur_badge: String,
}

fn default_contract_hours() -> u32 {
    35
}

fn default_badge_color() -> String {
    "#0f172a".to_string()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReglesHoraires {
    #[serde(default = "default_std_40")]
    pub standard_40h: String,
    #[serde(default = "default_four_35")]
    pub four_35h: String,
    #[serde(default = "default_four_40")]
    pub four_40h: String,
    #[serde(default = "default_std_35")]
    pub standard_35h: String,
}

fn default_std_40() -> String {
    "05h00 – 13h00".to_string()
}
fn default_four_35() -> String {
    "04h00 – 11h00".to_string()
}
fn default_four_40() -> String {
    "04h00 – 12h00".to_string()
}
fn default_std_35() -> String {
    "06h00 – 13h00".to_string()
}

impl Default for ReglesHoraires {
    fn default() -> Self {
        Self {
            standard_40h: default_std_40(),
            four_35h: default_four_35(),
            four_40h: default_four_40(),
            standard_35h: default_std_35(),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OctopusRappels {
    pub ouverture: OctopusSection,
    pub production: OctopusSection,
    pub fermeture: OctopusSection,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OctopusSection {
    pub titre: String,
    pub sous_titre: String,
    pub couleur: String,
    pub actions: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PlanNettoyage {
    pub etapes_methode: Vec<String>,
    pub frequences: PndFrequences,
    pub regles_securite: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PndFrequences {
    pub quotidien: Vec<PndItem>,
    pub hebdomadaire: Vec<PndItem>,
    pub mensuel: Vec<PndItem>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PndItem {
    pub zone: String,
    pub indications: String,
    pub point_vigilance: String,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum RotationKind {
    A,
    B,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ShiftStatus {
    Travail,
    Repos,
    Conge,
    Maladie,
    Ferie,
}

impl ShiftStatus {
    pub fn is_working(self) -> bool {
        matches!(self, ShiftStatus::Travail)
    }

    pub fn is_absence(self) -> bool {
        matches!(
            self,
            ShiftStatus::Repos | ShiftStatus::Conge | ShiftStatus::Maladie | ShiftStatus::Ferie
        )
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DayShift {
    pub status: ShiftStatus,
    #[serde(default)]
    pub horaire: String,
    #[serde(default)]
    pub is_four: bool,
    #[serde(default)]
    pub auto_replacement: bool,
    #[serde(default)]
    pub note: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WeekPlan {
    pub week_id: String,
    pub iso_year: i32,
    pub iso_week: u32,
    pub rotation: RotationKind,
    pub dates: Vec<String>,
    pub day_labels: Vec<String>,
    #[serde(default)]
    pub notes_semaine: String,
    #[serde(default)]
    pub horaires: BTreeMap<String, Vec<DayShift>>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AlertKind {
    FourNonCouvert,
    DoubleFour,
    EcartContrat,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BackupSuggestion {
    pub member_id: String,
    pub member_nom: String,
    pub horaire_four: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WeekAlert {
    pub kind: AlertKind,
    pub severity: String,
    pub day_idx: Option<usize>,
    pub member_id: Option<String>,
    pub message: String,
    #[serde(default)]
    pub suggestions: Vec<BackupSuggestion>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MemberHoursSummary {
    pub member_id: String,
    pub member_nom: String,
    pub contrat_heures: u32,
    pub worked_hours: f64,
    pub worked_formatted: String,
    pub absence_days: usize,
    pub status: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OctopusDayDuty {
    pub day_idx: usize,
    pub day_label: String,
    pub ouverture: Vec<String>,
    pub fermeture: Vec<String>,
    pub is_closed: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WeekViewResponse {
    pub week: WeekPlan,
    pub summaries: Vec<MemberHoursSummary>,
    pub alerts: Vec<WeekAlert>,
    pub octopus_duties: Vec<OctopusDayDuty>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CalendarEvent {
    #[serde(rename = "type")]
    pub event_type: String,
    pub texte: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MonthCalendar {
    pub mois: String,
    pub titre: String,
    #[serde(default)]
    pub objectifs_mois: Vec<String>,
    #[serde(default)]
    pub evenements: BTreeMap<String, Vec<CalendarEvent>>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct AppStore {
    #[serde(default)]
    pub weeks: BTreeMap<String, WeekPlan>,
    #[serde(default)]
    pub calendars: BTreeMap<String, MonthCalendar>,
}
