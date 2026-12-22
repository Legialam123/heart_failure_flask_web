const TEST_CASES = {
  TC01: {
    Age: 50, Sex: "M", ChestPainType: "ASY", RestingBP: 140, Cholesterol: 341,
    FastingBS: "0", RestingECG: "ST", MaxHR: 125, ExerciseAngina: "Y", Oldpeak: 2.5, ST_Slope: "Flat"
  },
  TC02: {
    Age: 52, Sex: "F", ChestPainType: "ATA", RestingBP: 120, Cholesterol: 210,
    FastingBS: "0", RestingECG: "Normal", MaxHR: 148, ExerciseAngina: "N", Oldpeak: 0.0, ST_Slope: "Up"
  },
  TC03: {
    Age: 58, Sex: "M", ChestPainType: "NAP", RestingBP: 132, Cholesterol: 224,
    FastingBS: "0", RestingECG: "LVH", MaxHR: 173, ExerciseAngina: "N", Oldpeak: 3.2, ST_Slope: "Up"
  },
  TC04: {
    Age: 60, Sex: "M", ChestPainType: "ASY", RestingBP: 130, Cholesterol: 0,
    FastingBS: "1", RestingECG: "Normal", MaxHR: 130, ExerciseAngina: "Y", Oldpeak: 1.1, ST_Slope: "Flat"
  },
  TC05: {
    Age: 45, Sex: "F", ChestPainType: "ATA", RestingBP: 118, Cholesterol: 215,
    FastingBS: "0", RestingECG: "Normal", MaxHR: 165, ExerciseAngina: "N", Oldpeak: -0.5, ST_Slope: "Up"
  }
};

const RADIO_FIELDS = ["Sex", "ChestPainType", "FastingBS", "RestingECG", "ExerciseAngina", "ST_Slope"];
const NUMERIC_FIELDS = ["Age", "RestingBP", "Cholesterol", "MaxHR", "Oldpeak"];

let chartSingleInstance = null;
let chartAllInstance = null;
let latestAllResults = null;

// ==========================================
// 1. FORM HELPERS & CLIENT VALIDATION
// ==========================================
function setRadioValue(name, value) {
  const radio = document.querySelector(`input[name="${name}"][value="${value}"]`);
  if (radio) radio.checked = true;
}

function fillForm(data) {
  Object.entries(data).forEach(([key, val]) => {
    if (RADIO_FIELDS.includes(key)) {
      setRadioValue(key, String(val));
    } else {
      const el = document.getElementById(key);
      if (el) el.value = val ?? "";
    }
  });
  clearAllFieldErrors();
}

function setFieldError(fieldName, message) {
  const wrap = document.querySelector(`.field[data-field="${fieldName}"]`);
  const errEl = document.getElementById(`err-${fieldName}`);
  if (wrap) wrap.classList.toggle("has-error", Boolean(message));
  if (errEl) errEl.textContent = message || "";
}

function clearAllFieldErrors() {
  NUMERIC_FIELDS.forEach((f) => setFieldError(f, ""));
}

function validateFormClientSide() {
  clearAllFieldErrors();
  let firstInvalidEl = null;
  let valid = true;

  const markInvalid = (field, msg) => {
    setFieldError(field, msg);
    if (!firstInvalidEl) firstInvalidEl = document.getElementById(field);
    valid = false;
  };

  const ageStr = document.getElementById("Age").value.trim();
  if (ageStr === "") markInvalid("Age", "Vui lòng nhập Độ tuổi (Age).");
  else {
    const v = Number(ageStr);
    if (Number.isNaN(v) || v < 18 || v > 100) markInvalid("Age", "Độ tuổi phải từ 18 đến 100.");
  }

  const rbpStr = document.getElementById("RestingBP").value.trim();
  if (rbpStr !== "") {
    const v = Number(rbpStr);
    if (Number.isNaN(v) || (v !== 0 && (v < 60 || v > 240))) {
      markInvalid("RestingBP", "Nhập 60–240 mmHg (hoặc 0/trống nếu khuyết).");
    }
  }

  const cholStr = document.getElementById("Cholesterol").value.trim();
  if (cholStr !== "") {
    const v = Number(cholStr);
    if (Number.isNaN(v) || (v !== 0 && (v < 60 || v > 650))) {
      markInvalid("Cholesterol", "Nhập 60–650 mg/dL (hoặc 0/trống nếu khuyết).");
    }
  }

  const hrStr = document.getElementById("MaxHR").value.trim();
  if (hrStr === "") markInvalid("MaxHR", "Vui lòng nhập Nhịp tim tối đa (MaxHR).");
  else {
    const v = Number(hrStr);
    if (Number.isNaN(v) || v < 50 || v > 220) markInvalid("MaxHR", "Nhịp tim tối đa phải từ 50 đến 220.");
  }

  const opStr = document.getElementById("Oldpeak").value.trim();
  if (opStr === "") markInvalid("Oldpeak", "Vui lòng nhập Độ chênh ST (Oldpeak).");
  else {
    const v = Number(opStr);
    if (Number.isNaN(v) || v < -3.0 || v > 7.0) markInvalid("Oldpeak", "Oldpeak phải trong khoảng -3.0 đến 7.0.");
  }

  if (firstInvalidEl) firstInvalidEl.focus();
  return valid;
}

// ==========================================
// 2. MODE & MODEL SELECTOR
// ==========================================
function setModelSelection(modelKey) {
  const selectEl = document.getElementById("model_key");
  if (selectEl) selectEl.value = modelKey || "rf";
}

// ==========================================
// 3. TEST CASES, RESET & QUICK DEMO BUTTONS
// ==========================================
function clearActiveTestCases() {
  document.querySelectorAll(".btn-tc[data-tc]").forEach((b) => b.classList.remove("active"));
}

document.querySelectorAll(".btn-tc[data-tc]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const tcKey = btn.dataset.tc;
    if (!TEST_CASES[tcKey]) return;
    clearActiveTestCases();
    btn.classList.add("active");
    fillForm(TEST_CASES[tcKey]);

    if (document.getElementById("autoRunToggle").checked) {
      document.getElementById("predictForm").requestSubmit();
    }
  });
});

document.getElementById("btnReset").addEventListener("click", () => {
  document.getElementById("predictForm").reset();
  clearActiveTestCases();
  clearAllFieldErrors();
  document.getElementById("errorBox").classList.add("hidden");
  document.getElementById("warningBox").classList.add("hidden");
});

NUMERIC_FIELDS.forEach((id) => {
  const el = document.getElementById(id);
  if (el) {
    el.addEventListener("input", () => {
      clearActiveTestCases();
      setFieldError(id, "");
    });
  }
});

document.querySelectorAll('#predictForm input[type="radio"]').forEach((r) => {
  r.addEventListener("change", clearActiveTestCases);
});

// ==========================================
// 4. ENHANCED SHAP CHART + FORMULA STRIP
// ==========================================
const shapVisualPlugin = {
  id: "shapVisualPlugin",
  afterDatasetsDraw(chart) {
    const { ctx, scales: { x, y }, chartArea } = chart;
    if (!x || !y) return;

    // 1. Draw crisp zero reference line
    const zeroX = x.getPixelForValue(0);
    if (zeroX >= chartArea.left && zeroX <= chartArea.right) {
      ctx.save();
      ctx.beginPath();
      ctx.strokeStyle = "#64748b";
      ctx.lineWidth = 1.5;
      ctx.moveTo(zeroX, chartArea.top);
      ctx.lineTo(zeroX, chartArea.bottom);
      ctx.stroke();
      ctx.restore();
    }

    // 2. Draw direct value labels at end of each bar
    const meta = chart.getDatasetMeta(0);
    const dataset = chart.data.datasets[0];
    const unitSuffix = chart.options.plugins.shapVisualPlugin?.unitSuffix || "";

    ctx.save();
    ctx.font = '600 12px "JetBrains Mono", monospace';
    ctx.textBaseline = "middle";

    meta.data.forEach((bar, i) => {
      const val = Number(dataset.data[i]);
      if (Number.isNaN(val)) return;
      const sign = val > 0 ? "+" : "";
      const text = `${sign}${val.toFixed(unitSuffix === "%" ? 2 : 3)}${unitSuffix === "%" ? "%" : ""}`;

      ctx.fillStyle = val >= 0 ? "#b91c1c" : "#047857";
      if (val >= 0) {
        ctx.textAlign = "left";
        ctx.fillText(text, bar.x + 6, bar.y);
      } else {
        ctx.textAlign = "right";
        ctx.fillText(text, bar.x - 6, bar.y);
      }
    });
    ctx.restore();
  }
};

function renderFormulaStrip(containerId, resultObj) {
  const el = document.getElementById(containerId);
  if (!el) return;

  if (resultObj.base_value === null || resultObj.additivity_sum === null) {
    el.innerHTML = "";
    return;
  }

  const isProb = resultObj.shap_unit === "probability";
  const suffix = isProb ? "%" : "";
  const decimals = isProb ? 2 : 3;
  const factors = resultObj.all_11_factors || [];

  const posSum = factors.filter((f) => f.shap_display > 0).reduce((acc, f) => acc + f.shap_display, 0);
  const negSum = factors.filter((f) => f.shap_display < 0).reduce((acc, f) => acc + f.shap_display, 0);

  el.innerHTML = `
    <div class="formula-box">
      <span>Giá trị nền (φ₀)</span>
      <strong>${Number(resultObj.base_value).toFixed(decimals)}${suffix}</strong>
    </div>
    <div class="formula-box f-pos">
      <span>Tổng đẩy tăng (+)</span>
      <strong>+${posSum.toFixed(decimals)}${suffix}</strong>
    </div>
    <div class="formula-box f-neg">
      <span>Tổng kéo giảm (−)</span>
      <strong>${negSum.toFixed(decimals)}${suffix}</strong>
    </div>
    <div class="formula-box f-sum">
      <span>Tổng cộng tính (φ₀ + Σφᵢ)</span>
      <strong>${Number(resultObj.additivity_sum).toFixed(decimals)}${suffix}</strong>
    </div>
  `;
}

function renderShapChart(canvasId, existingChart, resultObj, unitTagId, formulaStripId) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  if (existingChart) existingChart.destroy();

  const factors = resultObj.all_11_factors || [];
  const isProb = resultObj.shap_unit === "probability";
  const unitSuffix = isProb ? "%" : " log-odds";
  const axisLabel = isProb ? "Đóng góp vào xác suất (%)" : "Đóng góp vào Log-odds";

  document.getElementById(unitTagId).textContent =
    `${resultObj.explainer_label} · ${isProb ? "Đơn vị: Xác suất (%)" : "Đơn vị: Log-odds"}`;

  renderFormulaStrip(formulaStripId, resultObj);

  const labels = factors.map((f) => `${f.label_vi}  =  ${f.input_value}`);
  const values = factors.map((f) => f.shap_display);
  const bgColors = values.map((v) => (v >= 0 ? "rgba(239, 68, 68, 0.85)" : "rgba(16, 185, 129, 0.85)"));

  const maxAbs = Math.max(...values.map((v) => Math.abs(v)), isProb ? 5 : 0.5);
  const pad = maxAbs * 0.28;

  return new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: axisLabel,
        data: values,
        backgroundColor: bgColors,
        borderRadius: 5,
        barThickness: 19,
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      layout: {
        padding: { right: 24, left: 4 }
      },
      plugins: {
        legend: { display: false },
        shapVisualPlugin: { unitSuffix },
        tooltip: {
          backgroundColor: "#0f172a",
          titleFont: { family: "Plus Jakarta Sans", size: 12, weight: "700" },
          bodyFont: { family: "JetBrains Mono", size: 12 },
          padding: 10,
          cornerRadius: 8,
          callbacks: {
            label: (context) => {
              const v = context.parsed.x;
              const sign = v > 0 ? "+" : "";
              const dir = v >= 0 ? "Đẩy tăng nguy cơ" : "Kéo giảm nguy cơ";
              return ` ${dir}: ${sign}${v}${unitSuffix}`;
            }
          }
        }
      },
      scales: {
        x: {
          suggestedMin: -(maxAbs + pad),
          suggestedMax: maxAbs + pad,
          title: {
            display: true,
            text: axisLabel,
            color: "#475569",
            font: { family: "Plus Jakarta Sans", size: 12.5, weight: "700" }
          },
          ticks: {
            color: "#64748b",
            font: { family: "JetBrains Mono", size: 11.5 }
          },
          grid: { color: "#f1f5f9" }
        },
        y: {
          ticks: {
            color: "#1e293b",
            padding: 10,
            font: { family: "Plus Jakarta Sans", size: 12, weight: "600" }
          },
          grid: { display: false }
        }
      }
    },
    plugins: [shapVisualPlugin]
  });
}

// ==========================================
// 5. RENDER SINGLE MODEL RESULT + SVG GAUGE
// ==========================================
function updateRiskGauge(probPct) {
  const arc = document.getElementById("gaugeArc");
  if (!arc) return;
  const totalLen = arc.getTotalLength();
  arc.style.strokeDasharray = `${totalLen} ${totalLen}`;

  const clamped = Math.max(0, Math.min(100, probPct));
  const targetOffset = totalLen * (1 - clamped / 100);

  // Reset briefly so animation triggers cleanly
  arc.style.transition = "none";
  arc.style.strokeDashoffset = `${totalLen}`;
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      arc.style.transition = "stroke-dashoffset 0.75s cubic-bezier(0.22, 1, 0.36, 1)";
      arc.style.strokeDashoffset = `${targetOffset}`;
    });
  });
}

function renderFactorList(elId, items, unit, emptyTxt) {
  const ul = document.getElementById(elId);
  if (!items || items.length === 0) {
    ul.innerHTML = `<li class="factor-empty">${emptyTxt}</li>`;
    return;
  }
  const maxVal = Math.max(...items.map((f) => Math.abs(f.shap_display)), 0.001);
  ul.innerHTML = items.map((f) => {
    const sign = f.shap_display > 0 ? "+" : "";
    const widthPct = Math.max(8, Math.round((Math.abs(f.shap_display) / maxVal) * 100));
    return `
      <li>
        <div class="factor-item-top">
          <span class="factor-name">${f.label_vi} <span class="factor-val-pill">${f.input_value}</span></span>
          <span class="factor-impact">${sign}${f.shap_display}${unit}</span>
        </div>
        <div class="mini-bar-track">
          <div class="mini-bar-fill" style="width:${widthPct}%"></div>
        </div>
      </li>
    `;
  }).join("");
}

function renderSingleResult(res) {
  document.getElementById("allResultView").classList.add("hidden");
  document.getElementById("singleResultView").classList.remove("hidden");

  const prob = res.risk_probability_pct;
  const isBorderline = prob >= 35 && prob <= 65;
  const toneClass = isBorderline ? "borderline" : (res.predicted_label === 1 ? "high" : "low");

  const hero = document.getElementById("riskHero");
  hero.className = `risk-hero ${toneClass}`;

  document.getElementById("riskProbText").textContent = `${prob.toFixed(2)}%`;
  document.getElementById("riskLevelText").textContent = isBorderline
    ? `${res.risk_level} (Vùng biên)`
    : res.risk_level;
  document.getElementById("modelMetaText").textContent = `${res.model_name} · ${res.explainer_label}`;

  updateRiskGauge(prob);

  const unit = res.shap_unit === "probability" ? "%" : " log-odds";
  renderFactorList("topRiskList", res.top_risk_factors, unit, "Không có yếu tố đẩy tăng nguy cơ đáng kể.");
  renderFactorList("topSafeList", res.top_protective_factors, unit, "Không có yếu tố kéo giảm nguy cơ đáng kể.");

  chartSingleInstance = renderShapChart(
    "shapChartSingle", chartSingleInstance, res, "shapUnitTag", "formulaStripSingle"
  );
}

// ==========================================
// 6. RENDER ALL 5 MODELS COMPARISON
// ==========================================
function selectAllModelShap(modelKey) {
  if (!latestAllResults || !latestAllResults[modelKey]) return;
  const r = latestAllResults[modelKey];

  document.querySelectorAll("#shapTabs .shap-tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.key === modelKey);
  });
  document.querySelectorAll("#compareTableBody tr").forEach((tr) => {
    tr.classList.toggle("selected-row", tr.dataset.key === modelKey);
  });

  chartAllInstance = renderShapChart(
    "shapChartAll", chartAllInstance, r, "shapUnitTagAll", "formulaStripAll"
  );
}

function renderAllResults(data) {
  document.getElementById("singleResultView").classList.add("hidden");
  document.getElementById("allResultView").classList.remove("hidden");

  latestAllResults = data.results;
  const keys = data.ordered_keys || Object.keys(data.results);

  const avgProb = keys.reduce((sum, k) => sum + data.results[k].risk_probability_pct, 0) / Math.max(keys.length, 1);

  const consensusCard = document.getElementById("consensusCard");
  consensusCard.className = "consensus-card " + (data.consensus.label === 1 ? "high" : "low");
  document.getElementById("consensusText").textContent = data.consensus.text;
  document.getElementById("consensusAvgProb").textContent = `${avgProb.toFixed(2)}%`;

  document.getElementById("consensusMeter").innerHTML = keys.map((k) => {
    const r = data.results[k];
    const isHigh = r.predicted_label === 1;
    return `
      <div class="meter-seg ${isHigh ? "seg-high" : "seg-low"}">
        <span>${r.short_name}</span>
        <span class="mono">${r.risk_probability_pct.toFixed(0)}%</span>
      </div>
    `;
  }).join("");

  const tbody = document.getElementById("compareTableBody");
  tbody.innerHTML = keys.map((k) => {
    const r = data.results[k];
    const isHigh = r.predicted_label === 1;
    const pill = isHigh
      ? `<span class="pill-high">Nguy cơ cao</span>`
      : `<span class="pill-low">Không bệnh</span>`;
    return `
      <tr data-key="${k}">
        <td><strong>${r.model_name}</strong></td>
        <td>${pill}</td>
        <td>
          <div class="prob-cell">
            <div class="prob-cell-top">
              <span>${r.risk_probability_pct.toFixed(2)}%</span>
            </div>
            <div class="prob-bar-track">
              <div class="prob-bar-fill ${isHigh ? "high" : "low"}" style="width:${Math.min(100, Math.max(2, r.risk_probability_pct))}%"></div>
            </div>
          </div>
        </td>
        <td><span class="explainer-chip">${r.explainer_label}</span></td>
        <td class="mono">${r.cv_metrics.accuracy}</td>
      </tr>
    `;
  }).join("");

  tbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => selectAllModelShap(tr.dataset.key));
  });

  const tabsEl = document.getElementById("shapTabs");
  tabsEl.innerHTML = keys.map((k) => `
    <button type="button" class="shap-tab-btn" data-key="${k}">
      ${data.results[k].short_name}
    </button>
  `).join("");

  tabsEl.querySelectorAll(".shap-tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => selectAllModelShap(btn.dataset.key));
  });

  if (keys.length > 0) {
    selectAllModelShap(keys[0]);
  }
}

// ==========================================
// 7. FORM SUBMIT HANDLER
// ==========================================
document.getElementById("predictForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  if (!validateFormClientSide()) return;

  const errorBox = document.getElementById("errorBox");
  const warningBox = document.getElementById("warningBox");
  const emptyState = document.getElementById("emptyState");
  const loadingState = document.getElementById("loadingState");
  const loadingSubtext = document.getElementById("loadingSubtext");
  const btnSubmit = document.getElementById("btnSubmit");
  const btnSubmitText = document.getElementById("btnSubmitText");

  const formData = new FormData(e.target);
  const payload = Object.fromEntries(formData.entries());

  errorBox.classList.add("hidden");
  warningBox.classList.add("hidden");
  emptyState.classList.add("hidden");
  document.getElementById("singleResultView").classList.add("hidden");
  document.getElementById("allResultView").classList.add("hidden");

  loadingSubtext.textContent = payload.model_key === "all"
    ? "Đang chạy đồng thời 5 mô hình (TreeExplainer, LinearExplainer & KernelExplainer)..."
    : "Tiền xử lý dữ liệu và quy đổi đóng góp SHAP 15 → 11 thuộc tính lâm sàng gốc...";
  loadingState.classList.remove("hidden");

  btnSubmit.disabled = true;
  btnSubmitText.textContent = "Đang phân tích SHAP...";

  if (window.innerWidth <= 1080) {
    document.getElementById("resultPanel").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  try {
    const resp = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    loadingState.classList.add("hidden");

    if (!resp.ok || !data.success) {
      errorBox.innerHTML = "<strong>Lỗi dữ liệu đầu vào:</strong><ul>" +
        (data.errors || ["Không thể xử lý yêu cầu."]).map((err) => `<li>${err}</li>`).join("") + "</ul>";
      errorBox.classList.remove("hidden");
      return;
    }

    if (data.warnings && data.warnings.length > 0) {
      warningBox.innerHTML = "<strong>Lưu ý xử lý dữ liệu khuyết:</strong><ul>" +
        data.warnings.map((w) => `<li>${w}</li>`).join("") + "</ul>";
      warningBox.classList.remove("hidden");
    }

    if (data.mode === "all") {
      renderAllResults(data);
    } else {
      renderSingleResult(data.result);
    }
  } catch (err) {
    loadingState.classList.add("hidden");
    errorBox.textContent = "Lỗi kết nối máy chủ Flask: " + err.message;
    errorBox.classList.remove("hidden");
  } finally {
    btnSubmit.disabled = false;
    btnSubmitText.textContent = "Phân tích & Giải thích SHAP";
  }
});
