/**
 * LexOffice Pro — مساعدات Chart.js (RTL وتنسيق أرقام عربي)
 */
(function (global) {
  "use strict";

  const Chart = global.Chart;
  if (!Chart) {
    console.warn("[LexOffice] Chart.js غير محمّل");
    return;
  }

  /** لوحة ألوان متناسقة مع الواجهة */
  const palette = {
    primary: "#2563eb",
    secondary: "#64748b",
    success: "#16a34a",
    warning: "#ca8a04",
    danger: "#dc2626",
    info: "#0284c7",
    violet: "#7c3aed",
    teal: "#0d9488",
    amber: "#d97706",
    rose: "#e11d48",
  };

  const colorList = Object.values(palette);

  /** تنسيق أرقام للعرض (عربي - الكويت) */
  function formatChartNumber(value) {
    try {
      return new Intl.NumberFormat("ar-KW", { maximumFractionDigits: 2 }).format(
        Number(value)
      );
    } catch {
      return String(value);
    }
  }

  const rtl = document.documentElement.getAttribute("dir") === "rtl";

  const defaultOptions = {
    responsive: true,
    maintainAspectRatio: false,
    locale: "ar",
    plugins: {
      legend: {
        rtl,
        position: rtl ? "left" : "right",
        labels: {
          font: { family: "Tajawal, system-ui, sans-serif" },
        },
      },
      tooltip: {
        rtl,
        titleFont: { family: "Tajawal, system-ui, sans-serif" },
        bodyFont: { family: "Tajawal, system-ui, sans-serif" },
        callbacks: {
          label(ctx) {
            const v = ctx.parsed.y ?? ctx.parsed;
            const n = typeof v === "number" ? v : ctx.parsed;
            if (ctx.dataset && ctx.dataset.yAxisID === "y-money") {
              return (
                (ctx.dataset.label ? `${ctx.dataset.label}: ` : "") +
                (global.LexUtils
                  ? LexUtils.formatCurrency(n)
                  : formatChartNumber(n))
              );
            }
            return (
              (ctx.dataset.label ? `${ctx.dataset.label}: ` : "") +
              formatChartNumber(n)
            );
          },
        },
      },
    },
    scales: {
      x: {
        ticks: {
          font: { family: "Tajawal, system-ui, sans-serif" },
        },
        grid: { display: false },
      },
      y: {
        position: rtl ? "right" : "left",
        ticks: {
          font: { family: "Tajawal, system-ui, sans-serif" },
          callback: (v) => formatChartNumber(v),
        },
      },
    },
  };

  function mergeDeep(a, b) {
    const out = { ...a };
    if (!b) return out;
    for (const k of Object.keys(b)) {
      if (
        b[k] &&
        typeof b[k] === "object" &&
        !Array.isArray(b[k]) &&
        typeof a[k] === "object"
      ) {
        out[k] = mergeDeep(a[k] || {}, b[k]);
      } else {
        out[k] = b[k];
      }
    }
    return out;
  }

  /**
   * رسم خط للإيرادات
   * @param {HTMLCanvasElement|string} canvas
   * @param {{ labels: string[], data: number[] }} series
   */
  function revenueLineChart(canvas, series, extraOptions = {}) {
    const el = typeof canvas === "string" ? document.querySelector(canvas) : canvas;
    if (!el) return null;
    const ctx = el.getContext("2d");
    return new Chart(ctx, {
      type: "line",
      data: {
        labels: series.labels,
        datasets: [
          {
            label: "الإيرادات",
            data: series.data,
            yAxisID: "y-money",
            borderColor: palette.primary,
            backgroundColor: "rgba(37, 99, 235, 0.1)",
            fill: true,
            tension: 0.35,
          },
        ],
      },
      options: mergeDeep(defaultOptions, {
        scales: {
          y: {
            ticks: {
              callback: (v) =>
                global.LexUtils
                  ? LexUtils.formatCurrency(v).replace(/\s/g, " ")
                  : formatChartNumber(v),
            },
          },
        },
        ...extraOptions,
      }),
    });
  }

  /**
   * مخطط دائري لتوزيع القضايا
   */
  function caseDistributionDoughnut(canvas, labels, values, extraOptions = {}) {
    const el = typeof canvas === "string" ? document.querySelector(canvas) : canvas;
    if (!el) return null;
    const ctx = el.getContext("2d");
    const bg = labels.map((_, i) => colorList[i % colorList.length]);
    return new Chart(ctx, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: bg,
            borderWidth: 2,
            borderColor: "#fff",
          },
        ],
      },
      options: mergeDeep(defaultOptions, {
        cutout: "58%",
        ...extraOptions,
      }),
    });
  }

  /**
   * أعمدة مقارنة شهرية
   */
  function monthlyComparisonBar(canvas, labels, datasets, extraOptions = {}) {
    const el = typeof canvas === "string" ? document.querySelector(canvas) : canvas;
    if (!el) return null;
    const ctx = el.getContext("2d");
    const { stacked, ...rest } = extraOptions;
    const colored = datasets.map((ds, i) => ({
      ...ds,
      backgroundColor: ds.backgroundColor || colorList[i % colorList.length],
    }));
    return new Chart(ctx, {
      type: "bar",
      data: { labels, datasets: colored },
      options: mergeDeep(defaultOptions, {
        scales: {
          x: { stacked: !!stacked },
          y: { stacked: !!stacked },
        },
        ...rest,
      }),
    });
  }

  function resizeChartsIn(container) {
    if (!container) return;
    container.querySelectorAll("canvas").forEach((c) => {
      const ch = Chart.getChart(c);
      if (ch) ch.resize();
    });
  }

  global.LexCharts = {
    palette,
    colorList,
    defaultOptions,
    formatChartNumber,
    revenueLineChart,
    caseDistributionDoughnut,
    monthlyComparisonBar,
    mergeDeep,
    resizeChartsIn,
  };
})(typeof window !== "undefined" ? window : globalThis);
