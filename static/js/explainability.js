"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const make = (tag, className, text) => {
    const item = document.createElement(tag);
    if (className) item.className = className;
    if (text !== undefined) item.textContent = text;
    return item;
  };

  async function getJson(url) {
    const response = await fetch(url, {
      headers: { Accept: "application/json" },
      cache: "no-store"
    });
    let payload;
    try {
      payload = await response.json();
    } catch {
      throw new Error("The explanation service returned an unreadable response.");
    }
    if (!response.ok || payload.available === false) {
      throw new Error(payload.reason || "The explanation could not be generated.");
    }
    return payload;
  }

  function renderDriverRows(container, contributions) {
    container.replaceChildren();
    const visible = contributions.slice(0, 8);
    if (!visible.length) {
      container.append(make("div", "chart-empty", "No feature contributions were returned."));
      return;
    }
    const maxImpact = Math.max(
      0.001,
      ...visible.map((item) => Math.abs(item.impact_percentage_points))
    );

    visible.forEach((item) => {
      const impact = Number(item.impact_percentage_points);
      const positive = impact >= 0;
      const row = make("article", "shap-driver " + (positive ? "positive" : "negative"));
      const header = make("div", "shap-driver-header");
      const feature = make("div", "shap-driver-feature");
      feature.append(
        make("strong", "", item.feature),
        make("span", "shap-driver-value", String(item.value))
      );
      const impactText = (positive ? "+" : "−") + Math.abs(impact).toFixed(2) + " pp";
      header.append(feature, make("strong", "shap-impact", impactText));

      const track = make("div", "shap-track");
      const fill = make("span", "shap-fill");
      fill.style.width = Math.max(2, Math.abs(impact) / maxImpact * 100) + "%";
      track.append(fill);

      const explanation = positive
        ? "Pushes the estimate toward churn"
        : "Pushes the estimate away from churn";
      row.append(header, track, make("small", "shap-driver-caption", explanation));
      container.append(row);
    });
  }

  async function loadLocalExplanation(section) {
    const status = section.querySelector("#localShapStatus");
    const drivers = section.querySelector("#localShapDrivers");
    try {
      const data = await getJson(section.dataset.explanationUrl);
      const base = Number(data.base_probability_percent);
      const predicted = Number(data.predicted_probability_percent);
      const net = predicted - base;
      section.querySelector("#shapBaseline").textContent = base.toFixed(2) + "%";
      section.querySelector("#shapContributionTotal").textContent =
        (net >= 0 ? "+" : "−") + Math.abs(net).toFixed(2) + " pp";
      section.querySelector("#shapPrediction").textContent = predicted.toFixed(2) + "%";
      renderDriverRows(drivers, data.contributions || []);
      status.textContent =
        "TreeSHAP additivity check: " +
        Number(data.additivity_error_percentage_points).toFixed(4) +
        " percentage-point difference. " + data.interpretation;
    } catch (error) {
      drivers.replaceChildren(make("div", "chart-empty", error.message));
      status.textContent = "SHAP explanations are unavailable for this assessment.";
    }
  }

  async function loadGlobalExplanation(section) {
    const chart = section.querySelector("#globalShapChart");
    const status = section.querySelector("#globalShapStatus");
    try {
      const data = await getJson(section.dataset.explainabilityUrl);
      chart.replaceChildren();
      const features = data.features || [];
      if (!features.length) {
        chart.append(make("div", "chart-empty", "No global feature importance values are available."));
        return;
      }
      const maxImpact = Math.max(
        0.001,
        ...features.map((item) => Number(item.mean_absolute_impact_percentage_points))
      );
      features.forEach((item, index) => {
        const row = make("div", "global-shap-row");
        const header = make("div", "global-shap-header");
        header.append(
          make("span", "global-shap-rank", String(index + 1).padStart(2, "0")),
          make("strong", "global-shap-name", item.feature),
          make("strong", "global-shap-value", Number(item.mean_absolute_impact_percentage_points).toFixed(2) + " pp")
        );
        const track = make("div", "shap-track");
        const fill = make("span", "global-shap-fill");
        fill.style.width =
          Math.max(1, Number(item.mean_absolute_impact_percentage_points) / maxImpact * 100) + "%";
        track.append(fill);
        row.append(header, track);
        chart.append(row);
      });
      status.textContent =
        "Computed with TreeSHAP over " + data.reference_rows +
        " reference-cohort rows. Values are mean absolute probability contributions.";
    } catch (error) {
      chart.replaceChildren(make("div", "chart-empty", error.message));
      status.textContent = "Global feature importance is unavailable.";
    }
  }

  document.querySelectorAll("[data-local-shap]").forEach(loadLocalExplanation);
  document.querySelectorAll("[data-global-shap]").forEach(loadGlobalExplanation);
});
