"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-assessment-form]");
  if (form) {
    form.addEventListener("submit", () => {
      const button = form.querySelector('button[type="submit"]');
      if (button && !button.disabled) {
        button.disabled = true;
        button.textContent = "Processing assessment…";
      }
    });
  }

  const batchForm = document.querySelector("[data-batch-form]");
  if (batchForm) {
    const fileInput = batchForm.querySelector('input[type="file"]');
    const fileName = document.getElementById("batchFileName");
    if (fileInput && fileName) {
      fileInput.addEventListener("change", () => {
        fileName.textContent = fileInput.files && fileInput.files.length
          ? fileInput.files[0].name
          : "Choose a .csv file from your computer";
      });
    }
    batchForm.addEventListener("submit", () => {
      const button = batchForm.querySelector('button[type="submit"]');
      if (button && !button.disabled) {
        button.disabled = true;
        button.textContent = "Scoring and explaining batch…";
      }
    });
  }

  const dashboard = document.querySelector("[data-analytics-dashboard]");
  if (!dashboard) return;

  const byId = (id) => document.getElementById(id);
  const palette = {
    blue: "#78aaff",
    cyan: "#69d6d0",
    green: "#74d9a2",
    amber: "#f1c16b",
    red: "#ff8787",
    muted: "#9aacc2",
    line: "#26364d"
  };

  function element(tag, className, text) {
    const result = document.createElement(tag);
    if (className) result.className = className;
    if (text !== undefined) result.textContent = text;
    return result;
  }

  function showEmpty(container, message) {
    if (container) container.replaceChildren(element("div", "chart-empty", message));
  }

  function formatNumber(value) {
    return new Intl.NumberFormat().format(value || 0);
  }

  function svgElement(tag) {
    return document.createElementNS("http://www.w3.org/2000/svg", tag);
  }

  function renderDonut(assessments) {
    const chart = byId("outcomesChart");
    const legend = byId("outcomesLegend");
    if (!chart || !legend) return;
    chart.replaceChildren();
    legend.replaceChildren();

    const values = assessments.outcomes || [];
    const churn = values[0] ? values[0].count : 0;
    const stay = values[1] ? values[1].count : 0;
    const total = churn + stay;
    if (!total) {
      showEmpty(chart, "Complete an assessment to see prediction outcomes.");
      return;
    }

    const svg = svgElement("svg");
    svg.setAttribute("viewBox", "0 0 200 200");
    svg.setAttribute("role", "presentation");
    const circumference = 2 * Math.PI * 70;

    const track = svgElement("circle");
    track.setAttribute("cx", "100");
    track.setAttribute("cy", "100");
    track.setAttribute("r", "70");
    track.setAttribute("fill", "none");
    track.setAttribute("stroke", palette.line);
    track.setAttribute("stroke-width", "20");
    svg.append(track);

    const stayRing = svgElement("circle");
    stayRing.setAttribute("cx", "100");
    stayRing.setAttribute("cy", "100");
    stayRing.setAttribute("r", "70");
    stayRing.setAttribute("fill", "none");
    stayRing.setAttribute("stroke", palette.green);
    stayRing.setAttribute("stroke-width", "20");
    stayRing.setAttribute("stroke-dasharray", (stay / total * circumference) + " " + circumference);
    stayRing.setAttribute("transform", "rotate(-90 100 100)");
    svg.append(stayRing);

    const churnRing = svgElement("circle");
    churnRing.setAttribute("cx", "100");
    churnRing.setAttribute("cy", "100");
    churnRing.setAttribute("r", "70");
    churnRing.setAttribute("fill", "none");
    churnRing.setAttribute("stroke", palette.red);
    churnRing.setAttribute("stroke-width", "20");
    churnRing.setAttribute("stroke-dasharray", (churn / total * circumference) + " " + circumference);
    churnRing.setAttribute("stroke-dashoffset", String(-(stay / total) * circumference));
    churnRing.setAttribute("transform", "rotate(-90 100 100)");
    svg.append(churnRing);

    const centerValue = svgElement("text");
    centerValue.setAttribute("x", "100");
    centerValue.setAttribute("y", "96");
    centerValue.setAttribute("text-anchor", "middle");
    centerValue.setAttribute("class", "donut-total");
    centerValue.textContent = formatNumber(total);
    svg.append(centerValue);

    const centerLabel = svgElement("text");
    centerLabel.setAttribute("x", "100");
    centerLabel.setAttribute("y", "117");
    centerLabel.setAttribute("text-anchor", "middle");
    centerLabel.setAttribute("class", "donut-caption");
    centerLabel.textContent = "assessments";
    svg.append(centerLabel);
    chart.append(svg);

    [
      { label: "Predicted churn", count: churn, color: palette.red },
      { label: "Predicted stay", count: stay, color: palette.green }
    ].forEach((item) => {
      const row = element("div", "legend-row");
      const dot = element("span", "legend-dot");
      dot.style.background = item.color;
      row.append(
        dot,
        element("span", "legend-name", item.label),
        element("strong", "legend-value", formatNumber(item.count) + " · " + (item.count / total * 100).toFixed(1) + "%")
      );
      legend.append(row);
    });
  }

  function renderRisk(items) {
    const container = byId("riskChart");
    if (!container) return;
    container.replaceChildren();
    const total = items.reduce((sum, item) => sum + item.count, 0);
    if (!total) {
      showEmpty(container, "Risk levels will appear after your first saved assessment.");
      return;
    }
    const colors = { Low: palette.green, Medium: palette.amber, High: palette.red };
    items.forEach((item) => {
      const row = element("div", "bar-row");
      const header = element("div", "bar-header");
      header.append(
        element("span", "bar-label", item.label),
        element("strong", "bar-value", formatNumber(item.count))
      );
      const track = element("div", "bar-track");
      const fill = element("span", "bar-fill");
      fill.style.width = Math.max(0, item.count / total * 100) + "%";
      fill.style.background = colors[item.label] || palette.blue;
      track.append(fill);
      row.append(header, track, element("small", "bar-caption", (item.count / total * 100).toFixed(1) + "% of saved assessments"));
      container.append(row);
    });
  }

  function renderTrend(items) {
    const container = byId("trendChart");
    if (!container) return;
    const windowSize = Number(byId("trendWindow") ? byId("trendWindow").value : 12);
    const filtered = windowSize === 6 ? items.slice(-6) : items;
    container.replaceChildren();
    if (!filtered.some((item) => item.assessments > 0)) {
      showEmpty(container, "Monthly activity will appear as assessments are saved.");
      return;
    }

    const width = 720;
    const height = 230;
    const left = 42;
    const right = 18;
    const top = 18;
    const bottom = 42;
    const plotWidth = width - left - right;
    const plotHeight = height - top - bottom;
    const maxValue = Math.max(1, ...filtered.map((item) => item.assessments));
    const points = filtered.map((item, index) => {
      const x = left + (filtered.length === 1 ? plotWidth / 2 : index * plotWidth / (filtered.length - 1));
      const y = top + plotHeight - item.assessments / maxValue * plotHeight;
      return { x, y, item: item };
    });

    const svg = svgElement("svg");
    svg.setAttribute("viewBox", "0 0 " + width + " " + height);
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("role", "presentation");

    [0, 0.5, 1].forEach((fraction) => {
      const y = top + plotHeight * fraction;
      const line = svgElement("line");
      line.setAttribute("x1", left);
      line.setAttribute("x2", width - right);
      line.setAttribute("y1", y);
      line.setAttribute("y2", y);
      line.setAttribute("stroke", palette.line);
      line.setAttribute("stroke-dasharray", "4 5");
      svg.append(line);
    });

    const polyline = svgElement("polyline");
    polyline.setAttribute("points", points.map((point) => point.x + "," + point.y).join(" "));
    polyline.setAttribute("fill", "none");
    polyline.setAttribute("stroke", palette.blue);
    polyline.setAttribute("stroke-width", "3");
    polyline.setAttribute("stroke-linecap", "round");
    polyline.setAttribute("stroke-linejoin", "round");
    svg.append(polyline);

    points.forEach((point, index) => {
      const dot = svgElement("circle");
      dot.setAttribute("cx", point.x);
      dot.setAttribute("cy", point.y);
      dot.setAttribute("r", "4.5");
      dot.setAttribute("fill", palette.cyan);
      const title = svgElement("title");
      title.textContent = point.item.label + ": " + point.item.assessments + " assessments, " + point.item.predicted_churn + " predicted churn";
      dot.append(title);
      svg.append(dot);

      const labelEvery = Math.max(1, Math.ceil(points.length / 6));
      if (index % labelEvery === 0 || index === points.length - 1) {
        const label = svgElement("text");
        label.setAttribute("x", point.x);
        label.setAttribute("y", height - 14);
        label.setAttribute("text-anchor", "middle");
        label.setAttribute("class", "axis-label");
        label.textContent = point.item.label;
        svg.append(label);
      }
    });
    container.append(svg);
  }

  const segmentLabels = {
    contract: "Contract",
    tenure: "Tenure",
    payment_method: "Payment method",
    internet_service: "Internet service"
  };

  function renderSegments(cohort) {
    const container = byId("cohortChart");
    if (!container) return;
    const dimension = byId("cohortDimension") ? byId("cohortDimension").value : "contract";
    const segments = cohort && cohort.segments ? cohort.segments[dimension] || [] : [];
    container.replaceChildren();
    if (!cohort || !cohort.available || !segments.length) {
      showEmpty(container, cohort ? cohort.reason || "No cohort segment data is available." : "No cohort data available.");
      return;
    }
    container.append(element("p", "segment-subtitle", segmentLabels[dimension] + " · churn rate and cohort size"));
    segments.forEach((item) => {
      const row = element("div", "segment-row");
      const header = element("div", "segment-header");
      header.append(
        element("span", "segment-name", item.label),
        element("strong", "segment-value", item.churn_rate.toFixed(1) + "%")
      );
      const track = element("div", "segment-track");
      const fill = element("span", "segment-fill");
      fill.style.width = Math.min(100, Math.max(0, item.churn_rate)) + "%";
      track.append(fill);
      row.append(
        header,
        track,
        element("small", "segment-detail", formatNumber(item.churned) + " churned of " + formatNumber(item.customers) + " customers")
      );
      container.append(row);
    });
  }

  function updateKpis(data) {
    const summary = data.assessments.summary;
    byId("kpiAssessments").textContent = formatNumber(summary.total);
    byId("kpiPredictedChurn").textContent = formatNumber(summary.predicted_churn);
    byId("kpiPredictedChurnRate").textContent = summary.total
      ? (summary.predicted_churn / summary.total * 100).toFixed(1) + "% of saved assessments"
      : "No predictions saved yet";
    byId("kpiAverageProbability").textContent = summary.total
      ? summary.average_probability.toFixed(1) + "%"
      : "—";
    const auc = data.model && data.model.metrics ? data.model.metrics.roc_auc : null;
    byId("kpiRocAuc").textContent = Number.isFinite(auc) ? (auc * 100).toFixed(1) + "%" : "—";
  }

  let latestData = null;
  async function refreshAnalytics() {
    const refresh = byId("refreshAnalytics");
    if (refresh) {
      refresh.disabled = true;
      refresh.textContent = "↻ Refreshing…";
    }
    try {
      const response = await fetch(dashboard.dataset.analyticsUrl, {
        headers: { Accept: "application/json" },
        cache: "no-store"
      });
      if (!response.ok) throw new Error("Analytics request failed (" + response.status + ").");
      latestData = await response.json();
      updateKpis(latestData);
      renderDonut(latestData.assessments);
      renderRisk(latestData.assessments.risk_distribution || []);
      renderTrend(latestData.assessments.trend || []);
      renderSegments(latestData.cohort);
      const updated = new Date(latestData.generated_at);
      byId("analyticsUpdated").textContent = "Updated " + updated.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    } catch (error) {
      byId("analyticsUpdated").textContent = "Analytics unavailable";
      ["outcomesChart", "riskChart", "trendChart", "cohortChart"].forEach((id) => {
        showEmpty(byId(id), "Could not load analytics. Check that the ChurnIQ server is running, then refresh.");
      });
      console.error("ChurnIQ analytics:", error);
    } finally {
      if (refresh) {
        refresh.disabled = false;
        refresh.textContent = "↻ Refresh analytics";
      }
    }
  }

  byId("refreshAnalytics")?.addEventListener("click", refreshAnalytics);
  byId("trendWindow")?.addEventListener("change", () => {
    if (latestData) renderTrend(latestData.assessments.trend || []);
  });
  byId("cohortDimension")?.addEventListener("change", () => {
    if (latestData) renderSegments(latestData.cohort);
  });
  refreshAnalytics();
});
