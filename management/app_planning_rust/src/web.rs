use crate::auth::AuthManager;
use crate::models::{
    AtelierConfig, DayShift, MonthCalendar, RotationKind, ShiftStatus, WeekPlan, WeekViewResponse,
};
use crate::scheduler::{
    apply_smart_oven_rule, assign_oven_backup, default_rotation_for_week, evaluate_week,
    generate_default_week, parse_week_id,
};
use crate::storage::DataRepository;
use axum::{
    extract::{Path as AxumPath, Request, State},
    http::{header, HeaderMap, HeaderValue, StatusCode},
    middleware::{self, Next},
    response::{Html, IntoResponse, Response},
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

const INDEX_HTML: &str = include_str!("../static/index.html");
const STYLE_CSS: &str = include_str!("../static/style.css");
const APP_JS: &str = include_str!("../static/app.js");

pub struct AppState {
    pub repo: DataRepository,
    pub auth: AuthManager,
}

pub fn build_router(state: Arc<AppState>) -> Router {
    let protected_api = Router::new()
        .route("/config", get(get_config).put(update_config))
        .route("/weeks/{week_id}", get(get_week).put(save_week))
        .route("/weeks/{week_id}/reset", post(reset_week))
        .route("/weeks/{week_id}/shift", post(update_single_shift))
        .route("/weeks/{week_id}/assign-oven", post(assign_oven_handler))
        .route("/calendars/{ym}", get(get_calendar).put(save_calendar))
        .layer(middleware::from_fn_with_state(
            state.clone(),
            require_admin_cookie,
        ));

    let hermes_api = Router::new()
        .route("/weeks/{week_id}", get(hermes_get_week))
        .route("/weeks/{week_id}/absence", post(hermes_declare_absence))
        .route("/weeks/{week_id}/assign-oven", post(assign_oven_handler))
        .layer(middleware::from_fn_with_state(
            state.clone(),
            require_hermes_bearer,
        ));

    Router::new()
        .route("/", get(serve_index))
        .route("/static/style.css", get(serve_css))
        .route("/static/app.js", get(serve_js))
        .route("/healthz", get(healthz))
        .route("/api/login", post(login_handler))
        .route("/api/logout", post(logout_handler))
        .route("/api/me", get(me_handler))
        .nest("/api", protected_api)
        .nest("/api/hermes", hermes_api)
        .layer(middleware::from_fn(security_headers))
        .with_state(state)
}

async fn security_headers(req: Request, next: Next) -> Response {
    let mut res = next.run(req).await;
    let headers = res.headers_mut();
    headers.insert(
        header::X_CONTENT_TYPE_OPTIONS,
        HeaderValue::from_static("nosniff"),
    );
    headers.insert(header::X_FRAME_OPTIONS, HeaderValue::from_static("DENY"));
    headers.insert(
        header::HeaderName::from_static("referrer-policy"),
        HeaderValue::from_static("no-referrer"),
    );
    res
}

async fn require_admin_cookie(
    State(state): State<Arc<AppState>>,
    req: Request,
    next: Next,
) -> Response {
    let valid = req
        .headers()
        .get(header::COOKIE)
        .and_then(|v| v.to_str().ok())
        .and_then(AuthManager::extract_cookie_token)
        .map(|tok| state.auth.verify_session_token(&tok))
        .unwrap_or(false);

    if !valid {
        return (
            StatusCode::UNAUTHORIZED,
            Json(ErrorBody {
                error: "Authentification requise.".to_string(),
            }),
        )
            .into_response();
    }
    next.run(req).await
}

async fn require_hermes_bearer(
    State(state): State<Arc<AppState>>,
    req: Request,
    next: Next,
) -> Response {
    let auth_header = req
        .headers()
        .get(header::AUTHORIZATION)
        .and_then(|v| v.to_str().ok());

    if !state.auth.verify_hermes_bearer(auth_header) {
        return (
            StatusCode::UNAUTHORIZED,
            Json(ErrorBody {
                error: "Token Bearer Hermes manquant ou invalide.".to_string(),
            }),
        )
            .into_response();
    }
    next.run(req).await
}

#[derive(Serialize)]
struct ErrorBody {
    error: String,
}

fn api_err(status: StatusCode, msg: impl Into<String>) -> (StatusCode, Json<ErrorBody>) {
    (status, Json(ErrorBody { error: msg.into() }))
}

async fn serve_index() -> Html<&'static str> {
    Html(INDEX_HTML)
}

async fn serve_css() -> impl IntoResponse {
    (
        [(header::CONTENT_TYPE, "text/css; charset=utf-8")],
        STYLE_CSS,
    )
}

async fn serve_js() -> impl IntoResponse {
    (
        [(
            header::CONTENT_TYPE,
            "application/javascript; charset=utf-8",
        )],
        APP_JS,
    )
}

async fn healthz() -> impl IntoResponse {
    Json(serde_json::json!({ "status": "ok", "service": "planning-atelier" }))
}

#[derive(Deserialize)]
struct LoginRequest {
    password: String,
}

async fn login_handler(
    State(state): State<Arc<AppState>>,
    Json(payload): Json<LoginRequest>,
) -> Response {
    if state.auth.is_rate_limited() {
        return api_err(
            StatusCode::TOO_MANY_REQUESTS,
            "Trop de tentatives échouées. Réessayez dans quelques minutes.",
        )
            .into_response();
    }

    if !state.auth.verify_password(&payload.password) {
        state.auth.record_failed_login();
        return api_err(StatusCode::UNAUTHORIZED, "Mot de passe incorrect.").into_response();
    }

    state.auth.clear_failed_logins();
    let token = state.auth.issue_session_token();
    let cookie = state.auth.build_session_cookie(&token);

    let mut headers = HeaderMap::new();
    if let Ok(val) = HeaderValue::from_str(&cookie) {
        headers.insert(header::SET_COOKIE, val);
    }
    (
        StatusCode::OK,
        headers,
        Json(serde_json::json!({ "authenticated": true, "user": "Théau" })),
    )
        .into_response()
}

async fn logout_handler(State(state): State<Arc<AppState>>) -> Response {
    let cookie = state.auth.build_clear_cookie();
    let mut headers = HeaderMap::new();
    if let Ok(val) = HeaderValue::from_str(&cookie) {
        headers.insert(header::SET_COOKIE, val);
    }
    (
        StatusCode::OK,
        headers,
        Json(serde_json::json!({ "authenticated": false })),
    )
        .into_response()
}

async fn me_handler(State(state): State<Arc<AppState>>, headers: HeaderMap) -> impl IntoResponse {
    let authenticated = headers
        .get(header::COOKIE)
        .and_then(|v| v.to_str().ok())
        .and_then(AuthManager::extract_cookie_token)
        .map(|tok| state.auth.verify_session_token(&tok))
        .unwrap_or(false);
    Json(serde_json::json!({
        "authenticated": authenticated,
        "user": if authenticated { Some("Théau") } else { None }
    }))
}

async fn get_config(State(state): State<Arc<AppState>>) -> impl IntoResponse {
    let cfg = state.repo.config.read().await.clone();
    Json(cfg)
}

async fn update_config(
    State(state): State<Arc<AppState>>,
    Json(new_cfg): Json<AtelierConfig>,
) -> Result<Json<AtelierConfig>, (StatusCode, Json<ErrorBody>)> {
    if new_cfg.equipe.is_empty() {
        return Err(api_err(
            StatusCode::BAD_REQUEST,
            "La liste d'équipe ne peut pas être vide.",
        ));
    }
    let mut cfg = state.repo.config.write().await;
    state
        .repo
        .save_config_sync(&new_cfg)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    *cfg = new_cfg.clone();
    Ok(Json(new_cfg))
}

async fn load_or_generate_week(
    state: &AppState,
    week_id: &str,
) -> Result<(WeekPlan, AtelierConfig), (StatusCode, Json<ErrorBody>)> {
    let (iso_year, iso_week) =
        parse_week_id(week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let cfg = state.repo.config.read().await.clone();
    let store = state.repo.store.read().await;
    let week = if let Some(existing) = store.weeks.get(week_id) {
        existing.clone()
    } else {
        let rot = default_rotation_for_week(iso_week, cfg.odd_week_is_a);
        generate_default_week(iso_year, iso_week, rot, &cfg)
    };
    Ok((week, cfg))
}

async fn get_week(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    let (week, cfg) = load_or_generate_week(&state, &week_id).await?;
    Ok(Json(evaluate_week(&week, &cfg)))
}

async fn hermes_get_week(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    let (week, cfg) = load_or_generate_week(&state, &week_id).await?;
    Ok(Json(evaluate_week(&week, &cfg)))
}

async fn save_week(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
    Json(mut week): Json<WeekPlan>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    let (iso_year, iso_week) =
        parse_week_id(&week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    week.week_id = week_id.clone();
    week.iso_year = iso_year;
    week.iso_week = iso_week;

    let cfg = state.repo.config.read().await.clone();
    let mut store = state.repo.store.write().await;
    store.weeks.insert(week_id, week.clone());
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(evaluate_week(&week, &cfg)))
}

#[derive(Deserialize)]
struct ResetWeekRequest {
    rotation: RotationKind,
}

async fn reset_week(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
    Json(payload): Json<ResetWeekRequest>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    let (iso_year, iso_week) =
        parse_week_id(&week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let cfg = state.repo.config.read().await.clone();
    let week = generate_default_week(iso_year, iso_week, payload.rotation, &cfg);
    let mut store = state.repo.store.write().await;
    store.weeks.insert(week_id, week.clone());
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(evaluate_week(&week, &cfg)))
}

#[derive(Deserialize)]
struct UpdateShiftRequest {
    member_id: String,
    day_idx: usize,
    shift: DayShift,
    #[serde(default = "default_true")]
    apply_smart_rule: bool,
}

fn default_true() -> bool {
    true
}

async fn update_single_shift(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
    Json(payload): Json<UpdateShiftRequest>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    if payload.day_idx >= 7 {
        return Err(api_err(
            StatusCode::BAD_REQUEST,
            "day_idx doit être compris entre 0 (Lundi) et 6 (Dimanche).",
        ));
    }
    let (iso_year, iso_week) =
        parse_week_id(&week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let cfg = state.repo.config.read().await.clone();
    if !cfg.equipe.iter().any(|m| m.id == payload.member_id) {
        return Err(api_err(
            StatusCode::BAD_REQUEST,
            format!("Équipier inconnu : '{}'.", payload.member_id),
        ));
    }

    let mut store = state.repo.store.write().await;
    let week = store.weeks.entry(week_id.clone()).or_insert_with(|| {
        let rot = default_rotation_for_week(iso_week, cfg.odd_week_is_a);
        generate_default_week(iso_year, iso_week, rot, &cfg)
    });

    if let Some(days) = week.horaires.get_mut(&payload.member_id) {
        if payload.day_idx < days.len() {
            days[payload.day_idx] = payload.shift;
        }
    }

    if payload.apply_smart_rule {
        apply_smart_oven_rule(week, payload.day_idx, &cfg);
    }

    let updated = week.clone();
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(evaluate_week(&updated, &cfg)))
}

#[derive(Deserialize)]
struct AssignOvenRequest {
    day_idx: usize,
    member_id: String,
}

async fn assign_oven_handler(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
    Json(payload): Json<AssignOvenRequest>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    let (iso_year, iso_week) =
        parse_week_id(&week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let cfg = state.repo.config.read().await.clone();
    let mut store = state.repo.store.write().await;
    let week = store.weeks.entry(week_id.clone()).or_insert_with(|| {
        let rot = default_rotation_for_week(iso_week, cfg.odd_week_is_a);
        generate_default_week(iso_year, iso_week, rot, &cfg)
    });

    assign_oven_backup(week, payload.day_idx, &payload.member_id, &cfg)
        .map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;

    let updated = week.clone();
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(evaluate_week(&updated, &cfg)))
}

#[derive(Deserialize)]
struct HermesAbsenceRequest {
    member_id: String,
    day_indices: Vec<usize>,
    status: ShiftStatus,
    #[serde(default)]
    note: String,
}

async fn hermes_declare_absence(
    State(state): State<Arc<AppState>>,
    AxumPath(week_id): AxumPath<String>,
    Json(payload): Json<HermesAbsenceRequest>,
) -> Result<Json<WeekViewResponse>, (StatusCode, Json<ErrorBody>)> {
    if payload.day_indices.is_empty() || payload.day_indices.iter().any(|&d| d >= 7) {
        return Err(api_err(
            StatusCode::BAD_REQUEST,
            "day_indices doit contenir au moins un index entre 0 et 6.",
        ));
    }
    let (iso_year, iso_week) =
        parse_week_id(&week_id).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let cfg = state.repo.config.read().await.clone();
    if !cfg.equipe.iter().any(|m| m.id == payload.member_id) {
        return Err(api_err(
            StatusCode::BAD_REQUEST,
            format!("Équipier inconnu : '{}'.", payload.member_id),
        ));
    }

    let mut store = state.repo.store.write().await;
    let week = store.weeks.entry(week_id.clone()).or_insert_with(|| {
        let rot = default_rotation_for_week(iso_week, cfg.odd_week_is_a);
        generate_default_week(iso_year, iso_week, rot, &cfg)
    });

    for &day_idx in &payload.day_indices {
        if let Some(days) = week.horaires.get_mut(&payload.member_id) {
            if day_idx < days.len() {
                days[day_idx] = DayShift {
                    status: payload.status,
                    horaire: String::new(),
                    is_four: false,
                    auto_replacement: false,
                    note: payload.note.clone(),
                };
            }
        }
        apply_smart_oven_rule(week, day_idx, &cfg);
    }

    let updated = week.clone();
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(evaluate_week(&updated, &cfg)))
}

fn validate_ym(ym: &str) -> Result<(i32, u32), String> {
    let parts: Vec<&str> = ym.trim().split('-').collect();
    if parts.len() != 2 || parts[0].len() != 4 || parts[1].len() != 2 {
        return Err(format!("Format YYYY-MM invalide : '{ym}'."));
    }
    let y: i32 = parts[0]
        .parse()
        .map_err(|_| format!("Année invalide dans '{ym}'."))?;
    let m: u32 = parts[1]
        .parse()
        .map_err(|_| format!("Mois invalide dans '{ym}'."))?;
    if !(1..=12).contains(&m) {
        return Err(format!("Mois hors plage (01..12) dans '{ym}'."));
    }
    Ok((y, m))
}

fn french_month_name(month: u32) -> &'static str {
    match month {
        1 => "JANVIER",
        2 => "FÉVRIER",
        3 => "MARS",
        4 => "AVRIL",
        5 => "MAI",
        6 => "JUIN",
        7 => "JUILLET",
        8 => "AOÛT",
        9 => "SEPTEMBRE",
        10 => "OCTOBRE",
        11 => "NOVEMBRE",
        12 => "DÉCEMBRE",
        _ => "",
    }
}

async fn get_calendar(
    State(state): State<Arc<AppState>>,
    AxumPath(ym): AxumPath<String>,
) -> Result<Json<MonthCalendar>, (StatusCode, Json<ErrorBody>)> {
    let (y, m) = validate_ym(&ym).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    let store = state.repo.store.read().await;
    if let Some(cal) = store.calendars.get(&ym) {
        return Ok(Json(cal.clone()));
    }
    Ok(Json(MonthCalendar {
        mois: ym,
        titre: format!("CALENDRIER ATELIER — {} {}", french_month_name(m), y),
        objectifs_mois: vec![
            "Ouverture (04h00 Four) : relevés de températures sur Octopus HACCP.".to_string(),
            "En production : saisie traçabilité lots & DLC sur Octopus.".to_string(),
            "Fermeture (dernier parti) : relevés T° départ + validation nettoyage sur Octopus."
                .to_string(),
        ],
        evenements: Default::default(),
    }))
}

async fn save_calendar(
    State(state): State<Arc<AppState>>,
    AxumPath(ym): AxumPath<String>,
    Json(mut cal): Json<MonthCalendar>,
) -> Result<Json<MonthCalendar>, (StatusCode, Json<ErrorBody>)> {
    validate_ym(&ym).map_err(|e| api_err(StatusCode::BAD_REQUEST, e))?;
    cal.mois = ym.clone();
    let mut store = state.repo.store.write().await;
    store.calendars.insert(ym, cal.clone());
    state
        .repo
        .save_store_sync(&store)
        .map_err(|e| api_err(StatusCode::INTERNAL_SERVER_ERROR, e))?;
    Ok(Json(cal))
}
