/*
 * video-studio-skill motion runtime (MIT).
 * Makes any HTML/CSS page renderable frame-by-frame:
 *  - params from the renderer arrive in window.VS_PARAMS, canvas info in window.VS_META
 *  - [data-text="key"] gets the text of param `key`; [data-src="key"] gets its URL;
 *    [data-show="key"] is hidden when the param is empty/false
 *  - every string/number param is also a CSS variable: --key
 *  - CSS animations / transitions / Web Animations are paused and seeked to t on every frame
 *  - scripts can register vs.onSeek(t => ...) for JS-driven motion (must be a pure function of t)
 * Templates must never depend on wall-clock time (no setTimeout/Date.now for motion).
 */
(function () {
  const P = window.VS_PARAMS || {};
  const M = window.VS_META || { width: 1080, height: 1920, fps: 30, duration: 5, fonts: [] };
  const vs = {
    params: P, meta: M, hooks: [], keyFn: null,
    speed: parseFloat(((M.style || {}).tokens || {}).speed) || 1,
    onSeek(fn) { this.hooks.push(fn); },
    // Easing helpers for JS-driven motion.
    clamp: (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
    lerp: (a, b, k) => a + (b - a) * k,
    progress(t, start, dur) { return this.clamp((t - start) / dur); },
    ease: {
      linear: k => k,
      outCubic: k => 1 - Math.pow(1 - k, 3),
      inOutCubic: k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
      outBack: (k, s = 1.70158) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2),
      outElastic: k => (k === 0 || k === 1 ? k : Math.pow(2, -10 * k) * Math.sin((k * 10 - 0.75) * (2 * Math.PI) / 3) + 1),
      outExpo: k => (k === 1 ? 1 : 1 - Math.pow(2, -10 * k)),
    },
    // Seeded random numbers (mulberry32): same seed -> same sequence, so renders never flicker.
    random(seed = 1) {
      let a = (typeof seed === "string" ? [...seed].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 2654435761), 7) : seed) >>> 0;
      return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
                     t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    },
    // Eased progress of an animation that starts at `start` and lasts `dur` seconds (scaled by the style speed).
    at(t, start, dur, ease = "outCubic") {
      const k = this.progress(t, start * this.speed, Math.max(1e-6, dur * this.speed));
      return typeof ease === "function" ? ease(k) : this.ease[ease](k);
    },
    // A list param may arrive as an array or as JSON text; "a, b, c" becomes ["a","b","c"].
    list(name) {
      let v = P[name];
      if (typeof v === "string") {
        const s = v.trim();
        if (s.startsWith("[") || s.startsWith("{")) { try { v = JSON.parse(s); } catch (e) { v = []; } }
        else v = s ? s.split(/\s*[,\n]\s*/) : [];
      }
      return Array.isArray(v) ? v : v ? [v] : [];
    },
    // Data series: [{label, value}] from objects, [label, value] pairs, "label: 12,5" strings or bare numbers.
    // Numbers accept Brazilian (1.234,5) or English (1,234.5) writing. Missing/invalid values become 0.
    num(v) {
        if (typeof v === "number") return isFinite(v) ? v : 0;
        let s = String(v ?? "").replace(/[^\d,.\-]/g, "");
        if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, "");          // 1.028 / 1.234.567 = thousands (pt-BR)
        else if (/,\d{1,2}$/.test(s) || (s.includes(",") && s.includes(".") && s.lastIndexOf(",") > s.lastIndexOf("."))) s = s.replace(/\./g, "").replace(",", ".");
        else s = s.replace(/,/g, "");
        const n = parseFloat(s); return isFinite(n) ? n : 0;
      },
    data(name) {
      const num = v => this.num(v);
      return this.list(name).map((it, i) => {
        if (it && typeof it === "object" && !Array.isArray(it)) return { ...it, label: String(it.label ?? it.name ?? ""), value: num(it.value) };
        if (Array.isArray(it)) return { label: String(it[0] ?? ""), value: num(it[1]) };
        const m = String(it).match(/^(.*?)[:=]\s*([-\d.,]+)\s*$/);
        return m ? { label: m[1].trim(), value: num(m[2]) } : { label: String(i + 1), value: num(it) };
      });
    },
    // Replace the text of el by spans (".vs-w" words, ".vs-c" chars inside words). Returns the spans.
    split(el, mode = "words") {
      const text = el.textContent.trim().replace(/\s+/g, " ");
      el.textContent = "";
      const out = [];
      text.split(" ").forEach((word, wi, arr) => {
        const w = document.createElement("span"); w.className = "vs-w"; w.style.setProperty("--wi", wi);
        if (mode === "chars") {
          [...word].forEach(ch => { const c = document.createElement("span"); c.className = "vs-c"; c.textContent = ch;
                                    c.style.setProperty("--ci", out.length); w.appendChild(c); out.push(c); });
        } else { w.textContent = word; out.push(w); }
        el.appendChild(w);
        if (wi < arr.length - 1) el.appendChild(document.createTextNode(" "));
      });
      return out;
    },
    // Shrink el's font size until it fits inside its parent (or maxW/maxH px). Returns the final size.
    fit(el, { maxW, maxH, min = 8 } = {}) {
      const box = el.parentElement.getBoundingClientRect();
      const W = maxW || box.width, H = maxH || box.height || Infinity;
      let fs = parseFloat(getComputedStyle(el).fontSize);
      for (let i = 0; i < 60 && fs > min && (el.scrollWidth > W + 0.5 || el.getBoundingClientRect().height > H + 0.5); i++) {
        fs *= 0.95; el.style.fontSize = fs + "px";
      }
      return fs;
    },
    // Draw SVG strokes on: k in [0,1] (path lengths are measured once).
    draw(paths, k) {
      for (const p of paths) {
        if (p.__len === undefined) { p.__len = p.getTotalLength ? p.getTotalLength() : 0; p.style.strokeDasharray = p.__len + " " + p.__len; }
        p.style.strokeDashoffset = String(p.__len * (1 - this.clamp(k)));
      }
    },
    // Numbers in Brazilian style by default (1.234,5); locale param overrides.
    fmt(v, dec = 0, locale) {
      try { return new Intl.NumberFormat(locale || P.locale || "pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec }).format(v); }
      catch (e) { return Number(v).toFixed(dec); }
    },
    // True when a CSS color is dark (used by overlays to add a plate behind dark text over footage).
    isDark(color) {
      const c = document.createElement("canvas").getContext("2d");
      c.fillStyle = "#000"; c.fillStyle = color || "#000";
      const h = c.fillStyle;
      const m = h.startsWith("#") ? [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)) : (h.match(/\d+(\.\d+)?/g) || [0, 0, 0]).map(Number);
      return (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255 < 0.45;
    },
    // Current design tokens (CSS variables) as plain strings.
    token(name, fallback = "") {
      const v = getComputedStyle(document.documentElement).getPropertyValue("--" + name).trim();
      return v || fallback;
    },
  };
  window.vs = vs;

  function injectFonts() {
    if (M.fonts && M.fonts.length) {
      const css = M.fonts.map(f => `@font-face{font-family:"${f.family}";src:url("${f.url}");font-weight:${f.weight};font-style:${f.style || "normal"};font-display:block;}`).join("\n");
      const s = document.createElement("style");
      s.textContent = css;
      document.head.appendChild(s);
    }
    // A style (library/styles) sets the font stacks and design tokens used by every template.
    const S = M.style;
    if (S) {
      const root = document.documentElement;
      const fonts = S.fonts || {};
      for (const k of ["display", "body", "serif", "impact", "mono"]) if (fonts[k]) root.style.setProperty("--font-" + k, fonts[k]);
      for (const [k, v] of Object.entries(S.tokens || {})) root.style.setProperty("--" + k.replace(/_/g, "-"), String(v));
      if (S.id) root.classList.add("vs-style-" + S.id);
    }
  }

  function bind() {
    const root = document.documentElement.style;
    root.setProperty("--vs-width", M.width + "px");
    root.setProperty("--vs-height", M.height + "px");
    root.setProperty("--vs-duration", M.duration + "s");
    for (const [k, v] of Object.entries(P)) {
      if (typeof v === "string" || typeof v === "number") root.setProperty("--" + k, String(v));
    }
    document.querySelectorAll("[data-text]").forEach(el => {
      const v = P[el.dataset.text];
      if (v !== undefined && v !== null) el.textContent = String(v);
    });
    document.querySelectorAll("[data-src]").forEach(el => {
      const v = P[el.dataset.src];
      if (v) el.setAttribute("src", v);
    });
    document.querySelectorAll("[data-class]").forEach(el => {   // data-class="style" + style:"bold" -> class "style-bold"
      const k = el.dataset.class, v = P[k];
      if (v !== undefined && v !== null && v !== "") el.classList.add(`${k}-${String(v).replace(/[^\w-]/g, "")}`);
    });
    document.querySelectorAll("[data-show]").forEach(el => {
      const v = P[el.dataset.show];
      if (v === undefined || v === null || v === "" || v === false) el.style.display = "none";
    });
    // Orientation class lets one template adapt to 9:16, 1:1 and 16:9.
    const r = M.width / M.height;
    document.documentElement.classList.add(r < 0.8 ? "vs-portrait" : r > 1.2 ? "vs-landscape" : "vs-square");
  }

  window.__vsReadyPromise = new Promise(resolve => {
    const go = async () => {
      injectFonts();
      bind();
      // Freeze every animation at t=0 so measurements in vsSetup are stable.
      for (const a of document.getAnimations()) { a.pause(); a.currentTime = 0; }
      if (typeof window.vsSetup === "function") await window.vsSetup(vs);
      try { await document.fonts.ready; } catch (e) { /* ignore */ }
      const imgs = Array.from(document.images).filter(i => !i.complete);
      await Promise.all(imgs.map(i => new Promise(r => { i.onload = i.onerror = r; })));
      window.__vsSeek(0);
      resolve(true);
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go);
    else go();
  });

  window.__vsSeek = function (t) {
    const pending = [];
    for (const h of vs.hooks) {
      const r = h(t);
      if (r instanceof Promise) pending.push(r);   // async hooks (e.g. loading a frame) are awaited
    }
    const ms = t * 1000;
    for (const a of document.getAnimations()) {
      a.pause();
      a.currentTime = ms;
    }
    const finish = () => {
      void document.body.offsetHeight; // force style + layout before the screenshot
      return vs.keyFn ? vs.keyFn(t) : null;
    };
    return pending.length ? Promise.all(pending).then(finish) : finish();
  };
})();
