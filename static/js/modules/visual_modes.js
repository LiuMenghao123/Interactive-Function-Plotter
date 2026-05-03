const bindVisualModes = () => {
  const btnExportImg = document.getElementById("btn-export-img");
  if (btnExportImg) {
    btnExportImg.addEventListener("click", async () => {
      const plotDiv = document.getElementById("plot-div");
      if (!plotDiv.data || plotDiv.data.length === 0) {
        alert("Please plot at least one function first.");
        return;
      }
      try {
        const hiddenDiv = document.createElement("div");
        hiddenDiv.style.visibility = "hidden";
        hiddenDiv.style.position = "absolute";
        hiddenDiv.style.left = "-9999px";
        document.body.appendChild(hiddenDiv);

        const exportData = JSON.parse(JSON.stringify(plotDiv.data));
        const exportLayout = JSON.parse(JSON.stringify(plotDiv.layout));

        exportLayout.paper_bgcolor = "#ffffff";
        exportLayout.plot_bgcolor = "#ffffff";
        exportLayout.font = { family: "serif", color: "#000000" };

        if (exportLayout.xaxis) {
          exportLayout.xaxis.color = "#000000";
          exportLayout.xaxis.gridcolor = "#eeeeee";
        }
        if (exportLayout.yaxis) {
          exportLayout.yaxis.color = "#000000";
          exportLayout.yaxis.gridcolor = "#eeeeee";
        }

        await Plotly.newPlot(hiddenDiv, exportData, exportLayout);
        const imgDataUrl = await Plotly.toImage(hiddenDiv, {
          format: "png",
          width: 1200,
          height: 800,
          scale: 3,
        });

        Plotly.purge(hiddenDiv);
        hiddenDiv.remove();

        const link = document.createElement("a");
        link.download = "academic_plot.png";
        link.href = imgDataUrl;
        link.click();
      } catch (e) {
        alert("Export failed: " + e.message);
      }
    });
  }

  const btnGenReport = document.getElementById("btn-generate-report");
  if (btnGenReport) {
    btnGenReport.addEventListener("click", async () => {
      if (!document.querySelector(".btn-auth-logout")) {
        showAuthAlert(
          "Academic report generation requires system authentication.",
        );
        return;
      }

      const plotDiv = document.getElementById("plot-div");

      if (!plotDiv.data || plotDiv.data.length === 0) {
        alert("Please plot at least one function first.");
        return;
      }

      const exprs = [];
      plotDiv.data.forEach((trace) => {
        if (
          trace.name &&
          !["roots", "extrema", "area", "f'(x)", "f''(x)"].includes(trace.name)
        ) {
          if (!exprs.includes(trace.name)) exprs.push(trace.name);
        }
      });

      if (exprs.length === 0) {
        alert("No valid functions found.");
        return;
      }

      if (typeof setStatus === "function")
        setStatus("Preparing integrated academic report...");
      btnGenReport.disabled = true;

      try {
        const hiddenDiv = document.createElement("div");
        hiddenDiv.style.visibility = "hidden";
        hiddenDiv.style.position = "absolute";
        hiddenDiv.style.left = "-9999px";
        document.body.appendChild(hiddenDiv);

        const exportData = JSON.parse(JSON.stringify(plotDiv.data));
        const exportLayout = JSON.parse(JSON.stringify(plotDiv.layout));

        exportLayout.paper_bgcolor = "#ffffff";
        exportLayout.plot_bgcolor = "#ffffff";
        exportLayout.font = { family: "serif", color: "#000000" };

        if (exportLayout.xaxis) {
          exportLayout.xaxis.color = "#000000";
          exportLayout.xaxis.gridcolor = "#eeeeee";
        }
        if (exportLayout.yaxis) {
          exportLayout.yaxis.color = "#000000";
          exportLayout.yaxis.gridcolor = "#eeeeee";
        }

        await Plotly.newPlot(hiddenDiv, exportData, exportLayout);
        const imgDataUrl = await Plotly.toImage(hiddenDiv, {
          format: "png",
          width: 1000,
          height: 600,
          scale: 2,
        });

        Plotly.purge(hiddenDiv);
        hiddenDiv.remove();

        const res = await fetch("/api/generate-report", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ exprs: exprs }),
        });

        const data = await res.json();

        if (data.ok) {
          let finalHtml = data.report;
          const imgTag = `<div style="text-align:center; margin:20px 0;"><img src="${imgDataUrl}" style="width:100%; max-width:800px; border:1px solid #000;" /><p><i>Figure 1: Numerical Visualization</i></p></div>`;

          if (finalHtml.includes('<div id="plot-placeholder"></div>')) {
            finalHtml = finalHtml.replace(
              '<div id="plot-placeholder"></div>',
              imgTag,
            );
          } else {
            finalHtml = finalHtml.replace("</body>", `${imgTag}</body>`);
          }

          const printFrame = document.createElement("iframe");
          printFrame.style.position = "absolute";
          printFrame.style.width = "0";
          printFrame.style.height = "0";
          printFrame.style.border = "none";
          document.body.appendChild(printFrame);

          const frameDoc = printFrame.contentWindow.document;
          frameDoc.open();
          frameDoc.write(finalHtml);
          frameDoc.close();

          printFrame.contentWindow.focus();
          setTimeout(() => {
            printFrame.contentWindow.print();
            setTimeout(() => {
              document.body.removeChild(printFrame);
            }, 2000);
          }, 800);

          if (typeof setStatus === "function") setStatus("Report generated.");
        } else {
          alert("Report generation failed: " + data.error);
        }
      } catch (e) {
        alert("Error: " + e.message);
      } finally {
        btnGenReport.disabled = false;
      }
    });
  }

  const rangeInputs = [];
  if (typeof el !== "undefined" && el) {
    rangeInputs.push(el.xMin, el.xMax, el.nPoints);
  }
  rangeInputs.forEach((input) => {
    if (!input) return;
    input.addEventListener("input", () => {
      analysisOverlay = null;
      schedulePlot();
    });
  });
  window.addEventListener("hashchange", () => {
    const fromUrl = readStateFromUrl();
    if (!fromUrl) return;
    state = normalizeState(fromUrl);
    saveState();
    renderDomain();
    renderFunctions();

    document.querySelectorAll(".fn-expr").forEach(applySymbolReplacements);

    scheduleParams(0);
    schedulePlot(0);
  });
  document.querySelectorAll(".an-toggle input").forEach((chk) => {
    if (chk.id === "an-d1" || chk.id === "an-mark") {
      chk.checked = false;
    }

    const updateUI = () => {
      if (chk.checked) {
        chk.parentElement.classList.add("active-neon");
        chk.parentElement.style.color = "#d4af37";
      } else {
        chk.parentElement.classList.remove("active-neon");
        chk.parentElement.style.color = "";
      }
    };
    updateUI();

    chk.addEventListener("change", () => {
      updateUI();
      if (
        typeof runAnalyze === "function" &&
        typeof clearAnalysis === "function"
      ) {
        const anyChecked = document.querySelector(".an-toggle input:checked");
        if (anyChecked) {
          runAnalyze();
        } else {
          clearAnalysis();
          window.lastRenderedLatex = null;
          schedulePlot();
        }
      }
    });
  });

  ["an-a", "an-b", "an-fn"].forEach((id) => {
    const field = document.getElementById(id);
    if (field) {
      field.addEventListener("input", () => {
        if (
          document.querySelector(".an-toggle input:checked") &&
          typeof runAnalyze === "function"
        ) {
          runAnalyze();
        }
      });
    }
  });

  const btnAnalyze = document.getElementById("btn-analyze");
  if (btnAnalyze) {
    btnAnalyze.addEventListener("click", () => {
      if (typeof runAnalyze === "function") {
        runAnalyze();
      }
    });
  }

  const btnClearAnalysis = document.getElementById("btn-clear-analysis");
  if (btnClearAnalysis) {
    btnClearAnalysis.addEventListener("click", () => {
      if (typeof clearAnalysis === "function") {
        clearAnalysis();
        window.lastRenderedLatex = null;
        if (typeof schedulePlot === "function") schedulePlot(0);
      }
    });
  }

  const btn3D = document.getElementById("btn-3d");
  if (btn3D) btn3D.addEventListener("click", draw3D);
  const btnPlot3D = document.getElementById("btn-plot-3d");
  if (btnPlot3D) {
    btnPlot3D.addEventListener("click", draw3D);
  }

  const geoBtn = document.getElementById("btn-geo-toggle");
  const geoExportBtn = document.getElementById("btn-geo-export");
  const cmHeader = document.getElementById("cm-header");
  const controlMatrix = document.getElementById("control-matrix-row");
  const plotDiv = document.getElementById("plot-div");
  const geoDiv = document.getElementById("geometry-canvas");
  let desmosGeom = null;

  if (geoBtn) {
    geoBtn.onclick = () => {
      const isGeo = geoDiv.style.display === "none";

      geoDiv.style.display = isGeo ? "block" : "none";
      geoDiv.style.pointerEvents = isGeo ? "auto" : "none";

      plotDiv.style.display = isGeo ? "none" : "block";
      plotDiv.style.pointerEvents = isGeo ? "none" : "auto";

      if (cmHeader) cmHeader.style.display = isGeo ? "none" : "";
      if (controlMatrix) {
        controlMatrix.classList.add("is-hidden");
        controlMatrix.style.display = "";
      }

      if (geoExportBtn) geoExportBtn.style.display = isGeo ? "block" : "none";
      geoBtn.textContent = isGeo ? "Return to Graphing" : "Enter Geometry Mode";
      geoBtn.classList.toggle("active-neon", isGeo);

      if (isGeo) {
        if (typeof closeKeyboard === "function") closeKeyboard();
        if (!desmosGeom && window.Desmos) {
          desmosGeom = Desmos.Geometry(geoDiv, {
            settingsMenu: true,
            expressionsTopbar: true,
          });
        }
      }
    };
  }

  if (geoExportBtn) {
    geoExportBtn.onclick = () => {
      if (desmosGeom) {
        desmosGeom.asyncScreenshot(
          { width: 1200, height: 800, targetPixelRatio: 2 },
          (data) => {
            const link = document.createElement("a");
            link.download = "geometry_principia_export.png";
            link.href = data;
            link.click();
          },
        );
      }
    };
  }
  const helpIcon = document.getElementById("help-icon");
  const helpOverlay = document.getElementById("help-overlay");
  const closeHelp = document.getElementById("close-help");

  if (helpIcon && helpOverlay && closeHelp) {
    helpIcon.onclick = () => {
      helpOverlay.style.display = "block";
      const mathEls = helpOverlay.querySelectorAll(".render-me");
      mathEls.forEach((el) => {
        katex.render(el.textContent, el, {
          throwOnError: false,
          displayMode: false,
        });
      });
    };
    closeHelp.onclick = () => {
      helpOverlay.style.display = "none";
    };
  }
  const fn3dExpr = document.getElementById("fn-3d-expr");
  if (fn3dExpr) {
    fn3dExpr.addEventListener("input", () => {
      applySymbolReplacements(fn3dExpr);
      if (
        document.activeElement === fn3dExpr &&
        typeof draw3D === "function" &&
        fn3dExpr.value.trim().length > 0
      ) {
        draw3D();
      }
    });
  }
};
