/**
 * LexOffice Pro — إشعارات فورية عبر WebSocket
 * المسار الافتراضي: ws/notifications/ (نسبي لنفس الأصل)
 */
(function () {
  "use strict";

  const RECONNECT_BASE = 1000;
  const RECONNECT_MAX = 30000;
  let ws = null;
  let reconnectTimer = null;
  let attempt = 0;
  let manualClose = false;

  function wsUrlFromPath(path) {
    const p = path.startsWith("/") ? path : `/${path}`;
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${proto}//${window.location.host}${p}`;
  }

  function playNotifySound() {
    const enabled =
      typeof Alpine !== "undefined" &&
      Alpine.store &&
      Alpine.store("lexApp") &&
      Alpine.store("lexApp").preferences &&
      Alpine.store("lexApp").preferences.notifySound !== false;
    if (!enabled) return;
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.connect(g);
      g.connect(ctx.destination);
      o.frequency.value = 880;
      g.gain.value = 0.05;
      o.start();
      setTimeout(() => {
        o.stop();
        ctx.close();
      }, 120);
    } catch (_) {}
  }

  function updateBellCount(delta) {
    const bells = document.querySelectorAll("[data-notification-count]");
    bells.forEach((el) => {
      const cur = parseInt(el.textContent, 10) || 0;
      const next = Math.max(0, cur + delta);
      el.textContent = String(next);
      el.hidden = next === 0;
      el.classList.toggle("hidden", next === 0);
    });
  }

  function showNotificationToast(payload) {
    const U = globalThis.LexUtils;
    const title = payload.title || payload.message || "إشعار جديد";
    if (U && U.showToast) U.showToast(title, "info");
    else alert(title);
  }

  function appendToastTopRight(message, type) {
    const U = globalThis.LexUtils;
    if (U && U.showToast) U.showToast(message, type);
  }

  function markAsReadApi(notificationId, readUrlTemplate) {
    if (!notificationId || !readUrlTemplate) return Promise.resolve();
    const url = readUrlTemplate.replace("{id}", encodeURIComponent(notificationId));
    const fetchFn = globalThis.LexApp && LexApp.fetchWithCsrf ? LexApp.fetchWithCsrf : fetch;
    return fetchFn(url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ read: true }),
    }).catch((e) => {
      if (globalThis.LexUtils?.handleAjaxError)
        globalThis.LexUtils.handleAjaxError(e);
    });
  }

  function handleMessage(ev) {
    let data;
    try {
      data = JSON.parse(ev.data);
    } catch {
      return;
    }
    const type = data.type || data.event;
    if (type === "notification" || data.notification) {
      const n = data.notification || data;
      playNotifySound();
      updateBellCount(1);
      showNotificationToast(n);
      document.dispatchEvent(
        new CustomEvent("lexoffice:notification", { detail: n })
      );
    }
    if (type === "ping") {
      if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: "pong" }));
    }
  }

  function connect(path, options = {}) {
    const {
      readUrlTemplate = null,
      onOpen = null,
      onClose = null,
    } = options;
    manualClose = false;
    const url = wsUrlFromPath(path);
    try {
      ws = new WebSocket(url);
    } catch (e) {
      scheduleReconnect(path, options);
      return;
    }
    ws.onopen = () => {
      attempt = 0;
      if (onOpen) onOpen();
    };
    ws.onmessage = handleMessage;
    ws.onerror = () => {};
    ws.onclose = () => {
      if (onClose) onClose();
      if (!manualClose) scheduleReconnect(path, options);
    };
    LexNotifications._readUrlTemplate = readUrlTemplate;
  }

  function scheduleReconnect(path, options) {
    clearTimeout(reconnectTimer);
    const delay = Math.min(RECONNECT_BASE * Math.pow(2, attempt), RECONNECT_MAX);
    attempt += 1;
    reconnectTimer = setTimeout(() => connect(path, options), delay);
  }

  function disconnect() {
    manualClose = true;
    clearTimeout(reconnectTimer);
    if (ws) {
      ws.close();
      ws = null;
    }
  }

  /**
   * تهيئة من [data-notifications-ws] أو body[data-notifications-ws-path]
   * المسار الافتراضي: /ws/notifications/
   */
  function initFromDom() {
    const el = document.querySelector("[data-notifications-ws]");
    const bodyPath = document.body?.getAttribute("data-notifications-ws-path");
    if (!el && !bodyPath) return;
    const path =
      el?.getAttribute("data-notifications-ws") ||
      bodyPath ||
      "/ws/notifications/";
    const readTpl =
      el?.getAttribute("data-notification-read-url") ||
      document.body?.getAttribute("data-notification-read-url") ||
      "/api/notifications/{id}/read/";
    connect(path, { readUrlTemplate: readTpl });
  }

  const LexNotifications = {
    connect,
    disconnect,
    markAsRead: (id) => markAsReadApi(id, LexNotifications._readUrlTemplate),
    showToast: appendToastTopRight,
    updateBellCount,
    initFromDom,
  };

  globalThis.LexNotifications = LexNotifications;

  document.addEventListener("DOMContentLoaded", initFromDom);
})();
