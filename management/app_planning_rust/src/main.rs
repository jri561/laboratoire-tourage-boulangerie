use planning_atelier::auth::AuthManager;
use planning_atelier::storage::DataRepository;
use planning_atelier::web::{build_router, AppState};
use rand::RngCore;
use std::env;
use std::io::{self, BufRead};
use std::net::SocketAddr;
use std::path::PathBuf;
use std::sync::Arc;
use tokio::net::TcpListener;

#[tokio::main]
async fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--hash-password") {
        eprint!("Mot de passe admin à hacher : ");
        let mut line = String::new();
        if let Err(e) = io::stdin().lock().read_line(&mut line) {
            eprintln!("Erreur lecture stdin : {e}");
            std::process::exit(1);
        }
        let plain = line.trim_end_matches(&['\r', '\n'][..]);
        if plain.len() < 8 {
            eprintln!("Erreur : choisissez un mot de passe d'au moins 8 caractères.");
            std::process::exit(1);
        }
        match AuthManager::hash_password(plain) {
            Ok(hash) => {
                println!("{hash}");
                return;
            }
            Err(e) => {
                eprintln!("{e}");
                std::process::exit(1);
            }
        }
    }

    let bind_addr: SocketAddr = env::var("BIND_ADDR")
        .unwrap_or_else(|_| "127.0.0.1:8085".to_string())
        .parse()
        .unwrap_or_else(|e| {
            eprintln!("[ERREUR] BIND_ADDR invalide : {e}");
            std::process::exit(1);
        });

    let config_path = PathBuf::from(
        env::var("CONFIG_PATH").unwrap_or_else(|_| "../config_atelier.json".to_string()),
    );
    let data_dir = PathBuf::from(env::var("DATA_DIR").unwrap_or_else(|_| "./data".to_string()));

    let password_hash = match env::var("ADMIN_PASSWORD_HASH") {
        Ok(h) if !h.trim().is_empty() => h.trim().to_string(),
        _ => match env::var("ADMIN_PASSWORD") {
            Ok(p) if !p.trim().is_empty() => {
                eprintln!(
                    "[AVERTISSEMENT] ADMIN_PASSWORD en clair utilisé (mode dev). \
                     En production, utilisez ADMIN_PASSWORD_HASH généré avec --hash-password."
                );
                AuthManager::hash_password(p.trim()).unwrap_or_else(|e| {
                    eprintln!("[ERREUR] {e}");
                    std::process::exit(1);
                })
            }
            _ => {
                eprintln!(
                    "[ERREUR] Définissez ADMIN_PASSWORD_HASH (production) ou ADMIN_PASSWORD (dev) avant de lancer le serveur."
                );
                std::process::exit(1);
            }
        },
    };

    let session_secret = match env::var("SESSION_SECRET") {
        Ok(s) if s.trim().len() >= 16 => s.trim().as_bytes().to_vec(),
        _ => {
            eprintln!(
                "[AVERTISSEMENT] SESSION_SECRET absent ou < 16 caractères : clé éphémère générée (les sessions expireront au redémarrage)."
            );
            let mut key = vec![0u8; 32];
            rand::thread_rng().fill_bytes(&mut key);
            key
        }
    };

    let cookie_secure = env::var("COOKIE_SECURE")
        .map(|v| matches!(v.to_ascii_lowercase().as_str(), "1" | "true" | "yes"))
        .unwrap_or(false);

    let hermes_token = env::var("HERMES_API_TOKEN").ok();
    if hermes_token
        .as_deref()
        .map(str::trim)
        .unwrap_or("")
        .is_empty()
    {
        eprintln!("[INFO] HERMES_API_TOKEN non défini : endpoints /api/hermes/* désactivés (fail-closed).");
    }

    let repo = DataRepository::load(config_path, data_dir).unwrap_or_else(|e| {
        eprintln!("[ERREUR] Chargement des données : {e}");
        std::process::exit(1);
    });

    let auth = AuthManager::new(password_hash, session_secret, cookie_secure, hermes_token)
        .unwrap_or_else(|e| {
            eprintln!("[ERREUR] Initialisation auth : {e}");
            std::process::exit(1);
        });

    let app = build_router(Arc::new(AppState { repo, auth }));
    let listener = TcpListener::bind(bind_addr).await.unwrap_or_else(|e| {
        eprintln!("[ERREUR] Impossible d'écouter sur {bind_addr} : {e}");
        std::process::exit(1);
    });

    println!("[OK] Planning Atelier Rust prêt sur http://{bind_addr}");

    axum::serve(listener, app)
        .with_graceful_shutdown(shutdown_signal())
        .await
        .unwrap_or_else(|e| {
            eprintln!("[ERREUR] Serveur interrompu : {e}");
            std::process::exit(1);
        });
}

async fn shutdown_signal() {
    let ctrl_c = async {
        let _ = tokio::signal::ctrl_c().await;
    };
    #[cfg(unix)]
    let terminate = async {
        if let Ok(mut sig) =
            tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate())
        {
            sig.recv().await;
        }
    };
    #[cfg(not(unix))]
    let terminate = std::future::pending::<()>();

    tokio::select! {
        _ = ctrl_c => {},
        _ = terminate => {},
    }
    println!("[INFO] Arrêt propre de Planning Atelier...");
}
