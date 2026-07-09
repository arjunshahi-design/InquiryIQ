document.addEventListener("DOMContentLoaded", () => {
  // ---------------- Modal system ----------------
  // Any element with data-open-modal="modal-id" opens #modal-id.
  // Any element inside a modal with data-close-modal closes its parent.
  document.querySelectorAll("[data-open-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.getAttribute("data-open-modal"));
      if (target) target.classList.add("open");
    });
  });
  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.closest(".modal-backdrop").classList.remove("open");
    });
  });
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) backdrop.classList.remove("open");
    });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
    }
  });

  // Delete-confirmation modals: fill hidden pk input from the button that opened it
  document.querySelectorAll("[data-delete-pk]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const modalId = btn.getAttribute("data-open-modal");
      const modal = document.getElementById(modalId);
      if (!modal) return;
      const pkInput = modal.querySelector("input[name=pk]");
      const nameSpan = modal.querySelector("[data-delete-name]");
      if (pkInput) pkInput.value = btn.getAttribute("data-delete-pk");
      if (nameSpan) nameSpan.textContent = btn.getAttribute("data-delete-label") || "this item";
    });
  });

  // ---------------- Icon picker ----------------
  document.querySelectorAll(".icon-picker").forEach((picker) => {
    picker.querySelectorAll(".icon-option").forEach((label) => {
      label.addEventListener("click", () => {
        picker.querySelectorAll(".icon-option").forEach((l) => l.classList.remove("selected"));
        label.classList.add("selected");
        label.querySelector("input[type=radio]").checked = true;
      });
    });
  });

  // ---------------- Filter bar auto-submit ----------------
  document.querySelectorAll(".filter-bar select").forEach((sel) => {
    sel.addEventListener("change", () => sel.closest("form").submit());
  });

  // ---------------- Sidebar active link ----------------
  const path = window.location.pathname;
  document.querySelectorAll(".side-link").forEach((link) => {
    if (link.getAttribute("href") === path) link.classList.add("active");
  });

  // ---------------- Dashboard charts ----------------
  if (window.Chart && document.getElementById("chart-trend")) {
    const chartFont = { family: "IBM Plex Sans", size: 11 };
    Chart.defaults.color = "#8B93A1";
    Chart.defaults.font = chartFont;
    Chart.defaults.borderColor = "rgba(255,255,255,0.08)";

    fetch("/admin/api/chart/enquiries-trend").then((r) => r.json()).then((d) => {
      new Chart(document.getElementById("chart-trend"), {
        type: "line",
        data: {
          labels: d.labels,
          datasets: [{
            label: "Enquiries",
            data: d.values,
            borderColor: "#34E4C0",
            backgroundColor: "rgba(52,228,192,0.12)",
            fill: true, tension: 0.35, pointRadius: 3,
          }],
        },
        options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
      });
    });

    fetch("/admin/api/chart/enquiries-category").then((r) => r.json()).then((d) => {
      new Chart(document.getElementById("chart-category"), {
        type: "bar",
        data: { labels: d.labels, datasets: [{ data: d.values, backgroundColor: "#FFB020", borderRadius: 6 }] },
        options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
      });
    });

    fetch("/admin/api/chart/enquiries-priority").then((r) => r.json()).then((d) => {
      new Chart(document.getElementById("chart-priority"), {
        type: "doughnut",
        data: {
          labels: d.labels,
          datasets: [{ data: d.values, backgroundColor: ["#FF5468", "#FFB020", "#34E4C0"], borderWidth: 0 }],
        },
        options: { plugins: { legend: { position: "bottom", labels: { boxWidth: 10, padding: 14 } } } },
      });
    });

    fetch("/admin/api/chart/sentiment").then((r) => r.json()).then((d) => {
      new Chart(document.getElementById("chart-sentiment"), {
        type: "doughnut",
        data: {
          labels: d.labels,
          datasets: [{ data: d.values, backgroundColor: ["#34E4C0", "#8B93A1", "#FF5468"], borderWidth: 0 }],
        },
        options: { plugins: { legend: { position: "bottom", labels: { boxWidth: 10, padding: 14 } } } },
      });
    });
  }
});
