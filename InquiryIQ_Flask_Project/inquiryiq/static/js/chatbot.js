/**
 * InquiryIQ chatbot widget.
 * Talks to POST /api/chatbot. Session id persisted in localStorage so a
 * visitor's transcript stays linked across page navigations, mirroring
 * how the admin's Chat Sessions panel groups messages server-side.
 */
(function () {
  const toggleBtn = document.getElementById("chatbot-toggle");
  const panel = document.getElementById("chatbot-panel");
  const closeBtn = document.getElementById("chatbot-close");
  const body = document.getElementById("chatbot-body");
  const form = document.getElementById("chatbot-form");
  const input = document.getElementById("chatbot-input-field");
  const suggestionsWrap = document.getElementById("chatbot-suggestions");

  if (!toggleBtn || !panel) return;

  const CSRF_TOKEN = document.querySelector('meta[name="csrf-token"]').content;
  const SESSION_KEY = "inquiryiq_chat_session";
  let sessionId = localStorage.getItem(SESSION_KEY) || "";

  const SUGGESTIONS = [
  "🧠 AI Services",
  "💷 Pricing",
  "📂 Projects",
  "📅 Events",
  "📍 Location",
  "☎ Contact",
];

  function renderSuggestions() {
    if (!suggestionsWrap) return;
    suggestionsWrap.innerHTML = "";
    SUGGESTIONS.forEach((s) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "chip";
      chip.textContent = s;
      chip.addEventListener("click", () => sendMessage(s));
      suggestionsWrap.appendChild(chip);
    });
  }

  function appendMessage(text, role) {
    const div = document.createElement("div");
    div.className = "chat-msg " + (role === "user" ? "user" : "bot");
    div.textContent = text;
    body.appendChild(div);
    body.scrollTop = body.scrollHeight;
  }

  async function sendMessage(text) {
    if (!text.trim()) return;
    appendMessage(text, "user");
    input.value = "";

    try {
      const res = await fetch("/api/chatbot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": CSRF_TOKEN,
        },
        body: JSON.stringify({ message: text, session_id: sessionId }),
      });
      const data = await res.json();
      if (data.session_id) {
        sessionId = data.session_id;
        localStorage.setItem(SESSION_KEY, sessionId);
      }
      appendMessage(data.reply || "Sorry, something went wrong.", "bot");
    } catch (err) {
      appendMessage("Connection error -- please try again in a moment.", "bot");
    }
  }

  toggleBtn.addEventListener("click", () => {
    panel.classList.toggle("open");
    if (panel.classList.contains("open") && body.children.length === 0) {
     appendMessage("👋 Welcome to AI-Solutions! I can help with AI services, projects, pricing, events and contact information. How can I help you today?", "bot");
      renderSuggestions();
    }
  });
  if (closeBtn) closeBtn.addEventListener("click", () => panel.classList.remove("open"));

  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      sendMessage(input.value);
    });
  }
})();
