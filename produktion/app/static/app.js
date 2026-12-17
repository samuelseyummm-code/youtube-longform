// Schwarze Epochen · Studio – Oberfläche (ohne Framework)
const $ = (s, el = document) => el.querySelector(s);
const main = $('#main');
const TAGE = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
const STATUS = { entwurf: 'Entwurf', pruefen: 'Zur Prüfung', hochladen: 'Lädt hoch', hochgeladen: 'Hochgeladen', fehler: 'Fehler', cloud: 'In der Cloud' };
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let poll = null;
let navId = 0;            // verhindert, dass eine langsame Ansicht eine neuere überschreibt
const aktuell = n => n === navId;

async function api(url, opt = {}) {
  const r = await fetch(url, opt.body && typeof opt.body !== 'string' && !(opt.body instanceof Blob)
    ? { ...opt, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(opt.body) } : opt);
  if (r.status === 401) { location.href = '/login' + location.hash; throw new Error('Anmeldung nötig'); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.fehler || ('Fehler ' + r.status));
  return d;
}
function toast(t) {
  const el = document.createElement('div'); el.className = 'toast'; el.textContent = t; document.body.append(el);
  setTimeout(() => el.remove(), 3200);
}
const fmtTermin = iso => iso ? new Date(iso).toLocaleString('de-DE', { weekday: 'short', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : '–';
const fmtDauer = s => s ? `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')} min` : '';
const badge = s => `<span class="badge b-${s}">${STATUS[s] || s}</span>`;
const thumb = v => v.vorschaubild ? `/media/${v.id}/${v.vorschaubild}` : '';

function setHeader(titel, back) {
  $('#htitel').innerHTML = titel; $('#back').hidden = !back;
}
$('#back').onclick = () => { location.hash = '#videos'; };
document.querySelectorAll('nav.tabs button').forEach(b => b.onclick = () => { location.hash = '#' + b.dataset.tab; });

function route() {
  clearInterval(poll); navId++;
  const h = location.hash.slice(1) || 'videos';
  const tab = h.startsWith('v=') ? 'videos' : h;
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === tab));
  window.scrollTo(0, 0);
  if (h.startsWith('v=')) return detail(decodeURIComponent(h.slice(2)));
  if (h === 'plan') return planView();
  if (h === 'einst' || h === 'youtube') return einstView();
  return listView();
}
window.addEventListener('hashchange', route);

// ---------- Videos ----------
async function listView() {
  const n = navId;
  setHeader('Schwarze <span>Epochen</span>', false);
  main.innerHTML = '<p class="empty">Lade …</p>';
  const vs = await api('/api/videos');
  if (!aktuell(n)) return;
  const ord = { pruefen: 0, fehler: 1, hochladen: 2, entwurf: 3, hochgeladen: 4 };
  vs.sort((a, b) => (ord[a.status] ?? 9) - (ord[b.status] ?? 9));
  const offen = vs.filter(v => v.status === 'pruefen').length;
  const yt = await api('/api/youtube').catch(() => ({}));
  if (!aktuell(n)) return;
  const bald = yt.ablauf && !yt.abgelaufen && yt.ablauf * 1000 - Date.now() < 86400000;
  const warn = yt.abgelaufen ? 'YouTube-Verbindung abgelaufen – am Mac unter Einstellungen „Neu verbinden“.'
    : bald ? 'YouTube-Verbindung läuft in weniger als 24 Stunden ab – am Mac „Neu verbinden“.' : '';
  main.innerHTML = (warn ? `<a href="#einst" class="card" style="display:block;border-color:var(--rot);color:var(--creme);text-decoration:none">⚠️ ${warn}</a>` : '') + `
    <p class="label" style="margin:4px 2px 12px">${offen ? (offen > 1 ? `${offen} Videos warten auf deine Prüfung` : '1 Video wartet auf deine Prüfung') : 'Alle Videos'}</p>
    <div class="vlist">${vs.length ? vs.map(v => `
      <div class="vitem" data-id="${esc(v.id)}">
        <div class="thumb" style="background-image:url('${thumb(v)}')"></div>
        <div style="min-width:0">
          <div class="t">${esc(v.titel || v.id)}</div>
          <div class="m">${badge(v.status)} ${fmtDauer(v.dauer)}${v.termin ? ' · ' + fmtTermin(v.termin) : ''}</div>
        </div>
      </div>`).join('') : '<p class="empty">Noch keine Videos.</p>'}</div>`;
  main.querySelectorAll('.vitem').forEach(el => el.onclick = () => { location.hash = '#v=' + encodeURIComponent(el.dataset.id); });
}

const CHECKS = [
  ['angesehen', 'Ich habe das ganze Video angesehen und angehört'],
  ['fakten', 'Fakten und Jahreszahlen stimmen (Quellen im Skript)'],
  ['texte', 'Keine abgeschnittenen oder überlappenden Texte'],
  ['ton', 'Stimme gut verständlich, Musik nicht zu laut'],
];

async function detail(id) {
  setHeader('Video', true);
  main.innerHTML = '<p class="empty">Lade …</p>';
  const n = navId;
  let v = await api('/api/videos/' + encodeURIComponent(id));
  const [plan, yt] = await Promise.all([api('/api/plan'), api('/api/youtube')]);
  if (!aktuell(n)) return;
  const gesperrt = ['hochladen', 'hochgeladen', 'cloud'].includes(v.status);
  const cl = v.checkliste || {};
  const freie = plan.termine.filter(t => t.frei || t.termin === v.termin);
  const eigen = v.termin && !plan.termine.some(t => t.termin === v.termin);

  main.innerHTML = `
  <div class="detail">
    <div>
      ${v.hatVideo ? `<video src="/media/${v.id}/${esc(v.datei)}" controls playsinline preload="metadata" poster="${thumb(v)}"></video>` : '<div class="card empty">Video-Datei fehlt noch.</div>'}
      <div class="row" style="margin:12px 2px;align-items:center">${badge(v.status)}
        <span class="hint" style="margin:0">${fmtDauer(v.dauer)}${v.groesseMB ? ' · ' + v.groesseMB + ' MB' : ''}</span></div>
      <div id="upl"></div>
      ${v.standbilder.length ? `<details class="card"><summary>Standbilder (${v.standbilder.length})</summary>
        <div class="stills" style="margin-top:10px">${v.standbilder.map(s => `<a href="/media/${v.id}/check/${esc(s)}" target="_blank"><img loading="lazy" src="/media/${v.id}/check/${esc(s)}"></a>`).join('')}</div></details>` : ''}
      ${v.skript ? `<details class="card"><summary>Skript und Quellen</summary><pre class="skript">${esc(v.skript)}</pre></details>` : ''}
    </div>
    <div>
      <form class="card" id="meta">
        <label class="f label" for="titel">Titel <span class="count" id="ct"></span></label>
        <input type="text" id="titel" maxlength="100" value="${esc(v.titel)}" ${gesperrt ? 'disabled' : ''}>
        <label class="f label" for="beschr">Beschreibung <span class="count" id="cb"></span></label>
        <textarea id="beschr" maxlength="5000" ${gesperrt ? 'disabled' : ''}>${esc(v.beschreibung)}</textarea>
        <label class="f label" for="tags">Tags (mit Komma getrennt)</label>
        <input type="text" id="tags" value="${esc((v.tags || []).join(', '))}" ${gesperrt ? 'disabled' : ''}>
        <label class="f label" for="termin">Veröffentlichung</label>
        <select id="termin" ${gesperrt ? 'disabled' : ''}>
          <option value="">Kein Termin (bleibt privat)</option>
          ${freie.map(t => `<option value="${t.termin}" ${t.termin === v.termin ? 'selected' : ''}>${fmtTermin(t.termin)}</option>`).join('')}
          ${eigen ? `<option value="${v.termin}" selected>${fmtTermin(v.termin)} (eigener)</option>` : ''}
          <option value="__eigen">Eigener Termin …</option>
        </select>
        <input type="datetime-local" id="eigen" hidden style="margin-top:8px">
        <label class="f label">Für Kinder gemacht? (Pflichtangabe)</label>
        <select id="kinder" ${gesperrt ? 'disabled' : ''}>
          <option value="" ${v.fuerKinder == null ? 'selected' : ''}>Bitte wählen …</option>
          <option value="nein" ${v.fuerKinder === false ? 'selected' : ''}>Nein, nicht speziell für Kinder</option>
          <option value="ja" ${v.fuerKinder === true ? 'selected' : ''}>Ja, für Kinder gemacht</option>
        </select>
        <p class="hint">Deine Entscheidung als Kanalinhaber. „Ja“ schaltet u. a. Kommentare und personalisierte Werbung ab.</p>
        <label class="check"><input type="checkbox" id="synth" ${v.synthetisch ? 'checked' : ''} ${gesperrt ? 'disabled' : ''}>
          <span>Als „veränderte oder synthetische Inhalte“ kennzeichnen<br><span class="hint">Nur nötig bei realistisch wirkenden KI-Inhalten.</span></span></label>
        ${gesperrt ? '' : '<button class="btn block" style="margin-top:12px">Speichern</button>'}
      </form>
      ${gesperrt ? '' : `
      <div class="card">
        <p class="label" style="margin:0 0 4px">Prüfliste vor der Freigabe</p>
        ${CHECKS.map(([k, t]) => `<label class="check"><input type="checkbox" data-k="${k}" ${cl[k] ? 'checked' : ''}><span>${t}</span></label>`).join('')}
        <button class="btn primary block" id="frei" style="margin-top:14px">Freigeben &amp; hochladen</button>
        <p class="hint" id="freihint"></p>
      </div>`}
    </div>
  </div>`;

  const T = $('#titel'), B = $('#beschr');
  const counts = () => { $('#ct').textContent = T.value.length + '/100'; $('#ct').classList.toggle('zu', T.value.length > 90);
    $('#cb').textContent = B.value.length + '/5000'; };
  T.oninput = B.oninput = counts; counts();
  const sel = $('#termin'), eig = $('#eigen');
  sel.onchange = () => { eig.hidden = sel.value !== '__eigen'; };

  const formDaten = () => {
    let termin = sel.value;
    if (termin === '__eigen') termin = eig.value ? new Date(eig.value).toISOString() : '';
    const k = $('#kinder').value;
    return { titel: T.value.trim(), beschreibung: B.value, tags: $('#tags').value.split(',').map(s => s.trim()).filter(Boolean),
      termin: termin || null, fuerKinder: k === '' ? null : k === 'ja', synthetisch: $('#synth').checked };
  };
  if (!gesperrt) {
    $('#meta').onsubmit = async e => { e.preventDefault();
      try { v = await api('/api/videos/' + id, { method: 'POST', body: formDaten() }); toast('Gespeichert'); } catch (err) { toast(err.message); } };
    main.querySelectorAll('[data-k]').forEach(c => c.onchange = async () => {
      const checkliste = {}; main.querySelectorAll('[data-k]').forEach(x => checkliste[x.dataset.k] = x.checked);
      await api('/api/videos/' + id, { method: 'POST', body: { checkliste } }); updFrei();
    });
    const updFrei = () => {
      const alle = [...main.querySelectorAll('[data-k]')].every(x => x.checked);
      const d = formDaten(); const fehlt = [];
      if (!alle) fehlt.push('Prüfliste abhaken');
      if (d.fuerKinder === null) fehlt.push('„Für Kinder“ wählen');
      if (!yt.verbunden) fehlt.push('YouTube verbinden (Einstellungen)');
      if (!v.hatVideo) fehlt.push('Video-Datei fehlt');
      $('#frei').disabled = fehlt.length > 0;
      $('#freihint').textContent = fehlt.length ? 'Noch offen: ' + fehlt.join(' · ') : 'Wird als privat hochgeladen' + (d.termin ? ' und am ' + fmtTermin(d.termin) + ' automatisch veröffentlicht.' : '.');
    };
    sel.addEventListener('change', updFrei); $('#kinder').addEventListener('change', updFrei); eig.addEventListener('change', updFrei);
    updFrei();
    $('#frei').onclick = () => bestaetigen(id, formDaten());
  }
  zeigeUpload(v);
  if (v.status === 'hochladen') poll = setInterval(async () => {
    const n = await api('/api/videos/' + encodeURIComponent(id)); zeigeUpload(n);
    if (n.status !== 'hochladen') { clearInterval(poll); detail(id); }
  }, 2000);
}

function zeigeUpload(v) {
  const el = $('#upl'); if (!el) return; const u = v.upload || {};
  if (v.status === 'hochladen') el.innerHTML = `<div class="card">Lädt zu YouTube hoch … ${Math.round((u.fortschritt || 0) * 100)} %<div class="bar"><i style="width:${(u.fortschritt || 0) * 100}%"></i></div></div>`;
  else if (v.status === 'hochgeladen') el.innerHTML = `<div class="card">✅ Hochgeladen (privat)${v.termin ? ', geht am <b>' + fmtTermin(v.termin) + '</b> online' : ''}.<br>
    <a href="https://studio.youtube.com/video/${esc(u.youtubeId)}/edit" target="_blank">In YouTube Studio öffnen</a></div>`;
  else if (v.status === 'fehler' && u.fehler) el.innerHTML = `<div class="card" style="border-color:var(--rot)">⚠️ ${esc(u.fehler)}</div>`;
  else el.innerHTML = '';
}

function bestaetigen(id, d) {
  const m = document.createElement('div'); m.className = 'modal';
  m.innerHTML = `<div class="sheet">
    <h2 style="font-size:22px;margin-bottom:10px">Jetzt hochladen?</h2>
    <p><b>${esc(d.titel)}</b></p>
    <p class="hint">Wird als <b>privat</b> zu YouTube hochgeladen. ${d.termin ? 'Veröffentlichung: <b>' + fmtTermin(d.termin) + '</b>.' : 'Ohne Termin bleibt es privat.'}
    Für Kinder: <b>${d.fuerKinder ? 'Ja' : 'Nein'}</b>.</p>
    <div class="row" style="margin-top:16px"><button class="btn" id="nein" style="flex:1">Abbrechen</button>
    <button class="btn primary" id="ja" style="flex:1">Hochladen</button></div></div>`;
  document.body.append(m);
  $('#nein', m).onclick = () => m.remove();
  $('#ja', m).onclick = async () => {
    $('#ja', m).disabled = true;
    try {
      await api('/api/videos/' + id, { method: 'POST', body: d });
      await api('/api/videos/' + id + '/freigeben', { method: 'POST', body: { bestaetigt: true } });
      m.remove(); toast('Upload gestartet'); detail(id);
    } catch (e) { m.remove(); toast(e.message); }
  };
}

// ---------- Wochenplan ----------
async function planView() {
  const n = navId;
  setHeader('Wochenplan', false);
  const [p, vs, th] = await Promise.all([api('/api/plan'), api('/api/videos'), api('/api/themen')]);
  if (!aktuell(n)) return;
  const byT = {}; vs.forEach(v => { if (v.termin) byT[v.termin] = v; });
  const vor = th.themen.filter(t => t.status === 'vorschlag');
  const rest = th.themen.filter(t => ['freigegeben', 'in_arbeit', 'fertig'].includes(t.status));
  const TS = { freigegeben: 'geplant', in_arbeit: 'in Arbeit', fertig: 'fertig' };
  const zeile = t => `<div class="slot" style="align-items:flex-start;gap:10px">
      <span style="min-width:0"><b>${t.nr}.</b> ${t.bibel ? '📖 ' : ''}${esc(t.thema)}<br><span class="hint" style="margin:0">${esc(t.titel)}</span></span>
      <span class="hint" style="margin:0;white-space:nowrap">${TS[t.status] || ''}</span></div>`;
  main.innerHTML = `
    ${vor.length ? `<div class="card" style="border-color:var(--ocker)">
      <p class="label" style="margin:0 0 6px">Neuer Themenplan – bitte prüfen</p>
      <p class="hint" style="margin:0 0 10px">Lehnst du ein Thema ab, schlägt Claude dafür ein neues vor. Du kannst dazu einen Wunsch angeben.</p>
      <div class="slots">${vor.map(t => `<div class="slot" style="flex-direction:column;align-items:stretch;gap:6px">
        <span><b>${t.nr}.</b> ${t.bibel ? '📖 ' : ''}${esc(t.thema)}</span>
        <span class="hint" style="margin:0">${esc(t.titel)} · ${esc(t.schulstoff || '')}</span>
        <span class="hint" style="margin:0">${esc(t.hauptfrage || '')}</span>
        <button class="btn danger" data-ab="${t.nr}" style="min-height:38px;padding:6px 12px;align-self:flex-start">Ablehnen</button></div>`).join('')}</div>
      <button class="btn primary block" id="thfrei" style="margin-top:12px">Alle übrigen freigeben</button></div>` : ''}
    <p class="label" style="margin:4px 2px 10px">Themenplan${th.status.nachschubNoetig ? ' · Claude schlägt beim nächsten Arbeitsstart neue Themen vor' : ''}</p>
    <details class="card"><summary>${rest.length} Themen (${th.status.anzahl.freigegeben} geplant, ${th.status.anzahl.in_arbeit} in Arbeit, ${th.status.anzahl.fertig} fertig)</summary>
      <div class="slots" style="margin-top:10px">${rest.map(zeile).join('')}</div></details>
    <div class="card">
      <p class="label" style="margin:0 0 10px">Veröffentlichungstage</p>
      <div class="days">${TAGE.map((t, i) => `<label><input type="checkbox" value="${i}" ${p.plan.tage.includes(i) ? 'checked' : ''}><span>${t}</span></label>`).join('')}</div>
      <label class="f label" for="uhr">Uhrzeit</label>
      <input type="time" id="uhr" value="${p.plan.uhrzeit}">
      <p class="hint">${p.plan.tage.length} Videos pro Woche.</p>
      <button class="btn block" id="psave" style="margin-top:10px">Plan speichern</button>
    </div>
    <p class="label" style="margin:18px 2px 10px">Nächste Termine</p>
    <div class="slots">${p.termine.map(t => { const v = byT[t.termin]; return `
      <div class="slot ${v ? 'belegt' : ''}"><span>${fmtTermin(t.termin)}</span>
      ${v ? `<a href="#v=${encodeURIComponent(v.id)}">${esc(v.titel)}</a>` : '<span class="hint" style="margin:0">frei</span>'}</div>`; }).join('')}</div>`;
  main.querySelectorAll('[data-ab]').forEach(btn => btn.onclick = async () => {
    const wunsch = prompt('Thema ablehnen. Wunsch für den Ersatz (optional):', '');
    if (wunsch === null) return;
    try { await api('/api/themen', { method: 'POST', body: { aktion: 'ablehnen', nr: +btn.dataset.ab, wunsch } }); toast('Abgelehnt – Claude schlägt Ersatz vor'); planView(); } catch (e) { toast(e.message); }
  });
  if ($('#thfrei')) $('#thfrei').onclick = async () => {
    try { await api('/api/themen', { method: 'POST', body: { aktion: 'freigeben', nrs: 'alle' } }); toast('Themenplan freigegeben'); planView(); } catch (e) { toast(e.message); }
  };
  $('#psave').onclick = async () => {
    const tage = [...main.querySelectorAll('.days input:checked')].map(x => +x.value);
    await api('/api/plan', { method: 'POST', body: { tage, uhrzeit: $('#uhr').value } }); toast('Plan gespeichert'); planView();
  };
}

// ---------- Einstellungen ----------
async function einstView() {
  const n = navId;
  setHeader('Einstellungen', false);
  const [yt, e] = await Promise.all([api('/api/youtube'), api('/api/einstellungen')]);
  if (!aktuell(n)) return;
  const ntfyUrl = e.ntfy ? 'https://ntfy.sh/' + e.ntfy : '';
  main.innerHTML = `
  <div class="card">
    <h3 style="font-size:19px;margin-bottom:8px">YouTube</h3>
    ${yt.abgelaufen ? `<p style="color:var(--rot)">⚠️ ${esc(yt.fehler)}</p>
      ${e.lokal ? '<button class="btn primary" id="verb">Neu verbinden</button>' : '<p class="hint">Am Mac neu verbinden.</p>'}` :
    yt.verbunden ? `<p>✅ Verbunden${yt.kanal ? ' mit <b>' + esc(yt.kanal) + '</b>' : ''}.</p>${yt.fehler ? `<p class="hint" style="color:var(--rot)">${esc(yt.fehler)}</p>` : ''}
      ${yt.ablauf ? `<p class="hint">Gültig bis <b>${fmtTermin(new Date(yt.ablauf * 1000).toISOString())}</b>. Google erlaubt im Testmodus nur 7 Tage; einen Tag vorher kommt eine Erinnerung aufs Handy.</p>` : '<p class="hint">Läuft nicht ab. Nur wenn Google den Zugang entzieht, kommt eine Nachricht aufs Handy.</p>'}
      ${e.lokal ? '<div class="row"><button class="btn primary" id="verb">Neu verbinden</button><button class="btn danger" id="trennen">Trennen</button></div>' : ''}` : e.lokal ? `
      <ol class="steps">
        <li>In der <a href="https://console.cloud.google.com/" target="_blank">Google Cloud Console</a> ein Projekt anlegen.</li>
        <li>Unter „APIs &amp; Dienste“ die <b>YouTube Data API v3</b> aktivieren.</li>
        <li>„OAuth-Zustimmungsbildschirm“ einrichten (Typ „Extern“) und dich selbst als <b>Testnutzer</b> eintragen.</li>
        <li>„Anmeldedaten“ → „OAuth-Client-ID“ → Typ <b>Desktop-App</b> → JSON herunterladen.</li>
        <li>Die Datei hier auswählen: <input type="file" id="cfile" accept=".json,application/json" style="margin-top:8px"></li>
        <li>${yt.client ? '<button class="btn primary" id="verb">Mit YouTube verbinden</button>' : '<span class="hint">Danach erscheint hier „Mit YouTube verbinden“.</span>'}</li>
      </ol>
      <p class="hint">Hinweis: Bis Google dein API-Projekt geprüft hat, bleiben hochgeladene Videos privat. Planen geht dann in YouTube Studio.</p>`
      : '<p class="hint">Die Verbindung einmalig am Mac einrichten.</p>'}
  </div>
  <div class="card">
    <h3 style="font-size:19px;margin-bottom:8px">Benachrichtigungen aufs Handy</h3>
    ${e.ntfy ? `
      <ol class="steps">
        <li>App <b>ntfy</b> installieren (<a href="https://apps.apple.com/app/ntfy/id1625396347" target="_blank">iPhone</a> · <a href="https://play.google.com/store/apps/details?id=io.heckel.ntfy" target="_blank">Android</a>).</li>
        <li>In ntfy auf <b>+</b> tippen und dieses Thema abonnieren:<br><span class="mono">${esc(e.ntfy)}</span></li>
        <li>Testen: <button class="btn" id="test" style="min-height:40px;padding:8px 14px">Test senden</button></li>
      </ol>
      <p class="hint">Das Thema ist wie ein Passwort: nicht weitergeben. Gesendet werden nur Titel, kurzer Text und Link.</p>
      ${e.lokal ? '<button class="btn danger" id="ntfyaus" style="margin-top:8px">Benachrichtigungen ausschalten</button>' : ''}` :
      e.lokal ? '<p>Du bekommst eine Nachricht, wenn ein Video zur Prüfung bereit ist, ein Upload fertig ist oder etwas schiefgeht.</p><button class="btn primary" id="ntfyan">Benachrichtigungen einrichten</button>'
      : '<p class="hint">Am Mac einrichten.</p>'}
  </div>
  <div class="card">
    <h3 style="font-size:19px;margin-bottom:8px">Zugriff vom Handy</h3>
    ${e.lokal ? `
      <label class="f label" for="pw">${e.passwortGesetzt ? 'Neues Passwort' : 'Passwort festlegen'} (mind. 8 Zeichen)</label>
      <input type="password" id="pw" autocomplete="new-password">
      <button class="btn" id="pwsave" style="margin-top:10px">${e.passwortGesetzt ? 'Passwort ändern' : 'Passwort speichern'}</button>
      ${e.netz ? `<p style="margin-top:14px">Im gleichen WLAN auf dem Handy öffnen:<br><span class="mono">${esc(e.handyUrl)}</span></p>
        <p class="hint">iPhone: in Safari öffnen → Teilen → „Zum Home-Bildschirm“.</p>`
        : `<p class="hint" style="margin-top:14px">${e.passwortGesetzt ? 'Passwort ist gesetzt. Die App jetzt mit Handy-Zugriff starten (siehe Anleitung).' : 'Erst Passwort setzen, dann die App mit Handy-Zugriff starten.'}</p>`}`
      : '<p>✅ Du bist vom Handy angemeldet.</p>'}
  </div>`;
  const cf = $('#cfile');
  if (cf) cf.onchange = async () => { try { await api('/api/youtube/client', { method: 'POST', body: await cf.files[0].text() }); toast('Client-Datei gespeichert'); einstView(); } catch (er) { toast(er.message); } };
  if ($('#verb')) $('#verb').onclick = async () => { const r = await api('/api/youtube/connect'); window.open(r.url, '_blank'); };
  if ($('#trennen')) $('#trennen').onclick = async () => { await api('/api/youtube/trennen', { method: 'POST' }); einstView(); };
  if ($('#ntfyan')) $('#ntfyan').onclick = async () => { await api('/api/einstellungen', { method: 'POST', body: { ntfyNeu: true } }); einstView(); };
  if ($('#ntfyaus')) $('#ntfyaus').onclick = async () => { await api('/api/einstellungen', { method: 'POST', body: { ntfyAus: true } }); einstView(); };
  if ($('#test')) $('#test').onclick = async () => { try { await api('/api/test-benachrichtigung', { method: 'POST' }); toast('Gesendet – schau aufs Handy'); } catch (er) { toast(er.message); } };
  if ($('#pwsave')) $('#pwsave').onclick = async () => { try { await api('/api/einstellungen', { method: 'POST', body: { passwort: $('#pw').value } }); toast('Passwort gespeichert'); einstView(); } catch (er) { toast(er.message); } };
}

route();
