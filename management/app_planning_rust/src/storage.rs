use crate::models::{AppStore, AtelierConfig, MonthCalendar};
use std::fs;
use std::path::{Path, PathBuf};
use tokio::sync::RwLock;

const DEFAULT_CONFIG_FALLBACK: &str = include_str!("../../config_atelier.json");

pub struct DataRepository {
    config_path: PathBuf,
    store_path: PathBuf,
    pub config: RwLock<AtelierConfig>,
    pub store: RwLock<AppStore>,
}

impl DataRepository {
    pub fn load(config_path: PathBuf, data_dir: PathBuf) -> Result<Self, String> {
        fs::create_dir_all(&data_dir)
            .map_err(|e| format!("Impossible de créer DATA_DIR ({}): {e}", data_dir.display()))?;

        let config = if config_path.is_file() {
            let raw = fs::read_to_string(&config_path).map_err(|e| {
                format!("Impossible de lire {}: {e}", config_path.display())
            })?;
            serde_json::from_str::<AtelierConfig>(&raw).map_err(|e| {
                format!("JSON invalide dans {}: {e}", config_path.display())
            })?
        } else {
            let cfg = serde_json::from_str::<AtelierConfig>(DEFAULT_CONFIG_FALLBACK)
                .map_err(|e| format!("Config fallback invalide : {e}"))?;
            // On sauvegarde une copie locale exploitable si le dossier parent existe
            if let Some(parent) = config_path.parent() {
                let _ = fs::create_dir_all(parent);
            }
            let _ = write_json_atomic(&config_path, &cfg);
            cfg
        };

        let store_path = data_dir.join("store.json");
        let mut store = if store_path.is_file() {
            let raw = fs::read_to_string(&store_path).map_err(|e| {
                format!("Impossible de lire {}: {e}", store_path.display())
            })?;
            serde_json::from_str::<AppStore>(&raw).map_err(|e| {
                format!("JSON invalide dans {}: {e}", store_path.display())
            })?
        } else {
            AppStore::default()
        };

        // Pré-charger le calendrier 2026-12 existant s'il n'est pas encore dans le store
        if !store.calendars.contains_key("2026-12") {
            if let Some(parent) = config_path.parent() {
                let cal_seed = parent
                    .join("plannings")
                    .join("calendrier_mensuel_2026_12.json");
                if cal_seed.is_file() {
                    if let Ok(raw) = fs::read_to_string(&cal_seed) {
                        if let Ok(cal) = serde_json::from_str::<MonthCalendar>(&raw) {
                            store.calendars.insert("2026-12".to_string(), cal);
                            let _ = write_json_atomic(&store_path, &store);
                        }
                    }
                }
            }
        }

        Ok(Self {
            config_path,
            store_path,
            config: RwLock::new(config),
            store: RwLock::new(store),
        })
    }

    pub fn save_store_sync(&self, store: &AppStore) -> Result<(), String> {
        write_json_atomic(&self.store_path, store)
    }

    pub fn save_config_sync(&self, config: &AtelierConfig) -> Result<(), String> {
        write_json_atomic(&self.config_path, config)
    }
}

pub fn write_json_atomic<T: serde::Serialize>(path: &Path, value: &T) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .map_err(|e| format!("Création dossier échouée ({}): {e}", parent.display()))?;
    }
    let tmp_path = path.with_extension("json.tmp");
    let serialized = serde_json::to_string_pretty(value)
        .map_err(|e| format!("Erreur de sérialisation JSON : {e}"))?;
    fs::write(&tmp_path, serialized)
        .map_err(|e| format!("Écriture temporaire échouée ({}): {e}", tmp_path.display()))?;
    fs::rename(&tmp_path, path)
        .map_err(|e| format!("Renommage atomique échoué ({}): {e}", path.display()))?;
    Ok(())
}
