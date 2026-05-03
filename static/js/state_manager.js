let viewRanges = null;
let isInteracting = false;
let uiRev = 0;
let analysisOverlay = null;
let lastPlotReq = 0;
let plotDebounce = null;
let paramsDebounce = null;
let animationId = null;
let urlSaveDebounce = null;

const STORAGE_KEY = "ifp_state_v2";

(function initMathJax() {
  window.MathJax = {
    tex: {
      inlineMath: [["\\(", "\\)"]],
      displayMath: [["\\[", "\\]"]],
      processEscapes: true,
    },
    options: {
      skipHtmlTags: ["script", "noscript", "style", "textarea", "pre"],
    },
  };
  const script = document.createElement("script");
  script.src = "https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js";
  script.async = true;
  document.head.appendChild(script);
})();

function defaultState() {
  return {
    functions: [
      { expr: "sin(a*x)", color: "#1f77b4", visible: true, implicit: false },
      {
        expr: "x^2 + y^2 - 9",
        color: "#ff7f0e",
        visible: true,
        implicit: true,
      },
    ],
    domain: { xMin: -10, xMax: 10, nPoints: 1000 },
    params: { a: 1, b: 0 },
    paramMeta: {
      a: { min: -5, max: 5, step: 0.1 },
      b: { min: -5, max: 5, step: 0.1 },
    },
  };
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function toNum(v, fallback) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}

const uid = () => Math.random().toString(16).slice(2) + Date.now().toString(16);

let state = defaultState();

function readStateFromUrl() {
  const hash = location.hash.replace(/^#/, "").trim();
  if (!hash) return null;
  try {
    const json = decodeURIComponent(atob(hash));
    const parsed = JSON.parse(json);
    return parsed && typeof parsed === "object" ? parsed : null;
  } catch {
    return null;
  }
}

function writeStateToUrl() {
  try {
    const payload = JSON.stringify({
      functions: state.functions,
      domain: state.domain,
      params: state.params,
      paramMeta: state.paramMeta,
    });
    history.replaceState(null, "", "#" + btoa(encodeURIComponent(payload)));
  } catch {}
}

function normalizeState(s) {
  const base = defaultState();
  const rawFns = Array.isArray(s.functions) ? s.functions : base.functions;
  const rawDomain = s.domain || base.domain;

  return {
    functions: rawFns.slice(0, 12).map((f) => ({
      id: f.id || uid(),
      expr: typeof f.expr === "string" ? f.expr : "",
      color: typeof f.color === "string" ? f.color : "#1f77b4",
      visible: typeof f.visible === "boolean" ? f.visible : true,
      implicit: typeof f.implicit === "boolean" ? f.implicit : false,
    })),
    domain: {
      xMin: toNum(rawDomain.xMin, base.domain.xMin),
      xMax: toNum(rawDomain.xMax, base.domain.xMax),
      nPoints: clamp(toNum(rawDomain.nPoints, base.domain.nPoints), 50, 5000),
    },
    params: typeof s.params === "object" && s.params ? { ...s.params } : {},
    paramMeta:
      typeof s.paramMeta === "object" && s.paramMeta ? { ...s.paramMeta } : {},
  };
}

function loadState() {
  const fromUrl = readStateFromUrl();
  if (fromUrl) return normalizeState(fromUrl);

  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return defaultState();

  try {
    return normalizeState(JSON.parse(raw));
  } catch {
    return defaultState();
  }
}

function saveState(instant = false) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  if (instant) {
    writeStateToUrl();
  } else {
    clearTimeout(urlSaveDebounce);
    urlSaveDebounce = setTimeout(writeStateToUrl, 1000);
  }
}
