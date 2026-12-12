const DIFFICULTY = {
  de: { label: 'Dễ', min: 11.1 },
  vua: { label: 'Vừa', min: 9.8, max: 11.1 },
  kho: { label: 'Khó', min: 9.0, max: 9.8 },
};
const CUMULATIVE = false; // true: Vừa includes Dễ, Khó includes everyone
const MIN_SCORE = null; // optional floor applied to every difficulty
const DEFAULT_DIFFICULTY = 'de';
const FIRST_SEASON = 2000;
const MAX_SEARCH_RESULTS = 8;
const STORAGE_KEY = 'charades.config';
const DATA_URL = 'data/players.json';

const $ = (id) => document.getElementById(id);

let data;
let config;
let session;

// ---- data and filtering ----

const SPECIAL_LETTERS = { 'ø': 'o', 'æ': 'ae', 'œ': 'oe', 'ß': 'ss', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ı': 'i' };

function normalize(text) {
  return text
    .toLowerCase()
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/[øæœßđðþłı]/g, (c) => SPECIAL_LETTERS[c]);
}

function seasonLabel(year) {
  return `${year}/${String((year + 1) % 100).padStart(2, '0')}`;
}

function inDifficulty(score, level) {
  const { min, max } = DIFFICULTY[level];
  if (MIN_SCORE !== null && score < MIN_SCORE) return false;
  if (min !== undefined && score < min) return false;
  if (!CUMULATIVE && max !== undefined && score >= max) return false;
  return true;
}

function playedInRange(player, leagues, from, to) {
  return leagues.some((code) => (player.t[code] || []).some((year) => year >= from && year <= to));
}

function buildDeck({ leagues, from, to, difficulty }) {
  return data.players.filter(
    (p) => inDifficulty(p.s, difficulty) && playedInRange(p, leagues, from, to),
  );
}

function searchPlayers(query) {
  const q = normalize(query.trim());
  if (!q) return [];
  const hits = data.players.filter((p) => p.key.includes(q));
  const startsWord = (p) => p.key.startsWith(q) || p.key.includes(` ${q}`);
  hits.sort((a, b) => startsWord(b) - startsWord(a) || b.s - a.s);
  return hits.slice(0, MAX_SEARCH_RESULTS);
}

async function loadData() {
  const response = await fetch(DATA_URL);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const json = await response.json();
  json.players.forEach((p) => { p.key = normalize(p.n); });
  json.lastSeason = Math.max(...json.players.flatMap((p) => Object.values(p.t).flat()));
  return json;
}

// ---- config ----

function defaultConfig() {
  return {
    leagues: Object.keys(data.leagues),
    from: FIRST_SEASON,
    to: data.lastSeason,
    difficulty: DEFAULT_DIFFICULTY,
  };
}

function clampYear(year, fallback) {
  const n = Number(year);
  return Number.isInteger(n) ? Math.min(Math.max(n, FIRST_SEASON), data.lastSeason) : fallback;
}

function sanitizeConfig(saved) {
  const base = defaultConfig();
  const leagues = (saved.leagues || []).filter((code) => code in data.leagues);
  const from = clampYear(saved.from, base.from);
  const to = clampYear(saved.to, base.to);
  return {
    leagues: leagues.length ? leagues : base.leagues,
    from: Math.min(from, to),
    to: Math.max(from, to),
    difficulty: saved.difficulty in DIFFICULTY ? saved.difficulty : base.difficulty,
  };
}

function loadConfig() {
  try {
    return sanitizeConfig(JSON.parse(localStorage.getItem(STORAGE_KEY)) || {});
  } catch {
    return defaultConfig();
  }
}

function saveConfig() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
  } catch {
    // storage unavailable (private mode); config just won't persist
  }
}

// ---- session ----

function createSession(deck, firstPlayer) {
  const pool = [...deck];
  if (firstPlayer && !pool.includes(firstPlayer)) pool.push(firstPlayer);
  return { pool, current: firstPlayer, drawn: new Set(firstPlayer ? [firstPlayer.id] : []) };
}

function shuffle(s) {
  let remaining = s.pool.filter((p) => !s.drawn.has(p.id));
  if (!remaining.length) {
    s.drawn.clear();
    remaining = s.pool.length > 1 ? s.pool.filter((p) => p !== s.current) : s.pool;
  }
  s.current = remaining[Math.floor(Math.random() * remaining.length)];
  s.drawn.add(s.current.id);
}

// ---- rendering ----

function showScreen(name) {
  $('config').hidden = name !== 'config';
  $('play').hidden = name !== 'play';
}

function renderLeagues() {
  $('leagues').replaceChildren(...Object.entries(data.leagues).map(([code, name]) => {
    const input = Object.assign(document.createElement('input'), {
      type: 'checkbox', value: code, checked: config.leagues.includes(code),
    });
    const label = document.createElement('label');
    label.append(input, name);
    return label;
  }));
}

function renderSeasonOptions(select, value) {
  const options = [];
  for (let year = FIRST_SEASON; year <= data.lastSeason; year += 1) {
    options.push(new Option(seasonLabel(year), year));
  }
  select.replaceChildren(...options);
  select.value = value;
}

function renderDifficulty() {
  $('difficulty').replaceChildren(...Object.entries(DIFFICULTY).map(([key, { label }]) => {
    const input = Object.assign(document.createElement('input'), {
      type: 'radio', name: 'difficulty', value: key, checked: key === config.difficulty,
    });
    const text = document.createElement('span');
    text.textContent = label;
    const wrapper = document.createElement('label');
    wrapper.append(input, text);
    return wrapper;
  }));
}

function renderCount() {
  const size = buildDeck(config).length;
  $('count').textContent = `Bộ bài: ${size} cầu thủ`;
  $('start').disabled = size === 0;
}

function renderConfig() {
  renderLeagues();
  renderSeasonOptions($('season-from'), config.from);
  renderSeasonOptions($('season-to'), config.to);
  renderDifficulty();
  renderCount();
}

function renderResults() {
  const items = searchPlayers($('search').value).map((player) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = player.n;
    button.addEventListener('click', () => startSession(player));
    const li = document.createElement('li');
    li.append(button);
    return li;
  });
  $('results').replaceChildren(...items);
}

function renderPlay() {
  $('name').textContent = session.current.n;
}

// ---- actions ----

function startSession(firstPlayer) {
  session = createSession(buildDeck(config), firstPlayer);
  if (!firstPlayer) shuffle(session);
  showScreen('play');
  renderPlay();
  window.scrollTo(0, 0);
}

function backToConfig() {
  $('search').value = '';
  renderResults();
  renderCount();
  showScreen('config');
}

function readConfigFromForm() {
  const leagues = [...$('leagues').querySelectorAll('input:checked')].map((i) => i.value);
  const from = Number($('season-from').value);
  const to = Number($('season-to').value);
  config = {
    leagues,
    from: Math.min(from, to),
    to: Math.max(from, to),
    difficulty: document.querySelector('input[name="difficulty"]:checked').value,
  };
}

function onConfigChange(event) {
  if (event.target.closest('#leagues') && !$('leagues').querySelector('input:checked')) {
    event.target.checked = true;
  }
  readConfigFromForm();
  $('season-from').value = config.from;
  $('season-to').value = config.to;
  saveConfig();
  renderCount();
}

function bindEvents() {
  for (const id of ['leagues', 'season-from', 'season-to', 'difficulty']) {
    $(id).addEventListener('change', onConfigChange);
  }
  $('start').addEventListener('click', () => startSession(null));
  $('search').addEventListener('input', renderResults);
  $('back-config').addEventListener('click', backToConfig);
  $('shuffle').addEventListener('click', () => { shuffle(session); renderPlay(); });
}

async function init() {
  try {
    data = await loadData();
  } catch {
    const error = $('error');
    error.textContent = 'Không tải được dữ liệu cầu thủ. Hãy kiểm tra mạng rồi tải lại trang.';
    error.hidden = false;
    return;
  }
  config = loadConfig();
  renderConfig();
  bindEvents();
  showScreen('config');
}

init();
