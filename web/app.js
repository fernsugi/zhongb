/* Main UI controller for the Zhongb web converter. */

const SAMPLES = {
  "to-zhongb":
    "「你好，世界！」\n他说她的权利和它的权力不一样。慢慢地走，很长的一条路。\n我的iPhone和Gmail里有3.5GB照片。",
  "to-chinese":
    "[nijhaoj, sheuqjzieq!]\nthab shuob thabb terv cyendbliqd herd thabd terv cyendbliq puq iibiangq. manqmanq tervb zouj, hernj changdb terv iibthiaod luq.\nuoj terv IPhone herd Gmail lij iouj 3.5GB zhaoqphienq.",
};

const els = {
  statusPill: document.getElementById("status-pill"),
  statusText: document.getElementById("status-text"),
  modeToZhongb: document.getElementById("mode-to-zhongb"),
  modeToChinese: document.getElementById("mode-to-chinese"),
  zhongbOptions: document.getElementById("zhongb-options"),
  presetBtns: Array.from(document.querySelectorAll(".preset-btn")),
  optRank: document.getElementById("opt-rank"),
  optTone: document.getElementById("opt-tone"),
  optNeutral: document.getElementById("opt-neutral"),
  optBuzz: document.getElementById("opt-buzz"),
  optShortEr: document.getElementById("opt-short-er"),
  inputLabel: document.getElementById("input-label"),
  outputLabel: document.getElementById("output-label"),
  inputMeta: document.getElementById("input-meta"),
  outputMeta: document.getElementById("output-meta"),
  inputText: document.getElementById("input-text"),
  outputText: document.getElementById("output-text"),
  btnSample: document.getElementById("btn-sample"),
  btnPaste: document.getElementById("btn-paste"),
  btnClear: document.getElementById("btn-clear"),
  btnSwap: document.getElementById("btn-swap"),
  btnCopy: document.getElementById("btn-copy"),
};

let mode = "to-zhongb";
let engineReady = false;
let requestCounter = 0;
let latestRequestId = 0;
let debounceTimer = null;

const scriptSrc = document.currentScript ? document.currentScript.src : "";
const buildVersion = scriptSrc
  ? new URL(scriptSrc, window.location.href).searchParams.get("v")
  : null;
const workerUrl = buildVersion
  ? `worker.js?v=${encodeURIComponent(buildVersion)}`
  : "worker.js";
const worker = new Worker(workerUrl);

function setStatus(phase, detail) {
  els.statusPill.className = `status-pill status-${phase}`;
  els.statusText.textContent = detail;
}

function currentOptions() {
  return {
    tone: els.optTone.checked,
    neutral: els.optNeutral.checked,
    buzz: els.optBuzz.checked,
    rank: els.optRank.checked,
    short_er: els.optShortEr.checked,
  };
}

function canSwapToChinese() {
  const opts = currentOptions();
  return opts.tone && opts.neutral && opts.buzz && !opts.short_er;
}

function syncSwapButton() {
  const disabled = mode === "to-zhongb" && !canSwapToChinese();
  els.btnSwap.disabled = disabled;
  els.btnSwap.title = disabled
    ? "Reverse conversion requires full tones, buzzing eu, and full er"
    : "Move output to input and flip direction";
}

function syncOptionDependencies() {
  const toneOn = els.optTone.checked;
  const fullTones = toneOn && els.optNeutral.checked;
  const canRank = fullTones && els.optBuzz.checked && !els.optShortEr.checked;

  els.optNeutral.disabled = !toneOn;
  els.optNeutral.closest(".toggle").classList.toggle("disabled", !toneOn);

  els.optRank.disabled = !canRank;
  els.optRank.closest(".toggle").classList.toggle("disabled", !canRank);

  const opts = currentOptions();
  const activePreset =
    opts.tone && opts.neutral && opts.buzz && opts.rank && !opts.short_er
      ? "standard"
      : opts.tone && opts.neutral && opts.buzz && !opts.rank && !opts.short_er
        ? "no-rank"
        : !opts.tone && opts.buzz && !opts.short_er
          ? "no-tone"
          : null;

  for (const btn of els.presetBtns) {
    btn.classList.toggle("active", btn.dataset.preset === activePreset);
  }
  syncSwapButton();
}

function applyPreset(preset) {
  if (preset === "standard") {
    els.optTone.checked = true;
    els.optNeutral.checked = true;
    els.optBuzz.checked = true;
    els.optRank.checked = true;
    els.optShortEr.checked = false;
  } else if (preset === "no-rank") {
    els.optTone.checked = true;
    els.optNeutral.checked = true;
    els.optBuzz.checked = true;
    els.optRank.checked = false;
    els.optShortEr.checked = false;
  } else if (preset === "no-tone") {
    els.optTone.checked = false;
    els.optNeutral.checked = true;
    els.optBuzz.checked = true;
    els.optRank.checked = false;
    els.optShortEr.checked = false;
  }
  syncOptionDependencies();
  runConversion(true);
}

function setMode(nextMode) {
  mode = nextMode;
  const toZhongb = mode === "to-zhongb";

  els.modeToZhongb.classList.toggle("active", toZhongb);
  els.modeToZhongb.setAttribute("aria-selected", String(toZhongb));
  els.modeToChinese.classList.toggle("active", !toZhongb);
  els.modeToChinese.setAttribute("aria-selected", String(!toZhongb));

  els.zhongbOptions.classList.toggle("hidden", !toZhongb);
  els.inputLabel.textContent = toZhongb ? "Chinese" : "Zhongb";
  els.outputLabel.textContent = toZhongb ? "Zhongb" : "Chinese";
  els.inputText.placeholder = toZhongb
    ? "Paste or type Chinese text here — it converts automatically…"
    : "Paste standard zhongb text here to convert back to Chinese…";
  els.outputText.placeholder = toZhongb
    ? "Converted zhongb will appear here…"
    : "Converted Chinese will appear here…";
  els.outputText.classList.toggle("chinese-output", !toZhongb);
  syncSwapButton();

  runConversion(true);
}

function updateInputMeta() {
  const len = els.inputText.value.length;
  els.inputMeta.textContent = `${len.toLocaleString()} ${len === 1 ? "char" : "chars"}`;
}

function runConversion(immediate = false) {
  updateInputMeta();
  clearTimeout(debounceTimer);

  const text = els.inputText.value;
  if (!text) {
    latestRequestId = ++requestCounter;
    els.outputText.value = "";
    els.outputMeta.textContent = "";
    return;
  }

  if (!engineReady) {
    els.outputMeta.textContent = "Waiting for engine…";
    return;
  }

  const dispatch = () => {
    const id = ++requestCounter;
    latestRequestId = id;
    worker.postMessage({
      type: "convert",
      id,
      text,
      mode,
      options: currentOptions(),
    });
  };

  if (immediate) {
    dispatch();
  } else {
    debounceTimer = setTimeout(dispatch, 120);
  }
}

worker.onmessage = (event) => {
  const msg = event.data;
  if (!msg) return;

  if (msg.type === "status") {
    setStatus(msg.phase, msg.detail);
    if (msg.phase === "ready") {
      engineReady = true;
      if (els.inputText.value) {
        runConversion(true);
      }
    }
  } else if (msg.type === "result") {
    if (msg.id !== latestRequestId) return;
    els.outputText.value = msg.output;
    const len = msg.output.length;
    els.outputMeta.textContent = `${len.toLocaleString()} chars · ${msg.elapsedMs} ms`;
  } else if (msg.type === "error") {
    if (msg.id !== latestRequestId) return;
    els.outputMeta.textContent = `Error: ${msg.message}`;
  }
};

worker.onerror = (err) => {
  setStatus("error", err.message || "Worker failed to start");
};

// Automatic conversion on typing and immediate conversion on paste
els.inputText.addEventListener("input", () => runConversion(false));
els.inputText.addEventListener("paste", () => {
  setTimeout(() => runConversion(true), 0);
});

els.modeToZhongb.addEventListener("click", () => setMode("to-zhongb"));
els.modeToChinese.addEventListener("click", () => setMode("to-chinese"));

for (const btn of els.presetBtns) {
  btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
}

for (const checkbox of [
  els.optRank,
  els.optTone,
  els.optNeutral,
  els.optBuzz,
  els.optShortEr,
]) {
  checkbox.addEventListener("change", () => {
    syncOptionDependencies();
    runConversion(true);
  });
}

els.btnSample.addEventListener("click", () => {
  els.inputText.value = SAMPLES[mode];
  runConversion(true);
});

els.btnPaste.addEventListener("click", async () => {
  try {
    const clip = await navigator.clipboard.readText();
    els.inputText.value = clip;
    els.inputText.focus();
    runConversion(true);
  } catch {
    els.inputText.focus();
  }
});

els.btnClear.addEventListener("click", () => {
  els.inputText.value = "";
  els.inputText.focus();
  runConversion(true);
});

els.btnSwap.addEventListener("click", () => {
  if (els.btnSwap.disabled) return;
  const out = els.outputText.value;
  const nextMode = mode === "to-zhongb" ? "to-chinese" : "to-zhongb";
  if (out) {
    els.inputText.value = out;
  }
  setMode(nextMode);
});

els.btnCopy.addEventListener("click", async () => {
  const out = els.outputText.value;
  if (!out) return;
  try {
    await navigator.clipboard.writeText(out);
    const prev = els.btnCopy.textContent;
    els.btnCopy.textContent = "Copied!";
    setTimeout(() => {
      els.btnCopy.textContent = prev;
    }, 1400);
  } catch {
    els.outputText.select();
    document.execCommand("copy");
  }
});

syncOptionDependencies();
updateInputMeta();
