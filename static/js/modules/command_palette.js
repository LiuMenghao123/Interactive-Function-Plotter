const setupAutocomplete = () => {
  const suggestionList = [
    "plot",
    "plot3d",
    "solve",
    "sol",
    "int",
    "integrate",
    "diff",
    "derive",
    "der",
    "d/dx",
    "limit",
    "lim",
    "sum",
    "summation",
    "product",
    "prod",
    "series",
    "ser",
    "prime",
    "isprime",
    "nextprime",
    "nprime",
    "factor",
    "fac",
    "expand",
    "exp",
    "simplify",
    "sim",
    "apart",
    "pfrac",
    "together",
    "comb",
    "roots",
    "gcd",
    "lcm",
    "divisors",
    "pfactors",
    "primefactors",
    "mean",
    "avg",
    "median",
    "std",
    "stats",
    "rank",
    "trace",
    "tr",
    "transpose",
    "tp",
    "identity",
    "id",
    "random",
    "randm",
    "abs",
    "conj",
    "arg",
    "floor",
    "ceil",
    "min",
    "max",
  ];
  const sBox = document.createElement("div");
  sBox.id = "nav-suggestions";
  document.body.appendChild(sBox);

  let currentIndex = -1;
  let skipNextInput = false;

  const updatePosition = () => {
    const navInput = document.getElementById("nav-search-input");
    if (!navInput) return;
    const rect = navInput.getBoundingClientRect();
    sBox.style.left = rect.left + "px";
    sBox.style.top = rect.bottom + "px";
    sBox.style.width = rect.width + "px";
  };

  const updateHighlight = () => {
    const items = sBox.querySelectorAll(".s-item");
    items.forEach((item, index) => {
      if (index === currentIndex) {
        item.style.background = "rgba(0, 223, 216, 0.15)";
        item.style.color = "#d4af37";
      } else {
        item.style.background = "";
        item.style.color = "";
      }
    });
  };

  const handleInput = () => {
    if (skipNextInput) {
      skipNextInput = false;
      return;
    }
    const navInput = document.getElementById("nav-search-input");
    const val = navInput.value.trim().toLowerCase();
    if (!val) {
      sBox.style.display = "none";
      currentIndex = -1;
      return;
    }
    const matches = suggestionList.filter((s) => s.startsWith(val));
    if (matches.length) {
      sBox.innerHTML = matches
        .map((m) => `<div class="s-item">${m}</div>`)
        .join("");
      updatePosition();
      sBox.style.display = "block";
      currentIndex = -1;

      sBox.querySelectorAll(".s-item").forEach((item, index) => {
        item.addEventListener("mousedown", (e) => {
          e.preventDefault();
          skipNextInput = true;
          navInput.value = item.textContent + " ";
          sBox.style.display = "none";
          navInput.focus();
          navInput.dispatchEvent(new Event("input", { bubbles: true }));
        });
        item.addEventListener("mouseenter", () => {
          currentIndex = index;
          updateHighlight();
        });
      });
    } else {
      sBox.style.display = "none";
      currentIndex = -1;
    }
  };

  const navInput = document.getElementById("nav-search-input");
  if (navInput) {
    navInput.addEventListener("input", handleInput);
    navInput.addEventListener("keydown", (e) => {
      const items = sBox.querySelectorAll(".s-item");
      if (sBox.style.display === "block" && items.length > 0) {
        if (e.key === "ArrowDown") {
          e.preventDefault();
          currentIndex = (currentIndex + 1) % items.length;
          updateHighlight();
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          currentIndex = (currentIndex - 1 + items.length) % items.length;
          updateHighlight();
        } else if (e.key === "Tab") {
          e.preventDefault();
          const idx = currentIndex >= 0 ? currentIndex : 0;
          if (items[idx]) {
            skipNextInput = true;
            navInput.value = items[idx].textContent + " ";
            sBox.style.display = "none";
            navInput.dispatchEvent(new Event("input", { bubbles: true }));
          }
        }
      }
    });
    navInput.addEventListener("blur", () => {
      sBox.style.display = "none";
    });
  }
  window.addEventListener("resize", updatePosition);
};

document.addEventListener("DOMContentLoaded", () => {
  const tOrder = document.getElementById("taylor-order");
  const tCenter = document.getElementById("taylor-center");
  const tVal = document.getElementById("taylor-order-val");

  if (tOrder) {
    tOrder.addEventListener("input", () => {
      if (tVal) tVal.textContent = tOrder.value;
      if (typeof schedulePlot === "function") schedulePlot();
    });
  }
  if (tCenter) {
    tCenter.addEventListener("input", () => {
      if (typeof schedulePlot === "function") schedulePlot();
    });
  }
});

const sidebar = document.querySelector("section.panel");
const layout = document.querySelector("main.layout");

if (sidebar && layout) {
  sidebar.id = "sidebar";

  if (!document.querySelector(".sidebar-inner-scroll")) {
    const scrollWrapper = document.createElement("div");
    scrollWrapper.className = "sidebar-inner-scroll";

    while (sidebar.childNodes.length > 0) {
      const child = sidebar.firstChild;
      if (
        child.id === "sidebar-collapse-handle" ||
        (child.classList && child.classList.contains("collapse-handle"))
      ) {
        sidebar.removeChild(child);
      } else {
        scrollWrapper.appendChild(child);
      }
    }
    sidebar.appendChild(scrollWrapper);
  }

  let handle = document.getElementById("sidebar-collapse-handle");
  if (!handle) {
    handle = document.createElement("div");
    handle.id = "sidebar-collapse-handle";
    handle.className = "collapse-handle";
    handle.innerHTML = '<span id="handle-icon">◀</span>';
    sidebar.appendChild(handle);
  }

  const icon = document.getElementById("handle-icon");

  handle.addEventListener("click", () => {
    layout.classList.toggle("sidebar-collapsed");

    setTimeout(() => {
      if (typeof schedulePlot === "function") schedulePlot(0);
      window.dispatchEvent(new Event("resize"));
    }, 310);
  });
}

const cmHeader = document.getElementById("cm-header");
const cmRow = document.getElementById("control-matrix-row");
const cmIcon = document.getElementById("cm-toggle-icon");

if (cmHeader && cmRow && cmIcon) {
  cmHeader.addEventListener("click", () => {
    cmRow.classList.toggle("is-hidden");
    const isHidden = cmRow.classList.contains("is-hidden");

    cmIcon.style.transform = isHidden ? "rotate(-90deg)" : "rotate(0deg)";

    if (!isHidden && typeof schedulePlot === "function") {
      schedulePlot(0);
    }
  });
}
