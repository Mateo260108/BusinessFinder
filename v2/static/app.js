const PHASES = [
  "generalized_concentration",
  "local_dispersion_in_concentrated_area",
  "local_concentration_in_dispersed_area",
  "generalized_dispersion",
];
const DEFAULT_COUNTRY = { en: "United Kingdom", es: "Spain", fr: "France", it: "Italy", de: "Germany" };

const state = {
  lang: "en",
  countries: [],
  sectors: [],
  selectedSectors: new Map(),
  pois: [],
  selectedPois: new Map(),
  order: "relevance",
  areaResults: [],
  area: null,
  words: { include: [], exclude: [] },
  job: null,
  lastStatus: null,
  result: null,
  relevance: "everything",
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function t(key, vars = {}) {
  const dict = I18N[state.lang] || I18N.en;
  let value = dict[key] ?? I18N.en[key] ?? key;
  if (typeof value === "string") {
    for (const [k, v] of Object.entries(vars)) value = value.replaceAll(`{${k}}`, v);
  }
  return value;
}

function escapeHtml(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

function normalize(text) {
  return String(text || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

function areaType(type) {
  const idx = LANG_ORDER.indexOf(state.lang);
  return (AREA_TYPES[type] && AREA_TYPES[type][idx]) || type;
}

function formatSize(bytes) {
  const locale = state.lang === "en" ? "en-GB" : state.lang;
  const fmt = (n) => n.toLocaleString(locale, { maximumFractionDigits: 1 });
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${fmt(bytes / 1024)} KB`;
  return `${fmt(bytes / 1024 / 1024)} MB`;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  if (!response.ok) {
    let detail = "unexpected";
    try { detail = (await response.json()).detail || detail; } catch {}
    throw new Error(detail);
  }
  return response.json();
}

/* ---------- Language ---------- */

function applyI18n() {
  document.documentElement.lang = state.lang;
  $$("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
  $$("[data-i18n-html]").forEach((el) => (el.innerHTML = t(el.dataset.i18nHtml)));
  $$("[data-i18n-placeholder]").forEach((el) => (el.placeholder = t(el.dataset.i18nPlaceholder)));
  $$("[data-i18n-aria]").forEach((el) => el.setAttribute("aria-label", t(el.dataset.i18nAria)));
  $("#langCurrent").textContent = state.lang.toUpperCase();
  renderLangMenu();
  renderCountryOptions();
  renderPhaseOptions();
  renderAreaResults();
  renderSectorChips();
  renderSectorResults();
  renderSummary();
  if (state.lastStatus) renderProgress(state.lastStatus);
  if (state.result) renderResults();
}

function renderLangMenu() {
  $("#langMenu").innerHTML = LANG_ORDER.map(
    (code) => `<li role="option" data-lang="${code}" aria-selected="${code === state.lang}">${I18N[code]["lang.name"]}</li>`
  ).join("");
}

async function setLang(code) {
  state.lang = code;
  localStorage.setItem("bf-lang", code);
  await Promise.all([loadSectors(), loadPois()]);
  applyI18n();
  renderPoiChips();
  if ($("#poiInput").value || document.activeElement === $("#poiInput")) renderPoiResults(false);
}

function setupLangPicker() {
  const button = $("#langButton");
  const menu = $("#langMenu");
  const close = () => { menu.classList.remove("open"); button.setAttribute("aria-expanded", "false"); };
  button.addEventListener("click", (e) => {
    e.stopPropagation();
    const open = !menu.classList.contains("open");
    menu.classList.toggle("open", open);
    button.setAttribute("aria-expanded", String(open));
  });
  menu.addEventListener("click", (e) => {
    const li = e.target.closest("li[data-lang]");
    if (li) { setLang(li.dataset.lang); close(); }
  });
  document.addEventListener("click", close);
}

/* ---------- Country & area ---------- */

async function loadCountries() {
  state.countries = await api("/api/countries");
  const select = $("#country");
  renderCountryOptions();
  const preferred = DEFAULT_COUNTRY[state.lang];
  if (state.countries.some((c) => c.name === preferred)) select.value = preferred;
  select.addEventListener("change", () => {
    state.area = null;
    state.areaResults = [];
    $("#areaInput").value = "";
    $("#areaNotice").hidden = true;
    renderAreaResults();
    renderSummary();
  });
}

function countryLabel(country) {
  try {
    return new Intl.DisplayNames([state.lang], { type: "region" }).of(country.iso) || country.name;
  } catch {
    return country.name;
  }
}

function renderCountryOptions() {
  const select = $("#country");
  const current = select.value;
  const sorted = [...state.countries].sort((a, b) => countryLabel(a).localeCompare(countryLabel(b), state.lang));
  select.innerHTML = sorted.map((c) => `<option value="${escapeHtml(c.name)}">${escapeHtml(countryLabel(c))}</option>`).join("");
  if (current) select.value = current;
}

function setupArea() {
  const toggle = $("#areaToggle");
  const panel = $("#areaPanel");
  toggle.addEventListener("change", () => {
    panel.classList.toggle("open", toggle.checked);
    if (toggle.checked) setTimeout(() => $("#areaInput").focus(), 250);
    renderSummary();
  });

  $("#areaInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      searchAreas(e.target.value.trim());
    }
  });

  $("#areaResults").addEventListener("click", (e) => {
    const li = e.target.closest("li[data-index]");
    if (!li) return;
    state.area = state.areaResults[Number(li.dataset.index)];
    renderAreaResults();
    renderSummary();
  });
}

let areaMessageTimer = null;

function startRotatingMessages(target, messages) {
  let i = 0;
  target.textContent = messages[0];
  clearInterval(areaMessageTimer);
  areaMessageTimer = setInterval(() => {
    i = Math.min(i + 1, messages.length - 1);
    target.classList.add("fade");
    setTimeout(() => { target.textContent = messages[i]; target.classList.remove("fade"); }, 300);
  }, 2600);
}

async function searchAreas(query) {
  if (!query) return;
  const loader = $("#areaLoader");
  const notice = $("#areaNotice");
  state.area = null;
  state.areaResults = [];
  renderAreaResults();
  renderSummary();
  notice.hidden = true;
  loader.hidden = false;
  startRotatingMessages($("#areaLoaderText"), t("area.loading"));

  try {
    state.areaResults = await api("/api/areas", {
      method: "POST",
      body: { country: $("#country").value, query, lang: state.lang },
    });
    if (!state.areaResults.length) {
      notice.textContent = t("area.none");
      notice.hidden = false;
    }
  } catch {
    notice.textContent = t("area.error");
    notice.hidden = false;
  } finally {
    clearInterval(areaMessageTimer);
    loader.hidden = true;
    renderAreaResults();
  }
}

function renderAreaResults() {
  const list = $("#areaResults");
  list.innerHTML = state.areaResults.map((r, i) => `
    <li data-index="${i}" class="${state.area && state.area.area_id === r.area_id ? "selected" : ""}" style="animation-delay:${Math.min(i, 12) * 35}ms">
      <div><div class="result-main">${escapeHtml(r.display_name)}</div><div class="result-sub">${escapeHtml(areaType(r.type))}</div></div>
    </li>`).join("");
}

/* ---------- Sectors ---------- */

async function loadSectors() {
  state.sectors = await api(`/api/sectors?lang=${state.lang}`);
  const byTag = new Map(state.sectors.map((s) => [s.tag, s]));
  for (const tag of state.selectedSectors.keys()) state.selectedSectors.set(tag, byTag.get(tag));
  state.sectors.forEach((s) => (s.search = normalize(s.name)));
}

let sectorActive = -1;
let sectorMatches = [];

function setupSectors() {
  const input = $("#sectorInput");
  input.addEventListener("input", () => { sectorActive = -1; renderSectorResults(); });
  input.addEventListener("keydown", (e) => {
    if (!sectorMatches.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const step = e.key === "ArrowDown" ? 1 : -1;
      sectorActive = (sectorActive + step + sectorMatches.length) % sectorMatches.length;
      renderSectorResults(false);
    } else if (e.key === "Enter") {
      e.preventDefault();
      toggleSector(sectorMatches[Math.max(sectorActive, 0)].tag);
    }
  });
  $("#sectorResults").addEventListener("click", (e) => {
    const li = e.target.closest("li[data-tag]");
    if (li) toggleSector(li.dataset.tag);
  });
  $("#sectorChips").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-tag]");
    if (btn) toggleSector(btn.dataset.tag);
  });
}

function toggleSector(tag) {
  if (state.selectedSectors.has(tag)) state.selectedSectors.delete(tag);
  else state.selectedSectors.set(tag, state.sectors.find((s) => s.tag === tag));
  renderSectorChips();
  renderSectorResults(false);
  renderSummary();
}

function matchSectors(query) {
  const q = normalize(query.trim());
  if (!q) return [];
  const scored = [];
  for (const s of state.sectors) {
    let score = -1;
    if (s.search.startsWith(q)) score = 0;
    else if (s.search.split(/[\s\/\-()]+/).some((w) => w.startsWith(q))) score = 1;
    else if (q.length > 2 && s.search.includes(q)) score = 2;
    if (score >= 0) scored.push([score, s]);
  }
  scored.sort((a, b) => a[0] - b[0] || a[1].name.localeCompare(b[1].name, state.lang));
  return scored.slice(0, 30).map(([, s]) => s);
}

function highlight(name, query) {
  const q = normalize(query.trim());
  const idx = normalize(name).indexOf(q);
  if (!q || idx < 0) return escapeHtml(name);
  return escapeHtml(name.slice(0, idx)) + "<mark>" + escapeHtml(name.slice(idx, idx + q.length)) + "</mark>" + escapeHtml(name.slice(idx + q.length));
}

function renderSectorResults(animate = true) {
  const query = $("#sectorInput").value;
  sectorMatches = matchSectors(query);
  $("#sectorNotice").hidden = !(query.trim() && !sectorMatches.length);
  $("#sectorResults").innerHTML = sectorMatches.map((s, i) => `
    <li data-tag="${s.tag}" class="${state.selectedSectors.has(s.tag) ? "selected" : ""} ${i === sectorActive ? "active" : ""}"
        style="${animate ? `animation-delay:${Math.min(i, 12) * 25}ms` : "animation:none;opacity:1;transform:none"}">
      <div><div class="result-main">${highlight(s.name, query)}</div><div class="result-sub">${escapeHtml(s.field)} → ${escapeHtml(s.activity)}</div></div>
    </li>`).join("");
}

function renderSectorChips() {
  const sectors = [...state.selectedSectors.values()].filter(Boolean);
  $("#sectorChipsBlock").hidden = !sectors.length;
  $("#sectorChips").innerHTML = sectors.map(
    (s) => `<span class="chip">${escapeHtml(s.name)}<button type="button" data-tag="${s.tag}" aria-label="remove">×</button></span>`
  ).join("");
}

/* ---------- Places to be near ---------- */

async function loadPois() {
  state.pois = await api(`/api/pois?lang=${state.lang}`);
  const byKey = new Map(state.pois.map((p) => [p.key, p]));
  for (const key of state.selectedPois.keys()) state.selectedPois.set(key, byKey.get(key));
  state.pois.forEach((p) => (p.search = normalize(p.name)));
}

let poiActive = -1;
let poiMatches = [];

function setupPois() {
  const toggle = $("#poiToggle");
  const input = $("#poiInput");
  toggle.addEventListener("change", () => {
    $("#poiPanel").classList.toggle("open", toggle.checked);
    if (toggle.checked) setTimeout(() => input.focus(), 250);
    renderSummary();
  });
  input.addEventListener("focus", () => renderPoiResults());
  input.addEventListener("input", () => { poiActive = -1; renderPoiResults(); });
  input.addEventListener("keydown", (e) => {
    if (!poiMatches.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const step = e.key === "ArrowDown" ? 1 : -1;
      poiActive = (poiActive + step + poiMatches.length) % poiMatches.length;
      renderPoiResults(false);
    } else if (e.key === "Enter") {
      e.preventDefault();
      togglePoi(poiMatches[Math.max(poiActive, 0)].key);
    }
  });
  $("#poiResults").addEventListener("click", (e) => {
    const li = e.target.closest("li[data-key]");
    if (li) togglePoi(li.dataset.key);
  });
  $("#poiChips").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-key]");
    if (btn) togglePoi(btn.dataset.key);
  });
}

function togglePoi(key) {
  if (state.selectedPois.has(key)) state.selectedPois.delete(key);
  else state.selectedPois.set(key, state.pois.find((p) => p.key === key));
  renderPoiChips();
  renderPoiResults(false);
  renderSummary();
}

function matchPois(query) {
  const q = normalize(query.trim());
  if (!q) return state.pois.slice();
  return state.pois.filter(
    (p) => p.search.startsWith(q) || p.search.split(/[\s\/\-()]+/).some((w) => w.startsWith(q)) || (q.length > 2 && p.search.includes(q))
  );
}

function renderPoiResults(animate = true) {
  const query = $("#poiInput").value;
  poiMatches = matchPois(query);
  $("#poiNotice").hidden = !(query.trim() && !poiMatches.length);
  $("#poiResults").innerHTML = poiMatches.map((p, i) => `
    <li data-key="${p.key}" class="${state.selectedPois.has(p.key) ? "selected" : ""} ${i === poiActive ? "active" : ""}"
        style="${animate ? `animation-delay:${Math.min(i, 12) * 25}ms` : "animation:none;opacity:1;transform:none"}">
      <div><div class="result-main">${highlight(p.name, query)}</div><div class="result-sub">${escapeHtml(p.field)} → ${escapeHtml(p.activity)}</div></div>
    </li>`).join("");
}

function renderPoiChips() {
  const pois = [...state.selectedPois.values()].filter(Boolean);
  $("#poiChipsBlock").hidden = !pois.length;
  $("#poiChips").innerHTML = pois.map(
    (p) => `<span class="chip">${escapeHtml(p.name)}<button type="button" data-key="${p.key}" aria-label="remove">×</button></span>`
  ).join("");
}

function selectedPoiKeys() {
  return $("#poiToggle").checked ? [...state.selectedPois.keys()] : [];
}

function acceptableDistance(decayKm) {
  const km = decayKm * Math.sqrt(2 * Math.log(2));
  return `${km.toLocaleString(state.lang, { maximumFractionDigits: 1 })} km`;
}

/* ---------- Words ---------- */

function setupWords() {
  $$("[data-words]").forEach((card) => {
    const kind = card.dataset.words;
    const form = $(".word-form", card);
    const input = $("input", form);
    const chips = $(".chips", card);
    const render = () => {
      chips.innerHTML = state.words[kind].map(
        (w, i) => `<span class="chip">${escapeHtml(w)}<button type="button" data-i="${i}" aria-label="remove">×</button></span>`
      ).join("");
    };
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      for (const raw of input.value.split(",")) {
        const word = raw.trim();
        if (word && !state.words[kind].some((w) => w.toLowerCase() === word.toLowerCase())) state.words[kind].push(word);
      }
      input.value = "";
      render();
    });
    chips.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-i]");
      if (btn) { state.words[kind].splice(Number(btn.dataset.i), 1); render(); }
    });
  });
}

/* ---------- Columns ---------- */

function renderPhaseOptions() {
  const current = $("input[name=phase]:checked")?.value || PHASES[0];
  $("#phaseOptions").innerHTML = PHASES.map((p) => `
    <label class="check radio">
      <input type="radio" name="phase" value="${p}" ${p === current ? "checked" : ""}>
      <span class="check-box"></span>
      <span class="check-text">${escapeHtml(t(`phase.${p}`))}<small>${escapeHtml(t(`phase.${p}.desc`))}</small></span>
    </label>`).join("");
}

function setupColumns() {
  $$(".group").forEach((group) => {
    $(".chevron-button", group).addEventListener("click", () => {
      const open = !group.classList.contains("open");
      group.classList.toggle("open", open);
      $(".chevron-button", group).setAttribute("aria-expanded", String(open));
    });
  });

  const socialAll = $("#socialAll");
  const socials = $$("input.social");
  const syncSocial = () => {
    const checked = socials.filter((c) => c.checked).length;
    socialAll.checked = checked === socials.length;
    socialAll.indeterminate = checked > 0 && checked < socials.length;
  };
  socialAll.addEventListener("change", () => {
    socials.forEach((c) => (c.checked = socialAll.checked));
    $("#socialGroup").classList.add("open");
  });
  socials.forEach((c) => c.addEventListener("change", syncSocial));

  const phaseToggle = $("#phaseToggle");
  phaseToggle.addEventListener("change", () => {
    $("#phaseGroup").classList.toggle("open", phaseToggle.checked);
  });
  $("#phaseOptions").addEventListener("change", () => {
    phaseToggle.checked = true;
  });
}

function selectedColumns() {
  return $$("input[name=col]:checked").map((c) => c.value);
}

function selectedPhase() {
  return $("#phaseToggle").checked ? $("input[name=phase]:checked")?.value || PHASES[0] : null;
}

/* ---------- Summary & run ---------- */

function renderSummary() {
  const country = $("#country").selectedOptions[0]?.textContent || "";
  let where = country;
  if ($("#areaToggle").checked && state.area) where = `${state.area.display_name}, ${country}`;
  const nearby = selectedPoiKeys().map((k) => state.selectedPois.get(k)?.name).filter(Boolean);
  if (nearby.length) where = `${where} · ${t("summary.near", { list: nearby.join(", ") })}`;
  $("#summaryWhere").textContent = where || "—";
  const sectors = [...state.selectedSectors.values()].filter(Boolean).map((s) => s.name);
  $("#summaryWhat").textContent = sectors.length ? sectors.join(", ") : "—";
}

function validate() {
  if (!state.selectedSectors.size) return t("validate.sector");
  if ($("#areaToggle").checked && !state.area) return t("validate.area");
  if ($("#poiToggle").checked && !state.selectedPois.size) return t("validate.poi");
  return null;
}

let pollTimer = null;

async function startSearch() {
  const problem = validate();
  const notice = $("#runNotice");
  if (problem) {
    notice.textContent = problem;
    notice.hidden = false;
    return;
  }
  notice.hidden = true;
  $("#errorBlock").hidden = true;
  $("#results").hidden = true;
  state.result = null;
  state.lastStatus = { stage: "queued", progress: 0, info: {} };

  const body = {
    lang: state.lang,
    country: $("#country").value,
    area: $("#areaToggle").checked && state.area ? state.area : null,
    sectors: [...state.selectedSectors.keys()],
    include: state.words.include,
    exclude: state.words.exclude,
    columns: selectedColumns(),
    phase: selectedPhase(),
    pois: selectedPoiKeys(),
  };
  state.searchPois = body.pois.map((k) => state.selectedPois.get(k)).filter(Boolean);

  $("#runButton").hidden = true;
  $("#progress").hidden = false;
  renderProgress(state.lastStatus);

  try {
    const { job_id } = await api("/api/search", { method: "POST", body });
    state.job = job_id;
    pollJob();
  } catch (e) {
    showError(e.message === "busy" ? "busy" : "network");
  }
}

async function pollJob() {
  clearTimeout(pollTimer);
  try {
    const status = await api(`/api/jobs/${state.job}`);
    state.lastStatus = status;
    renderProgress(status);
    if (status.status === "done") {
      state.result = status.result;
      setTimeout(showResults, 500);
      return;
    }
    if (status.status === "error") {
      showError(status.error);
      return;
    }
  } catch {
    showError("network");
    return;
  }
  pollTimer = setTimeout(pollJob, 700);
}

function renderProgress(status) {
  $("#progressBar").style.width = `${status.progress || 0}%`;
  const text = $("#progressText");
  const next = t(`stage.${status.stage}`, status.info || {});
  if (text.textContent !== next) text.textContent = next;
}

function showError(code) {
  $("#progress").hidden = true;
  $("#runButton").hidden = false;
  $("#errorText").textContent = t(`error.${code}`) || t("error.unexpected");
  $("#errorBlock").hidden = false;
}

function showResults() {
  $("#progress").hidden = true;
  $("#runCard").hidden = true;
  renderResults();
  $("#results").hidden = false;
  $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderResults() {
  const r = state.result;
  if (!r) return;
  const withEmpty = $("#csvEmpty").checked;
  const filters = r.filters || {};
  const available = { everything: true, no_excluded: !!filters.no_excluded, relevant: !!filters.relevant };
  if (!available[state.relevance]) state.relevance = "everything";
  const showFilter = available.no_excluded || available.relevant;
  $("#csvRelevance").hidden = !showFilter;
  $("#csvRelevanceHint").hidden = !showFilter;
  $$("#csvRelevance button").forEach((button) => {
    const value = button.dataset.value;
    button.disabled = !available[value];
    button.setAttribute("aria-checked", String(value === state.relevance));
  });
  $("#csvRelevanceHint").textContent = t(`result.filter.${state.relevance}.hint`);
  const hasNear = !!filters.near;
  if (!hasNear) state.order = "relevance";
  const nearOnly = hasNear && $("#csvNear").checked;
  $("#csvNearBlock").hidden = !hasNear;
  $$("#csvOrder button").forEach((button) => button.setAttribute("aria-checked", String(button.dataset.value === state.order)));
  const limits = (state.searchPois || []).map((p) => t("result.near.item", { name: p.name, km: acceptableDistance(p.decay_km) }));
  $("#csvNearHint").textContent = limits.length ? `${limits.join(" · ")}.` : "";
  const key = `${state.relevance}_${withEmpty ? "all" : "filled"}_${nearOnly ? "near" : "any"}_${state.order}`;
  const csv = r.csv[key];
  $("#resultText").textContent = t("result.text", { places: r.places, area: r.area });
  $("#csvMeta").textContent = linesText(csv.rows + 1, csv.bytes);
  $("#jsonMeta").textContent = linesText(r.json.rows, r.json.bytes);
  $("#csvDownload").href = `/api/jobs/${state.job}/download/csv?empty=${withEmpty}&relevance=${state.relevance}&near=${nearOnly}&order=${state.order}`;
  $("#jsonDownload").href = `/api/jobs/${state.job}/download/json`;
}

function linesText(rows, bytes) {
  const key = rows === 1 ? "result.rows_one" : "result.rows";
  return t(key, { rows: rows.toLocaleString(state.lang), size: formatSize(bytes) });
}

function newSearch() {
  state.result = null;
  state.relevance = "everything";
  state.order = "relevance";
  $("#csvNear").checked = false;
  state.lastStatus = null;
  $("#results").hidden = true;
  $("#runCard").hidden = false;
  $("#runButton").hidden = false;
  $("#progressBar").style.width = "0";
  document.getElementById("where").scrollIntoView({ behavior: "smooth" });
}

/* ---------- Reveal on scroll ---------- */

function setupReveal() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
  $$(".reveal").forEach((el) => observer.observe(el));
}

/* ---------- Init ---------- */

async function init() {
  const stored = localStorage.getItem("bf-lang");
  const browser = (navigator.language || "en").slice(0, 2);
  state.lang = LANG_ORDER.includes(stored) ? stored : LANG_ORDER.includes(browser) ? browser : "en";

  setupLangPicker();
  setupReveal();
  setupArea();
  setupSectors();
  setupPois();
  setupWords();
  setupColumns();
  $("#runButton").addEventListener("click", startSearch);
  $("#retryButton").addEventListener("click", startSearch);
  $("#newSearch").addEventListener("click", newSearch);
  $("#csvEmpty").addEventListener("change", renderResults);
  $("#csvNear").addEventListener("change", renderResults);
  $$("#csvOrder button").forEach((button) =>
    button.addEventListener("click", () => {
      state.order = button.dataset.value;
      renderResults();
    })
  );
  $$("#csvRelevance button").forEach((button) =>
    button.addEventListener("click", () => {
      state.relevance = button.dataset.value;
      renderResults();
    })
  );

  await Promise.all([loadCountries(), loadSectors(), loadPois()]);
  applyI18n();
}

init();
