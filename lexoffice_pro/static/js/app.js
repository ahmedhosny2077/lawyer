/**
 * LexOffice Pro — التطبيق الرئيسي: Alpine store، CSRF، اختصارات، قوائم
 */
(function () {
  "use strict";

  const getCsrfToken = () => {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta && meta.content) return meta.content;
    const U = globalThis.LexUtils;
    return U && U.getCookie ? U.getCookie("csrftoken") : null;
  };

  /** رؤوس افتراضية لطلبات AJAX (Django CSRF) */
  function ajaxHeaders(extra = {}) {
    const headers = {
      Accept: "application/json",
      "X-Requested-With": "XMLHttpRequest",
      ...extra,
    };
    const t = getCsrfToken();
    if (t) headers["X-CSRFToken"] = t;
    return headers;
  }

  function fetchWithCsrf(url, options = {}) {
    const opts = {
      ...options,
      headers: ajaxHeaders(
        options.headers instanceof Headers
          ? Object.fromEntries(options.headers.entries())
          : options.headers || {}
      ),
    };
    return fetch(url, opts);
  }

  /** تهيئة القوائم المنسدلة (نقرة خارج = إغلاق) */
  function initDropdowns(root = document) {
    root.querySelectorAll("[data-dropdown]").forEach((wrap) => {
      const btn = wrap.querySelector("[data-dropdown-toggle]");
      const panel = wrap.querySelector("[data-dropdown-panel]");
      if (!btn || !panel) return;
      const close = () => {
        panel.hidden = true;
        btn.setAttribute("aria-expanded", "false");
      };
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const open = panel.hidden;
        root.querySelectorAll("[data-dropdown-panel]").forEach((p) => {
          p.hidden = true;
        });
        panel.hidden = !open;
        btn.setAttribute("aria-expanded", String(open));
      });
      panel.addEventListener("click", (e) => e.stopPropagation());
    });
    if (!initDropdowns._docBound) {
      document.addEventListener("click", () => {
        document.querySelectorAll("[data-dropdown-panel]").forEach((p) => {
          p.hidden = true;
        });
        document.querySelectorAll("[data-dropdown-toggle]").forEach((b) => {
          b.setAttribute("aria-expanded", "false");
        });
      });
      initDropdowns._docBound = true;
    }
  }

  /** تلميحات بسيطة عبر title أو data-tooltip */
  function initTooltips(root = document) {
    root.querySelectorAll("[data-tooltip]").forEach((el) => {
      const text = el.getAttribute("data-tooltip");
      if (!text) return;
      el.setAttribute("title", text);
    });
  }

  /** اختصارات لوحة المفاتيح العامة */
  function initKeyboardShortcuts() {
    document.addEventListener("keydown", (e) => {
      const mod = e.ctrlKey || e.metaKey;
      if (!mod) return;
      // Ctrl/Cmd + K — بحث (يُطلق حدثاً مخصصاً لـ search.js)
      if (e.key === "k" || e.key === "K") {
        e.preventDefault();
        document.dispatchEvent(new CustomEvent("lexoffice:open-search"));
      }
      // Ctrl/Cmd + B — الشريط الجانبي
      if (e.key === "b" || e.key === "B") {
        e.preventDefault();
        if (typeof Alpine !== "undefined" && Alpine.store("lexApp")) {
          Alpine.store("lexApp").sidebarOpen = !Alpine.store("lexApp").sidebarOpen;
        }
      }
    });
  }

  document.addEventListener("alpine:init", () => {
    Alpine.store("lexApp", {
      sidebarOpen: typeof window !== "undefined" && window.innerWidth >= 1024,
      darkMode: document.documentElement.classList.contains("dark"),
      preferences: {
        compactTables: false,
        notifySound: true,
      },
      toggleSidebar() {
        this.sidebarOpen = !this.sidebarOpen;
      },
      setDarkMode(v) {
        this.darkMode = !!v;
        document.documentElement.classList.toggle("dark", this.darkMode);
        document.documentElement.setAttribute(
          "data-theme",
          this.darkMode ? "dark" : "light"
        );
        try {
          localStorage.setItem(
            "lexoffice_theme",
            this.darkMode ? "dark" : "light"
          );
        } catch (_) {}
      },
    });
  });

  document.addEventListener("DOMContentLoaded", () => {
    initDropdowns();
    initTooltips();
    initKeyboardShortcuts();
  });

  globalThis.LexApp = {
    getCsrfToken,
    ajaxHeaders,
    fetchWithCsrf,
    initDropdowns,
    initTooltips,
    initKeyboardShortcuts,
  };
})();
