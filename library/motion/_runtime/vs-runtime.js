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
      if (r && typeof r.then === "function") pending.push(r);   // async hooks (e.g. loading a frame) are awaited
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
