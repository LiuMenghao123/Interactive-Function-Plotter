let isPlotting = false;
let plotPending = false;
let is3DBusy = false;
let pending3D = false;
let lastPlotTime = 0;
let plotTimer = null;

window.currentPlotMode = "2d";

document.addEventListener(
  "click",
  (e) => {
    const target = e.target;
    if (
      target.id === "btn-plot" ||
      target.closest("#btn-plot") ||
      target.id === "btn-reset" ||
      target.closest("#btn-reset") ||
      target.classList?.contains("fn-del")
    ) {
      window.currentPlotMode = "2d";
    }
  },
  true,
);

document.addEventListener(
  "input",
  (e) => {
    if (e.target.classList?.contains("fn-expr")) window.currentPlotMode = "2d";
  },
  true,
);

document.addEventListener(
  "change",
  (e) => {
    const cl = e.target.classList;
    if (cl?.contains("fn-visible") || cl?.contains("fn-implicit")) {
      window.currentPlotMode = "2d";
    }
  },
  true,
);

function schedulePlot() {
  if (isPlotting) {
    plotPending = true;
    return;
  }
  const now = performance.now();
  const THROTTLE = 40;
  if (now - lastPlotTime >= THROTTLE) {
    executePlot();
  } else {
    clearTimeout(plotTimer);
    plotTimer = setTimeout(executePlot, THROTTLE - (now - lastPlotTime));
  }
}

function executePlot() {
  if (isPlotting) return;
  isPlotting = true;
  plotPending = false;
  lastPlotTime = performance.now();

  setTimeout(async () => {
    try {
      if (window.currentPlotMode === "3d") await draw3D();
      else await draw();
    } finally {
      isPlotting = false;
      if (plotPending) schedulePlot();
    }
  }, 0);
}

function normalizeForMathJs(s) {
  if (!s) return "";
  s = s.replace(/\|([^|]+)\|/g, "abs($1)");
  const supMap = {
    "\u2070": "0",
    "\u00B9": "1",
    "\u00B2": "2",
    "\u00B3": "3",
    "\u2074": "4",
    "\u2075": "5",
    "\u2076": "6",
    "\u2077": "7",
    "\u2078": "8",
    "\u2079": "9",
    "\u207F": "n",
    "\u02E3": "x",
    "\u02B8": "y",
  };
  s = s.replace(
    /[\u2070\u00B9\u00B2\u00B3\u2074-\u2079\u207F\u02E3\u02B8]+(\.[0-9]+)?/g,
    (m, p2) => {
      const base = m
        .replace(p2 || "", "")
        .split("")
        .map((c) => supMap[c])
        .join("");
      return `^(${base}${p2 || ""})`;
    },
  );
  const replacements = {
    "\u221A": "sqrt",
    "\u03C0": "pi",
    "\u03B8": "theta",
    "\u00B7": "*",
    "\u00D7": "*",
    ln: "log",
  };
  for (const [k, v] of Object.entries(replacements)) {
    s = s.replace(new RegExp(k, "g"), v);
  }
  return s;
}

const ADVANCED_KEYWORDS = [
  "integrate",
  "int ",
  "\u222B",
  "diff",
  "limit",
  "lim",
  "sum",
  "\u2211",
  "prod",
  "solve",
  "prime",
];

async function draw() {
  readDomain();
  if (window.currentPlotController) window.currentPlotController.abort();
  window.currentPlotController = new AbortController();
  const reqId = ++lastPlotReq;

  const isAnimatingGlobal =
    typeof animationId !== "undefined" && animationId !== null;
  const isAnimatingLocal =
    window.activeAnimations && Object.keys(window.activeAnimations).length > 0;
  const isFastMode =
    window.isSliderDragging || isAnimatingGlobal || isAnimatingLocal;

  const localFuncs = [];
  const remoteFuncs = [];

  state.functions.forEach((f, idx) => {
    if (!f.expr?.trim()) return;
    const exprLow = f.expr.toLowerCase();
    const isAdvanced = ADVANCED_KEYWORDS.some((k) => exprLow.includes(k));
    const isImplicitExpr = exprLow.includes("=") && /[xy]/i.test(exprLow);
    const needsRemote =
      f.implicit ||
      isImplicitExpr ||
      isAdvanced ||
      state.isComplex ||
      typeof math === "undefined";

    if (needsRemote) {
      remoteFuncs.push({
        ...f,
        origIdx: idx,
        implicit: f.implicit || isImplicitExpr,
      });
    } else {
      localFuncs.push({ ...f, origIdx: idx });
    }
  });

  let localTraces = [];
  let remoteTraces = [];
  const latexList = new Array(state.functions.length).fill("");
  let hasRemoteError = false;

  if (localFuncs.length > 0) {
    const { xMin, xMax, nPoints: nPts } = state.domain;
    const xs = Array.from(
      { length: nPts },
      (_, i) => xMin + (xMax - xMin) * (i / (nPts - 1)),
    );

    localFuncs.forEach((f) => {
      try {
        let cleanExpr = normalizeForMathJs(f.expr)
          .replace(/([0-9a-zA-Z])\s+([a-zA-Z(])/g, "$1*$2")
          .replace(/E/g, "E_const")
          .replace(/pi/gi, "pi");
        const scope = { ...state.params, E_const: Math.E };
        const compiled = math.compile(cleanExpr);

        const ys = [];
        let prevY = null;
        let yLimit = Math.max(Math.abs(xMin), Math.abs(xMax)) * 15;
        if (yLimit < 50) yLimit = 50;

        for (let i = 0; i < xs.length; i++) {
          scope.x = xs[i];
          try {
            let y = compiled.evaluate(scope);
            if (typeof y === "object" && y.re !== undefined)
              y = y.im === 0 ? y.re : NaN;

            if (Math.abs(y) > yLimit) {
              ys.push(NaN);
              prevY = NaN;
              continue;
            }

            if (prevY !== null && !isNaN(prevY) && !isNaN(y)) {
              const diff = Math.abs(y - prevY);
              const signFlipped = prevY * y < 0;
              if ((signFlipped && diff > 4) || diff > yLimit * 0.08) {
                ys.push(NaN);
              }
            }

            ys.push(y);
            prevY = y;
          } catch {
            ys.push(NaN);
            prevY = NaN;
          }
        }

        localTraces.push({
          type: "scatter",
          mode: "lines",
          x: xs,
          y: ys,
          name: window.toUnicodeMath ? window.toUnicodeMath(f.expr) : f.expr,
          line: { color: f.color, width: 2.5 },
          connectgaps: false,
          visible: f.visible ? true : "legendonly",
        });

        const taylorTrace = computeTaylorTrace(
          cleanExpr,
          xs,
          scope,
          xMin,
          xMax,
          state.params,
        );
        if (taylorTrace) localTraces.push(taylorTrace);

        try {
          let rawTex = math.parse(cleanExpr).toTex();
          rawTex = rawTex.replace(
            /\^\{\\left\(\s*([^()]+)\s*\\right\)\}/g,
            "^{$1}",
          );
          rawTex = rawTex.replace(/\^\{\(\s*([^()]+)\s*\)\}/g, "^{$1}");
          latexList[f.origIdx] = rawTex;
        } catch {}
      } catch {}
    });
  }

  if (remoteFuncs.length > 0) {
    if (!isFastMode) setStatus("Plotting\u2026");
    const payload = {
      functions: remoteFuncs.map((f) => ({
        expr: f.expr,
        name: window.toUnicodeMath ? window.toUnicodeMath(f.expr) : f.expr,
        color: f.color,
        visible: f.visible,
        implicit: !!f.implicit,
      })),
      xMin: state.domain.xMin,
      xMax: state.domain.xMax,
      yMin: viewRanges?.yr ? viewRanges.yr[0] : state.domain.xMin,
      yMax: viewRanges?.yr ? viewRanges.yr[1] : state.domain.xMax,
      nPoints: isFastMode ? 80 : state.domain.nPoints,
      params: state.params,
      isComplex: !!state.isComplex,
    };

    try {
      const res = await fetch("/api/plot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: window.currentPlotController.signal,
      });
      const data = await res.json();

      if (data.ok) {
        for (const t of data.traces) {
          if (t.type === "scattergl") t.type = "scatter";
          remoteTraces.push(t);
        }
        if (data.latex_list) {
          data.latex_list.forEach((lx, i) => {
            if (remoteFuncs[i]) latexList[remoteFuncs[i].origIdx] = lx;
          });
        }
        const errs = Array.isArray(data.errors) ? data.errors : [];
        if (errs.length) {
          hasRemoteError = true;
          if (!isFastMode) {
            const msgs = errs.slice(0, 3).map((e) => {
              const rf = remoteFuncs[e.index];
              return rf
                ? `f${rf.origIdx + 1}: ${e.error}`
                : `Error: ${e.error}`;
            });
            setStatus(msgs.join(" \u2022 "), "warn");
          }
        }
      } else {
        hasRemoteError = true;
        console.error("/api/plot failed:", data);
        if (!isFastMode) setStatus(data.error || "Plot failed", "error");
      }
    } catch (e) {
      if (e.name === "AbortError") return;
      hasRemoteError = true;
      console.error("fetch /api/plot error:", e);
      if (!isFastMode) setStatus(e.message, "error");
    }
  }

  if (reqId !== lastPlotReq) return;

  updateLatexPreview(latexList);

  const xaxis = {
    title: state.isComplex ? "Real" : "x",
    zeroline: true,
    gridcolor: "rgba(160,160,160,0.25)",
  };
  const yaxis = {
    title: state.isComplex ? "Imaginary" : "y",
    zeroline: true,
    gridcolor: "rgba(160,160,160,0.25)",
    scaleanchor: "x",
    scaleratio: 1,
  };
  if (viewRanges?.xr && viewRanges?.yr) {
    xaxis.range = viewRanges.xr;
    yaxis.range = viewRanges.yr;
  }

  const layout = {
    title: "",
    margin: { l: 50, r: 25, t: 20, b: 45 },
    dragmode: el.plot.layout?.dragmode || "zoom",
    uirevision: "permanent-state",
    xaxis,
    yaxis,
    hovermode: isFastMode ? false : "closest",
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    showlegend: true,
    legend: { orientation: "h" },
  };
  const config = {
    responsive: true,
    displaylogo: false,
    scrollZoom: true,
    staticPlot: false,
    autosizable: true,
    frameMargins: 0,
    displayModeBar: !isFastMode,
    queueLength: 0,
  };

  let merged = [...localTraces, ...remoteTraces];
  if (analysisOverlay) {
    merged = merged.concat(
      analysisOverlay.shadeTrace ? [analysisOverlay.shadeTrace] : [],
      Array.isArray(analysisOverlay.traces) ? analysisOverlay.traces : [],
      Array.isArray(analysisOverlay.markerTraces)
        ? analysisOverlay.markerTraces
        : [],
    );
  }

  await Plotly.react(el.plot, merged, layout, config);
  bindPlotEvents(el.plot);

  if (!hasRemoteError && !isFastMode) setStatus("Ready");
}

function computeTaylorTrace(cleanExpr, xs, scope, xMin, xMax, params) {
  const order = parseInt(document.getElementById("taylor-order")?.value || 0);
  const center = parseFloat(
    document.getElementById("taylor-center")?.value || 0,
  );
  if (order <= 0) return null;

  try {
    let resultExpr = "";
    let currentFunc = cleanExpr;
    for (let n = 0; n <= order; n++) {
      const deriv =
        n === 0 ? currentFunc : math.derivative(currentFunc, "x").toString();
      currentFunc = deriv;
      const coeff = math.evaluate(deriv, {
        x: center,
        ...params,
        E_const: Math.E,
      });
      if (coeff !== 0) {
        const term = `(${coeff})/${math.factorial(n)} * (x - ${center})^${n}`;
        resultExpr += (resultExpr ? " + " : "") + term;
      }
    }
    if (!resultExpr) return null;

    const tCompiled = math.compile(resultExpr);
    let yLimit = Math.max(Math.abs(xMin), Math.abs(xMax)) * 15;
    if (yLimit < 50) yLimit = 50;

    const tys = xs.map((x) => {
      scope.x = x;
      try {
        let y = tCompiled.evaluate(scope);
        if (typeof y === "object" && y.re !== undefined)
          return y.im === 0 ? y.re : NaN;
        return Math.abs(y) > yLimit ? NaN : y;
      } catch {
        return NaN;
      }
    });

    return {
      type: "scatter",
      mode: "lines",
      x: xs,
      y: tys,
      name: `Taylor (n=${order})`,
      line: { color: "#d4af37", dash: "dash", width: 2 },
      opacity: 0.8,
    };
  } catch {
    return null;
  }
}

function updateLatexPreview(latexList) {
  const key = JSON.stringify(latexList);
  if (window.lastRenderedLatex === key) return;
  window.lastRenderedLatex = key;

  const previewEl = document.getElementById("latex-preview");
  if (!previewEl) return;
  previewEl.innerHTML = "";

  if (!latexList.some((l) => l)) return;

  previewEl.style.display = "flex";
  previewEl.style.flexDirection = "column";
  previewEl.style.alignItems = "center";
  previewEl.style.gap = "8px";

  latexList.forEach((tex, i) => {
    if (!tex) return;
    const row = document.createElement("div");
    previewEl.appendChild(row);
    if (typeof katex !== "undefined") {
      const display = tex.includes("=") ? tex : `f_{${i + 1}}(x) = ${tex}`;
      katex.render(display, row, { throwOnError: false, displayMode: false });
    }
  });
}

function bindPlotEvents(gd) {
  if (!gd.__viewBound) {
    gd.__viewBound = true;
    gd.on("plotly_relayouting", () => {
      isInteracting = true;
    });
    gd.on("plotly_relayout", (e) => {
      isInteracting = false;
      if (Array.isArray(e["xaxis.range"]) && Array.isArray(e["yaxis.range"])) {
        viewRanges = { xr: [...e["xaxis.range"]], yr: [...e["yaxis.range"]] };
      } else if (e["xaxis.range[0]"] !== undefined) {
        viewRanges = {
          xr: [e["xaxis.range[0]"], e["xaxis.range[1]"]],
          yr: [e["yaxis.range[0]"], e["yaxis.range[1]"]],
        };
      } else if (e["xaxis.autorange"]) {
        viewRanges = null;
      }
    });
  }

  if (!gd.__noNativeDrag) {
    gd.__noNativeDrag = true;
    gd.addEventListener("dragstart", (e) => e.preventDefault());
    gd.addEventListener("mousedown", () => gd.focus?.());
  }

  if (!gd.__spacePanBound) {
    gd.__spacePanBound = true;
    let spaceDown = false;
    const setDrag = (mode) => Plotly.relayout(gd, { dragmode: mode });

    document.addEventListener(
      "keydown",
      (e) => {
        if (e.target.tagName !== "INPUT" && e.code === "Space") {
          e.preventDefault();
          if (!spaceDown) {
            spaceDown = true;
            setDrag("pan");
          }
        }
      },
      true,
    );
    document.addEventListener(
      "keyup",
      (e) => {
        if (e.code === "Space") {
          spaceDown = false;
          setDrag("zoom");
        }
      },
      true,
    );
    window.addEventListener("blur", () => {
      spaceDown = false;
      setDrag("zoom");
    });
  }
}

async function draw3D() {
  if (is3DBusy) {
    pending3D = true;
    return;
  }
  if (window.currentPlotController) window.currentPlotController.abort();
  is3DBusy = true;
  pending3D = false;
  window.currentPlotMode = "3d";

  const expr3d = document.getElementById("fn-3d-expr")?.value.trim();
  if (!expr3d) {
    setStatus("Please enter a 3D function", "warn");
    is3DBusy = false;
    return;
  }

  const resolution = window.isSliderDragging ? 20 : 50;

  try {
    const res = await fetch("/api/plot3d", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expr: expr3d, params: state.params, resolution }),
    });
    const data = await res.json();

    if (data.ok) {
      const trace = {
        z: data.z,
        x: data.x,
        y: data.y,
        type: "surface",
        colorscale: "Viridis",
        showscale: false,
        contours: { z: { show: false } },
      };
      const layout = {
        title: `3D: ${expr3d}`,
        uirevision: String(uiRev) || "3d-view",
        scene: {
          xaxis: { title: "X", gridcolor: "#444" },
          yaxis: { title: "Y", gridcolor: "#444" },
          zaxis: { title: "Z", gridcolor: "#444" },
          camera: el.plot.layout?.scene?.camera,
        },
        margin: { l: 0, r: 0, b: 0, t: 40 },
        paper_bgcolor: "rgba(0,0,0,0)",
        font: { color: "#ccc" },
      };

      await Plotly.react(el.plot, [trace], layout, {
        displaylogo: false,
        responsive: true,
      });
      if (!window.isSliderDragging) setStatus("3D Mode Active");
    } else {
      setStatus(data.error, "error");
    }
  } catch (e) {
    if (e.name !== "AbortError") setStatus("3D Plot Error", "error");
  } finally {
    is3DBusy = false;
    if (pending3D) setTimeout(draw3D, 5);
  }
}
