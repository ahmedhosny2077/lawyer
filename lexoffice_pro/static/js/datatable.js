/**
 * LexOffice Pro — جداول بيانات: فرز، بحث، أعمدة، تحديد، تصدير
 */
(function () {
  "use strict";

  function parseJsonAttr(el, name, fallback) {
    try {
      const v = el.getAttribute(name);
      return v ? JSON.parse(v) : fallback;
    } catch {
      return fallback;
    }
  }

  class LexDataTable {
    constructor(table, options = {}) {
      this.table =
        typeof table === "string" ? document.querySelector(table) : table;
      if (!this.table) return;
      this.options = {
        searchInput: options.searchInput || null,
        columnToggle: options.columnToggle || null,
        exportCsvBtn: options.exportCsvBtn || null,
        rowSelectCheckbox: options.rowSelectCheckbox !== false,
        ...options,
      };
      this.tbody = this.table.querySelector("tbody");
      this.thead = this.table.querySelector("thead");
      this.sortState = { key: null, dir: 1 };
      this._build();
    }

    _build() {
      this._wrapSearch();
      this._bindSort();
      this._bindSelectAll();
      if (this.options.exportCsvBtn) {
        const btn = document.querySelector(this.options.exportCsvBtn);
        if (btn)
          btn.addEventListener("click", () => this.exportCsv());
      }
      this._columnVisibilityUI();
    }

    _wrapSearch() {
      const sel = this.options.searchInput;
      if (!sel) return;
      const input = document.querySelector(sel);
      if (!input) return;
      const deb =
        globalThis.LexUtils?.debounce ||
        function localDebounce(fn, delay) {
          let t;
          return (...args) => {
            clearTimeout(t);
            t = setTimeout(() => fn.apply(this, args), delay);
          };
        };
      input.addEventListener(
        "input",
        deb(() => {
          const q = input.value.trim().toLowerCase();
          this.filterRows(q);
        }, 200)
      );
    }

    filterRows(query) {
      if (!this.tbody) return;
      this.tbody.querySelectorAll("tr").forEach((tr) => {
        const text = tr.textContent.toLowerCase();
        tr.hidden = query && !text.includes(query);
      });
    }

    _bindSort() {
      if (!this.thead) return;
      this.thead.querySelectorAll("th[data-sort]").forEach((th) => {
        th.style.cursor = "pointer";
        th.setAttribute("role", "button");
        th.addEventListener("click", () => {
          const key = th.getAttribute("data-sort");
          const dir =
            this.sortState.key === key ? -this.sortState.dir : 1;
          this.sortState = { key, dir };
          this.sortByColumn(key, dir);
          this.thead.querySelectorAll("th[data-sort]").forEach((h) => {
            h.removeAttribute("aria-sort");
          });
          th.setAttribute(
            "aria-sort",
            dir === 1 ? "ascending" : "descending"
          );
        });
      });
    }

    sortByColumn(key, dir = 1) {
      if (!this.tbody) return;
      const rows = Array.from(this.tbody.querySelectorAll("tr:not([hidden])"));
      const getVal = (tr) => {
        const cell = tr.querySelector(`[data-sort-value="${key}"]`) ||
          tr.querySelector(`td:nth-child(${this._colIndex(key)})`);
        if (!cell) return "";
        const attr = cell.getAttribute("data-value");
        if (attr != null) return attr;
        return cell.textContent.trim();
      };
      const num = (v) => {
        const n = parseFloat(String(v).replace(/[^\d.-]/g, ""));
        return Number.isNaN(n) ? 0 : n;
      };
      rows.sort((a, b) => {
        const va = getVal(a);
        const vb = getVal(b);
        const na = num(va);
        const nb = num(vb);
        if (na !== 0 || nb !== 0 || /^[\d.-]+$/.test(va) || /^[\d.-]+$/.test(vb)) {
          return (na - nb) * dir;
        }
        return String(va).localeCompare(String(vb), "ar") * dir;
      });
      rows.forEach((r) => this.tbody.appendChild(r));
    }

    _colIndex(key) {
      if (!this.thead) return 1;
      const ths = this.thead.querySelectorAll("th");
      let i = 1;
      ths.forEach((th, idx) => {
        if (th.getAttribute("data-sort") === key) i = idx + 1;
      });
      return i;
    }

    _bindSelectAll() {
      if (!this.options.rowSelectCheckbox) return;
      const table = this.table;
      const master = table.querySelector('thead input[type="checkbox"][data-select-all]');
      if (!master) return;
      master.addEventListener("change", () => {
        const on = master.checked;
        table
          .querySelectorAll('tbody input[type="checkbox"][data-row-select]')
          .forEach((cb) => {
            cb.checked = on;
          });
        this._emitSelection();
      });
      this.tbody?.addEventListener("change", (e) => {
        if (e.target.matches('input[data-row-select]')) this._emitSelection();
      });
    }

    _emitSelection() {
      const ids = this.getSelectedIds();
      this.table.dispatchEvent(
        new CustomEvent("lextable:select", { detail: { ids } })
      );
    }

    getSelectedIds() {
      return Array.from(
        this.table.querySelectorAll(
          'tbody input[type="checkbox"][data-row-select]:checked'
        )
      ).map((cb) => cb.value);
    }

    _columnVisibilityUI() {
      const sel = this.options.columnToggle;
      if (!sel) return;
      const host = document.querySelector(sel);
      if (!host) return;
      const ths = this.thead?.querySelectorAll("th[data-col]");
      if (!ths || !ths.length) return;
      host.innerHTML = "";
      ths.forEach((th, idx) => {
        const col = th.getAttribute("data-col") || String(idx);
        const label = th.textContent.trim() || col;
        const id = `col-vis-${col}`;
        const wrap = document.createElement("label");
        wrap.className = "flex items-center gap-2 text-sm";
        const cb = document.createElement("input");
        cb.type = "checkbox";
        cb.checked = true;
        cb.id = id;
        cb.addEventListener("change", () => {
          this.setColumnVisible(col, cb.checked);
        });
        wrap.appendChild(cb);
        const span = document.createElement("span");
        span.textContent = label;
        wrap.appendChild(span);
        host.appendChild(wrap);
      });
    }

    setColumnVisible(colKey, visible) {
      const th = this.thead?.querySelector(`th[data-col="${colKey}"]`);
      if (!th) return;
      const index = Array.from(th.parentNode.children).indexOf(th) + 1;
      const display = visible ? "" : "none";
      this.table.querySelectorAll(`th:nth-child(${index})`).forEach((c) => {
        c.style.display = display;
      });
      this.table.querySelectorAll(`td:nth-child(${index})`).forEach((c) => {
        c.style.display = display;
      });
    }

    exportCsv(filename = "export.csv") {
      const rows = [];
      const head = Array.from(this.thead.querySelectorAll("th"))
        .map((th) => th.textContent.trim().replace(/\s+/g, " "))
        .filter(Boolean);
      if (head.length) rows.push(head.join(","));
      this.tbody.querySelectorAll("tr").forEach((tr) => {
        if (tr.hidden) return;
        const cells = Array.from(tr.querySelectorAll("td")).map((td) => {
          const t = td.textContent.trim().replace(/\s+/g, " ");
          return `"${t.replace(/"/g, '""')}"`;
        });
        if (cells.length) rows.push(cells.join(","));
      });
      const blob = new Blob(["\ufeff" + rows.join("\n")], {
        type: "text/csv;charset=utf-8;",
      });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
      URL.revokeObjectURL(a.href);
    }
  }

  function initAll(root = document) {
    root.querySelectorAll("table[data-lex-table]").forEach((table) => {
      if (table._lexTable) return;
      const opts = parseJsonAttr(table, "data-table-options", {});
      table._lexTable = new LexDataTable(table, opts);
    });
  }

  document.addEventListener("DOMContentLoaded", () => initAll());

  globalThis.LexDataTable = { LexDataTable, initAll };
})();
