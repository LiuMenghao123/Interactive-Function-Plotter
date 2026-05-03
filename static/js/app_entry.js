const _principiaParts = [
  "/static/js/modules/core_surface.js",
  "/static/js/modules/workspace_bridge.js",
  "/static/js/modules/visual_modes.js",
  "/static/js/modules/input_hub.js",
  "/static/js/modules/assistant_matrix.js",
  "/static/js/modules/compute_core.js",
  "/static/js/modules/command_palette.js",
];

const _principiaBase = (() => {
  const current = document.currentScript;
  if (current && current.src) {
    return new URL("./", current.src).href;
  }
  return new URL("./", location.href).href;
})();

const _loadDesmosFromBackendConfig = async () => {
  const res = await fetch("/api/config", {
    method: "GET",
    credentials: "same-origin",
  });

  if (!res.ok) {
    throw new Error("Failed to fetch /api/config");
  }

  const config = await res.json();
  const apiKey = config?.desmosApiKey;

  if (!apiKey) {
    throw new Error("DESMOS_API_KEY is missing in backend environment");
  }

  if (window.Desmos) {
    return;
  }

  await new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = `https://www.desmos.com/api/v1.11/calculator.js?apiKey=${encodeURIComponent(apiKey)}`;
    script.async = false;
    script.onload = resolve;
    script.onerror = () => reject(new Error("Failed to load Desmos script"));
    document.head.appendChild(script);
  });
};

const _principiaLoadModules = async () => {
  const parts = [];
  for (const file of _principiaParts) {
    const res = await fetch(new URL(file, _principiaBase));
    if (!res.ok) {
      throw new Error(`Failed to load ${file}`);
    }
    parts.push(await res.text());
  }
  (0, eval)(parts.join("\n"));
};

const _principiaBoot = async () => {
  await _loadDesmosFromBackendConfig();
  await _principiaLoadModules();

  if (document.readyState !== "loading") {
    document.dispatchEvent(new Event("DOMContentLoaded"));
    window.dispatchEvent(new Event("DOMContentLoaded"));
  }
};

_principiaBoot().catch((err) => {
  console.error("Principia boot error:", err);
});
