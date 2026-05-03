const showAuthAlert = (message) => {
  const overlay = document.createElement("div");
  overlay.className = "auth-alert-overlay";
  overlay.style.background = "rgba(0,0,0,0.55)";
  overlay.style.backdropFilter = "blur(4px)";
  overlay.style.webkitBackdropFilter = "blur(4px)";

  const box = document.createElement("div");
  box.className = "auth-alert-box";
  box.style.background = "#171a1d";
  box.style.border = "1px solid #d4af37";
  box.style.outline = "1px solid #5a3a0a";
  box.style.outlineOffset = "0";
  box.style.boxShadow =
    "0 0 0 1px rgba(0,0,0,0.65), 0 18px 40px rgba(0,0,0,0.45)";
  box.style.borderRadius = "0";
  box.style.padding = "42px";

  const title = document.createElement("div");
  title.className = "auth-alert-title";
  title.textContent = "Authentication Required";
  title.style.color = "#e7dcc0";
  title.style.borderBottom = "1px solid #d4af37";
  title.style.paddingBottom = "12px";
  title.style.marginBottom = "16px";
  title.style.letterSpacing = "0.04em";
  title.style.fontWeight = "700";

  const text = document.createElement("div");
  text.className = "auth-alert-text";
  text.textContent = message;
  text.style.color = "#e8eaed";
  text.style.marginBottom = "18px";

  const btnLogin = document.createElement("button");
  btnLogin.className = "auth-alert-btn-primary";
  btnLogin.textContent = "INITIALIZE LOGIN";
  btnLogin.style.background = "#1b1f23";
  btnLogin.style.border = "1px solid #d4af37";
  btnLogin.style.outline = "1px solid #5a3a0a";
  btnLogin.style.boxShadow = "0 0 0 1px rgba(0,0,0,0.65)";
  btnLogin.style.borderRadius = "0";
  btnLogin.style.color = "#e7dcc0";
  btnLogin.onclick = () => (window.location.href = "/login");

  const btnCancel = document.createElement("button");
  btnCancel.className = "auth-alert-btn-cancel";
  btnCancel.textContent = "DISMISS";
  btnCancel.style.background = "#1b1f23";
  btnCancel.style.border = "1px solid #d4af37";
  btnCancel.style.outline = "1px solid #5a3a0a";
  btnCancel.style.boxShadow = "0 0 0 1px rgba(0,0,0,0.65)";
  btnCancel.style.borderRadius = "0";
  btnCancel.style.color = "#e7dcc0";
  btnCancel.onclick = () => document.body.removeChild(overlay);

  box.appendChild(title);
  box.appendChild(text);
  box.appendChild(btnLogin);
  box.appendChild(btnCancel);
  overlay.appendChild(box);
  document.body.appendChild(overlay);
};

const resetAll = async () => {
  uiRev++;
  state = defaultState();
  viewRanges = null;
  analysisOverlay = null;
  saveState();
  renderDomain();
  renderFunctions();

  document.querySelectorAll(".fn-expr").forEach(applySymbolReplacements);

  scheduleParams(0);
  schedulePlot(0);
  try {
    await Plotly.relayout(el.plot, {
      "xaxis.autorange": true,
      "yaxis.autorange": true,
    });
  } catch {}
};

const copyShareLink = async () => {
  writeStateToUrl();
  const url = location.href;
  try {
    await navigator.clipboard.writeText(url);
    setStatus("Share link copied");
  } catch {
    setStatus("Could not copy link", "warn");
  }
};

window.activeAnimations = window.activeAnimations || {};
window.renderParamsUI = (params) => {
  const container =
    document.getElementById("params-list") || document.getElementById("params");
  if (!container) return;

  container.innerHTML = params
    .map((p) => {
      const isPlaying = window.activeAnimations[p.name];
      const btnText = isPlaying ? "⏸" : "▶";
      const neonClass = isPlaying ? "active-neon" : "";
      return `
    <div class="param-row" style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
      <button class="btn-play-param ${neonClass}" data-param="${p.name}" style="background:rgba(0,223,216,0.1); border:1px solid var(--accent); border-radius:50%; color:var(--accent); cursor:pointer; font-size:11px; width:26px; height:26px; display:flex; justify-content:center; align-items:center; padding:0; flex-shrink:0; outline:none;">${btnText}</button>
      <label style="width:15px; color:#a8b3d6; font-weight:bold;">${p.name}</label>
      <input type="range" min="${p.min}" max="${p.max}" step="${p.step}" value="${p.value}" data-param="${p.name}" style="flex:1;">
      <span class="param-val" style="width:35px; text-align:right; color:#fff; font-size:12px;">${parseFloat(p.value).toFixed(1)}</span>
    </div>
  `;
    })
    .join("");

  const _throttle = (fn, wait) => {
    let t = Date.now();
    return () => {
      if (Date.now() - t >= wait) {
        fn();
        t = Date.now();
      }
    };
  };
  const _debounce = (fn, wait) => {
    let t;
    return () => {
      clearTimeout(t);
      t = setTimeout(fn, wait);
    };
  };

  if (!window.sliderThrottle) {
    window.sliderThrottle = _throttle(() => {
      window.lastDrawWasLowRes = true;
      if (typeof schedulePlot === "function") schedulePlot();
    }, 60);
    window.sliderDebounce = _debounce(() => {
      window.lastDrawWasLowRes = false;
      if (typeof schedulePlot === "function") schedulePlot();
    }, 200);
  }

  container.querySelectorAll('input[type="range"]').forEach((input) => {
    input.oninput = (e) => {
      const name = e.target.dataset.param;
      const val = parseFloat(e.target.value);
      e.target.nextElementSibling.textContent = val.toFixed(1);

      if (typeof state !== "undefined" && Array.isArray(state.params)) {
        const pObj = state.params.find((x) => x.name === name);
        if (pObj) pObj.value = val;
      }

      window.sliderThrottle();
      window.sliderDebounce();
    };
  });

  container.querySelectorAll(".btn-play-param").forEach((btn) => {
    btn.onclick = () => {
      const paramName = btn.dataset.param;
      if (window.activeAnimations[paramName]) {
        clearInterval(window.activeAnimations[paramName]);
        delete window.activeAnimations[paramName];
        btn.textContent = "▶";
        btn.classList.remove("active-neon");
      } else {
        btn.textContent = "⏸";
        btn.classList.add("active-neon");
        window.activeAnimations[paramName] = setInterval(() => {
          const input = document.querySelector(
            `input[type="range"][data-param="${paramName}"]`,
          );
          if (!input) return;
          let val = parseFloat(input.value);
          let max = parseFloat(input.max);
          let min = parseFloat(input.min);
          let step = parseFloat(input.step) || 0.1;
          val += step;
          if (val > max) val = min;
          input.value = val;
          input.nextElementSibling.textContent = val.toFixed(1);

          if (typeof state !== "undefined" && Array.isArray(state.params)) {
            const pObj = state.params.find((x) => x.name === paramName);
            if (pObj) pObj.value = val;
          }

          if (typeof schedulePlot === "function") schedulePlot();
        }, 40);
      }
    };
  });
};
