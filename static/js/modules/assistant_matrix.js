document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("ai-toggle");
  const chatBox = document.getElementById("ai-chat-box");
  const closeBtn = document.getElementById("ai-close");
  const sendBtn = document.getElementById("ai-send");
  const inputEl = document.getElementById("ai-input");
  const msgArea = document.getElementById("ai-messages");

  if (!toggleBtn || !chatBox) return;

  const inputArea = document.querySelector(".ai-input-area");
  const camBtn = document.createElement("button");
  camBtn.textContent = "⎙";
  camBtn.title = "Analyze Plot Image";
  camBtn.style.marginRight = "5px";
  camBtn.style.background = "none";
  camBtn.style.border = "none";
  camBtn.style.fontSize = "1.5em";
  camBtn.style.cursor = "pointer";
  inputArea.insertBefore(camBtn, inputEl);

  const appendMsg = (text, type, imgUrl = null) => {
    const div = document.createElement("div");
    div.className = `ai-msg ${type}`;
    if (imgUrl) {
      const img = document.createElement("img");
      img.src = imgUrl;
      img.style.width = "100%";
      img.style.borderRadius = "5px";
      img.style.marginBottom = "5px";
      div.appendChild(img);
    }
    const span = document.createElement("div");
    span.textContent = text;
    div.appendChild(span);
    msgArea.appendChild(div);
    msgArea.scrollTop = msgArea.scrollHeight;
  };

  const handleSend = async (withImage = false) => {
    const text = inputEl.value.trim();
    if (!text && !withImage) return;

    let imgDataUrl = null;
    if (withImage) {
      const plotDiv = document.getElementById("plot-div");
      if (plotDiv && plotDiv.data && plotDiv.data.length > 0) {
        imgDataUrl = await Plotly.toImage(plotDiv, {
          format: "png",
          width: 600,
          height: 400,
        });
        appendMsg(
          text || "Please analyze this plot in detail.",
          "user",
          imgDataUrl,
        );
      } else {
        alert("No plot found to analyze.");
        return;
      }
    } else {
      appendMsg(text, "user");
    }

    inputEl.value = "";
    inputEl.disabled = true;
    sendBtn.disabled = true;
    camBtn.disabled = true;

    try {
      const payload = {
        prompt:
          text ||
          "Analyze this mathematical plot in detail. What functions might be displayed?",
      };
      if (imgDataUrl) payload.image = imgDataUrl;

      const res = await fetch("/api/ai-gen", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (res.status === 401) {
        showAuthAlert("Session expired. Please re-authenticate.");
        return;
      }

      const data = await res.json();

      if (data.ok) {
        appendMsg(withImage ? data.expr : `Generated: ${data.expr}`, "bot");
        if (
          !withImage &&
          typeof addFunction === "function" &&
          data.expr.length < 100
        ) {
          addFunction(
            data.expr,
            "#" + Math.floor(Math.random() * 16777215).toString(16),
          );
        }
      } else {
        appendMsg(`Error: ${data.error}`, "bot");
      }
    } catch (e) {
      appendMsg("Network error. Please check backend.", "bot");
    } finally {
      inputEl.disabled = false;
      sendBtn.disabled = false;
      camBtn.disabled = false;
      inputEl.focus();
    }
  };

  toggleBtn.addEventListener("click", () => {
    if (!document.querySelector(".btn-auth-logout")) {
      showAuthAlert("Fluxion AI access requires system authentication.");
      return;
    }
    const isHidden = chatBox.style.display === "none" || !chatBox.style.display;
    chatBox.style.display = isHidden ? "flex" : "none";
    if (isHidden) inputEl.focus();
  });

  closeBtn.addEventListener("click", () => {
    chatBox.style.display = "none";
  });

  sendBtn.addEventListener("click", () => handleSend(false));
  camBtn.addEventListener("click", () => handleSend(true));

  inputEl.addEventListener("keypress", (e) => {
    if (e.key === "Enter") handleSend(false);
  });
});

let _last3DVal = document.getElementById("fn-3d-expr")?.value || "";

let mR = 2,
  mC = 2;

const renderMatrixGrid = () => {
  const grid = document.getElementById("matrix-grid");
  if (!grid) return;
  grid.style.gridTemplateColumns = `repeat(${mC}, 1fr)`;
  grid.innerHTML = "";
  for (let i = 0; i < mR * mC; i++) {
    const input = document.createElement("input");
    input.className = "m-cell";
    input.placeholder = "0";
    grid.appendChild(input);
  }
};

document.querySelectorAll(".m-dim-btn").forEach((btn) => {
  btn.onclick = (e) => {
    e.preventDefault();
    const type = btn.dataset.type;
    const delta = parseInt(btn.dataset.d);
    if (type === "row") mR = Math.max(1, Math.min(5, mR + delta));
    else mC = Math.max(1, Math.min(5, mC + delta));
    document.getElementById("m-rows").textContent = mR;
    document.getElementById("m-cols").textContent = mC;
    renderMatrixGrid();
  };
});

let calcBox = document.getElementById("calc-box");
if (calcBox) {
  calcBox.style.display = "none";
}

let btnCalcToggle = document.getElementById("btn-calc-toggle");
if (btnCalcToggle) {
  const newToggle = btnCalcToggle.cloneNode(true);
  btnCalcToggle.parentNode.replaceChild(newToggle, btnCalcToggle);
  btnCalcToggle = newToggle;
}

const calcClose = document.getElementById("calc-close");
if (calcClose && calcBox) {
  calcClose.onclick = () => {
    calcBox.style.display = "none";
  };
}

if (btnCalcToggle && calcBox) {
  btnCalcToggle.onclick = (e) => {
    e.preventDefault();
    if (calcBox.style.display === "none" || calcBox.style.display === "") {
      calcBox.style.display = "flex";
    } else {
      calcBox.style.display = "none";
    }
  };
}

document.querySelectorAll(".btn-matrix-trigger").forEach((btn) => {
  const newBtn = btn.cloneNode(true);
  btn.parentNode.replaceChild(newBtn, btn);
  newBtn.addEventListener(
    "click",
    (e) => {
      e.preventDefault();
      e.stopImmediatePropagation();
      mR = parseInt(newBtn.dataset.r);
      mC = parseInt(newBtn.dataset.c);
      document.getElementById("m-rows").textContent = mR;
      document.getElementById("m-cols").textContent = mC;
      document.getElementById("matrix-builder-ui").style.display = "block";
      if (
        calcBox &&
        (calcBox.style.display === "none" || calcBox.style.display === "")
      ) {
        calcBox.style.display = "flex";
      }
      renderMatrixGrid();
    },
    true,
  );
});

const btnConfirm = document.getElementById("btn-confirm-matrix");
if (btnConfirm) {
  const newConfirm = btnConfirm.cloneNode(true);
  btnConfirm.parentNode.replaceChild(newConfirm, btnConfirm);
  newConfirm.onclick = () => {
    const cells = document.querySelectorAll(".m-cell");
    let rows = [];
    for (let i = 0; i < mR; i++) {
      let row = Array.from(cells)
        .slice(i * mC, (i + 1) * mC)
        .map((c) => c.value || "0");
      rows.push(`[${row.join(",")}]`);
    }
    const finalStr = `[${rows.join(",")}]`;
    const cInput = document.getElementById("calc-input");
    if (cInput) {
      const start = cInput.selectionStart || 0;
      cInput.value =
        cInput.value.slice(0, start) + finalStr + cInput.value.slice(start);
      cInput.focus();
    }
    document.getElementById("matrix-builder-ui").style.display = "none";
  };
}
