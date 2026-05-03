const wire = () => {
  el.btnAdd.addEventListener("click", () => addFunction("", "#2ca02c"));
  el.btnPlot.addEventListener("click", () => schedulePlot(0));
  el.btnReset.addEventListener("click", resetAll);
  const oldSearch = document.getElementById("nav-search-input");
  const searchInput = oldSearch ? oldSearch.cloneNode(true) : null;
  if (oldSearch && searchInput)
    oldSearch.parentNode.replaceChild(searchInput, oldSearch);

  const _PLOT_IGNORED = new Set([
    "sin",
    "cos",
    "tan",
    "cot",
    "sec",
    "csc",
    "asin",
    "acos",
    "atan",
    "acot",
    "asec",
    "acsc",
    "sinh",
    "cosh",
    "tanh",
    "asinh",
    "acosh",
    "atanh",
    "log",
    "ln",
    "exp",
    "sqrt",
    "root",
    "abs",
    "arg",
    "conj",
    "floor",
    "ceil",
    "min",
    "max",
    "pi",
    "e",
    "oo",
    "inf",
    "nan",
    "i",
    "integrate",
    "int",
    "limit",
    "lim",
    "diff",
    "derive",
    "der",
    "factor",
    "simplify",
    "series",
    "sum",
    "summation",
    "product",
    "prod",
    "gcd",
    "lcm",
    "solve",
    "sol",
    "expand",
    "apart",
    "pfrac",
    "together",
    "comb",
    "roots",
    "mean",
    "avg",
    "median",
    "std",
    "stats",
    "pfactors",
    "primefactors",
    "nextprime",
    "nprime",
    "divisors",
    "rank",
    "trace",
    "tr",
    "transpose",
    "tp",
    "id",
    "identity",
    "randm",
    "random",
    "matrix",
    "plot",
    "graph",
    "plot3d",
    "surf",
    "surface",
  ]);

  const _isSymbolToken = (s) => /^[A-Za-z_][A-Za-z0-9_]*$/.test(s || "");

  const _parsePlot2D = (clean) => {
    const m = clean.match(/^(plot|graph)\s+(.+)$/i);
    if (!m) return null;

    const body = m[2].trim();
    const args = body.split(/\s+/);

    let expr = body;
    let xmin = null;
    let xmax = null;

    if (args.length >= 4 && _isSymbolToken(args[args.length - 3])) {
      expr = args.slice(0, -3).join(" ").trim();
      xmin = args[args.length - 2];
      xmax = args[args.length - 1];
    }

    if (!expr) return null;

    return {
      expr,
      calc: false,
      plot: true,
      plot3d: false,
      xMin: xmin,
      xMax: xmax,
    };
  };

  const _BOUND_TOKEN =
    /^[+\-]?(?:\d+(?:\.\d+)?(?:\/\d+(?:\.\d+)?)?|pi|oo|inf|∞)$/i;

  const normalizeBoundToken = (s) => {
    const t = String(s || "")
      .trim()
      .toLowerCase();
    if (t === "∞" || t === "inf" || t === "+inf" || t === "+oo") return "oo";
    if (t === "-∞" || t === "-inf" || t === "-oo") return "-oo";
    return s;
  };

  const normalizeShortIntSyntax = (raw) => {
    let s = (raw || "").trim();
    if (!s) return null;

    if (s.startsWith("∫")) {
      s = "int " + s.slice(1).trim();
    }

    if (!/^int\b/i.test(s)) return null;

    const body = s.replace(/^int\b/i, "").trim();
    if (!body) return null;

    const parts = body.split(/\s+/);
    if (
      parts.length >= 3 &&
      _BOUND_TOKEN.test(parts[parts.length - 2]) &&
      _BOUND_TOKEN.test(parts[parts.length - 1])
    ) {
      const expr = parts.slice(0, -2).join(" ").trim();
      const a = normalizeBoundToken(parts[parts.length - 2]);
      const b = normalizeBoundToken(parts[parts.length - 1]);
      if (!expr) return null;
      return `integrate(${expr}, (x, ${a}, ${b}))`;
    }

    return `integrate(${body}, x)`;
  };

  const wolframPreprocess = (s) => {
    let clean = s.trim();

    const normalizedShortInt = normalizeShortIntSyntax(clean);
    if (normalizedShortInt) {
      return {
        expr: normalizedShortInt,
        calc: true,
        plot: false,
        plot3d: false,
        xMin: null,
        xMax: null,
      };
    }

    if (clean.includes("[[") && !clean.toLowerCase().includes("matrix")) {
      clean = clean.replace(/\[\[.*?\]\]/g, (m) => `Matrix(${m})`);
    }

    const plot3dMatch = clean.match(/^(plot3d|surf|surface)\s+(.+)/i);
    if (plot3dMatch) {
      return {
        expr: plot3dMatch[2].trim(),
        calc: false,
        plot: false,
        plot3d: true,
      };
    }

    const parsed2D = _parsePlot2D(clean);
    if (parsed2D) return parsed2D;

    const isMatrix = clean.includes("Matrix(");
    const isEq = clean.includes("=");
    const isCmd =
      /^(det|inv|eigenvals|solve|sol|limit|lim|factor|fac|expand|exp|simplify|sim|prime|isprime|nextprime|nprime|stats|derive|der|id|identity|randm|random|gcd|lcm|roots|pfactors|primefactors|divisors|rank|trace|tr|transpose|tp|mean|avg|median|std|abs|conj|arg|floor|ceil|min|max)/i.test(
        clean,
      );
    const isCalculus =
      /^(diff|d\/dx|d\/dy|d\/dz|integrate|int|∫|sum|summation|prod|product|series|ser)/i.test(
        clean,
      );
    const isDefinite =
      /^(integrate|int|∫|lim|limit|sum|summation|prod|product)\s+(.+?)\s+([^\s]+)\s+([^\s]+)$/i.test(
        clean.replace(/\s+detail$/i, ""),
      );
    const hasX = /(^|[^a-zA-Z])x([^a-zA-Z]|$)/i.test(clean);
    const hasY = /(^|[^a-zA-Z])y([^a-zA-Z]|$)/i.test(clean);
    const hasI = /(^|[^a-zA-Z])[iI]([^a-zA-Z]|$)/.test(clean);
    const looks3D = hasX && hasY && !isEq && !isMatrix && !isCmd && !isCalculus;

    return {
      expr: clean,
      calc: isMatrix || isEq || isCmd || isCalculus || (!hasX && !hasY) || hasI,
      plot:
        !looks3D &&
        ((isCalculus && !isDefinite) ||
          (hasI && !isCmd) ||
          (hasX && !isMatrix && !isEq && !isCmd && !isCalculus)),
      plot3d: looks3D,
      xMin: null,
      xMax: null,
    };
  };

  searchInput?.addEventListener("keydown", async (e) => {
    if (e.key !== "Enter") return;

    if (document.activeElement) document.activeElement.blur();
    if (typeof closeKeyboard === "function") closeKeyboard();

    let val = searchInput.value.trim();
    if (!val) return;

    let wantDetail = false;
    if (val.toLowerCase().endsWith(" detail")) {
      wantDetail = true;
      val = val.substring(0, val.length - 7).trim();
    }

    searchInput.classList.remove("pulse-effect");
    void searchInput.offsetWidth;
    searchInput.classList.add("pulse-effect");

    const res = wolframPreprocess(val);

    if (wantDetail && (res.plot || res.plot3d) && !res.calc) {
      alert(
        "Step-by-step details are not available for pure plotting functions.",
      );
      return;
    }

    if (res.plot3d) {
      const input3d = document.getElementById("fn-3d-expr");
      if (input3d) {
        input3d.value =
          typeof window.toUnicodeMath === "function"
            ? window.toUnicodeMath(res.expr)
            : res.expr;
        if (typeof applySymbolReplacements === "function")
          applySymbolReplacements(input3d);
      }
      window.currentPlotMode = "3d";
      if (typeof updateParams === "function") await updateParams();
      if (typeof draw3D === "function") await draw3D();
      searchInput.value = "";
      return;
    }

    if (res.plot && typeof addFunction === "function") {
      if (res.xMin != null && res.xMax != null) {
        const xMinEl = document.getElementById("xMin");
        const xMaxEl = document.getElementById("xMax");
        if (xMinEl) xMinEl.value = res.xMin;
        if (xMaxEl) xMaxEl.value = res.xMax;
        if (typeof readDomain === "function") readDomain();
      }

      addFunction(res.expr, "#d4af37");
      window.currentPlotMode = "2d";

      if (typeof scheduleParams === "function") scheduleParams(0);
      if (typeof schedulePlot === "function") schedulePlot(0);
    }

    if (res.calc) {
      const cInput = document.getElementById("calc-input");
      const cBox = document.getElementById("calc-box");
      if (cInput) cInput.value = res.expr;
      if (cBox) cBox.style.display = "flex";
      if (typeof window.doCalc === "function") window.doCalc(null, wantDetail);
    }

    searchInput.value = "";
    return;
  });

  const complexBtn = document.createElement("button");
  complexBtn.id = "btn-complex-toggle";
  complexBtn.className = "btn secondary";
  complexBtn.style.marginLeft = "10px";
  complexBtn.textContent = "COMPLEX: OFF";

  if (el.btnPlot && el.btnPlot.parentNode) {
    el.btnPlot.parentNode.insertBefore(complexBtn, el.btnPlot.nextSibling);
  }

  complexBtn.addEventListener("click", () => {
    state.isComplex = !state.isComplex;
    complexBtn.textContent = state.isComplex ? "COMPLEX: ON" : "COMPLEX: OFF";
    complexBtn.classList.toggle("active-neon", state.isComplex);
    schedulePlot();
  });
  el.btnShare.addEventListener("click", copyShareLink);

  const btnSaveHistory = document.getElementById("btn-save-history");
  if (btnSaveHistory) {
    btnSaveHistory.addEventListener("click", async () => {
      if (!document.querySelector(".btn-auth-logout")) {
        showAuthAlert(
          "Saving workspace history requires system authentication.",
        );
        return;
      }
      try {
        const res = await fetch("/api/history/save", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ functions: state.functions }),
        });
        const data = await res.json();
        if (data.ok) {
          if (typeof setStatus === "function")
            setStatus("Workspace saved to cloud.");
          else alert("Saved to cloud.");
        } else {
          alert("Error: " + data.error);
        }
      } catch (e) {
        alert("Error: " + e.message);
      }
    });
  }

  const btnLoadHistory = document.getElementById("btn-load-history");
  if (btnLoadHistory) {
    btnLoadHistory.addEventListener("click", async () => {
      if (!document.querySelector(".btn-auth-logout")) {
        showAuthAlert(
          "Loading workspace history requires system authentication.",
        );
        return;
      }
      try {
        const res = await fetch("/api/history/load");
        const data = await res.json();
        if (data.ok) {
          if (data.functions && data.functions.length > 0) {
            state.functions = data.functions;
            saveState();
            renderFunctions();

            document
              .querySelectorAll(".fn-expr")
              .forEach(applySymbolReplacements);

            schedulePlot(0);
            if (typeof setStatus === "function")
              setStatus("History loaded from cloud.");
            else alert("History loaded.");
          } else {
            alert("No saved history found in cloud.");
          }
        } else {
          alert("Error: " + data.error);
        }
      } catch (e) {
        alert("Error: " + e.message);
      }
    });
  }

  bindVisualModes();
};
