// Mobile nav toggle
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => links.classList.toggle("open"));
  }

  // Auto-dismiss flash messages
  document.querySelectorAll(".flash").forEach((el) => {
    setTimeout(() => { el.style.opacity = "0"; el.style.transition = "opacity .4s"; }, 4500);
    setTimeout(() => el.remove(), 5000);
  });

  // Star rating input (feedback form)
  const starInput = document.getElementById("star-input");
  const ratingField = document.getElementById("rating-field");
  if (starInput && ratingField) {
    const stars = Array.from(starInput.querySelectorAll("span"));
    function paint(value) {
      stars.forEach((s, i) => s.classList.toggle("active", i < value));
    }
    stars.forEach((s, i) => {
      s.addEventListener("click", () => { ratingField.value = i + 1; paint(i + 1); });
      s.addEventListener("mouseenter", () => paint(i + 1));
    });
    starInput.addEventListener("mouseleave", () => paint(parseInt(ratingField.value || "0", 10)));
    paint(parseInt(ratingField.value || "0", 10));
  }

  // Simple gallery lightbox
  document.querySelectorAll("[data-lightbox]").forEach((thumb) => {
    thumb.addEventListener("click", () => {
      const overlay = document.createElement("div");
      overlay.style.cssText = "position:fixed;inset:0;background:rgba(6,8,12,.9);z-index:500;display:flex;align-items:center;justify-content:center;padding:24px;cursor:zoom-out;";
      const img = document.createElement("img");
      img.src = thumb.getAttribute("data-lightbox");
      img.style.cssText = "max-width:90vw;max-height:88vh;border-radius:12px;";
      overlay.appendChild(img);
      overlay.addEventListener("click", () => overlay.remove());
      document.body.appendChild(overlay);
    });
  });

  // Radar hero blips (decorative)
  const radar = document.querySelector(".radar-visual");
  if (radar) {
    const colors = ["#FF5468", "#FFB020", "#34E4C0"];
    for (let i = 0; i < 6; i++) {
      const blip = document.createElement("div");
      blip.className = "radar-blip";
      const angle = Math.random() * Math.PI * 2;
      const radius = 15 + Math.random() * 35;
      blip.style.left = 50 + Math.cos(angle) * radius + "%";
      blip.style.top = 50 + Math.sin(angle) * radius + "%";
      blip.style.color = colors[i % colors.length];
      blip.style.animation = `pulse-dot ${2 + Math.random() * 2}s infinite`;
      radar.appendChild(blip);
    }
  }
});
