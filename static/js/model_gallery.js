const renderGalleryMath = () => {
  const elements = document.querySelectorAll(".latex-math");
  if (typeof katex === "undefined") {
    setTimeout(renderGalleryMath, 100);
    return;
  }
  elements.forEach((el) => {
    if (el.getAttribute("data-rendered") === "true") return;

    const rawFormula = el.getAttribute("data-formula") || el.textContent.trim();
    el.setAttribute("data-formula", rawFormula);

    try {
      katex.render(rawFormula, el, {
        throwOnError: false,
        displayMode: false,
      });
      el.setAttribute("data-rendered", "true");
    } catch (e) {}
  });
};

const loadPreset = async (type) => {
  const presets = {
    interference: {
      expr: "sin(5*x) + sin(5.5*x)",
      xMin: -20,
      xMax: 20,
      is3D: false,
    },
    wavepacket: {
      expr: "exp(-(x/5)^2) * cos(2*x)",
      xMin: -20,
      xMax: 20,
      is3D: false,
    },
    sombrero: { expr: "sin(sqrt(x^2 + y^2)) / sqrt(x^2 + y^2)", is3D: true },
    saddle: { expr: "x^2 - y^2", is3D: true },
    heart: {
      expr: "sqrt(abs(x))-0.7*(4-x*x)^(0.01) + sqrt(cos(x))*cos(300*x)",
      xMin: -2,
      xMax: 2,
      is3D: false,
    },
    butterfly: {
      expr: "exp(sin(x)) - 2*cos(4*x) + sin((2*x-pi)/24)^5",
      xMin: -10,
      xMax: 10,
      is3D: false,
    },
    bessel: { expr: "sin(x)/x", xMin: -20, xMax: 20, is3D: false },
    lennard: {
      expr: "4 * ((1/x)^12 - (1/x)^6)",
      xMin: 0.85,
      xMax: 3,
      is3D: false,
    },
    monkey: { expr: "x^3 - 3*x*y^2", is3D: true },
    soliton: { expr: "(2/(exp(x)+exp(-x)))^2", xMin: -5, xMax: 5, is3D: false },
    fresnel: { expr: "sin(x^2)", xMin: -10, xMax: 10, is3D: false },
    topologist: { expr: "sin(1/x)", xMin: -1, xMax: 1, is3D: false },
  };

  const data = presets[type];
  if (!data) return;

  const displayExpr =
    typeof window.toUnicodeMath === "function"
      ? window.toUnicodeMath(data.expr)
      : data.expr;

  if (data.is3D) {
    const input3d = document.getElementById("fn-3d-expr");
    if (input3d) {
      input3d.value = displayExpr;
    }
    if (typeof draw3D === "function") await draw3D();
  } else {
    viewRanges = null;
    uiRev++;

    if (state.functions.length === 0 && typeof addFunction === "function")
      addFunction();

    state.functions.forEach((f, i) => {
      if (i === 0) {
        f.expr = data.expr;
        f.implicit = false;
        f.visible = true;
      } else {
        f.visible = false;
      }
    });

    document.getElementById("xMin").value = data.xMin;
    document.getElementById("xMax").value = data.xMax;

    saveState();
    if (typeof renderFunctions === "function") renderFunctions();

    const fnInputs = document.querySelectorAll(".fn-expr");
    if (fnInputs[0]) fnInputs[0].value = displayExpr;

    if (typeof updateParams === "function") updateParams();
    if (typeof schedulePlot === "function") schedulePlot(0);
  }

  setTimeout(() => {
    if (window.Plotly) Plotly.Plots.resize(document.getElementById("plot-div"));
  }, 100);
};

window.addEventListener("load", renderGalleryMath);
