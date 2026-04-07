/**
 * LexOffice Pro — رفع ملفات: سحب وإفلات، تحقق من النوع والحجم، شريط تقدم، معاينة
 */
(function () {
  "use strict";

  const DEFAULT_MAX_MB = 25;
  const IMAGE_TYPES = /^image\//;
  const PDF_TYPE = "application/pdf";

  function parseAccept(accept) {
    if (!accept) return () => true;
    const parts = accept.split(",").map((s) => s.trim().toLowerCase());
    return (file) => {
      const name = file.name.toLowerCase();
      const type = (file.type || "").toLowerCase();
      return parts.some((p) => {
        if (p.startsWith(".")) return name.endsWith(p);
        if (p.endsWith("/*")) return type.startsWith(p.slice(0, -1));
        return type === p;
      });
    };
  }

  function createPreview(file, container) {
    container.innerHTML = "";
    if (IMAGE_TYPES.test(file.type)) {
      const img = document.createElement("img");
      img.alt = file.name;
      img.style.maxHeight = "120px";
      img.style.borderRadius = "0.5rem";
      img.src = URL.createObjectURL(file);
      img.onload = () => URL.revokeObjectURL(img.src);
      container.appendChild(img);
      return;
    }
    if (file.type === PDF_TYPE || file.name.toLowerCase().endsWith(".pdf")) {
      const embed = document.createElement("embed");
      embed.type = "application/pdf";
      embed.src = URL.createObjectURL(file);
      embed.style.width = "100%";
      embed.style.height = "200px";
      embed.style.borderRadius = "0.5rem";
      container.appendChild(embed);
      return;
    }
    const p = document.createElement("p");
    p.className = "text-muted text-sm";
    p.textContent = file.name;
    container.appendChild(p);
  }

  class LexFileUpload {
    constructor(zone, options = {}) {
      this.zone =
        typeof zone === "string" ? document.querySelector(zone) : zone;
      if (!this.zone) return;
      this.options = {
        input: this.zone.querySelector('input[type="file"]'),
        list: this.zone.querySelector("[data-upload-list]"),
        progress: this.zone.querySelector("[data-upload-progress]"),
        preview: this.zone.querySelector("[data-upload-preview]"),
        maxSizeMb: Number(this.zone.dataset.maxMb) || options.maxSizeMb || DEFAULT_MAX_MB,
        accept: this.zone.dataset.accept || options.accept || "",
        uploadUrl: this.zone.dataset.uploadUrl || options.uploadUrl,
        multiple: options.multiple !== false,
        onUploaded: options.onUploaded || null,
        ...options,
      };
      this._matchAccept = parseAccept(this.options.accept);
      this._bind();
    }

    _bind() {
      const z = this.zone;
      const input = this.options.input;
      if (!input) return;

      ["dragenter", "dragover", "dragleave", "drop"].forEach((ev) => {
        z.addEventListener(ev, (e) => {
          e.preventDefault();
          e.stopPropagation();
        });
      });
      z.addEventListener("dragenter", () => z.classList.add("lex-dropzone--active"));
      z.addEventListener("dragleave", () => z.classList.remove("lex-dropzone--active"));
      z.addEventListener("dragover", () => z.classList.add("lex-dropzone--active"));
      z.addEventListener("drop", (e) => {
        z.classList.remove("lex-dropzone--active");
        const files = e.dataTransfer?.files;
        if (files?.length) this.handleFiles(files);
      });

      z.addEventListener("click", (e) => {
        if (e.target === input) return;
        if (e.target.closest("button")) return;
        input.click();
      });

      input.addEventListener("change", () => {
        if (input.files?.length) this.handleFiles(input.files);
      });
    }

    handleFiles(fileList) {
      const files = Array.from(fileList);
      const maxBytes = this.options.maxSizeMb * 1024 * 1024;
      const valid = [];
      for (const file of files) {
        if (!this._matchAccept(file)) {
          globalThis.LexUtils?.showToast?.(`نوع الملف غير مسموح: ${file.name}`, "warning");
          continue;
        }
        if (file.size > maxBytes) {
          globalThis.LexUtils?.showToast?.(
            `الملف كبير جداً (الحد ${this.options.maxSizeMb} ميجابايت): ${file.name}`,
            "error"
          );
          continue;
        }
        valid.push(file);
      }
      if (!valid.length) return;
      if (this.options.preview && valid.length === 1) {
        createPreview(valid[0], this.options.preview);
      }
      if (this.options.list) {
        this.options.list.innerHTML = valid.map((f) => `<li>${f.name}</li>`).join("");
      }
      if (this.options.uploadUrl) {
        valid.forEach((f) => this._uploadOne(f));
      } else {
        this.zone.dispatchEvent(
          new CustomEvent("lexoffice:files-selected", { detail: { files: valid } })
        );
      }
    }

    _uploadOne(file) {
      const url = this.options.uploadUrl;
      const fd = new FormData();
      fd.append("file", file);
      const xhr = new XMLHttpRequest();
      xhr.open("POST", url);
      const token = globalThis.LexApp?.getCsrfToken?.();
      if (token) xhr.setRequestHeader("X-CSRFToken", token);
      xhr.upload.onprogress = (e) => {
        if (!e.lengthComputable || !this.options.progress) return;
        const pct = Math.round((e.loaded / e.total) * 100);
        const bar = this.options.progress.querySelector(".lex-upload-progress__bar");
        if (bar) bar.style.width = `${pct}%`;
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          globalThis.LexUtils?.showToast?.(`تم رفع: ${file.name}`, "success");
          if (this.options.onUploaded) {
            try {
              this.options.onUploaded(JSON.parse(xhr.responseText), file);
            } catch {
              this.options.onUploaded(xhr.responseText, file);
            }
          }
        } else {
          globalThis.LexUtils?.showToast?.(`فشل رفع: ${file.name}`, "error");
        }
      };
      xhr.onerror = () =>
        globalThis.LexUtils?.handleAjaxError?.(new Error("network"));
      xhr.send(fd);
    }
  }

  function initAll(root = document) {
    root.querySelectorAll("[data-lex-dropzone]").forEach((z) => {
      if (z._lexUpload) return;
      z._lexUpload = new LexFileUpload(z);
    });
  }

  document.addEventListener("DOMContentLoaded", () => initAll());

  globalThis.LexFileUpload = { LexFileUpload, initAll, createPreview };
})();
