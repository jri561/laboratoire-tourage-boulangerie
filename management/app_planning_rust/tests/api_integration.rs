use axum::body::Body;
use axum::http::{header, Method, Request, StatusCode};
use http_body_util::BodyExt;
use planning_atelier::auth::AuthManager;
use planning_atelier::storage::DataRepository;
use planning_atelier::web::{build_router, AppState};
use serde_json::{json, Value};
use std::path::PathBuf;
use std::sync::Arc;
use tower::ServiceExt;

fn test_app() -> (axum::Router, PathBuf) {
    let uniq = format!(
        "planning_test_{}_{}",
        std::process::id(),
        rand::random::<u64>()
    );
    let tmp_dir = std::env::temp_dir().join(uniq);
    std::fs::create_dir_all(&tmp_dir).unwrap();

    let cfg_path = tmp_dir.join("config_atelier.json");
    let data_dir = tmp_dir.join("data");
    let repo = DataRepository::load(cfg_path, data_dir).expect("repo load");

    let hash = AuthManager::hash_password("SuperSecret2026!").expect("hash");
    let auth = AuthManager::new(
        hash,
        b"test-session-secret-key-32-bytes!".to_vec(),
        false,
        Some("hermes-secret-token-123".to_string()),
    )
    .expect("auth init");

    let router = build_router(Arc::new(AppState { repo, auth }));
    (router, tmp_dir)
}

async fn body_json(res: axum::response::Response) -> Value {
    let bytes = res.into_body().collect().await.unwrap().to_bytes();
    serde_json::from_slice(&bytes).expect("valid json body")
}

#[tokio::test]
async fn test_auth_fail_closed_et_login_cookie_httponly() {
    let (app, tmp) = test_app();

    // 1. Sans cookie -> 401
    let res = app
        .clone()
        .oneshot(
            Request::builder()
                .uri("/api/weeks/2026-W50")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res.status(), StatusCode::UNAUTHORIZED);

    // 2. Mauvais mot de passe -> 401
    let res_bad = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/login")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(json!({"password": "wrong"}).to_string()))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_bad.status(), StatusCode::UNAUTHORIZED);

    // 3. Bon mot de passe -> 200 + Set-Cookie HttpOnly
    let res_ok = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/login")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({"password": "SuperSecret2026!"}).to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_ok.status(), StatusCode::OK);
    let set_cookie = res_ok
        .headers()
        .get(header::SET_COOKIE)
        .expect("Set-Cookie présent")
        .to_str()
        .unwrap()
        .to_string();
    assert!(set_cookie.contains("HttpOnly"));
    assert!(set_cookie.contains("SameSite=Lax"));

    let cookie_pair = set_cookie.split(';').next().unwrap().to_string();

    // 4. Appel authentifié sur semaine 2026-W49 (impaire -> Rotation A)
    let res_week = app
        .clone()
        .oneshot(
            Request::builder()
                .uri("/api/weeks/2026-W49")
                .header(header::COOKIE, &cookie_pair)
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_week.status(), StatusCode::OK);
    let json_week = body_json(res_week).await;
    assert_eq!(json_week["week"]["rotation"], "A");
    assert_eq!(json_week["alerts"].as_array().unwrap().len(), 0);

    let _ = std::fs::remove_dir_all(tmp);
}

#[tokio::test]
async fn test_hermes_bearer_auth_absence_et_resolution_four() {
    let (app, tmp) = test_app();

    // 1. Sans Bearer -> 401
    let res_no_tok = app
        .clone()
        .oneshot(
            Request::builder()
                .uri("/api/hermes/weeks/2026-W49")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_no_tok.status(), StatusCode::UNAUTHORIZED);

    // 2. Mauvais Bearer -> 401
    let res_bad_tok = app
        .clone()
        .oneshot(
            Request::builder()
                .uri("/api/hermes/weeks/2026-W49")
                .header(header::AUTHORIZATION, "Bearer bad-token")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_bad_tok.status(), StatusCode::UNAUTHORIZED);

    // 3. Hermes déclare Lucas malade mardi (day_idx=1) -> Adrien bascule auto au four (04h00 – 11h00)
    let res_abs = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/hermes/weeks/2026-W49/absence")
                .header(header::AUTHORIZATION, "Bearer hermes-secret-token-123")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({
                        "member_id": "lucas",
                        "day_indices": [1],
                        "status": "maladie",
                        "note": "Grippe"
                    })
                    .to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_abs.status(), StatusCode::OK);
    let data = body_json(res_abs).await;
    assert_eq!(data["week"]["horaires"]["adrien"][1]["is_four"], true);
    assert_eq!(
        data["week"]["horaires"]["adrien"][1]["horaire"],
        "04h00 – 11h00"
    );

    // 4. Hermes déclare Adrien malade mardi aussi -> alerte four_non_couvert
    let res_double = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/hermes/weeks/2026-W49/absence")
                .header(header::AUTHORIZATION, "Bearer hermes-secret-token-123")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({
                        "member_id": "adrien",
                        "day_indices": [1],
                        "status": "maladie",
                        "note": "Maladie"
                    })
                    .to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_double.status(), StatusCode::OK);
    let data_double = body_json(res_double).await;
    assert!(data_double["alerts"]
        .as_array()
        .unwrap()
        .iter()
        .any(|a| a["kind"] == "four_non_couvert" && a["day_idx"] == 1));

    // 5. Hermes assigne Théau au four mardi -> 04h00 – 12h00 (40h conservées), alerte résolue
    let res_fix = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/hermes/weeks/2026-W49/assign-oven")
                .header(header::AUTHORIZATION, "Bearer hermes-secret-token-123")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({"day_idx": 1, "member_id": "theau"}).to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_fix.status(), StatusCode::OK);
    let data_fix = body_json(res_fix).await;
    assert_eq!(
        data_fix["week"]["horaires"]["theau"][1]["horaire"],
        "04h00 – 12h00"
    );
    assert!(!data_fix["alerts"]
        .as_array()
        .unwrap()
        .iter()
        .any(|a| a["kind"] == "four_non_couvert"));

    let _ = std::fs::remove_dir_all(tmp);
}

#[tokio::test]
async fn test_calendrier_persistance_et_headers_securite() {
    let (app, tmp) = test_app();

    // Login
    let res_ok = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::POST)
                .uri("/api/login")
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({"password": "SuperSecret2026!"}).to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(
        res_ok.headers().get(header::X_FRAME_OPTIONS).unwrap(),
        "DENY"
    );
    assert_eq!(
        res_ok
            .headers()
            .get(header::X_CONTENT_TYPE_OPTIONS)
            .unwrap(),
        "nosniff"
    );
    let cookie_pair = res_ok
        .headers()
        .get(header::SET_COOKIE)
        .unwrap()
        .to_str()
        .unwrap()
        .split(';')
        .next()
        .unwrap()
        .to_string();

    // Sauvegarde d'un calendrier 2027-01
    let res_put = app
        .clone()
        .oneshot(
            Request::builder()
                .method(Method::PUT)
                .uri("/api/calendars/2027-01")
                .header(header::COOKIE, &cookie_pair)
                .header(header::CONTENT_TYPE, "application/json")
                .body(Body::from(
                    json!({
                        "mois": "2027-01",
                        "titre": "CALENDRIER ATELIER — JANVIER 2027",
                        "objectifs_mois": ["Galettes des Rois"],
                        "evenements": {
                            "6": [{"type": "equipe", "texte": "Épiphanie"}]
                        }
                    })
                    .to_string(),
                ))
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_put.status(), StatusCode::OK);

    // Relecture
    let res_get = app
        .clone()
        .oneshot(
            Request::builder()
                .uri("/api/calendars/2027-01")
                .header(header::COOKIE, &cookie_pair)
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res_get.status(), StatusCode::OK);
    let cal = body_json(res_get).await;
    assert_eq!(cal["evenements"]["6"][0]["texte"], "Épiphanie");

    let _ = std::fs::remove_dir_all(tmp);
}
