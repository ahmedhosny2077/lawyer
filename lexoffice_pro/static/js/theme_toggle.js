/**
 * LexOffice Pro — تبديل المظهر الفاتح/الداكن
 * حفظ في localStorage وتطبيق تفضيل النظام عند أول زيارة
 */
(function () {
  "use strict";

  const STORAGE_KEY = "lexoffice_theme";
  const CLASS_DARK = "dark";
  const TRANSITION_MS = 200;

  function getStoredTheme() {
    try {
      const t = localStorage.getItem(STORAGE_KEY);
      if (t) return t;
      const legacy = localStorage.getItem("darkMode");
      if (legacy === "true") return "dark";
      if (legacy === "false") return "light";
      return null;
    } catch {
      return null;
    }
  }

  function setStoredTheme(value) {
    try {
      if (value === null || value === "system") localStorage.removeItem(STORAGE_KEY);
      else localStorage.setItem(STORAGE_KEY, value);
    } catch (_) {}
  }

  function systemPrefersDark() {
    return globalThis.matchMedia && globalThis.matchMedia("(prefers-color-scheme: dark)").matches;
  }

  function resolveDarkMode(stored) {
    if (stored === "dark") return true;
    if (stored === "light") return false;
    return systemPrefersDark();
  }

  function applyTheme(isDark, smooth = false) {
    const html = document.documentElement;
    if (smooth) html.style.transition = `background-color ${TRANSITION_MS}ms ease, color ${TRANSITION_MS}ms ease`;
    html.classList.toggle(CLASS_DARK, isDark);
    html.setAttribute("data-theme", isDark ? "dark" : "light");
    if (smooth) {
      requestAnimationFrame(() => {
        setTimeout(() => {
          html.style.transition = "";
        }, TRANSITION_MS);
      });
    }
    try {
      document.dispatchEvent(
        new CustomEvent("lexoffice:themechange", { detail: { dark: isDark } })
      );
    } catch (_) {}
  }

  /** تطبيق أولي قبل الرسم لتفادي الوميض */
  function initFirstPaint() {
    const stored = getStoredTheme();
    const isDark = resolveDarkMode(stored);
    applyTheme(isDark, false);
    return { stored, isDark };
  }

  function toggle(smooth = true) {
    const next = !document.documentElement.classList.contains(CLASS_DARK);
    applyTheme(next, smooth);
    setStoredTheme(next ? "dark" : "light");
    syncAlpineStore(next);
    return next;
  }

  function setMode(mode, smooth = true) {
    let isDark;
    if (mode === "system") {
      setStoredTheme("system");
      isDark = systemPrefersDark();
    } else if (mode === "dark") {
      setStoredTheme("dark");
      isDark = true;
    } else {
      setStoredTheme("light");
      isDark = false;
    }
    applyTheme(isDark, smooth);
    syncAlpineStore(isDark);
  }

  function syncAlpineStore(isDark) {
    if (typeof Alpine !== "undefined" && Alpine.store && Alpine.store("lexApp")) {
      Alpine.store("lexApp").darkMode = isDark;
    }
  }

  const state = initFirstPaint();

  globalThis.LexTheme = {
    toggle,
    setMode,
    get isDark() {
      return document.documentElement.classList.contains(CLASS_DARK);
    },
    initFirstPaint,
    /** استمع لتغيير تفضيل النظام عندما يكون الوضع «system» */
    watchSystemPreference() {
      const mq = globalThis.matchMedia("(prefers-color-scheme: dark)");
      const handler = () => {
        const s = getStoredTheme();
        if (s !== "dark" && s !== "light") applyTheme(systemPrefersDark(), true);
      };
      if (mq.addEventListener) mq.addEventListener("change", handler);
      else mq.addListener(handler);
    },
    _initial: state,
  };

  document.addEventListener("DOMContentLoaded", () => {
    LexTheme.watchSystemPreference();
  });
})();
