(() => {
  const SCRIPT_ID = "rcx-widget-script";
  const STYLE_ID = "rcx-widget-style";
  const WIDGET_ID = "rcx-widget";

  const script = document.currentScript || document.querySelector(`script[data-practice-id][src*="widget"]`);
  if (!script) return;

  const practiceId = script.getAttribute("data-practice-id");
  if (!practiceId) {
    console.warn("[360 Receptionist] Missing data-practice-id on widget script.");
    return;
  }

  // Inject CSS
  if (!document.getElementById(STYLE_ID)) {
    const link = document.createElement("link");
    link.id = STYLE_ID;
    link.rel = "stylesheet";
    link.href = (new URL("../css/widget.css", script.src)).href;
    document.head.appendChild(link);
  }

  // Avoid duplicate widget
  if (document.getElementById(WIDGET_ID)) return;

  const container = document.createElement("div");
  container.id = WIDGET_ID;
  container.className = "rcx-container";
  container.innerHTML = `
    <button class="rcx-fab" aria-label="Open chat">
      <span class="rcx-fab-pulse"></span>
      <span class="rcx-fab-icon">✺</span>
    </button>
    <div class="rcx-panel">
      <div class="rcx-panel-header">
        <div class="rcx-heading">
          <span class="rcx-dot"></span>
          <div>
            <p class="rcx-title">Need a hand?</p>
            <p class="rcx-subtitle">We're here to help</p>
          </div>
        </div>
        <div class="rcx-actions">
          <button class="rcx-action rcx-minimize" aria-label="Minimize chat">_</button>
          <button class="rcx-action rcx-close" aria-label="Close chat">×</button>
        </div>
      </div>
      <iframe class="rcx-iframe" title="360 Receptionist Chat" allow="clipboard-read; clipboard-write" referrerpolicy="origin-when-cross-origin"></iframe>
    </div>
    <div class="rcx-overlay"></div>
  `;

  document.body.appendChild(container);

  const fab = container.querySelector(".rcx-fab");
  const panel = container.querySelector(".rcx-panel");
  const overlay = container.querySelector(".rcx-overlay");
  const iframe = container.querySelector(".rcx-iframe");
  const closeBtn = container.querySelector(".rcx-close");
  const minimizeBtn = container.querySelector(".rcx-minimize");

  const iframeSrc = `${window.location.origin}/chat/standalone?practice_id=${encodeURIComponent(practiceId)}`;
  iframe.setAttribute("src", iframeSrc);

  let isOpen = false;

  const open = () => {
    if (isOpen) return;
    isOpen = true;
    container.classList.add("rcx-open");
    panel.focus();
  };

  const close = () => {
    if (!isOpen) return;
    isOpen = false;
    container.classList.remove("rcx-open");
  };

  const toggle = () => (isOpen ? close() : open());

  fab.addEventListener("click", toggle);
  overlay.addEventListener("click", close);
  closeBtn.addEventListener("click", close);
  minimizeBtn.addEventListener("click", close);

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close();
  });

  // Responsive: fullscreen on mobile
  const mq = window.matchMedia("(max-width: 640px)");
  const handleMQ = () => {
    if (mq.matches) {
      container.classList.add("rcx-mobile");
    } else {
      container.classList.remove("rcx-mobile");
    }
  };
  handleMQ();
  mq.addEventListener("change", handleMQ);
})();
