/**
 * LexOffice Pro — بناء الفاتورة: صفوف ديناميكية، إجماليات، خصم، ضريبة
 */
(function () {
  "use strict";

  function parseNum(v) {
    const n = parseFloat(String(v).replace(/[^\d.-]/g, ""));
    return Number.isNaN(n) ? 0 : n;
  }

  function formatMoney(n) {
    return globalThis.LexUtils?.formatCurrency
      ? globalThis.LexUtils.formatCurrency(n)
      : n.toFixed(3);
  }

  class LexInvoiceBuilder {
    constructor(root, options = {}) {
      this.root = typeof root === "string" ? document.querySelector(root) : root;
      if (!this.root) return;
      this.options = {
        tbodySelector: "tbody[data-invoice-lines]",
        addBtn: "[data-invoice-add-line]",
        removeBtn: "[data-invoice-remove-line]",
        ...options,
      };
      this.tbody = this.root.querySelector(this.options.tbodySelector);
      this._bind();
      this.recalculate();
    }

    _bind() {
      this.root.addEventListener("click", (e) => {
        const add = e.target.closest(this.options.addBtn);
        if (add) {
          e.preventDefault();
          this.addLine();
        }
        const rm = e.target.closest(this.options.removeBtn);
        if (rm) {
          e.preventDefault();
          const tr = rm.closest("tr");
          if (tr && this.tbody.querySelectorAll("tr").length > 1) tr.remove();
          this.recalculate();
        }
      });
      this.root.addEventListener("input", (e) => {
        if (e.target.matches("[data-line-qty], [data-line-price], [data-discount], [data-tax-rate]")) {
          this.recalculate();
        }
      });
    }

    addLine() {
      if (!this.tbody) return;
      const first = this.tbody.querySelector("tr");
      const tr = first ? first.cloneNode(true) : null;
      if (!tr) return;
      tr.querySelectorAll("input").forEach((inp) => {
        inp.value = inp.type === "number" ? "0" : "";
      });
      tr.querySelector("[data-line-total]") &&
        (tr.querySelector("[data-line-total]").textContent = formatMoney(0));
      this.tbody.appendChild(tr);
      this.recalculate();
    }

    lineTotal(tr) {
      const qty = parseNum(tr.querySelector("[data-line-qty]")?.value);
      const price = parseNum(tr.querySelector("[data-line-price]")?.value);
      const total = qty * price;
      const cell = tr.querySelector("[data-line-total]");
      if (cell) cell.textContent = formatMoney(total);
      return total;
    }

    recalculate() {
      if (!this.tbody) return;
      let subtotal = 0;
      this.tbody.querySelectorAll("tr").forEach((tr) => {
        subtotal += this.lineTotal(tr);
      });

      const discEl = this.root.querySelector("[data-discount]");
      const taxEl = this.root.querySelector("[data-tax-rate]");
      const discount = discEl ? parseNum(discEl.value) : 0;
      const taxRate = taxEl ? parseNum(taxEl.value) : 0;

      const afterDiscount = Math.max(0, subtotal - discount);
      const tax = afterDiscount * (taxRate / 100);
      const grand = afterDiscount + tax;

      const setText = (sel, val) => {
        const el = this.root.querySelector(sel);
        if (el) el.textContent = formatMoney(val);
      };
      setText("[data-invoice-subtotal]", subtotal);
      setText("[data-invoice-after-discount]", afterDiscount);
      setText("[data-invoice-tax]", tax);
      setText("[data-invoice-grand-total]", grand);

      this.root.dispatchEvent(
        new CustomEvent("lexoffice:invoice-totals", {
          detail: { subtotal, discount, afterDiscount, taxRate, tax, grand },
        })
      );
    }

    getLinesPayload() {
      if (!this.tbody) return [];
      return Array.from(this.tbody.querySelectorAll("tr")).map((tr) => ({
        description: tr.querySelector('[name*="description"], [data-line-desc]')?.value || "",
        quantity: parseNum(tr.querySelector("[data-line-qty]")?.value),
        unit_price: parseNum(tr.querySelector("[data-line-price]")?.value),
      }));
    }
  }

  function initAll(root = document) {
    root.querySelectorAll("[data-invoice-builder]").forEach((el) => {
      if (el._lexInvoice) return;
      el._lexInvoice = new LexInvoiceBuilder(el);
    });
  }

  document.addEventListener("DOMContentLoaded", () => initAll());

  globalThis.LexInvoiceBuilder = { LexInvoiceBuilder, initAll };
})();
