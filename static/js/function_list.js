function renderFunctions() {
  el.fnList.innerHTML = "";

  state.functions.forEach((f) => {
    const node = el.fnRowTpl.content.firstElementChild.cloneNode(true);
    node.dataset.id = f.id;

    const visible = node.querySelector(".fn-visible");
    const expr = node.querySelector(".fn-expr");
    const implicit = node.querySelector(".fn-implicit");
    const color = node.querySelector(".fn-color");
    const del = node.querySelector(".fn-del");

    visible.checked = !!f.visible;
    implicit.checked = !!f.implicit;
    expr.value = f.expr;
    color.value = f.color;

    visible.addEventListener("change", () => {
      f.visible = visible.checked;
      saveState();
      schedulePlot(0);
    });

    implicit.addEventListener("change", () => {
      f.implicit = implicit.checked;
      saveState();
      schedulePlot(0);
    });

    expr.addEventListener("input", () => {
      f.expr = expr.value;
      analysisOverlay = null;
      saveState();
      renderAnalyzeTargets();
      scheduleParams();
      schedulePlot();
    });

    expr.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        schedulePlot(0);
      }
    });

    color.addEventListener("input", () => {
      f.color = color.value;
      saveState();
      schedulePlot(0);
    });

    del.addEventListener("click", () => {
      state.functions = state.functions.filter((x) => x.id !== f.id);
      if (state.functions.length === 0) {
        state.functions = [
          {
            id: uid(),
            expr: "sin(x)",
            color: "#1f77b4",
            visible: true,
            implicit: false,
          },
        ];
      }
      saveState();
      renderFunctions();
      scheduleParams(0);
      schedulePlot(0);
    });

    el.fnList.appendChild(node);
  });

  renderAnalyzeTargets();
}

function currentExpressions() {
  return state.functions
    .map((f) => (f.expr || "").trim())
    .filter((s) => s.length > 0);
}

function scheduleParams(delay = 250) {
  clearTimeout(paramsDebounce);
  paramsDebounce = setTimeout(updateParams, delay);
}

async function updateParams() {
  const expressions = state.functions
    .map((f) => (f.expr || "").trim())
    .filter((s) => s.length > 0);

  const expr3d = document.getElementById("fn-3d-expr")?.value.trim();
  if (expr3d) expressions.push(expr3d);

  const aniSelect = document.getElementById("ani-param-select");

  if (expressions.length === 0) {
    el.params.innerHTML = "";
    if (aniSelect) aniSelect.innerHTML = '<option value="">None</option>';
    return;
  }

  try {
    const res = await fetch("/api/params", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expressions }),
    });
    const data = await res.json();
    if (!data.ok) return;

    const names = (data.params || []).map((p) => p.name);
    const nextParams = { ...state.params };
    for (const n of names) {
      if (!(n in nextParams)) nextParams[n] = 1.0;
    }
    for (const k of Object.keys(nextParams)) {
      if (!names.includes(k)) delete nextParams[k];
    }
    state.params = nextParams;
    saveState();
    renderParams(data.params || []);
  } catch (e) {
    console.error("Update Params Error:", e);
  }
}

window.activeAnimations = window.activeAnimations || {};

function renderParams(defs) {
  if (!el.params) return;
  el.params.innerHTML = "";

  const aniSelect = document.getElementById("ani-param-select");
  const lastSelected = aniSelect ? aniSelect.value : null;
  if (aniSelect) aniSelect.innerHTML = '<option value="">None</option>';

  if (!defs.length) {
    el.params.innerHTML = '<div class="muted">No parameters detected.</div>';
    return;
  }

  defs.forEach((d) => {
    const name = d.name;
    const node = el.paramTpl.content.firstElementChild.cloneNode(true);
    node.dataset.name = name;

    const title = node.querySelector(".param-name");
    const valueEl = node.querySelector(".param-value");
    const slider = node.querySelector(".param-slider");
    const minEl = node.querySelector(".param-min");
    const maxEl = node.querySelector(".param-max");
    const stepEl = node.querySelector(".param-step");
    const playBtn = node.querySelector(".btn-play-param");

    const meta = state.paramMeta[name] || {
      min: d.min,
      max: d.max,
      step: d.step,
    };
    state.params[name] = toNum(state.params[name], d.value);
    state.paramMeta[name] = {
      min: toNum(meta.min, d.min),
      max: toNum(meta.max, d.max),
      step: Math.max(0.0001, toNum(meta.step, d.step)),
    };

    title.textContent = name;

    if (playBtn) {
      const forceStyle = (prop, val) =>
        playBtn.style.setProperty(prop, val, "important");
      forceStyle("display", "flex");
      forceStyle("align-items", "center");
      forceStyle("justify-content", "center");
      forceStyle("line-height", "0");
      forceStyle("padding", "0");

      const applyBtnState = (animating) => {
        forceStyle("transform", "none");
        forceStyle("margin", "0");
        forceStyle("line-height", "22px");
        forceStyle("text-align", "center");

        if (animating) {
          playBtn.textContent = "\u23F8";
          playBtn.classList.add("active-neon");
          forceStyle("font-size", "15px");
          forceStyle("padding", "0");
        } else {
          playBtn.textContent = "\u25B6";
          playBtn.classList.remove("active-neon");
          forceStyle("font-size", "11px");
          forceStyle("padding-left", "1.5px");
          forceStyle("padding-top", "0px");
        }
      };

      applyBtnState(!!window.activeAnimations[name]);

      playBtn.onclick = () => {
        if (window.activeAnimations[name]) {
          clearInterval(window.activeAnimations[name]);
          delete window.activeAnimations[name];
          applyBtnState(false);
        } else {
          applyBtnState(true);
          window.activeAnimations[name] = setInterval(() => {
            let val =
              parseFloat(slider.value) + (parseFloat(stepEl.value) || 0.1);
            if (val > parseFloat(maxEl.value)) val = parseFloat(minEl.value);
            slider.value = val;
            state.params[name] = val;
            valueEl.textContent = formatParamValue(val);
            schedulePlot();
          }, 40);
        }
      };
    }

    const syncUi = () => {
      const m = state.paramMeta[name];
      slider.min = m.min;
      slider.max = m.max;
      slider.step = m.step;
      slider.value = clamp(toNum(state.params[name], d.value), m.min, m.max);
      valueEl.textContent = formatParamValue(slider.value);
      minEl.value = m.min;
      maxEl.value = m.max;
      stepEl.value = m.step;
    };

    slider.oninput = () => {
      state.params[name] = toNum(slider.value, d.value);
      valueEl.textContent = formatParamValue(slider.value);
      window.isSliderDragging = true;
      schedulePlot();
    };

    slider.onchange = () => {
      window.isSliderDragging = false;
      saveState();
      syncUi();
      schedulePlot();
    };

    const onMetaChange = () => {
      state.paramMeta[name] = {
        min: toNum(minEl.value, -5),
        max: toNum(maxEl.value, 5),
        step: Math.max(0.0001, toNum(stepEl.value, 0.1)),
      };
      syncUi();
    };
    minEl.onchange = maxEl.onchange = stepEl.onchange = onMetaChange;

    syncUi();
    el.params.appendChild(node);
  });
}

function formatParamValue(v) {
  return Number(v).toFixed(4).replace(/0+$/, "").replace(/\.$/, "");
}

function addFunction(expr = "", color = "#2ca02c") {
  state.functions.push({
    id: uid(),
    expr,
    color,
    visible: true,
    implicit: false,
  });
  saveState();
  renderFunctions();
  scheduleParams(0);
  schedulePlot(0);
}

function playAnimation() {
  if (animationId) return;
  const aniSelect = document.getElementById("ani-param-select");
  const pName = aniSelect ? aniSelect.value : null;
  if (!pName) {
    setStatus("Please select a parameter to animate", "warn");
    return;
  }
  const meta = state.paramMeta[pName] || { min: -5, max: 5, step: 0.1 };
  animationId = setInterval(() => {
    let next = state.params[pName] + (meta.step || 0.1);
    if (next > meta.max) next = meta.min;
    state.params[pName] = next;
    const slider = document.querySelector(
      `.param[data-name="${pName}"] .param-slider`,
    );
    const valEl = document.querySelector(
      `.param[data-name="${pName}"] .param-value`,
    );
    if (slider) slider.value = next;
    if (valEl) valEl.textContent = next.toFixed(2);
    schedulePlot(0);
  }, 16);
  setStatus(`Animating: ${pName}`);
}

function stopAnimation() {
  if (!animationId) return;
  clearInterval(animationId);
  animationId = null;
  setStatus("Animation stopped");
}
