function renderAnalyzeTargets() {
  if (!el.anFn) return;
  el.anFn.innerHTML = "";
  state.functions.forEach((f, i) => {
    const opt = document.createElement("option");
    opt.value = String(i);
    const raw = (f.expr || "").trim();
    const label = raw ? `f${i + 1}: ${raw}` : `f${i + 1}: (empty)`;
    opt.textContent = label.length > 48 ? label.slice(0, 48) + "…" : label;
    el.anFn.appendChild(opt);
  });
}

function clearAnalysis() {
  analysisOverlay = null;
  if (el.anOut) {
    el.anOut.className = "status";
    el.anOut.textContent = "";
  }
  schedulePlot(0);
}

async function runAnalyze() {
  if (!el.anFn) return;
  const idx = Number(el.anFn.value || 0);
  const f = state.functions[idx];
  if (!f?.expr) return;

  const payload = {
    expr: f.expr,
    xMin: state.domain.xMin,
    xMax: state.domain.xMax,
    nPoints: 1200,
    params: state.params,
    showD1: el.anD1 ? !!el.anD1.checked : false,
    showD2: el.anD2 ? !!el.anD2.checked : false,
    showMarkers: el.anMark ? !!el.anMark.checked : false,
    doIntegral: el.anArea ? !!el.anArea.checked : false,
    a: el.anA ? Number(el.anA.value) : 0,
    b: el.anB ? Number(el.anB.value) : 1,
  };

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!data.ok) {
      console.error("/api/analyze failed:", data);
      if (el.anOut) {
        el.anOut.className = "status error";
        el.anOut.textContent = data.error || "Analyze failed";
      }
      return;
    }

    analysisOverlay = data;

    if (data.latex && typeof katex !== "undefined") {
      const preview = document.getElementById("latex-preview");
      if (preview) {
        katex.render(data.latex, preview, {
          throwOnError: false,
          displayMode: true,
        });
      }
    }

    if (el.anOut) {
      const nRoots = data.roots ? data.roots.length : 0;
      const nExtrema = data.extrema ? data.extrema.length : 0;
      el.anOut.textContent = `Roots: ${nRoots} Extrema: ${nExtrema}`;
    }

    schedulePlot(0);

    const rootsEl = document.getElementById("stat-roots");
    const extremaEl = document.getElementById("stat-extrema");
    const integralEl = document.getElementById("stat-integral");

    if (rootsEl) {
      rootsEl.textContent = data.roots?.length
        ? data.roots.map((r) => r.toFixed(3)).join(", ")
        : "None";
    }
    if (extremaEl) {
      extremaEl.textContent = data.extrema?.length
        ? data.extrema.length + " points"
        : "None";
    }
    if (integralEl) {
      integralEl.textContent =
        data.integral && typeof data.integral.value === "number"
          ? data.integral.value.toFixed(4)
          : "0.000";
    }
  } catch (e) {
    console.error(e);
  }
}

window.toUnicodeMath = (function () {
  const SUPERSCRIPT = {
    0: "\u2070",
    1: "\u00B9",
    2: "\u00B2",
    3: "\u00B3",
    4: "\u2074",
    5: "\u2075",
    6: "\u2076",
    7: "\u2077",
    8: "\u2078",
    9: "\u2079",
    "+": "\u207A",
    "-": "\u207B",
    "(": "\u207D",
    ")": "\u207E",
    n: "\u207F",
    i: "\u2071",
    x: "\u02E3",
    a: "\u1D43",
    b: "\u1D47",
    c: "\u1D9C",
    d: "\u1D48",
    e: "\u1D49",
    k: "\u1D4F",
    m: "\u1D50",
    t: "\u1D57",
  };
  const SUBSCRIPT = {
    0: "\u2080",
    1: "\u2081",
    2: "\u2082",
    3: "\u2083",
    4: "\u2084",
    5: "\u2085",
    6: "\u2086",
    7: "\u2087",
    8: "\u2088",
    9: "\u2089",
    "+": "\u208A",
    "-": "\u208B",
    "(": "\u208D",
    ")": "\u208E",
    a: "\u2090",
    e: "\u2091",
    x: "\u2093",
    n: "\u2099",
    i: "\u1D62",
  };
  const toSup = (s) =>
    s
      .split("")
      .map((c) => SUPERSCRIPT[c] || c)
      .join("");
  const toSub = (s) =>
    s
      .split("")
      .map((c) => SUBSCRIPT[c] || c)
      .join("");

  const GREEK = [
    [/\bpi\b/g, "\u03C0"],
    [/\binf\b/gi, "\u221E"],
    [/\btheta\b/gi, "\u03B8"],
    [/\balpha\b/gi, "\u03B1"],
    [/\bbeta\b/gi, "\u03B2"],
    [/\bgamma\b/gi, "\u03B3"],
    [/\bdelta\b/gi, "\u03B4"],
    [/\bsigma\b/gi, "\u03C3"],
    [/\bomega\b/gi, "\u03C9"],
    [/\blambda\b/gi, "\u03BB"],
    [/\bphi\b/gi, "\u03C6"],
    [/\bepsilon\b/gi, "\u03B5"],
    [/\btau\b/gi, "\u03C4"],
  ];

  return function (str) {
    if (!str) return str;
    let r = str;
    r = r.replace(/\bsqrt\(([^)]+)\)/g, "\u221A($1)");
    r = r.replace(/\bcbrt\(([^)]+)\)/g, "\u221B($1)");
    for (const [re, ch] of GREEK) r = r.replace(re, ch);
    r = r.replace(/\*\*\(([^)]+)\)/g, (_, e) => toSup(e));
    r = r.replace(/\*\*(-?\d+)/g, (_, e) => toSup(e));
    r = r.replace(/\^{([^}]+)}/g, (_, e) => toSup(e));
    r = r.replace(/\^\(([^)]+)\)/g, (_, e) => toSup(e));
    r = r.replace(/\^(-?\d+)/g, (_, e) => toSup(e));
    r = r.replace(/_{([^}]+)}/g, (_, s) => toSub(s));
    r = r.replace(/_(\d+)/g, (_, s) => toSub(s));
    r = r.replace(/\*/g, "\u00B7");
    r = r.replace(/>=/g, "\u2265");
    r = r.replace(/<=/g, "\u2264");
    r = r.replace(/!=/g, "\u2260");
    r = r.replace(/\+-/g, "\u00B1");
    return r;
  };
})();

const audio = {
  ctx: null,
  osc: null,
  gain: null,
  dot: null,
  timer: null,
};

window.populateAudioFuncs = function () {
  const select = document.getElementById("audio-target-func");
  if (!select) return;

  const saved = select.value;
  select.innerHTML = "";

  if (typeof state === "undefined" || !state?.functions?.length) {
    select.innerHTML = '<option value="">No functions</option>';
    return;
  }

  let count = 0;
  state.functions.forEach((f, i) => {
    if (!f.visible || f.implicit) return;
    const expr = (f.expr || "").trim();
    if (!expr) return;
    const opt = document.createElement("option");
    opt.value = String(i);
    opt.textContent = window.toUnicodeMath(expr);
    select.appendChild(opt);
    count++;
  });

  if (count === 0) {
    select.innerHTML = '<option value="">No playable functions</option>';
  } else if (Array.from(select.options).some((o) => o.value === saved)) {
    select.value = saved;
  }
};

window.stopMathAudio = function () {
  if (audio.timer) {
    clearInterval(audio.timer);
    audio.timer = null;
  }
  try {
    audio.osc?.stop();
  } catch {}
  audio.osc = null;
  try {
    audio.gain?.disconnect();
  } catch {}
  audio.gain = null;
  try {
    audio.ctx?.close();
  } catch {}
  audio.ctx = null;
  if (audio.dot) audio.dot.style.display = "none";
};

window.playMathAudio = async function () {
  window.stopMathAudio();

  const select = document.getElementById("audio-target-func");
  if (!select || select.value === "") return;

  const funcIdx = parseInt(select.value);
  if (typeof state === "undefined" || !state.functions) return;
  const func = state.functions[funcIdx];
  if (!func?.expr) return;

  const plotDiv = document.getElementById("plot-div");
  if (!plotDiv?._fullLayout) return;

  const xa = plotDiv._fullLayout.xaxis;
  const ya = plotDiv._fullLayout.yaxis;
  if (!xa?.range || !ya?.range) return;

  const viewXMin = Math.min(+xa.range[0], +xa.range[1]);
  const viewXMax = Math.max(+xa.range[0], +xa.range[1]);
  const yMin = Math.min(+ya.range[0], +ya.range[1]);
  const yMax = Math.max(+ya.range[0], +ya.range[1]);

  const reqXMin = Math.max(viewXMin, state.domain.xMin);
  const reqXMax = Math.min(viewXMax, state.domain.xMax);
  if (reqXMin >= reqXMax) return;

  let points = [];
  try {
    const res = await fetch("/api/plot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        functions: [
          {
            expr: func.expr,
            name: func.expr,
            color: func.color,
            visible: true,
            implicit: false,
          },
        ],
        xMin: reqXMin,
        xMax: reqXMax,
        yMin,
        yMax,
        nPoints: 800,
        params: state.params,
        isComplex: false,
      }),
    });
    const data = await res.json();
    if (!data.ok || !data.traces) return;

    let trace = null;
    for (const t of data.traces) {
      if (!t.x?.length || !t.y?.length) continue;
      const isScatter =
        !t.type || t.type === "scatter" || t.type === "scattergl";
      const isLines =
        !t.mode || t.mode === "lines" || t.mode === "lines+markers";
      if (isScatter && isLines) {
        trace = t;
        break;
      }
    }
    if (!trace) return;

    for (let k = 0; k < trace.x.length && k < trace.y.length; k++) {
      const xv = trace.x[k];
      const yv = trace.y[k];
      if (xv == null || yv == null) continue;
      if (typeof xv === "string" || typeof yv === "string") continue;
      if (!Number.isFinite(xv) || !Number.isFinite(yv)) continue;
      points.push([xv, yv]);
    }
  } catch {
    return;
  }

  points.sort((a, b) => a[0] - b[0]);
  if (points.length < 2) return;

  audio.ctx = new (window.AudioContext || window.webkitAudioContext)();
  if (audio.ctx.state === "suspended") await audio.ctx.resume();

  audio.osc = audio.ctx.createOscillator();
  audio.gain = audio.ctx.createGain();

  const inst = document.getElementById("audio-instrument")?.value || "sine";
  const customWaves = {
    "custom-bell": [0, 1, 0.6, 0.2, 0.1, 0.05],
    "custom-bass": [0, 0.9, 0.4, 0.1, 0.05],
    "custom-organ": [0, 0.8, 0.6, 0.6, 0.2, 0.1],
  };
  if (customWaves[inst]) {
    const real = new Float32Array(customWaves[inst]);
    const imag = new Float32Array(real.length);
    audio.osc.setPeriodicWave(audio.ctx.createPeriodicWave(real, imag));
  } else {
    audio.osc.type = inst;
  }

  audio.osc.connect(audio.gain);
  audio.gain.connect(audio.ctx.destination);
  audio.gain.gain.setValueAtTime(0, audio.ctx.currentTime);
  audio.osc.start();

  if (!audio.dot) {
    audio.dot = document.createElement("div");
    audio.dot.style.cssText =
      "position:fixed;" +
      "width:14px;" +
      "height:14px;" +
      "background:#ffffff;" +
      "box-shadow:0 0 6px rgba(255,255,255,0.7),0 0 12px rgba(255,255,255,0.25);" +
      "pointer-events:none;" +
      "z-index:999999;" +
      "display:none;" +
      "transform:translate(-50%,-50%);";
    audio.dot.style.setProperty("border-radius", "999px", "important");
    audio.dot.style.setProperty("min-width", "14px", "important");
    audio.dot.style.setProperty("min-height", "14px", "important");
    audio.dot.style.setProperty("aspect-ratio", "1 / 1", "important");
    document.body.appendChild(audio.dot);
  }
  audio.dot.style.display = "none";

  const DURATION_MS = 3000;
  const INTERVAL_MS = 16;
  const totalSteps = Math.floor(DURATION_MS / INTERVAL_MS);
  let step = 0;

  const startX = points[0][0];
  const endX = points[points.length - 1][0];

  audio.timer = setInterval(() => {
    if (step >= totalSteps || !audio.osc || !audio.ctx) {
      window.stopMathAudio();
      return;
    }

    const progress = step / (totalSteps - 1 || 1);
    const targetX = startX + progress * (endX - startX);

    let i0 = 0;
    let lo = 0,
      hi = points.length - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (points[mid][0] <= targetX) {
        i0 = mid;
        lo = mid + 1;
      } else hi = mid - 1;
    }

    const i1 = Math.min(i0 + 1, points.length - 1);
    const p0 = points[i0];
    const p1 = points[i1];
    const frac = p1[0] === p0[0] ? 0 : (targetX - p0[0]) / (p1[0] - p0[0]);
    const yVal = p0[1] + (p1[1] - p0[1]) * frac;
    const xVal = targetX;

    const yNorm = Math.atan(yVal / 5) / (Math.PI / 2);
    const freq = 400 * Math.pow(2, yNorm * 2);
    audio.osc.frequency.setTargetAtTime(freq, audio.ctx.currentTime, 0.01);

    const isVisible =
      yVal >= yMin && yVal <= yMax && xVal >= viewXMin && xVal <= viewXMax;
    audio.gain.gain.setTargetAtTime(
      isVisible ? 0.1 : 0,
      audio.ctx.currentTime,
      0.01,
    );

    const curXa = plotDiv._fullLayout.xaxis;
    const curYa = plotDiv._fullLayout.yaxis;
    const rect = plotDiv.getBoundingClientRect();
    const sz = plotDiv._fullLayout._size;

    if (sz && curXa && curYa) {
      if (isVisible) {
        audio.dot.style.display = "block";
        audio.dot.style.left = rect.left + sz.l + curXa.l2p(xVal) + "px";
        audio.dot.style.top = rect.top + sz.t + curYa.l2p(yVal) + "px";
      } else {
        audio.dot.style.display = "none";
      }
    }

    step++;
  }, INTERVAL_MS);
};
window.renderAnalyzeTargets = renderAnalyzeTargets;
window.clearAnalysis = clearAnalysis;
window.runAnalyze = runAnalyze;
