/**
 * LexOffice Pro — دوال مساعدة عامة
 */
(function (global) {
  "use strict";

  const KW_LOCALE = "ar-KW";
  const CURRENCY_CODE = "KWD";

  /**
   * تنسيق مبلغ بالدينار الكويتي (عرض عربي)
   */
  function formatCurrency(amount) {
    const n = Number(amount);
    if (Number.isNaN(n)) return "—";
    try {
      return new Intl.NumberFormat(KW_LOCALE, {
        style: "currency",
        currency: CURRENCY_CODE,
        minimumFractionDigits: 3,
        maximumFractionDigits: 3,
      }).format(n);
    } catch {
      return `${n.toFixed(3)} د.ك`;
    }
  }

  /**
   * تاريخ بالتنسيق العربي (الكويت)
   */
  function formatDate(date) {
    const d = date instanceof Date ? date : new Date(date);
    if (Number.isNaN(d.getTime())) return "—";
    try {
      return new Intl.DateTimeFormat(KW_LOCALE, {
        year: "numeric",
        month: "long",
        day: "numeric",
        weekday: "long",
      }).format(d);
    } catch {
      return d.toLocaleDateString("ar");
    }
  }

  /**
   * إظهار رسالة Toast بسيطة (يعتمد على حاوية #lex-toast-root إن وُجدت)
   */
  function showToast(message, type = "info") {
    const root =
      document.getElementById("lex-toast-root") || createToastRoot();
    const el = document.createElement("div");
    el.className = `lex-toast lex-toast--${type} animate-slide-up`;
    el.setAttribute("role", "alert");
    el.textContent = message;
    Object.assign(el.style, {
      marginBottom: "0.5rem",
      padding: "0.75rem 1rem",
      borderRadius: "0.5rem",
      fontSize: "0.875rem",
      maxWidth: "20rem",
      boxShadow: "0 10px 15px -3px rgb(0 0 0 / 0.15)",
    });
    const colors = {
      success: { bg: "#16a34a", fg: "#fff" },
      error: { bg: "#dc2626", fg: "#fff" },
      warning: { bg: "#ca8a04", fg: "#fff" },
      info: { bg: "#2563eb", fg: "#fff" },
    };
    const c = colors[type] || colors.info;
    el.style.background = c.bg;
    el.style.color = c.fg;
    root.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity 200ms ease";
      setTimeout(() => el.remove(), 220);
    }, 4000);
  }

  function createToastRoot() {
    const r = document.createElement("div");
    r.id = "lex-toast-root";
    const rtl = document.documentElement.getAttribute("dir") === "rtl";
    Object.assign(r.style, {
      position: "fixed",
      top: "1rem",
      zIndex: "9999",
      ...(rtl ? { left: "1rem" } : { right: "1rem" }),
    });
    document.body.appendChild(r);
    return r;
  }

  /**
   * حوار تأكيد بسيط (بديل عن window.confirm للتخصيص لاحقاً)
   */
  function confirmAction(message) {
    return global.Promise.resolve(global.confirm(message));
  }

  function copyToClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(String(text));
    }
    const ta = document.createElement("textarea");
    ta.value = String(text);
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      return Promise.resolve();
    } catch (e) {
      return Promise.reject(e);
    } finally {
      ta.remove();
    }
  }

  function debounce(fn, delay = 300) {
    let t;
    return function debounced(...args) {
      clearTimeout(t);
      t = setTimeout(() => fn.apply(this, args), delay);
    };
  }

  function getCookie(name) {
    const m = document.cookie.match(
      new RegExp("(?:^|; )" + name.replace(/([.$?*|{}()[\]\\/+^])/g, "\\$1") + "=([^;]*)")
    );
    return m ? decodeURIComponent(m[1]) : null;
  }

  /**
   * معالجة أخطاء طلبات fetch / AJAX
   */
  function handleAjaxError(error) {
    const msg =
      error?.message ||
      (typeof error === "string" ? error : "حدث خطأ في الاتصال بالخادم");
    showToast(msg, "error");
    if (global.console && console.error) console.error("[LexOffice]", error);
  }

  const LexUtils = {
    formatCurrency,
    formatDate,
    showToast,
    confirmAction,
    copyToClipboard,
    debounce,
    getCookie,
    handleAjaxError,
  };

  global.LexUtils = LexUtils;
})(typeof window !== "undefined" ? window : globalThis);
