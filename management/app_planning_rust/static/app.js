(() => {
  'use strict';

  const state = {
    config: null,
    activeTab: 'planning',
    activePoster: 'octopus',
    currentWeekId: currentIsoWeekId(),
    weekView: null,
    currentYm: currentYearMonth(),
    calendarData: null,
    editingShift: null,
    editingCalDay: null,
  };

  // Helper DOM sûr (zéro innerHTML avec données dynamiques)
  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined) continue;
      if (k === 'className') node.className = v;
      else if (k === 'text') node.textContent = String(v);
      else if (k === 'style' && typeof v === 'object') Object.assign(node.style, v);
      else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2).toLowerCase(), v);
      else node.setAttribute(k, String(v));
    }
    const list = Array.isArray(children) ? children : [children];
    for (const child of list) {
      if (child === null || child === undefined) continue;
      if (typeof child === 'string' || typeof child === 'number') {
        node.appendChild(document.createTextNode(String(child)));
      } else {
        node.appendChild(child);
      }
    }
    return node;
  }

  function clearNode(node) {
    while (node.firstChild) node.removeChild(node.firstChild);
  }

  let toastTimer = null;
  function showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.remove('hidden');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.add('hidden'), 2800);
  }

  async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
      ...options,
    });
    if (res.status === 401 && url !== '/api/login') {
      showLogin();
      throw new Error('Session expirée, veuillez vous reconnecter.');
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || `Erreur HTTP ${res.status}`);
    }
    return data;
  }

  // Dates ISO
  function dateToIsoWeek(date) {
    const d = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
    const dayNum = d.getUTCDay() || 7;
    d.setUTCDate(d.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    const weekNo = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
    return { year: d.getUTCFullYear(), week: weekNo };
  }

  function currentIsoWeekId() {
    const { year, week } = dateToIsoWeek(new Date());
    return `${year}-W${String(week).padStart(2, '0')}`;
  }

  function currentYearMonth() {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
  }

  function shiftIsoWeek(weekId, deltaWeeks) {
    const [yStr, wStr] = weekId.split('-W');
    const year = Number(yStr);
    const week = Number(wStr);
    const simple = new Date(Date.UTC(year, 0, 1 + (week - 1) * 7));
    const dow = simple.getUTCDay();
    const monday = new Date(simple);
    if (dow <= 4) monday.setUTCDate(simple.getUTCDate() - (dow === 0 ? 6 : dow - 1));
    else monday.setUTCDate(simple.getUTCDate() + (8 - dow));
    monday.setUTCDate(monday.getUTCDate() + deltaWeeks * 7);
    const next = dateToIsoWeek(new Date(monday.getUTCFullYear(), monday.getUTCMonth(), monday.getUTCDate()));
    return `${next.year}-W${String(next.week).padStart(2, '0')}`;
  }

  function shiftYearMonth(ym, deltaMonths) {
    const [y, m] = ym.split('-').map(Number);
    const d = new Date(y, m - 1 + deltaMonths, 1);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
  }

  function showLogin() {
    document.getElementById('app-shell').classList.add('hidden');
    document.getElementById('login-view').classList.remove('hidden');
    document.getElementById('login-password').focus();
  }

  function showApp() {
    document.getElementById('login-view').classList.add('hidden');
    document.getElementById('app-shell').classList.remove('hidden');
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    document.getElementById('tab-planning').classList.toggle('hidden', tabName !== 'planning');
    document.getElementById('tab-calendrier').classList.toggle('hidden', tabName !== 'calendrier');
    document.getElementById('tab-affiches').classList.toggle('hidden', tabName !== 'affiches');

    if (tabName === 'calendrier' && !state.calendarData) {
      loadCalendar(state.currentYm);
    }
    if (tabName === 'affiches') {
      renderPosters();
    }
  }

  function triggerPrint(orientation) {
    const styleNode = document.getElementById('print-orientation-style');
    styleNode.textContent = `@page { size: A4 ${orientation}; margin: 8mm; }`;
    window.print();
  }

  // ==================== PLANNING SEMAINE ====================
  async function loadWeek(weekId) {
    state.currentWeekId = weekId;
    document.getElementById('week-picker').value = weekId;
    try {
      state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(weekId)}`);
      renderWeek();
    } catch (err) {
      showToast(err.message);
    }
  }

  function statusLabel(status) {
    switch (status) {
      case 'repos': return 'REPOS';
      case 'conge': return 'CONGÉ';
      case 'maladie': return 'MALADIE';
      case 'ferie': return 'FÉRIÉ';
      default: return 'TRAVAIL';
    }
  }

  function renderWeek() {
    const view = state.weekView;
    const cfg = state.config;
    if (!view || !cfg) return;
    const week = view.week;

    const rotLabel = week.rotation === 'A' ? 'Rotation A (Lucas Lun–Ven • Adrien Mar–Sam)' : 'Rotation B (Adrien Lun–Ven • Lucas Mar–Sam)';
    document.getElementById('rotation-pill').textContent = `Rotation ${week.rotation}`;
    document.getElementById('sheet-week-title').textContent = `PLANNING ÉQUIPE — SEMAINE ${week.iso_week} (${week.iso_year})`;
    document.getElementById('sheet-week-sub').textContent = `${cfg.atelier_nom} • ${rotLabel}`;
    document.getElementById('sheet-week-badge').textContent = `ROTATION ${week.rotation}`;
    document.getElementById('week-notes-input').value = week.notes_semaine || '';
    document.getElementById('week-notes-print').textContent = week.notes_semaine || '';
    document.getElementById('sheet-team-footer').textContent = `Équipe : ${cfg.equipe.map((m) => m.nom).join(', ')}`;

    // Alertes + boutons 1-clic de résolution
    const alertsWrap = document.getElementById('planning-alerts');
    clearNode(alertsWrap);
    for (const al of view.alerts) {
      const actions = el('div', { className: 'alert-actions' });
      if (al.kind === 'four_non_couvert' && al.day_idx !== null && al.day_idx !== undefined) {
        for (const sug of al.suggestions || []) {
          actions.appendChild(
            el('button', {
              type: 'button',
              className: 'btn btn-xs btn-secondary',
              text: `Mettre ${sug.member_nom} au four (${sug.horaire_four})`,
              onClick: () => assignOven(al.day_idx, sug.member_id),
            })
          );
        }
      }
      alertsWrap.appendChild(
        el('div', { className: `alert-card alert-${al.severity}` }, [
          el('span', { text: al.message }),
          actions,
        ])
      );
    }

    // Table Head
    const thead = document.getElementById('planning-thead');
    clearNode(thead);
    const headRow = el('tr');
    headRow.appendChild(el('th', { className: 'col-member', text: 'Équipier' }));
    for (const lbl of week.day_labels) {
      headRow.appendChild(el('th', { text: lbl }));
    }
    headRow.appendChild(el('th', { className: 'col-total', text: 'Total' }));
    thead.appendChild(headRow);

    // Table Body
    const tbody = document.getElementById('planning-tbody');
    clearNode(tbody);

    for (const member of cfg.equipe) {
      const tr = el('tr');
      const memberPill = el('div', {
        className: 'member-pill',
        style: { borderLeft: `4px solid ${member.couleur_badge || '#0f172a'}` },
      }, [
        el('span', { className: 'member-name', text: member.nom }),
        el('span', { className: 'member-meta', text: `${member.contrat_heures}h/sem` }),
      ]);
      tr.appendChild(el('td', { className: 'member-cell' }, [memberPill]));

      const shifts = week.horaires[member.id] || [];
      for (let dayIdx = 0; dayIdx < 7; dayIdx++) {
        const sh = shifts[dayIdx] || { status: 'repos', horaire: '', is_four: false, note: '' };
        const td = el('td', {
          className: `shift-cell status-${sh.status}`,
          title: 'Cliquer pour modifier ce créneau',
          onClick: () => openShiftModal(member, dayIdx, sh),
        });

        if (sh.status === 'travail') {
          td.appendChild(el('div', { className: 'shift-time', text: sh.horaire || '—' }));
          if (sh.is_four) {
            td.appendChild(el('span', {
              className: 'shift-tag tag-four',
              text: sh.note || 'Four • Ouverture Octopus',
            }));
          } else if (sh.note) {
            td.appendChild(el('span', { className: 'shift-tag tag-note', text: sh.note }));
          }
        } else {
          td.appendChild(el('div', { className: 'shift-status-label', text: statusLabel(sh.status) }));
          if (sh.note) {
            td.appendChild(el('span', { className: 'shift-tag tag-note', text: sh.note }));
          }
        }
        tr.appendChild(td);
      }

      const sum = view.summaries.find((s) => s.member_id === member.id);
      const totalClass = sum ? `total-${sum.status}` : '';
      const totalTd = el('td', { className: 'total-cell' }, [
        el('span', { className: `total-hours ${totalClass}`, text: sum ? sum.worked_formatted : '0h' }),
        el('span', { className: 'total-target', text: `/ ${member.contrat_heures}h` }),
      ]);
      tr.appendChild(totalTd);
      tbody.appendChild(tr);
    }

    // Devoirs Octopus (Lun–Sam)
    const dutiesGrid = document.getElementById('octopus-duties-grid');
    clearNode(dutiesGrid);
    for (const d of view.octopus_duties.slice(0, 6)) {
      const box = el('div', { className: 'duty-pill' }, [
        el('div', { className: 'duty-day', text: d.day_label.split(' ')[0] }),
      ]);
      if (d.is_closed) {
        box.appendChild(el('div', { className: 'duty-line', text: 'Fermé' }));
      } else {
        box.appendChild(el('div', { className: 'duty-line', text: `Ouv: ${d.ouverture.join('/') || '—'}` }));
        box.appendChild(el('div', { className: 'duty-line', text: `Ferm: ${d.fermeture.join('/') || '—'}` }));
      }
      dutiesGrid.appendChild(box);
    }
  }

  async function assignOven(dayIdx, memberId) {
    try {
      state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(state.currentWeekId)}/assign-oven`, {
        method: 'POST',
        body: JSON.stringify({ day_idx: dayIdx, member_id: memberId }),
      });
      renderWeek();
      showToast('Remplaçant assigné au poste du four.');
    } catch (err) {
      showToast(err.message);
    }
  }

  function openShiftModal(member, dayIdx, shift) {
    state.editingShift = { member, dayIdx };
    const dayLabel = state.weekView.week.day_labels[dayIdx] || `Jour ${dayIdx + 1}`;
    document.getElementById('shift-modal-title').textContent = `${member.nom} — ${dayLabel}`;
    document.getElementById('shift-status').value = shift.status;
    document.getElementById('shift-horaire').value = shift.horaire || '';
    document.getElementById('shift-is-four').checked = Boolean(shift.is_four);
    document.getElementById('shift-note').value = shift.note || '';
    document.getElementById('shift-smart-rule').checked = true;
    syncShiftFormVisibility();

    const presetsWrap = document.getElementById('shift-presets');
    clearNode(presetsWrap);
    const r = state.config.regles_horaires;
    const presets = [
      { label: `Standard 40h (${r.standard_40h})`, status: 'travail', horaire: r.standard_40h, is_four: false, note: '' },
      { label: `Standard 35h (${r.standard_35h})`, status: 'travail', horaire: r.standard_35h, is_four: false, note: '' },
      { label: `Four 35h (${r.four_35h})`, status: 'travail', horaire: r.four_35h, is_four: true, note: 'Four • Ouverture Octopus' },
      { label: `Four 40h (${r.four_40h})`, status: 'travail', horaire: r.four_40h, is_four: true, note: 'Four • Ouverture Octopus' },
      { label: 'Repos', status: 'repos', horaire: '', is_four: false, note: '' },
      { label: 'Congé payé', status: 'conge', horaire: '', is_four: false, note: 'CP' },
      { label: 'Maladie', status: 'maladie', horaire: '', is_four: false, note: 'Maladie' },
    ];
    for (const p of presets) {
      presetsWrap.appendChild(
        el('button', {
          type: 'button',
          className: 'btn btn-xs btn-secondary',
          text: p.label,
          onClick: () => {
            document.getElementById('shift-status').value = p.status;
            document.getElementById('shift-horaire').value = p.horaire;
            document.getElementById('shift-is-four').checked = p.is_four;
            document.getElementById('shift-note').value = p.note;
            syncShiftFormVisibility();
          },
        })
      );
    }

    document.getElementById('shift-modal').classList.remove('hidden');
  }

  function syncShiftFormVisibility() {
    const isWork = document.getElementById('shift-status').value === 'travail';
    document.getElementById('row-horaire').classList.toggle('hidden', !isWork);
    document.getElementById('row-is-four').classList.toggle('hidden', !isWork);
  }

  function closeShiftModal() {
    document.getElementById('shift-modal').classList.add('hidden');
    state.editingShift = null;
  }

  async function submitShiftForm(e) {
    e.preventDefault();
    if (!state.editingShift) return;
    const { member, dayIdx } = state.editingShift;
    const status = document.getElementById('shift-status').value;
    const payload = {
      member_id: member.id,
      day_idx: dayIdx,
      apply_smart_rule: document.getElementById('shift-smart-rule').checked,
      shift: {
        status,
        horaire: status === 'travail' ? document.getElementById('shift-horaire').value.trim() : '',
        is_four: status === 'travail' && document.getElementById('shift-is-four').checked,
        auto_replacement: false,
        note: document.getElementById('shift-note').value.trim(),
      },
    };
    try {
      state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(state.currentWeekId)}/shift`, {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      closeShiftModal();
      renderWeek();
      showToast('Créneau enregistré.');
    } catch (err) {
      showToast(err.message);
    }
  }

  async function setWholeDayFerie() {
    if (!state.editingShift || !state.weekView) return;
    const { dayIdx } = state.editingShift;
    const week = structuredClone(state.weekView.week);
    const note = document.getElementById('shift-note').value.trim() || 'Jour férié';
    for (const id of Object.keys(week.horaires)) {
      if (week.horaires[id][dayIdx]) {
        week.horaires[id][dayIdx] = {
          status: 'ferie',
          horaire: '',
          is_four: false,
          auto_replacement: false,
          note,
        };
      }
    }
    try {
      state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(state.currentWeekId)}`, {
        method: 'PUT',
        body: JSON.stringify(week),
      });
      closeShiftModal();
      renderWeek();
      showToast('Jour marqué Férié pour toute l’équipe.');
    } catch (err) {
      showToast(err.message);
    }
  }

  // ==================== CALENDRIER MENSUEL ====================
  async function loadCalendar(ym) {
    state.currentYm = ym;
    document.getElementById('month-picker').value = ym;
    try {
      state.calendarData = await apiFetch(`/api/calendars/${encodeURIComponent(ym)}`);
      renderCalendar();
    } catch (err) {
      showToast(err.message);
    }
  }

  function renderCalendar() {
    const cal = state.calendarData;
    const cfg = state.config;
    if (!cal || !cfg) return;

    document.getElementById('cal-title').textContent = cal.titre;
    document.getElementById('cal-badge').textContent = cal.mois;
    document.getElementById('cal-objectifs-text').textContent = (cal.objectifs_mois || []).join(' • ');
    document.getElementById('cal-team-footer').textContent = `Équipe : ${cfg.equipe.map((m) => m.nom).join(', ')}`;

    const [year, month] = cal.mois.split('-').map(Number);
    const firstDay = new Date(year, month - 1, 1);
    const startOffset = (firstDay.getDay() + 6) % 7; // Lundi = 0
    const daysInMonth = new Date(year, month, 0).getDate();

    const tbody = document.getElementById('cal-tbody');
    clearNode(tbody);

    let dayNum = 1;
    for (let row = 0; row < 6 && dayNum <= daysInMonth; row++) {
      const tr = el('tr');
      for (let col = 0; col < 7; col++) {
        if ((row === 0 && col < startOffset) || dayNum > daysInMonth) {
          tr.appendChild(el('td', { className: 'cal-empty-cell' }));
        } else {
          const currentDay = dayNum;
          const isWe = col >= 5;
          const td = el('td', {
            className: `cal-day-cell${isWe ? ' cal-weekend' : ''}`,
            onClick: () => openCalDayModal(currentDay),
          });
          td.appendChild(el('div', { className: 'cal-day-num', text: String(currentDay) }));
          const evWrap = el('div', { className: 'cal-events' });
          const evs = (cal.evenements && cal.evenements[String(currentDay)]) || [];
          for (const ev of evs) {
            const cls = ev.type === 'nettoyage' ? 'chip-nettoyage' : ev.type === 'ferme' ? 'chip-ferme' : 'chip-equipe';
            evWrap.appendChild(el('span', { className: `chip ${cls}`, text: ev.texte }));
          }
          td.appendChild(evWrap);
          tr.appendChild(td);
          dayNum++;
        }
      }
      tbody.appendChild(tr);
    }
  }

  function openCalDayModal(day) {
    state.editingCalDay = String(day);
    document.getElementById('cal-modal-title').textContent = `Jour ${day} — ${state.calendarData.mois}`;
    document.getElementById('cal-event-text').value = '';
    renderCalModalList();
    document.getElementById('cal-modal').classList.remove('hidden');
  }

  function renderCalModalList() {
    const wrap = document.getElementById('cal-modal-list');
    clearNode(wrap);
    const list = (state.calendarData.evenements && state.calendarData.evenements[state.editingCalDay]) || [];
    if (!list.length) {
      wrap.appendChild(el('p', { text: 'Aucun repère sur cette date.' }));
      return;
    }
    list.forEach((ev, idx) => {
      wrap.appendChild(
        el('div', { className: 'event-item' }, [
          el('span', { text: ev.texte }),
          el('button', {
            type: 'button',
            className: 'btn btn-xs btn-danger-outline',
            text: 'Supprimer',
            onClick: () => removeCalEvent(idx),
          }),
        ])
      );
    });
  }

  async function saveCurrentCalendar(toastMsg) {
    state.calendarData = await apiFetch(`/api/calendars/${encodeURIComponent(state.currentYm)}`, {
      method: 'PUT',
      body: JSON.stringify(state.calendarData),
    });
    renderCalendar();
    renderCalModalList();
    showToast(toastMsg);
  }

  async function removeCalEvent(idx) {
    const dayKey = state.editingCalDay;
    const list = state.calendarData.evenements[dayKey] || [];
    list.splice(idx, 1);
    if (!list.length) delete state.calendarData.evenements[dayKey];
    try {
      await saveCurrentCalendar('Repère supprimé.');
    } catch (err) {
      showToast(err.message);
    }
  }

  async function addCalEvent(e) {
    e.preventDefault();
    const dayKey = state.editingCalDay;
    const type = document.getElementById('cal-event-type').value;
    const texte = document.getElementById('cal-event-text').value.trim();
    if (!texte) return;
    if (!state.calendarData.evenements) state.calendarData.evenements = {};
    if (!state.calendarData.evenements[dayKey]) state.calendarData.evenements[dayKey] = [];
    state.calendarData.evenements[dayKey].push({ type, texte });
    document.getElementById('cal-event-text').value = '';
    try {
      await saveCurrentCalendar('Repère ajouté.');
    } catch (err) {
      showToast(err.message);
    }
  }

  // ==================== AFFICHES OCTOPUS & PND ====================
  function renderPosters() {
    const cfg = state.config;
    if (!cfg) return;

    // 1. Affiche Octopus
    const octoNode = document.getElementById('printable-poster-octopus');
    clearNode(octoNode);
    octoNode.appendChild(
      el('div', { className: 'sheet-topbar' }, [
        el('div', {}, [
          el('h2', { className: 'sheet-title', text: 'RAPPELS TRAÇABILITÉ & TEMPÉRATURES' }),
          el('p', { className: 'sheet-sub', text: `${cfg.atelier_nom} • Fiche réflexe équipe — Application Octopus HACCP` }),
        ]),
        el('div', { className: 'sheet-badge', text: 'AFFICHE MURALE' }),
      ])
    );

    const chips = el('div', { className: 'team-chips' });
    for (const m of cfg.equipe) {
      chips.appendChild(
        el('span', { className: 'team-chip', style: { borderColor: m.couleur_badge } }, [
          el('span', { className: 'dot', style: { background: m.couleur_badge } }),
          el('span', { text: m.nom }),
        ])
      );
    }
    octoNode.appendChild(
      el('div', { className: 'octo-banner' }, [
        el('span', { text: 'Le 1er arrivé (poste du four à 04h00) fait les relevés d’ouverture, le dernier parti fait les relevés et la clôture sur Octopus.' }),
        chips,
      ])
    );

    const sections = [
      ['1', cfg.octopus_rappels.ouverture],
      ['2', cfg.octopus_rappels.production],
      ['3', cfg.octopus_rappels.fermeture],
    ];
    for (const [num, sec] of sections) {
      const ul = el('ul', { className: 'octo-list' });
      for (const act of sec.actions || []) {
        ul.appendChild(el('li', {}, [el('span', { text: '☐' }), el('span', { text: act })]));
      }
      octoNode.appendChild(
        el('div', { className: 'octo-card', style: { borderLeft: `6px solid ${sec.couleur}` } }, [
          el('div', { className: 'octo-head' }, [
            el('div', { className: 'octo-num', style: { background: sec.couleur }, text: num }),
            el('div', {}, [
              el('div', { className: 'octo-title', text: sec.titre }),
              el('div', { className: 'octo-sub', style: { color: sec.couleur }, text: sec.sous_titre }),
            ]),
          ]),
          ul,
        ])
      );
    }
    octoNode.appendChild(
      el('div', { className: 'sheet-footer' }, [
        el('span', { text: 'Toute la traçabilité (lots, DLC, températures, PND) est enregistrée dans Octopus HACCP' }),
        el('span', { text: 'Affiche Atelier • Format A4 Portrait' }),
      ])
    );

    // 2. Affiche PND
    const pndNode = document.getElementById('printable-poster-pnd');
    clearNode(pndNode);
    const pnd = cfg.plan_nettoyage;
    pndNode.appendChild(
      el('div', { className: 'sheet-topbar' }, [
        el('div', {}, [
          el('h2', { className: 'sheet-title', text: 'PLAN DE NETTOYAGE & DÉSINFECTION' }),
          el('p', { className: 'sheet-sub', text: `${cfg.atelier_nom} • Indications par fréquence & points de vigilance` }),
        ]),
        el('div', { className: 'sheet-badge', style: { background: '#0f766e' }, text: 'VALIDATION OCTOPUS' }),
      ])
    );

    const stepsBar = el('div', { className: 'pnd-steps' });
    for (const st of pnd.etapes_methode || []) {
      stepsBar.appendChild(el('div', { className: 'pnd-step', text: st }));
    }
    pndNode.appendChild(stepsBar);

    const freqMeta = [
      ['quotidien', 'QUOTIDIEN', 'Chaque fin de production', '#2563eb'],
      ['hebdomadaire', 'HEBDOMADAIRE', '1 fois par semaine', '#0f766e'],
      ['mensuel', 'MENSUEL', '1 fois par mois', '#b45309'],
    ];
    for (const [key, label, sub, color] of freqMeta) {
      const items = (pnd.frequences && pnd.frequences[key]) || [];
      const tbody = el('tbody');
      for (const it of items) {
        tbody.appendChild(
          el('tr', {}, [
            el('td', { className: 'pnd-zone', text: it.zone }),
            el('td', { text: it.indications }),
            el('td', { className: 'pnd-vig', text: it.point_vigilance }),
          ])
        );
      }
      pndNode.appendChild(
        el('div', { className: 'pnd-block' }, [
          el('div', { className: 'pnd-block-head', style: { background: color } }, [
            el('span', { text: label }),
            el('span', { text: sub }),
          ]),
          el('table', { className: 'pnd-table' }, [
            el('thead', {}, [
              el('tr', {}, [
                el('th', { text: 'Zone / Équipement' }),
                el('th', { text: 'Indications opératoires' }),
                el('th', { text: 'Point de vigilance' }),
              ]),
            ]),
            tbody,
          ]),
        ])
      );
    }

    const secList = el('ul', { className: 'pnd-sec-list' });
    for (const r of pnd.regles_securite || []) {
      secList.appendChild(el('li', { text: r }));
    }
    pndNode.appendChild(
      el('div', { className: 'pnd-sec-box' }, [
        el('h4', { text: 'Sécurité chimique, EPI & validation Octopus' }),
        secList,
      ])
    );
    pndNode.appendChild(
      el('div', { className: 'sheet-footer' }, [
        el('span', { text: 'Respecter les dosages et temps de contact • Validation dans Octopus HACCP' }),
        el('span', { text: 'Affiche Atelier • Format A4 Portrait' }),
      ])
    );

    syncPosterVisibility();
  }

  function syncPosterVisibility() {
    const isOcto = state.activePoster === 'octopus';
    document.getElementById('printable-poster-octopus').classList.toggle('hidden', !isOcto);
    document.getElementById('printable-poster-pnd').classList.toggle('hidden', isOcto);
    document.getElementById('btn-poster-octopus').classList.toggle('active-choice', isOcto);
    document.getElementById('btn-poster-pnd').classList.toggle('active-choice', !isOcto);
  }

  function openPosterEditor() {
    const wrap = document.getElementById('poster-form-fields');
    clearNode(wrap);
    if (state.activePoster === 'octopus') {
      document.getElementById('poster-modal-title').textContent = 'Modifier les rappels Octopus (1 ligne = 1 point)';
      for (const [key, label] of [
        ['ouverture', '1. Ouverture (Premier arrivé — 04h00)'],
        ['production', '2. En production (Toute l’équipe)'],
        ['fermeture', '3. Fermeture (Dernier parti)'],
      ]) {
        const ta = el('textarea', { id: `edit-octo-${key}`, rows: '4' });
        ta.value = (state.config.octopus_rappels[key].actions || []).join('\n');
        wrap.appendChild(el('div', { className: 'form-row' }, [el('label', { text: label }), ta]));
      }
    } else {
      document.getElementById('poster-modal-title').textContent = 'Modifier les règles sécurité & étapes PND (1 ligne = 1 point)';
      const taSteps = el('textarea', { id: 'edit-pnd-steps', rows: '5' });
      taSteps.value = (state.config.plan_nettoyage.etapes_methode || []).join('\n');
      const taSec = el('textarea', { id: 'edit-pnd-sec', rows: '4' });
      taSec.value = (state.config.plan_nettoyage.regles_securite || []).join('\n');
      wrap.appendChild(el('div', { className: 'form-row' }, [el('label', { text: 'Les 5 étapes méthode' }), taSteps]));
      wrap.appendChild(el('div', { className: 'form-row' }, [el('label', { text: 'Règles sécurité, EPI & Octopus' }), taSec]));
    }
    document.getElementById('poster-modal').classList.remove('hidden');
  }

  async function submitPosterEditor(e) {
    e.preventDefault();
    const updated = structuredClone(state.config);
    const lines = (id) => document.getElementById(id).value.split('\n').map((s) => s.trim()).filter(Boolean);
    if (state.activePoster === 'octopus') {
      updated.octopus_rappels.ouverture.actions = lines('edit-octo-ouverture');
      updated.octopus_rappels.production.actions = lines('edit-octo-production');
      updated.octopus_rappels.fermeture.actions = lines('edit-octo-fermeture');
    } else {
      updated.plan_nettoyage.etapes_methode = lines('edit-pnd-steps');
      updated.plan_nettoyage.regles_securite = lines('edit-pnd-sec');
    }
    try {
      state.config = await apiFetch('/api/config', {
        method: 'PUT',
        body: JSON.stringify(updated),
      });
      document.getElementById('poster-modal').classList.add('hidden');
      renderPosters();
      showToast('Consignes mises à jour et sauvegardées.');
    } catch (err) {
      showToast(err.message);
    }
  }

  // ==================== INITIALISATION & EVENTS ====================
  async function bootstrapApp() {
    try {
      state.config = await apiFetch('/api/config');
      document.getElementById('header-atelier-nom').textContent = state.config.atelier_nom;
      showApp();
      await loadWeek(state.currentWeekId);
    } catch (err) {
      showLogin();
    }
  }

  function wireEvents() {
    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errNode = document.getElementById('login-error');
      errNode.classList.add('hidden');
      const password = document.getElementById('login-password').value;
      try {
        await apiFetch('/api/login', { method: 'POST', body: JSON.stringify({ password }) });
        document.getElementById('login-password').value = '';
        await bootstrapApp();
      } catch (err) {
        errNode.textContent = err.message;
        errNode.classList.remove('hidden');
      }
    });

    document.getElementById('btn-logout').addEventListener('click', async () => {
      await fetch('/api/logout', { method: 'POST', credentials: 'same-origin' });
      showLogin();
    });

    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    document.getElementById('btn-prev-week').addEventListener('click', () => loadWeek(shiftIsoWeek(state.currentWeekId, -1)));
    document.getElementById('btn-next-week').addEventListener('click', () => loadWeek(shiftIsoWeek(state.currentWeekId, 1)));
    document.getElementById('btn-today-week').addEventListener('click', () => loadWeek(currentIsoWeekId()));
    document.getElementById('week-picker').addEventListener('change', (e) => {
      if (e.target.value) loadWeek(e.target.value);
    });

    document.getElementById('btn-toggle-rotation').addEventListener('click', async () => {
      if (!state.weekView) return;
      const nextRot = state.weekView.week.rotation === 'A' ? 'B' : 'A';
      try {
        state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(state.currentWeekId)}/reset`, {
          method: 'POST',
          body: JSON.stringify({ rotation: nextRot }),
        });
        renderWeek();
        showToast(`Semaine basculée en Rotation ${nextRot}.`);
      } catch (err) {
        showToast(err.message);
      }
    });

    document.getElementById('btn-save-notes').addEventListener('click', async () => {
      if (!state.weekView) return;
      const week = structuredClone(state.weekView.week);
      week.notes_semaine = document.getElementById('week-notes-input').value.trim();
      try {
        state.weekView = await apiFetch(`/api/weeks/${encodeURIComponent(state.currentWeekId)}`, {
          method: 'PUT',
          body: JSON.stringify(week),
        });
        renderWeek();
        showToast('Notes enregistrées.');
      } catch (err) {
        showToast(err.message);
      }
    });

    document.getElementById('btn-print-planning').addEventListener('click', () => triggerPrint('landscape'));
    document.getElementById('btn-print-calendar').addEventListener('click', () => triggerPrint('landscape'));
    document.getElementById('btn-print-poster').addEventListener('click', () => triggerPrint('portrait'));

    document.getElementById('shift-status').addEventListener('change', syncShiftFormVisibility);
    document.getElementById('shift-modal-close').addEventListener('click', closeShiftModal);
    document.getElementById('shift-form').addEventListener('submit', submitShiftForm);
    document.getElementById('btn-set-day-ferie').addEventListener('click', setWholeDayFerie);

    document.getElementById('btn-prev-month').addEventListener('click', () => loadCalendar(shiftYearMonth(state.currentYm, -1)));
    document.getElementById('btn-next-month').addEventListener('click', () => loadCalendar(shiftYearMonth(state.currentYm, 1)));
    document.getElementById('month-picker').addEventListener('change', (e) => {
      if (e.target.value) loadCalendar(e.target.value);
    });
    document.getElementById('cal-modal-close').addEventListener('click', () => {
      document.getElementById('cal-modal').classList.add('hidden');
    });
    document.getElementById('cal-event-form').addEventListener('submit', addCalEvent);

    document.getElementById('btn-poster-octopus').addEventListener('click', () => {
      state.activePoster = 'octopus';
      syncPosterVisibility();
    });
    document.getElementById('btn-poster-pnd').addEventListener('click', () => {
      state.activePoster = 'pnd';
      syncPosterVisibility();
    });
    document.getElementById('btn-edit-poster').addEventListener('click', openPosterEditor);
    document.getElementById('poster-modal-close').addEventListener('click', () => {
      document.getElementById('poster-modal').classList.add('hidden');
    });
    document.getElementById('poster-form').addEventListener('submit', submitPosterEditor);
  }

  document.addEventListener('DOMContentLoaded', async () => {
    wireEvents();
    try {
      const me = await fetch('/api/me', { credentials: 'same-origin' }).then((r) => r.json());
      if (me && me.authenticated) {
        await bootstrapApp();
      } else {
        showLogin();
      }
    } catch {
      showLogin();
    }
  });
})();
