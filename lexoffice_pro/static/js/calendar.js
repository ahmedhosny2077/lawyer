/**
 * LexOffice Pro — FullCalendar: عربي، RTL، جلب أحداث، سحب لإنشاء حدث
 * يتطلب تحميل FullCalendar + @fullcalendar/daygrid + @fullcalendar/interaction (+ locales-all اختياري)
 */
(function () {
  "use strict";

  const TYPE_COLORS = {
    session: "#2563eb",
    hearing: "#7c3aed",
    deadline: "#dc2626",
    meeting: "#0d9488",
    task: "#ca8a04",
    default: "#64748b",
  };

  function eventColor(type) {
    const k = String(type || "").toLowerCase();
    return TYPE_COLORS[k] || TYPE_COLORS.default;
  }

  /**
   * @param {HTMLElement|string} el
   * @param {object} config
   * @param {string} config.eventsUrl — مسار JSON للأحداث
   * @param {function} [config.onEventClick] — (info) => void
   * @param {function} [config.onDateSelect] — عند السحب لإنشاء حدث
   */
  function initLexCalendar(el, config = {}) {
    const element = typeof el === "string" ? document.querySelector(el) : el;
    if (!element) return null;

    const FC = globalThis.FullCalendar;
    if (!FC || typeof FC.Calendar !== "function") {
      console.warn("[LexOffice] FullCalendar غير محمّل (Calendar)");
      return null;
    }

    const {
      eventsUrl,
      extraParams = {},
      onEventClick,
      onDateSelect,
      initialView = "dayGridMonth",
      headerToolbar = {
        right: "prev,next today",
        center: "title",
        left: "dayGridMonth,timeGridWeek,timeGridDay",
      },
    } = config;

    const calendar = new FC.Calendar(element, {
      locale: "ar",
      direction: "rtl",
      firstDay: 6,
      initialView,
      headerToolbar,
      buttonText: {
        today: "اليوم",
        month: "شهر",
        week: "أسبوع",
        day: "يوم",
      },
      events: eventsUrl
        ? async (info, success, failure) => {
            try {
              const u = new URL(eventsUrl, window.location.origin);
              u.searchParams.set("start", info.startStr);
              u.searchParams.set("end", info.endStr);
              u.searchParams.set("timezone", info.timeZone);
              Object.entries(extraParams).forEach(([k, v]) =>
                u.searchParams.set(k, v)
              );
              const fetchFn =
                globalThis.LexApp?.fetchWithCsrf ||
                ((url, o) => fetch(url, { ...o, credentials: "same-origin" }));
              const res = await fetchFn(u.toString(), { headers: { Accept: "application/json" } });
              if (!res.ok) throw new Error(String(res.status));
              const data = await res.json();
              const list = Array.isArray(data) ? data : data.results || data.events || [];
              success(
                list.map((e) => ({
                  id: e.id,
                  title: e.title,
                  start: e.start || e.start_time,
                  end: e.end || e.end_time,
                  allDay: !!e.all_day,
                  backgroundColor: eventColor(e.event_type || e.type),
                  borderColor: eventColor(e.event_type || e.type),
                  extendedProps: e,
                }))
              );
            } catch (err) {
              failure(err);
              if (globalThis.LexUtils?.handleAjaxError)
                globalThis.LexUtils.handleAjaxError(err);
            }
          }
        : [],

      eventClick(info) {
        if (onEventClick) onEventClick(info);
        else if (info.event.extendedProps?.url) {
          window.location.href = info.event.extendedProps.url;
        } else if (info.event.id) {
          document.dispatchEvent(
            new CustomEvent("lexoffice:calendar-event", {
              detail: { id: info.event.id, event: info.event },
            })
          );
        }
      },

      selectable: true,
      selectMirror: true,
      select(info) {
        if (onDateSelect) onDateSelect(info);
        else {
          document.dispatchEvent(
            new CustomEvent("lexoffice:calendar-select", {
              detail: {
                start: info.startStr,
                end: info.endStr,
                allDay: info.allDay,
              },
            })
          );
        }
      },

      eventDidMount(info) {
        const t = info.event.extendedProps?.event_type || info.event.extendedProps?.type;
        if (t) {
          info.el.style.borderLeftWidth = "4px";
          info.el.style.borderLeftColor = eventColor(t);
        }
      },
    });

    calendar.render();
    return calendar;
  }

  function initFromDom() {
    document.querySelectorAll("[data-lex-calendar]").forEach((node) => {
      if (node._lexCalendar) return;
      const url = node.getAttribute("data-events-url");
      node._lexCalendar = initLexCalendar(node, {
        eventsUrl: url || "/api/calendar/events/",
      });
    });
  }

  document.addEventListener("DOMContentLoaded", initFromDom);

  globalThis.LexCalendar = {
    init: initLexCalendar,
    initFromDom,
    eventColor,
    TYPE_COLORS,
  };
})();
