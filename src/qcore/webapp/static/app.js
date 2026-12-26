const SAMPLE_PROBLEM = {
  variables: ["a", "b", "c"],
  terms: [
    { variables: ["a"], coefficient: -2 },
    { variables: ["b"], coefficient: -2 },
    { variables: ["c"], coefficient: -2 },
    { variables: ["a", "b"], coefficient: 2 },
    { variables: ["a", "c"], coefficient: 2 },
    { variables: ["b", "c"], coefficient: 2 }
  ]
};

const state = { page: 0, pageSize: 25, total: 0, selectedExperiment: null, authRequired: false };
const $ = (id) => document.getElementById(id);
const apiToken = () => sessionStorage.getItem("qcore-api-token") || "";

function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.hidden = false;
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => { toast.hidden = true; }, 4200);
}

async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (options.body) headers.set("Content-Type", "application/json");
  if (apiToken()) headers.set("Authorization", `Bearer ${apiToken()}`);
  const response = await fetch(path, { ...options, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401) $("token-panel").hidden = false;
    throw new Error(data.detail || `Request failed (${response.status})`);
  }
  return data;
}

function setFeedback(message, kind = "") {
  const node = $("input-feedback");
  node.textContent = message;
  node.className = `inline-feedback ${kind}`;
}

function setBusy(button, busy, label) {
  button.disabled = busy;
  if (busy) {
    button.dataset.originalLabel = button.textContent;
    button.textContent = label || "Running…";
  } else if (button.dataset.originalLabel) {
    button.textContent = button.dataset.originalLabel;
    delete button.dataset.originalLabel;
  }
}

function parsedProblem() {
  let value;
  try { value = JSON.parse($("problem-json").value); }
  catch (error) { throw new Error(`Invalid JSON: ${error.message}`); }
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new Error("The problem document must be a JSON object.");
  }
  return value;
}

function showResult(result, experiment, label) {
  $("empty-results").hidden = true;
  $("result-content").hidden = false;
  $("result-state").textContent = label.toUpperCase();
  $("metric-grid").replaceChildren();
  const first = result.energy ?? result.expected_energy ?? result.best_energy ?? result.reference?.energy ?? null;
  const metrics = [
    ["Objective energy", first === null ? "See payload" : Number(first).toPrecision(7)],
    ["Runtime", `${(experiment.runtime_seconds * 1000).toFixed(2)} ms`],
    ["Algorithm", experiment.algorithm],
    ["Saved record", experiment.id.slice(0, 8)]
  ];
  for (const [name, value] of metrics) {
    const card = document.createElement("div");
    card.className = "metric";
    const caption = document.createElement("span");
    caption.textContent = name;
    const strong = document.createElement("strong");
    strong.textContent = String(value);
    card.append(caption, strong);
    $("metric-grid").append(card);
  }
  $("result-json").textContent = JSON.stringify({ experiment, result }, null, 2);
  refreshExperiments().catch((error) => showToast(error.message));
}

async function validateModel() {
  const button = $("validate-button");
  try {
    setBusy(button, true, "Validating…");
    const data = await api("/api/v1/validate", {
      method: "POST", body: JSON.stringify({ problem: parsedProblem() })
    });
    setFeedback(
      `Valid model · ${data.num_variables} variables · ${data.num_terms} terms · density ${(100 * data.density).toFixed(1)}%`,
      "success"
    );
  } catch (error) {
    setFeedback(error.message, "error");
  } finally { setBusy(button, false); }
}

async function convertIsing() {
  const button = $("convert-button");
  try {
    setBusy(button, true, "Converting…");
    const data = await api("/api/v1/convert/ising", {
      method: "POST", body: JSON.stringify({ problem: parsedProblem() })
    });
    $("empty-results").hidden = true;
    $("result-content").hidden = false;
    $("result-state").textContent = "ISING CONVERSION";
    $("metric-grid").replaceChildren();
    $("result-json").textContent = JSON.stringify(data, null, 2);
    setFeedback("QUBO converted to an energy-equivalent Ising representation.", "success");
  } catch (error) {
    setFeedback(error.message, "error");
  } finally { setBusy(button, false); }
}

function numeric(id) {
  const value = Number($(id).value);
  if (!Number.isFinite(value)) throw new Error(`Enter a valid number for ${id.replaceAll("-", " ")}.`);
  return value;
}

function angleList(id) {
  const raw = $(id).value.trim();
  if (!raw) throw new Error(`Enter at least one angle for ${id}.`);
  const values = raw.split(",").map((part) => Number(part.trim()));
  if (!values.length || values.length > 5 || values.some((value) => !Number.isFinite(value))) {
    throw new Error(`Enter one to five finite angles for ${id}.`);
  }
  return values;
}

async function sampleMeasurements() {
  const button = $("sample-button");
  try {
    setBusy(button, true, "Sampling…");
    const data = await api("/api/v1/sample", {
      method: "POST",
      body: JSON.stringify({
        problem: parsedProblem(),
        name: `${$("experiment-name").value.trim() || "QAOA"} finite-shot sample`,
        gammas: angleList("gammas"),
        betas: angleList("betas"),
        shots: numeric("shots"),
        seed: numeric("seed"),
        max_qubits: numeric("max-qubits")
      })
    });
    showResult(data.result, data.experiment, "Finite-shot sample archived");
    setFeedback("Finite-shot sample completed and archived. This is a classical statevector sample.", "success");
    showToast("Measurement sample saved to the experiment library.");
  } catch (error) {
    setFeedback(error.message, "error");
    showToast(error.message);
  } finally { setBusy(button, false); }
}


async function runSolver() {
  const button = $("run-button");
  try {
    setBusy(button, true, "Solving…");
    const algorithm = $("algorithm").value;
    const payload = {
      problem: parsedProblem(),
      name: $("experiment-name").value.trim() || null,
      algorithm,
      seed: numeric("seed"),
      max_variables: numeric("max-variables"),
      iterations: numeric("iterations"),
      start_temperature: numeric("start-temperature"),
      end_temperature: numeric("end-temperature"),
      depth: numeric("depth"),
      search_steps: numeric("search-steps"),
      max_qubits: numeric("max-qubits")
    };
    const data = await api("/api/v1/solve", { method: "POST", body: JSON.stringify(payload) });
    showResult(data.result, data.experiment, "Saved experiment");
    setFeedback("Optimization completed and archived.", "success");
    showToast("Experiment saved to the local library.");
  } catch (error) {
    setFeedback(error.message, "error");
    showToast(error.message);
  } finally { setBusy(button, false); }
}

async function runBenchmark() {
  const button = $("benchmark-button");
  try {
    setBusy(button, true, "Benchmarking…");
    const data = await api("/api/v1/benchmark", {
      method: "POST",
      body: JSON.stringify({
        problem: parsedProblem(),
        name: `${$("experiment-name").value.trim() || "QUBO"} benchmark`,
        repeats: numeric("benchmark-repeats"),
        seed: numeric("seed"),
        iterations: numeric("iterations"),
        include_qaoa: $("algorithm").value === "qaoa",
        depth: Math.min(3, numeric("depth")),
        search_steps: Math.min(32, numeric("search-steps")),
        max_exact_variables: Math.min(18, numeric("max-variables")),
        max_qubits: Math.min(12, numeric("max-qubits"))
      })
    });
    showResult(data.result, data.experiment, "Benchmark archived");
    setFeedback("Benchmark completed and archived.", "success");
    showToast("Benchmark saved to the experiment library.");
  } catch (error) {
    setFeedback(error.message, "error");
    showToast(error.message);
  } finally { setBusy(button, false); }
}

async function refreshExperiments() {
  const algorithm = $("algorithm-filter").value;
  const query = new URLSearchParams({ limit: String(state.pageSize), offset: String(state.page * state.pageSize) });
  if (algorithm) query.set("algorithm", algorithm);
  const data = await api(`/api/v1/experiments?${query.toString()}`);
  state.total = data.total;
  $("experiment-count").textContent = String(data.total);
  $("library-description").textContent = `${data.total} saved record${data.total === 1 ? "" : "s"} · stored locally in SQLite`;
  const tbody = $("experiment-rows");
  tbody.replaceChildren();
  if (!data.items.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 6;
    td.className = "table-empty";
    td.textContent = "No experiments found. Run a solver from the Experiment lab to create the first record.";
    tr.append(td);
    tbody.append(tr);
  } else {
    for (const item of data.items) tbody.append(makeExperimentRow(item));
  }
  const start = data.total ? data.offset + 1 : 0;
  const end = Math.min(data.offset + data.items.length, data.total);
  $("pagination-label").textContent = `Showing ${start}–${end} of ${data.total}`;
  $("previous-page").disabled = state.page === 0;
  $("next-page").disabled = (state.page + 1) * state.pageSize >= data.total;
}

function makeExperimentRow(item) {
  const tr = document.createElement("tr");
  const name = document.createElement("td");
  name.textContent = item.name;
  name.title = item.problem_sha256;
  const method = document.createElement("td");
  const tag = document.createElement("span");
  tag.className = "method-tag";
  tag.textContent = item.algorithm;
  method.append(tag);
  const created = document.createElement("td");
  created.textContent = new Date(item.created_at).toLocaleString();
  const runtime = document.createElement("td");
  runtime.textContent = `${(item.runtime_seconds * 1000).toFixed(2)} ms`;
  const result = document.createElement("td");
  const summary = item.summary || {};
  result.textContent = summary.energy ?? summary.expected_energy ?? summary.best_energy ?? summary.reference_energy ?? "—";
  const actions = document.createElement("td");
  const open = document.createElement("button");
  open.type = "button"; open.className = "table-action"; open.textContent = "Open";
  open.addEventListener("click", () => openExperiment(item.id));
  const remove = document.createElement("button");
  remove.type = "button"; remove.className = "table-action danger"; remove.textContent = "Delete";
  remove.addEventListener("click", () => deleteExperiment(item.id));
  actions.append(open, remove);
  tr.append(name, method, created, runtime, result, actions);
  return tr;
}

async function openExperiment(id) {
  try {
    const item = await api(`/api/v1/experiments/${encodeURIComponent(id)}`);
    state.selectedExperiment = item;
    $("experiment-detail").hidden = false;
    $("detail-title").textContent = item.name;
    $("detail-meta").textContent =
      `Created ${new Date(item.created_at).toLocaleString()} · ${item.algorithm} · ${item.runtime_seconds.toFixed(4)} s · SHA-256 ${item.problem_sha256}`;
    $("detail-json").textContent = JSON.stringify({
      problem: item.problem, configuration: item.configuration, result: item.result,
      qcore_version: item.qcore_version, python_version: item.python_version
    }, null, 2);
    $("experiment-detail").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) { showToast(error.message); }
}

async function deleteExperiment(id) {
  if (!window.confirm("Delete this saved experiment record? This cannot be undone.")) return;
  try {
    await api(`/api/v1/experiments/${encodeURIComponent(id)}`, { method: "DELETE" });
    await refreshExperiments();
    $("experiment-detail").hidden = true;
    showToast("Experiment deleted.");
  } catch (error) { showToast(error.message); }
}

function loadSelectedExperiment() {
  const item = state.selectedExperiment;
  if (!item) return;
  $("problem-json").value = JSON.stringify(item.problem, null, 2);
  $("experiment-name").value = `${item.name} (re-run)`;

  const config = item.configuration || {};
  let selectedAlgorithm = item.algorithm;
  if (selectedAlgorithm === "sample") selectedAlgorithm = "qaoa";
  if (selectedAlgorithm === "benchmark") {
    selectedAlgorithm = config.include_qaoa ? "qaoa" : "anneal";
  }
  if (["exact", "anneal", "qaoa"].includes(selectedAlgorithm)) {
    $("algorithm").value = selectedAlgorithm;
    selectAlgorithm();
  }

  const fieldMap = {
    seed: "seed",
    max_variables: "max-variables",
    iterations: "iterations",
    start_temperature: "start-temperature",
    end_temperature: "end-temperature",
    depth: "depth",
    search_steps: "search-steps",
    max_qubits: "max-qubits",
    repeats: "benchmark-repeats",
    shots: "shots"
  };
  for (const [key, id] of Object.entries(fieldMap)) {
    if (config[key] !== undefined && $(id)) $(id).value = String(config[key]);
  }
  if (Array.isArray(config.gammas)) $("gammas").value = config.gammas.join(", ");
  if (Array.isArray(config.betas)) $("betas").value = config.betas.join(", ");

  switchView("workspace");
  validateModel();
}

function switchView(name) {
  $("workspace-view").hidden = name !== "workspace";
  $("experiments-view").hidden = name !== "experiments";
  $("page-title").textContent = name === "workspace" ? "Experiment lab" : "Experiment library";
  document.querySelectorAll(".nav-link").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === name);
  });
  if (name === "experiments") refreshExperiments().catch((error) => showToast(error.message));
}

function selectAlgorithm() {
  const algorithm = $("algorithm").value;
  $("exact-fields").hidden = algorithm !== "exact";
  $("anneal-fields").hidden = algorithm !== "anneal";
  $("qaoa-fields").hidden = algorithm !== "qaoa";
  $("run-button").innerHTML = "<span>▶</span> Run optimization";
}

async function initialize() {
  $("problem-json").value = JSON.stringify(SAMPLE_PROBLEM, null, 2);
  $("algorithm").addEventListener("change", selectAlgorithm);
  document.querySelectorAll(".nav-link").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });
  $("load-example").addEventListener("click", () => {
    $("problem-json").value = JSON.stringify(SAMPLE_PROBLEM, null, 2);
    $("experiment-name").value = "Triangle MaxCut baseline";
    setFeedback("Triangle MaxCut example loaded.");
  });
  $("validate-button").addEventListener("click", validateModel);
  $("convert-button").addEventListener("click", convertIsing);
  $("run-button").addEventListener("click", runSolver);
  $("benchmark-button").addEventListener("click", runBenchmark);
  $("sample-button").addEventListener("click", sampleMeasurements);
  $("refresh-experiments").addEventListener("click", () => refreshExperiments().catch((e) => showToast(e.message)));
  $("algorithm-filter").addEventListener("change", () => { state.page = 0; refreshExperiments().catch((e) => showToast(e.message)); });
  $("previous-page").addEventListener("click", () => { state.page = Math.max(0, state.page - 1); refreshExperiments().catch((e) => showToast(e.message)); });
  $("next-page").addEventListener("click", () => { state.page += 1; refreshExperiments().catch((e) => showToast(e.message)); });
  $("close-detail").addEventListener("click", () => { $("experiment-detail").hidden = true; });
  $("load-experiment").addEventListener("click", loadSelectedExperiment);
  $("download-experiment").addEventListener("click", async () => {
    if (!state.selectedExperiment) return;
    try {
      const fullRecord = await api(
        `/api/v1/experiments/${encodeURIComponent(state.selectedExperiment.id)}/export`
      );
      const blob = new Blob([JSON.stringify(fullRecord, null, 2)], { type: "application/json" });
      const objectUrl = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = `qcore-${fullRecord.id}.json`;
      document.body.append(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
      showToast("Full experiment record exported.");
    } catch (error) { showToast(error.message); }
  });
  $("copy-result").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText($("result-json").textContent); showToast("Result JSON copied."); }
    catch { showToast("Clipboard access is not available in this browser context."); }
  });
  $("connect-token").addEventListener("click", async () => {
    const value = $("token-input").value.trim();
    if (value.length < 32) { showToast("The token must contain at least 32 characters."); return; }
    sessionStorage.setItem("qcore-api-token", value);
    try {
      await api("/api/v1/experiments?limit=1");
      $("token-panel").hidden = true;
      showToast("Connected to protected QCORE API.");
      refreshExperiments().catch((e) => showToast(e.message));
    } catch (error) {
      sessionStorage.removeItem("qcore-api-token");
      showToast(error.message);
    }
  });
  try {
    const health = await api("/api/v1/health");
    $("app-version").textContent = health.version;
    $("health-label").textContent = "API online";
    $("health-dot").classList.remove("offline");
    state.authRequired = health.authentication_required;
    if (state.authRequired && !apiToken()) $("token-panel").hidden = false;
    if (!state.authRequired || apiToken()) await refreshExperiments();
  } catch (error) {
    $("health-label").textContent = "API unavailable";
    $("health-dot").classList.add("offline");
    setFeedback(error.message, "error");
  }
  selectAlgorithm();
}

document.addEventListener("DOMContentLoaded", initialize);
