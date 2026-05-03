const _BOUND_TOKEN_CALC =
  /^[+\-]?(?:\d+(?:\.\d+)?(?:\/\d+(?:\.\d+)?)?|pi|oo|inf|∞)$/i;

const normalizeBoundTokenForCalc = (s) => {
  const t = String(s || "")
    .trim()
    .toLowerCase();
  if (t === "∞" || t === "inf" || t === "+inf" || t === "+oo") return "oo";
  if (t === "-∞" || t === "-inf" || t === "-oo") return "-oo";
  return s;
};

const normalizeShortIntSyntaxForCalc = (raw) => {
  let s = (raw || "").trim();
  if (!s) return s;

  if (s.startsWith("∫")) {
    s = "int " + s.slice(1).trim();
  }

  if (!/^int\b/i.test(s)) return s;

  const body = s.replace(/^int\b/i, "").trim();
  if (!body) return s;

  const parts = body.split(/\s+/);
  if (
    parts.length >= 3 &&
    _BOUND_TOKEN_CALC.test(parts[parts.length - 2]) &&
    _BOUND_TOKEN_CALC.test(parts[parts.length - 1])
  ) {
    const expr = parts.slice(0, -2).join(" ").trim();
    const a = normalizeBoundTokenForCalc(parts[parts.length - 2]);
    const b = normalizeBoundTokenForCalc(parts[parts.length - 1]);
    return `integrate(${expr}, (x, ${a}, ${b}))`;
  }

  return `integrate(${body}, x)`;
};

const formatMatrixToLatex = (str) => {
  if (!str) return "";
  let s = String(str).trim();
  s = s.replace(/\*\*(\d+)/g, "^{$1}");
  s = s.replace(/\*/g, " \\cdot ");
  s = s.replace(/I/g, "i");
  s = s.replace(/Matrix\((.*?)\)/g, "$1");
  s = s.replace(/\[\[(.*?)\]\]/g, (match, inner) => {
    let rows = inner.split(/\]\s*,\s*\[/);
    let body = rows
      .map((r) =>
        r
          .replace(/[\[\]]/g, "")
          .split(",")
          .join(" & "),
      )
      .join(" \\\\ ");
    return `\\begin{pmatrix} ${body} \\end{pmatrix}`;
  });
  s = s.replace(/(-?\d+)\/(\d+)/g, "\\frac{$1}{$2}");
  s = s.replace(/sqrt\((.*?)\)/g, "\\sqrt{$1}");
  return s;
};

window.doCalc = async (e, wantDetail = false) => {
  if (e && e.preventDefault) e.preventDefault();
  const cInput = document.getElementById("calc-input");
  const cRes = document.getElementById("calc-res");
  const cLatex = document.getElementById("calc-latex-res");
  if (!cInput?.value || !cLatex) return;

  let safeExpr = cInput.value.replace(/·/g, "*").replace(/×/g, "*");

  if (safeExpr.toLowerCase().endsWith(" detail")) {
    wantDetail = true;
    safeExpr = safeExpr.substring(0, safeExpr.length - 7).trim();
    cInput.value = safeExpr;
  }

  safeExpr = normalizeShortIntSyntaxForCalc(safeExpr);

  if (safeExpr.includes("[[") && !safeExpr.includes("Matrix(")) {
    safeExpr = safeExpr.replace(/\[\[.*?\]\]/g, (match) => `Matrix(${match})`);
  }

  if (safeExpr.toLowerCase().endsWith(" detail")) {
    wantDetail = true;
    safeExpr = safeExpr.substring(0, safeExpr.length - 7).trim();
    cInput.value = safeExpr;
  }

  try {
    cRes.style.color = "#d4af37";
    cRes.textContent = "Computing...";

    cLatex.innerHTML = `
            <style>
                #calc-latex-res .katex-display { margin: 0 !important; padding: 2px 0 !important; text-align: left !important; }
                .math-scroll { width: 100%; overflow-x: auto; overflow-y: auto; max-height: 140px; margin-bottom: 12px; border-bottom: 1px solid rgba(0,223,216,0.1); padding-bottom: 8px; text-align: left; }
                .math-scroll::-webkit-scrollbar { height: 6px; width: 6px; }
                .math-scroll::-webkit-scrollbar-thumb { background: rgba(0,223,216,0.3); border-radius: 4px; }
            </style>
        `;

    const response = await fetch("/api/calc", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expr: safeExpr, detail: wantDetail }),
    });
    const data = await response.json();

    if (data.ok) {
      cRes.textContent = "";

      if (data.interpretation && /[a-zA-Z]/.test(safeExpr)) {
        const interpBox = document.createElement("div");
        interpBox.className = "math-scroll";
        interpBox.style.borderBottom = "1px dashed rgba(0,223,216,0.2)";
        interpBox.style.marginBottom = "8px";
        interpBox.style.paddingBottom = "8px";
        interpBox.innerHTML = `<div style="font-size:12px; color:#a8b3d6; font-weight:bold; margin-bottom:4px;">INPUT INTERPRETATION</div>`;
        const interpContent = document.createElement("div");
        if (typeof katex !== "undefined") {
          katex.render(data.interpretation, interpContent, {
            throwOnError: false,
            displayMode: true,
          });
        } else {
          interpContent.textContent = data.interpretation;
        }
        interpBox.appendChild(interpContent);
        cLatex.appendChild(interpBox);
      }

      const parts = data.result.split(/\s*\|\s*/);
      parts.forEach((part, index) => {
        let [label, content] = part.includes(":")
          ? part.split(/:\s*(.+)/)
          : [null, part];
        if (!label) label = "Result";
        const scrollBox = document.createElement("div");
        scrollBox.className = "math-scroll";
        if (index === parts.length - 1) {
          scrollBox.style.borderBottom = "none";
          scrollBox.style.marginBottom = "0";
          scrollBox.style.paddingBottom = "0";
        }
        const labelDiv = document.createElement("div");
        labelDiv.style.fontSize = "12px";
        labelDiv.style.color = "#a8b3d6";
        labelDiv.style.textTransform = "uppercase";
        labelDiv.style.fontWeight = "bold";
        labelDiv.style.marginBottom = "8px";
        labelDiv.textContent = label.trim();
        scrollBox.appendChild(labelDiv);
        const mathContent = document.createElement("div");
        let latexStr =
          typeof formatMatrixToLatex === "function"
            ? formatMatrixToLatex(content)
            : content;
        if (typeof katex !== "undefined") {
          katex.render(latexStr, mathContent, {
            throwOnError: false,
            displayMode: true,
          });
        } else {
          mathContent.textContent = content;
        }
        scrollBox.appendChild(mathContent);
        cLatex.appendChild(scrollBox);
      });

      if (data.decimal) {
        const decBox = document.createElement("div");
        decBox.className = "math-scroll";
        decBox.style.marginTop = "8px";
        decBox.style.borderTop = "1px dashed rgba(0,223,216,0.2)";
        decBox.style.paddingTop = "8px";
        decBox.style.borderBottom = "none";
        decBox.style.marginBottom = "0";
        decBox.style.paddingBottom = "0";
        decBox.innerHTML = `<div style="font-size:12px; color:#a8b3d6; font-weight:bold; margin-bottom:4px;">DECIMAL APPROXIMATION</div><div style="font-family:'JetBrains Mono', monospace; color:#fff; font-size:14px;">≈ ${data.decimal}</div>`;
        cLatex.appendChild(decBox);
      }

      const stepsContent = document.getElementById("steps-content");
      const hasSteps = Array.isArray(data.steps) && data.steps.length > 0;

      if (stepsContent) {
        if (hasSteps) {
          stepsContent.innerHTML = "";
          data.steps.forEach((step, idx) => {
            const stepDiv = document.createElement("div");
            stepDiv.className = "step-card-cyber";
            stepDiv.innerHTML = `
                <h4>STEP ${idx + 1}: ${step.title}</h4>
                <div class="step-latex"></div>
            `;
            const mathDiv = stepDiv.querySelector(".step-latex");
            if (typeof katex !== "undefined") {
              katex.render(step.latex, mathDiv, {
                throwOnError: false,
                displayMode: true,
              });
            } else {
              mathDiv.textContent = step.latex;
            }
            stepsContent.appendChild(stepDiv);
          });
        } else if (wantDetail) {
          stepsContent.innerHTML = `
            <div class="empty-state-cyber" style="padding:24px; text-align:center;">
                <b style="display:block; margin-bottom:8px;">No detailed steps were generated.</b>
                <span style="opacity:0.8;">The calculator result is shown above, but the step engine returned no steps for this input.</span>
            </div>
        `;
        }
      }

      if (wantDetail && hasSteps) {
        const calcBox = document.getElementById("calc-box");
        if (calcBox) {
          calcBox.classList.remove("calc-animate-show");
          calcBox.style.display = "none";
        }
        if (typeof closeKeyboard === "function") closeKeyboard();
        if (document.activeElement) document.activeElement.blur();
        setTimeout(() => {
          stepsContent.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 100);
      }
    } else {
      cRes.style.color = "#ff6a6a";
      cRes.textContent = data.error || "Syntax Error";
    }
  } catch (err) {
    cRes.textContent = "Error";
  }
};

const oldEvalBtn = document.getElementById("calc-eval-btn");
const evalBtn = oldEvalBtn ? oldEvalBtn.cloneNode(true) : null;
if (oldEvalBtn && evalBtn) {
  oldEvalBtn.parentNode.replaceChild(evalBtn, oldEvalBtn);
  evalBtn.onclick = window.doCalc;
}

const oldCInput = document.getElementById("calc-input");
const cInputForEnter = oldCInput ? oldCInput.cloneNode(true) : null;
if (oldCInput && cInputForEnter) {
  oldCInput.parentNode.replaceChild(cInputForEnter, oldCInput);
  cInputForEnter.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      window.doCalc(e, true);
    }
  });
}

renderMatrixGrid();
