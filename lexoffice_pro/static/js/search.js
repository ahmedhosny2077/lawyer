/**
 * LexOffice Pro — بحث عام: debounce، فئات النتائج، تنقل باللوحة
 */
(function () {
  "use strict";

  const DEBOUNCE_MS = 300;

  function escapeHtml(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  }

  class LexGlobalSearch {
    constructor(options = {}) {
      this.input =
        typeof options.input === "string"
          ? document.querySelector(options.input)
          : options.input;
      this.panel =
        typeof options.panel === "string"
          ? document.querySelector(options.panel)
          : options.panel;
      this.url = options.url || "/api/search/";
      if (!this.input) return;

      this.activeIndex = -1;
      this.lastResults = null;

      const deb =
        globalThis.LexUtils?.debounce ||
        function (fn, d) {
          let t;
          return (...a) => {
            clearTimeout(t);
            t = setTimeout(() => fn(...a), d);
          };
        };

      this._run = deb((q) => this.fetchResults(q), DEBOUNCE_MS);

      this.input.addEventListener("input", () => {
        const q = this.input.value.trim();
        if (!q) this.close();
        else this._run(q);
      });

      this.input.addEventListener("focus", () => {
        if (this.input.value.trim() && this.lastResults) this.open();
      });

      this.input.addEventListener("keydown", (e) => this._onKey(e));

      document.addEventListener("click", (e) => {
        if (!this.panel || !this.input) return;
        if (
          !this.panel.contains(e.target) &&
          !this.input.contains(e.target)
        ) {
          this.close();
        }
      });

      document.addEventListener("lexoffice:open-search", () => {
        this.input.focus();
        this.input.select();
      });
    }

    async fetchResults(query) {
      if (!this.panel) return;
      const u = new URL(this.url, window.location.origin);
      u.searchParams.set("q", query);
      try {
        const fetchFn = globalThis.LexApp?.fetchWithCsrf || fetch;
        const res = await fetchFn(u.toString(), {
          credentials: "same-origin",
          headers: { Accept: "application/json" },
        });
        if (!res.ok) throw new Error(String(res.status));
        const data = await res.json();
        this.lastResults = data;
        this.render(data, query);
        this.open();
      } catch (e) {
        globalThis.LexUtils?.handleAjaxError?.(e);
        this.panel.innerHTML =
          '<div class="p-3 text-sm text-danger">تعذر تحميل النتائج</div>';
        this.open();
      }
    }

    render(data, query) {
      const clients = data.clients || data.client_results || [];
      const cases = data.cases || data.case_results || [];
      const documents = data.documents || data.document_results || [];
      const sections = [
        { key: "clients", title: "العملاء", items: clients, icon: "👤" },
        { key: "cases", title: "القضايا", items: cases, icon: "⚖" },
        { key: "documents", title: "المستندات", items: documents, icon: "📄" },
      ];
      let html = "";
      let flat = [];
      sections.forEach((sec) => {
        if (!sec.items.length) return;
        html += `<div class="px-2 py-1 text-xs font-semibold text-muted uppercase tracking-wide">${escapeHtml(sec.title)}</div><ul class="list-none m-0 p-0">`;
        sec.items.forEach((item, i) => {
          const id = `gs-${sec.key}-${i}`;
          const label = item.title || item.name || item.label || String(item.id);
          const href = item.url || item.link || "#";
          const idx = flat.length;
          flat.push({ id, href, label });
          html += `<li><a id="${id}" href="${escapeHtml(href)}" class="lex-search-item block px-3 py-2 text-sm hover:bg-slate-100 dark:hover:bg-slate-700 rounded-md" data-lex-search-idx="${idx}">${sec.icon} ${escapeHtml(label)}</a></li>`;
        });
        html += "</ul>";
      });
      if (!html) {
        html = `<div class="p-4 text-sm text-muted">لا توجد نتائج لـ «${escapeHtml(query)}»</div>`;
      }
      this.panel.innerHTML = html;
      this._flat = flat;
      this.activeIndex = -1;
      this.panel.querySelectorAll(".lex-search-item").forEach((a) => {
        a.addEventListener("mousedown", (e) => e.preventDefault());
      });
    }

    open() {
      if (this.panel) {
        this.panel.hidden = false;
        this.panel.classList.remove("hidden");
      }
    }

    close() {
      if (this.panel) {
        this.panel.hidden = true;
        this.panel.classList.add("hidden");
      }
      this.activeIndex = -1;
      this._clearActive();
    }

    _clearActive() {
      if (!this.panel) return;
      this.panel.querySelectorAll(".lex-search-item").forEach((a) => {
        a.classList.remove("bg-slate-200", "dark:bg-slate-600");
      });
    }

    _onKey(e) {
      if (!this.panel || this.panel.hidden) return;
      const items = this.panel.querySelectorAll(".lex-search-item");
      if (!items.length) return;

      if (e.key === "ArrowDown") {
        e.preventDefault();
        this.activeIndex = Math.min(this.activeIndex + 1, items.length - 1);
        this._highlight(items);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        this.activeIndex = Math.max(this.activeIndex - 1, 0);
        this._highlight(items);
      } else if (e.key === "Enter") {
        if (this.activeIndex >= 0 && items[this.activeIndex]) {
          e.preventDefault();
          items[this.activeIndex].click();
        }
      } else if (e.key === "Escape") {
        this.close();
      }
    }

    _highlight(items) {
      this._clearActive();
      const el = items[this.activeIndex];
      if (el) {
        el.classList.add("bg-slate-200", "dark:bg-slate-600");
        el.scrollIntoView({ block: "nearest" });
      }
    }
  }

  function initFromDom() {
    const input = document.querySelector("[data-global-search-input]");
    const panel = document.querySelector("[data-global-search-panel]");
    if (!input || !panel) return;
    const url = input.getAttribute("data-search-url") || "/api/search/";
    globalThis._lexGlobalSearch = new LexGlobalSearch({ input, panel, url });
  }

  document.addEventListener("DOMContentLoaded", initFromDom);

  globalThis.LexGlobalSearch = { LexGlobalSearch, initFromDom };
})();
