const el = {
  fnList: document.getElementById("fn-list"),
  btnAdd: document.getElementById("btn-add"),
  btnPlot: document.getElementById("btn-plot"),
  btnReset: document.getElementById("btn-reset"),
  btnShare: document.getElementById("btn-share"),
  xMin: document.getElementById("xMin"),
  xMax: document.getElementById("xMax"),
  nPoints: document.getElementById("nPoints"),
  params: document.getElementById("params"),
  status: document.getElementById("status"),
  plot: document.getElementById("plot-div"),
  fnRowTpl: document.getElementById("fn-row-template"),
  paramTpl: document.getElementById("param-template"),
  anFn: document.getElementById("an-fn"),
  anA: document.getElementById("an-a"),
  anB: document.getElementById("an-b"),
  anD1: document.getElementById("an-d1"),
  anD2: document.getElementById("an-d2"),
  anMark: document.getElementById("an-mark"),
  anArea: document.getElementById("an-area"),
  btnAnalyze: document.getElementById("btn-analyze"),
  btnClearAnalysis: document.getElementById("btn-clear-analysis"),
  anOut: document.getElementById("an-out"),
};

const setStatus = (msg, kind = "") => {
  el.status.className = "status" + (kind ? ` ${kind}` : "");
  el.status.textContent = msg || "";
};

const renderDomain = () => {
  el.xMin.value = state.domain.xMin;
  el.xMax.value = state.domain.xMax;
  el.nPoints.value = state.domain.nPoints;
};

const readDomain = () => {
  const xMin = toNum(el.xMin.value, state.domain.xMin);
  const xMax = toNum(el.xMax.value, state.domain.xMax);
  const nPoints = clamp(
    toNum(el.nPoints.value, state.domain.nPoints),
    50,
    5000,
  );
  state.domain = { xMin, xMax, nPoints };
};
