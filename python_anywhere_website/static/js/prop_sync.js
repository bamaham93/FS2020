(() => {
  "use strict";
  const form = document.getElementById("prop-sync-form");
  if (!form || !window.fetch || !window.AbortController) return;
  const worksheet = form.closest(".prop-sync-worksheet");
  const status = document.getElementById("prop-live-status");
  const errors = document.getElementById("prop-errors");
  const dialog = document.getElementById("prop-settings");
  const settings = document.getElementById("open-prop-settings");
  const print = document.getElementById("print-prop-sync");
  if (typeof dialog.showModal === "function") {
    worksheet.classList.add("prop-live");
    settings.hidden = false;
    settings.addEventListener("click", () => dialog.showModal());
    document.getElementById("close-prop-settings").addEventListener("click", () => dialog.close());
    if (dialog.dataset.errors && dialog.querySelector(".errorlist")) dialog.showModal();
  }
  print.hidden = false;
  print.addEventListener("click", () => window.print());
  document.getElementById("compare-prop-sync").hidden = true;
  const rows = [...form.querySelectorAll("[data-reading]")];
  let timer;
  let controller;
  let revision = 0;
  function pending(message) {
    status.textContent = message;
    for (const row of rows) {
      row.className = "prop-reading prop-neutral";
      row.querySelector("[data-status]").textContent = "Updating…";
      row.querySelector("[data-value]").textContent = "";
      row.querySelector("[data-detail]").textContent = "";
    }
    document.getElementById("prop-phase-detail").textContent = "";
  }
  async function compare(version) {
    controller = new AbortController();
    try {
      const response = await fetch(form.action, {
        method: "POST", body: new FormData(form), signal: controller.signal,
        headers: {"Accept": "application/json"}, credentials: "same-origin",
      });
      if (!response.ok) throw new Error("Comparison unavailable");
      const data = await response.json();
      if (version !== revision) return;
      errors.replaceChildren();
      for (const [key, messages] of Object.entries(data.errors)) {
        const paragraph = document.createElement("p");
        const field = form.elements.namedItem(key);
        const label = field && form.querySelector(`label[for="${field.id}"]`);
        paragraph.textContent = `${label ? label.textContent : key}: ${messages.map(item => item.message).join(" ")}`;
        errors.append(paragraph);
      }
      if (!data.valid) {
        pending("Some entries need correction. Comparisons cleared.");
        for (const row of rows) row.querySelector("[data-status]").textContent = "Review entries";
        return;
      }
      for (const result of data.rows) {
        const row = rows.find(item => item.dataset.reading === result.key);
        if (!row) continue;
        const tone = ["neutral", "good", "caution", "bad"].includes(result.tone) ? result.tone : "neutral";
        row.className = `prop-reading prop-${tone}`;
        for (const key of ["expected", "status", "value", "detail"]) {
          row.querySelector(`[data-${key}]`).textContent = result[key];
        }
      }
      document.getElementById("prop-phase-detail").textContent = data.phase_detail;
      status.textContent = "Live comparison updated. Readings are not saved.";
    } catch (error) {
      if (error.name === "AbortError" || version !== revision) return;
      pending("Live comparison unavailable. Use Compare recorded readings to retry.");
      for (const row of rows) row.querySelector("[data-status]").textContent = "Comparison unavailable";
      document.getElementById("compare-prop-sync").hidden = false;
    }
  }
  function schedule(event) {
    if (event) event.preventDefault();
    clearTimeout(timer);
    if (controller) controller.abort();
    revision += 1;
    const version = revision;
    pending("Updating comparisons…");
    timer = setTimeout(() => compare(version), 180);
  }
  form.addEventListener("input", () => schedule());
  form.addEventListener("change", () => schedule());
  // Keep the ordinary submit available as a fallback if the live request fails.
  schedule();
})();
