const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
const page = document.body.dataset.page;
const byId = id => document.getElementById(id);
const ARGENTINA_TIME_ZONE = 'America/Argentina/Salta';
const argentinaDateTime = new Intl.DateTimeFormat('es-AR', {
  timeZone: ARGENTINA_TIME_ZONE,
  day: '2-digit', month: '2-digit', year: 'numeric',
  hour: '2-digit', minute: '2-digit', second: '2-digit',
  hourCycle: 'h23'
});
const asUtcDate = value => {
  if (value instanceof Date) return value;
  let timestamp = String(value || '');
  if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?$/.test(timestamp)) timestamp += 'Z';
  return value ? new Date(timestamp) : new Date();
};
const formatTime = value => {
  const date = asUtcDate(value);
  if (Number.isNaN(date.getTime())) return String(value || '—');
  const parts = Object.fromEntries(argentinaDateTime.formatToParts(date).map(part => [part.type, part.value]));
  return `${parts.day}/${parts.month}/${parts.year} ${parts.hour}:${parts.minute}:${parts.second} ART`;
};

document.querySelectorAll('[data-clock]').forEach(clock => {
  const tick = () => { clock.textContent = formatTime(); };
  tick();
  setInterval(tick, 1000);
});
const lastDetectionLabel = document.querySelector('#metric-last-detection + small');
if (lastDetectionLabel) lastDetectionLabel.textContent = 'ART TIMESTAMP';

function addLine(container, kind, label, text) {
  if (!container) return;
  const line = document.createElement('p');
  line.className = `line ${kind.toLowerCase()}`;
  const marker = document.createElement('b');
  marker.textContent = `[${label}] `;
  line.append(marker, document.createTextNode(text));
  container.appendChild(line);
  container.scrollTop = container.scrollHeight;
}

const pipelineNames = ['Simulation Request', 'Flask Backend', 'Security Event', 'MySQL', 'Detection Engine', 'SOC Alert'];
function renderPipeline(active = -1, status = 'pending') {
  const pipeline = byId('pipeline');
  if (!pipeline) return;
  pipeline.replaceChildren();
  pipelineNames.forEach((name, index) => {
    const step = document.createElement('div');
    let state = index < active ? 'completed' : index === active ? 'running' : 'pending';
    if (status === 'detected' && index <= active) state = index === active ? 'detected' : 'completed';
    if (status === 'failed' && index === active) state = 'failed';
    step.className = `pipeline-step ${state}`;
    const small = document.createElement('small');
    small.textContent = state.toUpperCase();
    const strong = document.createElement('strong');
    strong.textContent = name;
    step.append(small, strong);
    pipeline.appendChild(step);
  });
}
renderPipeline();

async function runSimulation(button) {
  document.querySelectorAll('.simulate').forEach(item => { item.disabled = true; });
  const terminal = byId('simulation-terminal');
  terminal.replaceChildren();
  const kind = button.dataset.simulation;
  addLine(terminal, 'info', 'COMMAND', `simulate ${kind} (controlled)`);
  addLine(terminal, 'info', 'INFO', 'Scenario request initialized');
  byId('run-id').textContent = 'CREATING';
  byId('run-status').textContent = 'RUNNING';
  byId('run-status').className = 'state running';
  renderPipeline(1);
  try {
    const response = await fetch(`/api/simulations/${encodeURIComponent(kind)}`, {
      method: 'POST', headers: {'X-CSRFToken': csrf, Accept: 'application/json'}
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Simulation failed');
    byId('run-id').textContent = `RUN #${data.simulation_id}`;
    (data.trace || []).forEach(item => addLine(terminal, item.startsWith('AUTH_') ? 'event' : 'info', item.startsWith('AUTH_') ? 'EVENT' : 'INFO', item));
    addLine(terminal, 'ok', 'OK', 'Telemetry persisted in MySQL');
    if (data.alert) {
      addLine(terminal, 'info', 'INFO', `Internal rule evaluated: ${data.alert.rule}`);
      addLine(terminal, 'ok', 'OK', `Evidence-backed alert created: ${data.alert.title}`);
    }
    byId('run-status').textContent = data.status;
    byId('run-status').className = `state ${data.status.toLowerCase()}`;
    byId('pipeline-message').textContent = data.alert ? 'Detection completed. The SOC console receives persisted evidence over SSE.' : 'Telemetry completed without a rule match.';
    renderPipeline(data.alert ? 5 : 4, data.alert ? 'detected' : 'completed');
  } catch (error) {
    addLine(terminal, 'alert', 'ERROR', error.message);
    byId('run-status').textContent = 'FAILED';
    byId('run-status').className = 'state failed';
    renderPipeline(1, 'failed');
  } finally {
    document.querySelectorAll('.simulate').forEach(item => { item.disabled = false; });
  }
}
document.querySelectorAll('.simulate').forEach(button => button.addEventListener('click', () => runSimulation(button)));

const BASELINE_KEY = 'cloudready.soc.baseline';
let alertsById = new Map();
let eventCount = 0;
let currentBaseline = 0;
let eventSource = null;
let historicalMode = false;

function safeStoredBaseline() {
  const value = Number.parseInt(sessionStorage.getItem(BASELINE_KEY) || '', 10);
  return Number.isSafeInteger(value) && value >= 0 ? value : null;
}

function setBaseline(value) {
  currentBaseline = Number.isSafeInteger(value) && value >= 0 ? value : 0;
  sessionStorage.setItem(BASELINE_KEY, String(currentBaseline));
  if (byId('baseline-value')) byId('baseline-value').textContent = `EVENT #${currentBaseline}`;
}

function makeField(label, value) {
  const div = document.createElement('div');
  const dt = document.createElement('dt');
  const dd = document.createElement('dd');
  dt.textContent = label;
  dd.textContent = value ?? '—';
  div.append(dt, dd);
  return div;
}

function investigationSection(title) {
  const section = document.createElement('section');
  section.className = 'investigation-section';
  const heading = document.createElement('h3');
  heading.textContent = title;
  section.appendChild(heading);
  return section;
}

function openAlert(alert) {
  const drawer = byId('investigation');
  const body = byId('investigation-body');
  byId('investigation-title').textContent = alert.title;
  body.replaceChildren();
  const summary = investigationSection('ALERT SUMMARY');
  const grid = document.createElement('dl');
  grid.className = 'summary-grid';
  [['Title', alert.title], ['Severity', alert.severity], ['Status', alert.status], ['Rule', alert.rule], ['Simulation ID', alert.simulation_id], ['Timestamp', formatTime(alert.timestamp)], ['Target', alert.target], ['Detection source', alert.detection_source]].forEach(item => grid.appendChild(makeField(...item)));
  summary.appendChild(grid);
  body.appendChild(summary);
  const evidence = investigationSection('EVIDENCE');
  (alert.evidence || []).forEach(item => {
    const row = document.createElement('div');
    row.className = 'evidence-row';
    row.textContent = `#${item.id} · ${formatTime(item.created_at)} · ${item.message}`;
    evidence.appendChild(row);
  });
  body.appendChild(evidence);
  const logic = investigationSection('DETECTION LOGIC');
  const box = document.createElement('p');
  box.className = 'logic-box';
  box.textContent = alert.logic;
  logic.appendChild(box);
  body.appendChild(logic);
  const response = investigationSection('RECOMMENDED RESPONSE');
  const list = document.createElement('ol');
  list.className = 'playbook';
  (alert.recommendations || []).forEach(action => {
    const item = document.createElement('li');
    item.textContent = action;
    list.appendChild(item);
  });
  response.appendChild(list);
  body.appendChild(response);
  drawer.classList.remove('hidden');
  byId('drawer-backdrop').classList.remove('hidden');
}

function closeDrawer() {
  byId('investigation')?.classList.add('hidden');
  byId('drawer-backdrop')?.classList.add('hidden');
}
byId('close-drawer')?.addEventListener('click', closeDrawer);
byId('drawer-backdrop')?.addEventListener('click', closeDrawer);

function alertCard(alert) {
  const card = document.createElement('article');
  card.className = `alert-card ${alert.severity.toLowerCase()}`;
  const header = document.createElement('header');
  const severity = document.createElement('span');
  severity.className = `severity ${alert.severity.toLowerCase()}`;
  severity.textContent = alert.severity;
  const status = document.createElement('span');
  status.className = 'state';
  status.textContent = alert.status;
  header.append(severity, status);
  const title = document.createElement('h3');
  title.textContent = alert.title;
  const button = document.createElement('button');
  button.className = 'button';
  button.textContent = 'Investigate →';
  button.addEventListener('click', () => openAlert(alert));
  card.append(header, title, button);
  return card;
}

function renderAlerts() {
  const list = byId('alerts-list');
  list.replaceChildren();
  const alerts = [...alertsById.values()].sort((a, b) => b.id - a.id);
  if (!alerts.length) {
    const empty = document.createElement('div');
    empty.className = 'empty';
    empty.textContent = historicalMode ? 'No persisted alerts available.' : 'No alerts in this live session.';
    list.appendChild(empty);
    return;
  }
  alerts.forEach(alert => list.appendChild(alertCard(alert)));
}

function updateMetrics() {
  const alerts = [...alertsById.values()];
  byId('metric-events').textContent = eventCount;
  byId('metric-alerts').textContent = alerts.length;
  const high = alerts.filter(alert => alert.severity === 'HIGH').length;
  const medium = alerts.filter(alert => alert.severity === 'MEDIUM').length;
  byId('severity-summary').textContent = `HIGH ${high} · MEDIUM ${medium}`;
  byId('metric-last-detection').textContent = alerts.length ? formatTime(alerts.sort((a, b) => b.id - a.id)[0].timestamp) : '—';
}

function emptyLiveView() {
  alertsById.clear();
  eventCount = 0;
  const stream = byId('soc-stream');
  stream.replaceChildren();
  const waiting = document.createElement('p');
  waiting.className = 'line dim';
  waiting.textContent = 'Waiting for security telemetry...';
  stream.appendChild(waiting);
  renderAlerts();
  updateMetrics();
  byId('history-panel').classList.add('hidden');
  byId('view-mode').textContent = 'LIVE SESSION';
  byId('history-status').textContent = 'Historical data hidden';
  byId('show-history').textContent = 'Show historical events';
  document.body.classList.remove('history-mode');
  historicalMode = false;
}

function connectSse() {
  if (eventSource) eventSource.close();
  const live = byId('live-indicator');
  eventSource = new EventSource(`/api/soc/stream?after=${encodeURIComponent(currentBaseline)}`);
  eventSource.onopen = () => {
    live.className = 'live-badge connected';
    live.textContent = '● LIVE';
  };
  eventSource.onerror = () => {
    live.className = 'live-badge reconnecting';
    live.textContent = '● RECONNECTING';
  };
  eventSource.addEventListener('security-event', event => {
    const payload = JSON.parse(event.data);
    if (payload.event_id <= currentBaseline) return;
    eventCount += 1;
    payload.timeline.forEach(item => addLine(byId('soc-stream'), item.kind, item.label, `${formatTime(item.timestamp)}  ${item.event_type}`));
    if (payload.alert) alertsById.set(String(payload.alert.id), payload.alert);
    renderAlerts();
    updateMetrics();
  });
}

async function fetchCurrentBaseline() {
  const response = await fetch('/api/soc/baseline', {headers: {Accept: 'application/json'}});
  const data = await response.json();
  if (!response.ok || !Number.isSafeInteger(data.baseline)) throw new Error(data.error || 'Baseline unavailable');
  return data.baseline;
}

async function resetLiveSession() {
  const button = byId('reset-soc');
  button.disabled = true;
  try {
    setBaseline(await fetchCurrentBaseline());
    emptyLiveView();
    connectSse();
  } catch (_) {
    addLine(byId('soc-stream'), 'alert', 'ERROR', 'Unable to establish the live-session baseline.');
  } finally {
    button.disabled = false;
  }
}

function renderHistoricalRuns(runs) {
  const body = byId('runs-body');
  body.replaceChildren();
  runs.forEach(run => {
    const row = document.createElement('tr');
    [run.id, run.simulation_type, run.status, formatTime(run.started_at), run.completed_at ? formatTime(run.completed_at) : '—'].forEach(value => {
      const cell = document.createElement('td');
      cell.textContent = value;
      row.appendChild(cell);
    });
    body.appendChild(row);
  });
}

async function toggleHistory() {
  if (historicalMode) {
    emptyLiveView();
    connectSse();
    return;
  }
  const response = await fetch('/api/soc/feed', {headers: {Accept: 'application/json'}});
  const data = await response.json();
  if (!response.ok) return;
  if (eventSource) eventSource.close();
  historicalMode = true;
  alertsById = new Map(data.alerts.map(alert => [String(alert.id), alert]));
  eventCount = data.events.length;
  renderAlerts();
  updateMetrics();
  renderHistoricalRuns(data.runs);
  byId('history-panel').classList.remove('hidden');
  byId('view-mode').textContent = 'HISTORICAL VIEW';
  byId('history-status').textContent = 'Persisted data visible · read only';
  byId('show-history').textContent = 'Return to live session';
  document.body.classList.add('history-mode');
}

async function initializeSoc() {
  if (page !== 'soc') return;
  const stored = safeStoredBaseline();
  try {
    setBaseline(stored === null ? await fetchCurrentBaseline() : stored);
    emptyLiveView();
    connectSse();
  } catch (_) {
    byId('live-indicator').textContent = 'BASELINE ERROR';
  }
}

byId('reset-soc')?.addEventListener('click', resetLiveSession);
byId('show-history')?.addEventListener('click', toggleHistory);
initializeSoc();
