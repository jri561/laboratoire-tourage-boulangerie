use argon2::{
    password_hash::{rand_core::OsRng, PasswordHash, PasswordHasher, PasswordVerifier, SaltString},
    Argon2,
};
use chrono::Utc;
use hmac::{Hmac, Mac};
use rand::RngCore;
use sha2::Sha256;
use std::collections::VecDeque;
use std::sync::Mutex;
use subtle::ConstantTimeEq;

type HmacSha256 = Hmac<Sha256>;

pub const SESSION_COOKIE_NAME: &str = "planning_atelier_session";
const SESSION_TTL_SECONDS: i64 = 7 * 24 * 3600;
const RATE_LIMIT_WINDOW_SECS: i64 = 300;
const RATE_LIMIT_MAX_FAILS: usize = 10;

pub struct AuthManager {
    admin_password_hash: String,
    session_secret: Vec<u8>,
    pub cookie_secure: bool,
    hermes_token: Option<Vec<u8>>,
    failed_logins: Mutex<VecDeque<i64>>,
}

impl AuthManager {
    pub fn new(
        admin_password_hash: String,
        session_secret: Vec<u8>,
        cookie_secure: bool,
        hermes_token: Option<String>,
    ) -> Result<Self, String> {
        // Vérifier que le hash PHC est syntaxiquement valide dès le démarrage
        PasswordHash::new(&admin_password_hash)
            .map_err(|e| format!("ADMIN_PASSWORD_HASH invalide : {e}"))?;
        if session_secret.len() < 16 {
            return Err("SESSION_SECRET doit faire au moins 16 octets.".to_string());
        }
        let hermes_bytes = hermes_token
            .map(|t| t.trim().to_string())
            .filter(|t| !t.is_empty())
            .map(|t| t.into_bytes());

        Ok(Self {
            admin_password_hash,
            session_secret,
            cookie_secure,
            hermes_token: hermes_bytes,
            failed_logins: Mutex::new(VecDeque::new()),
        })
    }

    pub fn hash_password(plain: &str) -> Result<String, String> {
        let salt = SaltString::generate(&mut OsRng);
        Argon2::default()
            .hash_password(plain.as_bytes(), &salt)
            .map(|h| h.to_string())
            .map_err(|e| format!("Échec du hachage Argon2 : {e}"))
    }

    pub fn is_rate_limited(&self) -> bool {
        let now = Utc::now().timestamp();
        let mut guard = self.failed_logins.lock().unwrap_or_else(|e| e.into_inner());
        while let Some(&ts) = guard.front() {
            if now - ts > RATE_LIMIT_WINDOW_SECS {
                guard.pop_front();
            } else {
                break;
            }
        }
        guard.len() >= RATE_LIMIT_MAX_FAILS
    }

    pub fn record_failed_login(&self) {
        let now = Utc::now().timestamp();
        let mut guard = self.failed_logins.lock().unwrap_or_else(|e| e.into_inner());
        guard.push_back(now);
    }

    pub fn clear_failed_logins(&self) {
        let mut guard = self.failed_logins.lock().unwrap_or_else(|e| e.into_inner());
        guard.clear();
    }

    pub fn verify_password(&self, candidate: &str) -> bool {
        let Ok(parsed) = PasswordHash::new(&self.admin_password_hash) else {
            return false;
        };
        Argon2::default()
            .verify_password(candidate.as_bytes(), &parsed)
            .is_ok()
    }

    pub fn issue_session_token(&self) -> String {
        let exp = Utc::now().timestamp() + SESSION_TTL_SECONDS;
        let mut nonce = [0u8; 16];
        rand::thread_rng().fill_bytes(&mut nonce);
        let payload = format!("theau.{exp}.{}", hex::encode(nonce));
        let sig = self.sign(&payload);
        format!("{payload}.{sig}")
    }

    pub fn verify_session_token(&self, token: &str) -> bool {
        let parts: Vec<&str> = token.split('.').collect();
        if parts.len() != 4 {
            return false;
        }
        if parts[0] != "theau" {
            return false;
        }
        let Ok(exp) = parts[1].parse::<i64>() else {
            return false;
        };
        if Utc::now().timestamp() > exp {
            return false;
        }
        let payload = format!("{}.{}.{}", parts[0], parts[1], parts[2]);
        let expected_sig = self.sign(&payload);
        constant_time_eq_str(parts[3], &expected_sig)
    }

    pub fn build_session_cookie(&self, token: &str) -> String {
        let secure_attr = if self.cookie_secure { "; Secure" } else { "" };
        format!(
            "{SESSION_COOKIE_NAME}={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={SESSION_TTL_SECONDS}{secure_attr}"
        )
    }

    pub fn build_clear_cookie(&self) -> String {
        let secure_attr = if self.cookie_secure { "; Secure" } else { "" };
        format!("{SESSION_COOKIE_NAME}=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0{secure_attr}")
    }

    pub fn extract_cookie_token(cookie_header: &str) -> Option<String> {
        for part in cookie_header.split(';') {
            let trimmed = part.trim();
            if let Some(val) = trimmed.strip_prefix(&format!("{SESSION_COOKIE_NAME}=")) {
                if !val.is_empty() {
                    return Some(val.to_string());
                }
            }
        }
        None
    }

    pub fn verify_hermes_bearer(&self, auth_header: Option<&str>) -> bool {
        let Some(expected) = &self.hermes_token else {
            return false;
        };
        let Some(raw) = auth_header else {
            return false;
        };
        let Some(token) = raw.strip_prefix("Bearer ").map(str::trim) else {
            return false;
        };
        let candidate = token.as_bytes();
        if candidate.len() != expected.len() {
            return false;
        }
        bool::from(candidate.ct_eq(expected))
    }

    fn sign(&self, payload: &str) -> String {
        let mut mac =
            HmacSha256::new_from_slice(&self.session_secret).expect("HMAC key length valid");
        mac.update(payload.as_bytes());
        hex::encode(mac.finalize().into_bytes())
    }
}

fn constant_time_eq_str(a: &str, b: &str) -> bool {
    let ab = a.as_bytes();
    let bb = b.as_bytes();
    if ab.len() != bb.len() {
        return false;
    }
    bool::from(ab.ct_eq(bb))
}
