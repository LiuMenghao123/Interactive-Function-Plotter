const beautifyText = (str) => {
  if (!str) return "";
  let text = String(str);
  text = text.replace(/\bint\b/g, "∫");

  const patterns = [
    {
      reg: /integrate\((.*?), \((x|y), (.*?), (.*?)\)\)/g,
      rep: (m, f, v, a, b) => `∫${a}→${b}(${f})d${v}`,
    },
    { reg: /integrate\((.*?), (x|y)\)/g, rep: (m, f, v) => `∫(${f})d${v}` },
    {
      reg: /Sum\((.*?), \((k|n|i), (.*?), (.*?)\)\)/g,
      rep: (m, f, v, a, b) => `∑${a}→${b}(${f})`,
    },
    { reg: /diff\((.*?), (x|y)\)/g, rep: (m, f, v) => `∂(${f})/∂${v}` },
    {
      reg: /limit\((.*?), (x|y), (.*?)\)/g,
      rep: (m, f, v, a) => `lim ${v}→${a} (${f})`,
    },
    { reg: /abs\((.*?)\)/g, rep: (m, inner) => `|${inner}|` },
  ];

  for (const p of patterns) text = text.replace(p.reg, p.rep);

  const replacements = {
    sqrt: "√",
    pi: "π",
    theta: "θ",
    alpha: "α",
    beta: "β",
    gamma: "γ",
    delta: "δ",
    epsilon: "ε",
    mu: "μ",
    sigma: "σ",
    phi: "φ",
    omega: "ω",
    "<=": "≤",
    ">=": "≥",
    "!=": "≠",
    "->": "→",
    "*": "·",
  };

  for (const [key, sym] of Object.entries(replacements)) {
    text = text.replaceAll(key, sym);
  }

  text = text.replace(/\bexp\(/g, "exp(");
  text = text.replace(/\bsin\(/g, "sin(");
  text = text.replace(/\bcos\(/g, "cos(");
  text = text.replace(/\btan\(/g, "tan(");
  text = text.replace(/\blog\(/g, "log(");
  text = text.replace(/\bln\(/g, "ln(");

  const supMap = {
    0: "⁰",
    1: "¹",
    2: "²",
    3: "³",
    4: "⁴",
    5: "⁵",
    6: "⁶",
    7: "⁷",
    8: "⁸",
    9: "⁹",
    "+": "⁺",
    "-": "⁻",
    "=": "⁼",
    "(": "⁽",
    ")": "⁾",
    n: "ⁿ",
    i: "ⁱ",
    a: "ᵃ",
    b: "ᵇ",
    k: "ᵏ",
    m: "ᵐ",
    x: "ˣ",
    y: "ʸ",
  };

  const subMap = {
    0: "₀",
    1: "₁",
    2: "₂",
    3: "₃",
    4: "₄",
    5: "₅",
    6: "₆",
    7: "₇",
    8: "₈",
    9: "₉",
    "+": "₊",
    "-": "₋",
    "=": "₌",
    "(": "₍",
    ")": "₎",
    a: "ₐ",
    e: "ₑ",
    i: "ᵢ",
    j: "ⱼ",
    k: "ₖ",
    l: "ₗ",
    m: "ₘ",
    n: "ₙ",
    o: "ₒ",
    p: "ₚ",
    r: "ᵣ",
    s: "ₛ",
    t: "ₜ",
    u: "ᵤ",
    v: "ᵥ",
    x: "ₓ",
  };

  text = text.replace(/\^([0-9+\-=()nabkmixy]+)/g, (m, p1) => {
    return p1
      .split("")
      .map((c) => supMap[c] || c)
      .join("");
  });

  text = text.replace(/_([0-9+\-=()aeijklmnoprstuvx]+)/g, (m, p1) => {
    return p1
      .split("")
      .map((c) => subMap[c] || c)
      .join("");
  });

  return text;
};

const init = () => {
  state = loadState();
  state.functions = state.functions.map((f) => ({ ...f, id: f.id || uid() }));
  renderDomain();
  renderFunctions();
  renderAnalyzeTargets();
  if (typeof renderGalleryMath === "function") renderGalleryMath();
  wire();

  const fn3d = document.getElementById("fn-3d-expr");
  if (fn3d) {
    applySymbolReplacements(fn3d);
    _last3DVal = fn3d.value;
  }

  scheduleParams(0);
  schedulePlot(0);
  setupAutocomplete();
};
window.addEventListener("DOMContentLoaded", init);

let activeInput = null;
const kbEl = document.getElementById("virtual-keyboard");

const applySymbolReplacements = (input) => {
  if (!input || typeof input.value !== "string") return;
  const oldVal = input.value;
  const newVal = beautifyText(oldVal);
  if (oldVal !== newVal) {
    const hasFocus = document.activeElement === input;
    const cursor = input.selectionStart || 0;
    input.value = newVal;
    if (hasFocus) {
      input.selectionStart = input.selectionEnd = Math.max(
        0,
        cursor - (oldVal.length - newVal.length),
      );
    }
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }
};

document.addEventListener("input", (e) => {
  const isFnInput =
    e.target.classList && e.target.classList.contains("fn-expr");
  const isCalcInput = e.target.id === "calc-input";
  const isSearchInput = e.target.id === "nav-search-input";

  if (isFnInput || isCalcInput || isSearchInput) {
    applySymbolReplacements(e.target);
    if (isFnInput) {
      const idx = e.target.dataset.idx;
      if (idx !== undefined) {
        state.functions[idx].expr = e.target.value;
        schedulePlot();
      }
    }
  }
});
const insertAtCursor = (input, value, offset = 0) => {
  if (!input) return;
  const start = input.selectionStart;
  const end = input.selectionEnd;
  const oldText = input.value;
  const contentToInsert = beautifyText(value);
  input.value =
    oldText.substring(0, start) + contentToInsert + oldText.substring(end);
  applySymbolReplacements(input);
  const newPos = start + contentToInsert.length + offset;
  input.selectionStart = input.selectionEnd = Math.max(0, newPos);
  input.dispatchEvent(new Event("input", { bubbles: true }));

  if (input.id === "fn-3d-expr" && typeof draw3D === "function") {
    draw3D();
  }
};
const backspaceAtCursor = (input) => {
  if (!input) return;
  const start = input.selectionStart;
  const end = input.selectionEnd;
  const text = input.value;
  if (start === end && start > 0) {
    input.value = text.substring(0, start - 1) + text.substring(end);
    input.selectionStart = input.selectionEnd = start - 1;
  } else if (start !== end) {
    input.value = text.substring(0, start) + text.substring(end);
    input.selectionStart = input.selectionEnd = start;
  }
  input.dispatchEvent(new Event("input", { bubbles: true }));
};

const closeKeyboard = () => {
  if (kbEl) kbEl.style.display = "none";
};

document.addEventListener("focusin", (e) => {
  if (
    e.target.tagName === "INPUT" &&
    e.target.type === "text" &&
    e.target.id !== "ai-input"
  ) {
    activeInput = e.target;
    if (kbEl) {
      kbEl.style.display = "block";
    }
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closeKeyboard();
    if (activeInput) activeInput.blur();
  }
});

document.addEventListener("DOMContentLoaded", () => {
  if (!kbEl) return;

  const tabs = kbEl.querySelectorAll(".kb-tab");
  const panels = kbEl.querySelectorAll(".kb-panel");
  const hideBtn = document.getElementById("kb-hide");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      panels.forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById(tab.dataset.target).classList.add("active");
    });
  });

  if (hideBtn) {
    hideBtn.addEventListener("click", closeKeyboard);
  }

  kbEl.querySelectorAll(".kb-key").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (!activeInput) return;

      if (btn.id === "kb-bs") {
        backspaceAtCursor(activeInput);
      } else if (btn.id === "kb-go") {
        closeKeyboard();
        if (typeof schedulePlot === "function") schedulePlot(0);
      } else {
        const val = btn.dataset.val || btn.textContent;
        const offset = btn.dataset.offset ? parseInt(btn.dataset.offset) : 0;
        insertAtCursor(activeInput, val, offset);
      }
      activeInput.focus();
    });
  });

  kbEl.addEventListener("mousedown", (e) => e.preventDefault());
});
