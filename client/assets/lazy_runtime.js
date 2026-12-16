// Non-blocking SSR enhancer, silent background Pyodide initializer, and singleton reuse.
window.__PYFRONT_LAZY_MODE__ = true;

const HERO_INSTALL_CMD =
  "pip install --index-url https://test.pypi.org/simple/ pyfront-web==0.1.0a1";

const SSR_NAV_ITEMS = [
  ["/features", "Features"],
  ["/playground", "Playground"],
  ["/docs", "Docs"],
  ["/examples", "Examples"],
  ["/showcase", "Showcase"],
  ["/roadmap", "Roadmap"],
  ["/community", "Community"],
];

function normalizeLifecycleState(raw) {
  if (!raw || raw === "not_initialized" || raw === "not_started") return "not_started";
  if (raw === "downloading") return "downloading";
  if (
    raw === "restoring_snapshot" ||
    raw === "initializing" ||
    raw === "loading_application" ||
    raw === "recovering"
  ) {
    return "initializing";
  }
  if (raw === "ready") return "ready";
  if (raw === "failed") return "failed";
  return "initializing";
}

const lazyState = (window.__PYFRONT_LAZY__ = {
  status: "not_started", // not_started | downloading | initializing | ready | failed
  rawLifecycle: "not_started",
  detail: "",
  error: null,
  showLocalStatus: false,
  workerLoads: 0,
  bootPromise: null,
  swReadyPromise: null,
  backgroundScheduled: false,
  triggerContainer: null,
  ssrCache: new Map(),
  tocObserver: null,
});

function isPyFrontMounted() {
  return Boolean(window.__PYFRONT_RUNTIME__ && window.__PYFRONT_RUNTIME__.isMounted());
}

function isPlaygroundPath(pathname) {
  return pathname === "/playground" || pathname.startsWith("/playground/");
}

function registerRuntimeServiceWorker() {
  if (!("serviceWorker" in navigator)) return null;
  if (lazyState.swReadyPromise) return lazyState.swReadyPromise;
  lazyState.swReadyPromise = (async () => {
    try {
      await navigator.serviceWorker.register("/sw.js", { scope: "/" });
      await Promise.race([
        navigator.serviceWorker.ready,
        new Promise((resolve) => window.setTimeout(resolve, 400)),
      ]);
      if (!navigator.serviceWorker.controller) {
        await new Promise((resolve) => {
          const timer = window.setTimeout(resolve, 800);
          navigator.serviceWorker.addEventListener(
            "controllerchange",
            () => {
              window.clearTimeout(timer);
              resolve();
            },
            { once: true }
          );
        });
      }
    } catch {
      // Service Worker unavailable or private mode: fall back transparently to HTTP/IDB caching.
    }
  })();
  return lazyState.swReadyPromise;
}

function getInlineMountHost() {
  const path = window.location.pathname;
  if (isPlaygroundPath(path)) {
    const toolbar = document.querySelector('[data-testid="pg-toolbar"]');
    if (toolbar && toolbar.parentElement) {
      return { parent: toolbar.parentElement, after: toolbar };
    }
    const pgRoot = document.querySelector('[data-testid="playground-root"]');
    if (pgRoot) return { parent: pgRoot, after: null };
  }
  const tc = lazyState.triggerContainer;
  if (tc && tc.isConnected) {
    return { parent: tc, after: null };
  }
  const pfRoot = document.getElementById("pf-root");
  return pfRoot ? { parent: pfRoot, after: null } : null;
}

function removeInlineStatus() {
  const existing = document.querySelector('[data-testid="lazy-runtime-status"]');
  if (existing) existing.remove();
}

function renderInlineStatus() {
  // Never show global loading/error UI during silent background initialization.
  if (!lazyState.showLocalStatus || lazyState.status === "not_started" || lazyState.status === "ready") {
    removeInlineStatus();
    return;
  }
  if (isPyFrontMounted() && lazyState.status !== "failed") {
    removeInlineStatus();
    return;
  }

  const host = getInlineMountHost();
  if (!host || !host.parent) return;

  let bar = document.querySelector('[data-testid="lazy-runtime-status"]');
  if (!bar) {
    bar = document.createElement("div");
    bar.setAttribute("data-testid", "lazy-runtime-status");
    bar.setAttribute("role", "status");
    bar.setAttribute("aria-live", "polite");
    if (host.after && host.after.parentElement === host.parent) {
      host.after.insertAdjacentElement("afterend", bar);
    } else {
      host.parent.prepend(bar);
    }
  }

  const isFailed = lazyState.status === "failed";
  bar.style.cssText = [
    "display:flex",
    "align-items:center",
    "justify-content:space-between",
    "flex-wrap:wrap",
    "gap:12px",
    "padding:10px 16px",
    "margin:8px 0",
    "background:#111111",
    "border:1px solid rgba(255,255,255,0.18)",
    `border-left:2px solid ${isFailed ? "#ff7a7a" : "#ffffff"}`,
    'font-family:"JetBrains Mono",ui-monospace,monospace',
    "font-size:12px",
    "color:#e8e8e8",
    "box-sizing:border-box",
    "width:100%",
  ].join(";");

  bar.innerHTML = "";

  const left = document.createElement("span");
  left.style.cssText = "display:inline-flex;align-items:center;gap:10px;";

  const dot = document.createElement("span");
  dot.style.cssText = `width:7px;height:7px;border-radius:999px;background:${isFailed ? "#ff7a7a" : "#ffffff"};flex-shrink:0;`;

  const msg = document.createElement("span");
  let label = "Preparing Python browser runtime...";
  if (lazyState.status === "downloading") {
    label = lazyState.detail
      ? `Downloading Pyodide runtime (${lazyState.detail})...`
      : "Downloading Pyodide WebAssembly runtime...";
  } else if (lazyState.status === "initializing") {
    label = "Initializing Python runtime in background worker...";
  } else if (isFailed) {
    label = `Python runtime failed to initialize: ${lazyState.error || "Network or worker error."}`;
  }
  msg.textContent = label;
  left.append(dot, msg);
  bar.appendChild(left);

  if (isFailed) {
    const retryBtn = document.createElement("button");
    retryBtn.type = "button";
    retryBtn.setAttribute("data-testid", "lazy-runtime-retry");
    retryBtn.textContent = "Retry Runtime";
    retryBtn.style.cssText = [
      "background:#ffffff",
      "color:#000000",
      "border:1px solid #ffffff",
      "border-radius:2px",
      'font-family:"JetBrains Mono",monospace',
      "font-size:11px",
      "font-weight:600",
      "letter-spacing:0.06em",
      "padding:6px 12px",
      "cursor:pointer",
    ].join(";");
    retryBtn.addEventListener("click", (ev) => {
      ev.preventDefault();
      ev.stopPropagation();
      void retryPyodide();
    });
    bar.appendChild(retryBtn);
  }
}

window.addEventListener("pyfront:lifecycle", (ev) => {
  const d = ev.detail || {};
  lazyState.rawLifecycle = d.state || "not_started";
  lazyState.status = normalizeLifecycleState(d.state);
  lazyState.detail = d.detail || "";
  if (lazyState.status === "failed") {
    lazyState.error = d.detail || "Initialization failed.";
    lazyState.bootPromise = null;
  } else if (lazyState.status === "ready") {
    lazyState.error = null;
    closeSsrMobileMenu();
    document.querySelector('[data-testid="ssr-mobile-menu-toggle"]')?.remove();
  }
  if (window.__PYFRONT_RUNTIME__ && typeof window.__PYFRONT_RUNTIME__.workerStartCount === "number") {
    lazyState.workerLoads = window.__PYFRONT_RUNTIME__.workerStartCount;
  }
  renderInlineStatus();
});

export async function ensurePyodideStarted(triggerEl = null, { silent = true } = {}) {
  if (!silent) {
    lazyState.showLocalStatus = true;
  }
  if (triggerEl && triggerEl instanceof Element) {
    lazyState.triggerContainer =
      triggerEl.closest(
        '[data-testid^="example-row-"], [data-testid="showcase-root"], [data-testid="playground-root"], section, article'
      ) || triggerEl.parentElement;
  }

  // If background init already failed silently and the user now opens an interactive feature,
  // expose the inline failure banner + local Retry button without auto-looping retries.
  if (!silent && lazyState.status === "failed" && !lazyState.bootPromise) {
    renderInlineStatus();
    return;
  }

  if (window.__PYFRONT_RUNTIME__ && (window.__PYFRONT_RUNTIME__.isMounted() || window.__PYFRONT_RUNTIME__.hasWorker())) {
    if (!silent && !window.__PYFRONT_RUNTIME__.isMounted()) {
      renderInlineStatus();
    }
    return window.__PYFRONT_RUNTIME__.ensureStarted();
  }

  if (lazyState.bootPromise) {
    if (!silent) renderInlineStatus();
    return lazyState.bootPromise;
  }

  lazyState.status = "downloading";
  lazyState.rawLifecycle = "downloading";
  lazyState.error = null;
  if (!silent) renderInlineStatus();

  lazyState.bootPromise = (async () => {
    try {
      await registerRuntimeServiceWorker();
      await import("/_pyfront/bridge/main.js");
      if (!window.__PYFRONT_RUNTIME__ || typeof window.__PYFRONT_RUNTIME__.ensureStarted !== "function") {
        throw new Error("PyFront bridge did not expose runtime initializer.");
      }
      await window.__PYFRONT_RUNTIME__.ensureStarted();
      lazyState.workerLoads = window.__PYFRONT_RUNTIME__.workerStartCount ?? lazyState.workerLoads;
    } catch (err) {
      lazyState.rawLifecycle = "failed";
      lazyState.status = "failed";
      lazyState.error = err instanceof Error ? err.message : String(err);
      lazyState.bootPromise = null;
      renderInlineStatus();
    }
  })();

  return lazyState.bootPromise;
}

export async function retryPyodide() {
  if (isPyFrontMounted()) return;
  if (lazyState.bootPromise && lazyState.status !== "failed") {
    return lazyState.bootPromise;
  }
  lazyState.bootPromise = null;
  lazyState.error = null;
  lazyState.showLocalStatus = true;
  if (window.__PYFRONT_RUNTIME__ && typeof window.__PYFRONT_RUNTIME__.retry === "function") {
    lazyState.status = "downloading";
    lazyState.rawLifecycle = "downloading";
    renderInlineStatus();
    lazyState.bootPromise = (async () => {
      try {
        await window.__PYFRONT_RUNTIME__.retry();
        lazyState.workerLoads = window.__PYFRONT_RUNTIME__.workerStartCount ?? lazyState.workerLoads;
      } catch (err) {
        lazyState.rawLifecycle = "failed";
        lazyState.status = "failed";
        lazyState.error = err instanceof Error ? err.message : String(err);
        lazyState.bootPromise = null;
        renderInlineStatus();
      }
    })();
    return lazyState.bootPromise;
  }
  return ensurePyodideStarted(lazyState.triggerContainer, { silent: false });
}

function scheduleBackgroundPyodideInit() {
  if (lazyState.backgroundScheduled || isPyFrontMounted() || lazyState.bootPromise) return;
  lazyState.backgroundScheduled = true;

  const kick = () => {
    if (isPyFrontMounted() || lazyState.bootPromise || lazyState.status === "failed") return;
    if (isPlaygroundPath(window.location.pathname)) {
      void ensurePyodideStarted(document.querySelector('[data-testid="playground-root"]'), {
        silent: false,
      });
    } else {
      void ensurePyodideStarted(null, { silent: true });
    }
  };

  const afterPaint = () => {
    window.requestAnimationFrame(() => {
      window.requestAnimationFrame(() => {
        if ("requestIdleCallback" in window) {
          window.requestIdleCallback(kick, { timeout: 1500 });
        } else {
          window.setTimeout(kick, 400);
        }
      });
    });
  };

  if (document.readyState === "complete") {
    afterPaint();
  } else {
    window.addEventListener("load", afterPaint, { once: true });
  }
}

function updateHeaderScrollStyle() {
  if (isPyFrontMounted()) return;
  const header = document.querySelector('[data-testid="app-header"]');
  if (!header) return;
  const scrolled = window.scrollY > 24;
  header.style.backgroundColor = scrolled ? "rgba(8, 8, 8, 0.96)" : "#080808";
  header.style.backdropFilter = scrolled ? "blur(12px)" : "none";
  header.style.borderBottom = scrolled
    ? "1px solid rgba(255, 255, 255, 0.08)"
    : "1px solid rgba(255, 255, 255, 0.04)";
}

function setupSsrDocsEnhancements() {
  if (lazyState.tocObserver) {
    lazyState.tocObserver.disconnect();
    lazyState.tocObserver = null;
  }

  const sidebar = document.querySelector('[data-testid="docs-sidebar"]');
  const searchInput = document.querySelector('[data-testid="docs-search-input"]');
  if (sidebar && searchInput && !searchInput.dataset.lazyBound) {
    searchInput.dataset.lazyBound = "1";
    searchInput.addEventListener("input", () => {
      if (isPyFrontMounted()) return;
      const q = (searchInput.value || "").trim().toLowerCase();
      for (const link of sidebar.querySelectorAll('[data-testid^="docs-link-"]')) {
        const match = !q || (link.textContent || "").toLowerCase().includes(q);
        link.style.display = match ? "flex" : "none";
      }
    });
  }

  const tocAside = document.querySelector('[data-testid="docs-toc-aside"]');
  const article = document.querySelector('[data-testid="docs-article"]');
  if (tocAside && article) {
    const links = Array.from(tocAside.querySelectorAll('[data-testid^="docs-toc-link-"]'));
    const sections = Array.from(article.querySelectorAll("section[id]"));
    if (links.length && sections.length && "IntersectionObserver" in window) {
      const visible = new Map();
      const setActive = (id) => {
        for (const a of links) {
          const isMatch = a.getAttribute("href") === `#${id}`;
          a.style.fontWeight = isMatch ? "500" : "400";
          a.style.color = isMatch ? "#ffffff" : "#bdbdbd";
          a.style.borderLeftColor = isMatch ? "#ffffff" : "transparent";
        }
      };
      lazyState.tocObserver = new IntersectionObserver(
        (entries) => {
          if (isPyFrontMounted()) return;
          for (const entry of entries) {
            if (entry.isIntersecting) visible.set(entry.target.id, entry.intersectionRatio);
            else visible.delete(entry.target.id);
          }
          if (!visible.size) return;
          const ordered = sections.find((s) => visible.has(s.id));
          if (ordered) setActive(ordered.id);
        },
        { threshold: 0.22 }
      );
      for (const sec of sections) lazyState.tocObserver.observe(sec);
    }
  }
}

function setupSsrStagePlaceholders() {
  if (isPyFrontMounted()) return;
  for (const host of document.querySelectorAll('[data-pf-interactive-stage="view3d"]')) {
    if (host.querySelector('[data-testid="lazy-3d-prompt"]')) continue;
    const prompt = document.createElement("div");
    prompt.setAttribute("data-testid", "lazy-3d-prompt");
    prompt.style.cssText = [
      "width:100%",
      "height:100%",
      "min-height:260px",
      "display:flex",
      "flex-direction:column",
      "align-items:center",
      "justify-content:center",
      "gap:12px",
      "padding:24px",
      "box-sizing:border-box",
      "text-align:center",
      'font-family:"JetBrains Mono",monospace',
      "font-size:12px",
      "color:#bdbdbd",
    ].join(";");
    const txt = document.createElement("span");
    txt.textContent = "Interactive WebGL + Pyodide 3D scene initializing in background.";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.setAttribute("data-pf-has-events", "1");
    btn.setAttribute("data-testid", "lazy-activate-3d");
    btn.textContent = "Activate 3D Stage";
    btn.style.cssText = [
      "background:#ffffff",
      "color:#000000",
      "border:1px solid #ffffff",
      "border-radius:2px",
      'font-family:"JetBrains Mono",monospace',
      "font-size:11px",
      "font-weight:600",
      "padding:8px 14px",
      "cursor:pointer",
    ].join(";");
    prompt.append(txt, btn);
    host.appendChild(prompt);
  }
}

function closeSsrMobileMenu() {
  document.querySelector('[data-testid="ssr-mobile-nav-drawer"]')?.remove();
  const toggle = document.querySelector('[data-testid="ssr-mobile-menu-toggle"]');
  if (toggle) {
    toggle.textContent = "Menu";
    toggle.setAttribute("aria-expanded", "false");
  }
}

function openSsrMobileMenu() {
  closeSsrMobileMenu();
  const drawer = document.createElement("div");
  drawer.setAttribute("data-testid", "ssr-mobile-nav-drawer");
  drawer.setAttribute("role", "dialog");
  drawer.setAttribute("aria-modal", "true");
  drawer.setAttribute("aria-label", "Navigation");
  drawer.style.cssText = [
    "position:fixed",
    "inset:0",
    "z-index:80",
    "background:rgba(0,0,0,0.78)",
    "display:flex",
    "align-items:center",
    "justify-content:center",
    "padding:20px",
    "box-sizing:border-box",
  ].join(";");

  const panel = document.createElement("div");
  panel.style.cssText = [
    "width:100%",
    "max-width:640px",
    "max-height:90vh",
    "overflow-y:auto",
    "background:#080808",
    "border:1px solid rgba(255,255,255,0.18)",
    "padding:20px 24px",
    "box-sizing:border-box",
    "display:flex",
    "flex-direction:column",
  ].join(";");

  const topRow = document.createElement("div");
  topRow.style.cssText = "display:flex;align-items:center;justify-content:space-between;padding-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.08);";
  const heading = document.createElement("span");
  heading.textContent = "NAVIGATION";
  heading.style.cssText = 'font-family:"JetBrains Mono",monospace;font-size:12px;letter-spacing:0.08em;color:#8a8a8a;';
  const closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.textContent = "Close";
  closeBtn.setAttribute("aria-label", "Close navigation menu");
  closeBtn.style.cssText = 'background:transparent;color:#ffffff;border:1px solid rgba(255,255,255,0.18);border-radius:2px;font-family:"JetBrains Mono",monospace;font-size:12px;min-height:36px;padding:0 12px;cursor:pointer;';
  closeBtn.addEventListener("click", closeSsrMobileMenu);
  topRow.append(heading, closeBtn);
  panel.appendChild(topRow);

  SSR_NAV_ITEMS.forEach(([href, label], idx) => {
    const a = document.createElement("a");
    a.href = href;
    a.style.cssText = [
      "display:flex",
      "align-items:baseline",
      "gap:16px",
      "padding:12px 0",
      "border-bottom:1px solid rgba(255,255,255,0.08)",
      "text-decoration:none",
      "color:#ffffff",
    ].join(";");
    const num = document.createElement("span");
    num.textContent = String(idx + 1).padStart(2, "0");
    num.style.cssText = 'font-family:"JetBrains Mono",monospace;font-size:12px;color:#8a8a8a;';
    const txt = document.createElement("span");
    txt.textContent = label;
    txt.style.cssText = 'font-family:"Inter Tight","Helvetica Neue",Arial,sans-serif;font-size:24px;font-weight:600;color:#ffffff;';
    a.append(num, txt);
    panel.appendChild(a);
  });

  const footer = document.createElement("div");
  footer.style.cssText = "display:flex;align-items:center;justify-content:space-between;padding-top:16px;";
  const gh = document.createElement("a");
  gh.href = "https://github.com/pyfront/pyfront";
  gh.target = "_blank";
  gh.rel = "noopener noreferrer";
  gh.textContent = "GitHub";
  gh.style.cssText = 'font-family:"Inter Tight",sans-serif;font-size:14px;color:#e8e8e8;text-decoration:none;';
  const inst = document.createElement("a");
  inst.href = "/docs/installation";
  inst.textContent = "Install";
  inst.style.cssText = 'background:#ffffff;color:#000000;border:1px solid #ffffff;border-radius:2px;font-family:"Inter Tight",sans-serif;font-size:14px;font-weight:600;min-height:44px;padding:0 20px;display:inline-flex;align-items:center;text-decoration:none;';
  footer.append(gh, inst);
  panel.appendChild(footer);

  drawer.appendChild(panel);
  drawer.addEventListener("click", (ev) => {
    if (ev.target === drawer) closeSsrMobileMenu();
  });
  document.body.appendChild(drawer);

  const toggle = document.querySelector('[data-testid="ssr-mobile-menu-toggle"]');
  if (toggle) {
    toggle.textContent = "Close";
    toggle.setAttribute("aria-expanded", "true");
  }
}

function setupSsrMobileMenu() {
  const existingBtn = document.querySelector('[data-testid="ssr-mobile-menu-toggle"]');
  if (isPyFrontMounted() || window.innerWidth >= 1100) {
    closeSsrMobileMenu();
    existingBtn?.remove();
    return;
  }
  const hdrRow = document.querySelector('[data-testid="app-header"] .pf-row');
  if (!hdrRow) return;
  if (!existingBtn) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.setAttribute("data-testid", "ssr-mobile-menu-toggle");
    btn.setAttribute("aria-label", "Toggle navigation menu");
    btn.setAttribute("aria-expanded", "false");
    btn.textContent = "Menu";
    btn.style.cssText = [
      "background-color:transparent",
      "color:#ffffff",
      "border:1px solid rgba(255,255,255,0.18)",
      "border-radius:2px",
      'font-family:"JetBrains Mono",ui-monospace,monospace',
      "font-size:12px",
      "text-transform:uppercase",
      "min-height:44px",
      "padding:0 16px",
      "cursor:pointer",
      "flex-shrink:0",
    ].join(";");
    btn.addEventListener("click", () => {
      if (document.querySelector('[data-testid="ssr-mobile-nav-drawer"]')) {
        closeSsrMobileMenu();
      } else {
        openSsrMobileMenu();
      }
    });
    hdrRow.appendChild(btn);
  }
}

function enhanceCurrentDom() {
  updateHeaderScrollStyle();
  setupSsrMobileMenu();
  setupSsrDocsEnhancements();
  setupSsrStagePlaceholders();
}

async function swapSsrRoute(urlStr, pushHistory) {
  closeSsrMobileMenu();
  const url = new URL(urlStr, window.location.origin);
  const path = url.pathname || "/";
  const full = `${path}${url.search}${url.hash}`;

  let html = lazyState.ssrCache.get(path);
  if (html == null) {
    const resp = await fetch(`/_pyfront/ssr?path=${encodeURIComponent(path)}`, {
      headers: { Accept: "application/json" },
    });
    if (!resp.ok) {
      window.location.assign(full);
      return;
    }
    const payload = await resp.json();
    html = payload.html || "";
    lazyState.ssrCache.set(path, html);
  }

  if (pushHistory && `${window.location.pathname}${window.location.search}${window.location.hash}` !== full) {
    window.history.pushState({}, "", full);
  }

  const root = document.getElementById("pf-root");
  if (root) {
    root.innerHTML = html;
  }

  if (url.hash) {
    const target = document.getElementById(url.hash.slice(1));
    if (target) target.scrollIntoView({ behavior: "auto" });
    else window.scrollTo({ left: 0, top: 0, behavior: "auto" });
  } else {
    window.scrollTo({ left: 0, top: 0, behavior: "auto" });
  }

  enhanceCurrentDom();

  if (isPlaygroundPath(path)) {
    void ensurePyodideStarted(document.querySelector('[data-testid="playground-root"]'), {
      silent: false,
    });
  } else {
    lazyState.showLocalStatus = false;
    removeInlineStatus();
  }
}

function extractCodeBlockText(btn) {
  const aria = btn.getAttribute("aria-label") || "";
  if (aria === "Copy install command") {
    const strip = btn.closest('[data-testid]')?.parentElement || btn.parentElement;
    const raw = (strip?.textContent || "").replace(/\s*(COPIED|COPY)\s*$/i, "").trim();
    return raw.replace(/^\$\s*/, "") || HERO_INSTALL_CMD;
  }
  const card = btn.closest("div")?.parentElement;
  const pre = card?.querySelector("pre");
  if (!pre) return "";
  const rows = pre.querySelectorAll("code > div");
  if (rows.length > 0) {
    return Array.from(rows)
      .map((row) => (row.lastElementChild ? row.lastElementChild.textContent : ""))
      .join("\n");
  }
  return pre.textContent || "";
}

document.addEventListener(
  "click",
  (ev) => {
    if (isPyFrontMounted()) return;
    const target = ev.target instanceof Element ? ev.target : null;
    if (!target) return;
    if (
      target.closest('[data-testid="lazy-runtime-status"]') ||
      target.closest('[data-testid="ssr-mobile-menu-toggle"]')
    ) {
      return;
    }

    // 1. Copy buttons work immediately without waiting on Pyodide
    const copyBtn = target.closest(
      'button[aria-label="Copy code"], button[aria-label="Copy install command"]'
    );
    if (copyBtn) {
      ev.preventDefault();
      ev.stopPropagation();
      const text = extractCodeBlockText(copyBtn);
      if (text && navigator.clipboard) {
        void navigator.clipboard
          .writeText(text)
          .then(() => {
            const orig = copyBtn.textContent;
            copyBtn.textContent = "COPIED";
            window.setTimeout(() => {
              if (!isPyFrontMounted()) copyBtn.textContent = orig;
            }, 1500);
          })
          .catch(() => {});
      }
      return;
    }

    // 2. Internal SPA navigation without interrupting background initialization
    const anchor = target.closest("a[href]");
    if (anchor) {
      const rawHref = anchor.getAttribute("href") || "";
      if (
        ev.defaultPrevented ||
        ev.metaKey ||
        ev.ctrlKey ||
        ev.shiftKey ||
        ev.altKey ||
        ev.button !== 0 ||
        anchor.target === "_blank"
      ) {
        return;
      }
      if (rawHref.startsWith("#")) {
        return;
      }
      const url = new URL(anchor.href, window.location.origin);
      if (url.origin !== window.location.origin) {
        return;
      }
      if (
        url.pathname.startsWith("/assets/") ||
        url.pathname.startsWith("/_pyfront/") ||
        url.pathname === "/favicon.ico" ||
        url.pathname === "/sw.js"
      ) {
        return;
      }
      ev.preventDefault();
      ev.stopPropagation();
      void swapSsrRoute(url.href, true);
      return;
    }

    // 3. Explicit interactive trigger shows local inline status if runtime is still loading or failed
    const interactive = target.closest(
      '[data-pf-has-events="1"], [data-pf-interactive-stage="canvas"], [data-pf-interactive-stage="view3d"]'
    );
    if (interactive) {
      ev.preventDefault();
      ev.stopPropagation();
      void ensurePyodideStarted(interactive, { silent: false });
    }
  },
  true
);

window.addEventListener("popstate", () => {
  if (isPyFrontMounted()) return;
  void swapSsrRoute(window.location.href, false);
});

window.addEventListener("scroll", updateHeaderScrollStyle, { passive: true });
window.addEventListener("resize", setupSsrMobileMenu, { passive: true });
window.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape" && !isPyFrontMounted()) closeSsrMobileMenu();
});

// Initial non-blocking SSR enhancement + Service Worker registration + silent background boot
enhanceCurrentDom();
void registerRuntimeServiceWorker();
if (isPlaygroundPath(window.location.pathname)) {
  void ensurePyodideStarted(document.querySelector('[data-testid="playground-root"]'), {
    silent: false,
  });
} else {
  scheduleBackgroundPyodideInit();
}
