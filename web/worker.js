/* Web Worker that runs zhongb's actual Python morpher/unmorpher via Pyodide. */

const PYODIDE_BASE = "https://cdn.jsdelivr.net/pyodide/v0.27.5/full/";

const ZHONGB_FILES = [
  "const.py",
  "lexicon.py",
  "morpher.py",
  "unmorpher.py",
  "character_readings.tsv",
  "word_readings.tsv",
  "lexicon.tsv",
];

let pyodide = null;
let ready = false;

function postStatus(phase, detail) {
  self.postMessage({ type: "status", phase, detail });
}

const BUILD_VERSION = new URL(self.location.href).searchParams.get("v");

function versionedUrl(relPath) {
  const url = new URL(relPath, self.location.href);
  if (BUILD_VERSION) {
    url.searchParams.set("v", BUILD_VERSION);
  }
  return url;
}

async function init() {
  try {
    postStatus("loading", "Loading Python runtime…");
    importScripts(`${PYODIDE_BASE}pyodide.js`);
    pyodide = await loadPyodide({ indexURL: PYODIDE_BASE });

    postStatus("loading", "Loading dictionary packages…");
    const manifestResp = await fetch(versionedUrl("./wheels/manifest.json"));
    if (!manifestResp.ok) {
      throw new Error(`Failed to load wheels manifest (${manifestResp.status})`);
    }
    const { wheels } = await manifestResp.json();
    const wheelUrls = wheels.map((w) => new URL(`./wheels/${w}`, self.location.href).href);

    const filePromises = ZHONGB_FILES.map(async (name) => {
      const resp = await fetch(versionedUrl(`./zhongb/${name}`));
      if (!resp.ok) {
        throw new Error(`Failed to load ${name} (${resp.status})`);
      }
      return [name, await resp.text()];
    });

    const [, files] = await Promise.all([
      pyodide.loadPackage(wheelUrls),
      Promise.all(filePromises),
    ]);

    pyodide.FS.mkdirTree("/zhongb");
    for (const [name, content] of files) {
      pyodide.FS.writeFile(`/zhongb/${name}`, content, { encoding: "utf8" });
    }

    postStatus("loading", "Initializing jieba & lexicon…");
    await pyodide.runPythonAsync(`
import sys
sys.path.insert(0, "/zhongb")

import jieba
jieba.setLogLevel(60)  # silence jieba startup logs

from morpher import Options, process_text
from unmorpher import Reverser

_reverser = Reverser()
# Warm up jieba's prefix dict and lexicon ranks once
process_text("中")

def convert_to_zhongb(
    text, tone=True, neutral=True, buzz=True, rank=True, short_er=False
):
    opts = Options(
        tone=tone, neutral=neutral, buzz=buzz, rank=rank, short_er=short_er
    )
    return process_text(text, opts)

def convert_to_chinese(text):
    return _reverser.text(text)
`);

    ready = true;
    postStatus("ready", "Ready");
  } catch (err) {
    postStatus("error", err && err.message ? err.message : String(err));
  }
}

self.onmessage = async (event) => {
  const msg = event.data;
  if (!msg || msg.type !== "convert") return;
  if (!ready) return;

  const { id, text, mode, options } = msg;
  const t0 = performance.now();
  try {
    let output = "";
    if (text) {
      if (mode === "to-chinese") {
        const fn = pyodide.globals.get("convert_to_chinese");
        output = fn(text);
        fn.destroy();
      } else {
        const fn = pyodide.globals.get("convert_to_zhongb");
        output = fn(
          text,
          Boolean(options.tone),
          Boolean(options.neutral),
          Boolean(options.buzz),
          Boolean(options.rank),
          Boolean(options.short_er)
        );
        fn.destroy();
      }
    }
    const elapsedMs = Math.round(performance.now() - t0);
    self.postMessage({ type: "result", id, output, elapsedMs });
  } catch (err) {
    self.postMessage({
      type: "error",
      id,
      message: err && err.message ? err.message : String(err),
    });
  }
};

init();
