#!/usr/bin/env node
/**
 * render.mjs: renders a page and MEASURES it, so a design claim is evidence
 * and not taste. Shared by /design-it and /judge-charly-design.
 *
 *   node render.mjs --url http://localhost:3000/ --out <dir>
 *   node render.mjs --file mockup.html --out <dir> --widths 1440,390 --schemes light,dark
 *   node render.mjs --url <u> --theme-attr data-theme=light,dark,party --snapshot
 *
 * Options
 *   --url <u> | --file <path>   what to render (one is required)
 *   --out <dir>                 where screenshots and metrics go (created)
 *   --widths 1440,390           viewport widths; height is 900 for wide, 844 for phone
 *   --schemes light,dark        prefers-color-scheme values to emulate
 *   --theme-attr name=a,b,c     instead of schemes: set this attribute on <html> per run
 *   --selector <css>            clip screenshots to one element
 *   --wait <ms>                 settle time after load, default 900
 *   --load-timeout <ms>         how long to wait for the load event once the document is
 *                               in, default 15000; a page whose load never fires (one
 *                               stalled resource) is measured anyway and flagged
 *   --storage <state.json>      Playwright storageState, for pages behind a login; used by
 *                               every pass, the reduced-motion one included
 *   --snapshot                  also write snapshot.html: the rendered DOM with its CSS
 *                               inlined and every script removed, for static prototyping
 *   --no-focus                  skip the keyboard walk (it presses Tab up to 40 times)
 *
 * Set DESIGN_IT_TRACE=1 to print a timestamp after every step on stderr.
 * DESIGN_IT_LOCK_PORT (default 18791) and DESIGN_IT_LOCK_WAIT_MS (default ten
 * minutes) set the machine-wide browser lock; the self-test uses both.
 *
 * Output: <out>/<width>-<theme>.png, <out>/metrics.json, and a summary on stdout.
 * Exit 0 when it measured, 2 on bad arguments (nothing is measured then, ever),
 * 3 when no browser could start.
 *
 * WHAT IT CANNOT SEE, so silence here is never read as a pass: text over an
 * image or a gradient (reported as contrast "unknown"), anything that only
 * appears on hover or after interaction, motion that only starts on input,
 * and pages it cannot reach without the storage state.
 */
import { createRequire } from "node:module";
import { createServer } from "node:net";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

// ---------------------------------------------------------------- one browser at a time
// Alejandro, 2026-10-19: "no usen procesos paralelos". The jury runs three
// researchers at once and each one renders, so the browser itself is
// serialised here, machine-wide.
//
// THE LOCK IS A LISTENING PORT, NOT A FILE (2026-10-20). The first version was
// an atomic directory holding the owner's PID, taken over when that PID was no
// longer alive. Windows hands PIDs out again quickly, so a dead render's PID
// can belong to any other process a minute later, and "is it alive" then
// answers yes for ten minutes of waiting; two waiters could also both decide
// the owner was dead and both take over. This machine has paid for exactly
// that pattern before (a watchdog that believed a recycled PID for fifteen
// hours). Only one process can listen on a port, and the operating system
// frees it the instant that process ends, however it ends, so there is no
// stale state to judge and nothing to take over.
const LOCK_PORT = Number(process.env.DESIGN_IT_LOCK_PORT) || 18791;
const LOCK_WAIT_MS = Number(process.env.DESIGN_IT_LOCK_WAIT_MS) || 10 * 60 * 1000;
const TRACE = process.env.DESIGN_IT_TRACE ? (m) => console.error("[trace " + new Date().toISOString().slice(11, 23) + "] " + m) : () => {};
function tryLock() {
  return new Promise((done, fail) => {
    const server = createServer();
    server.once("error", (e) => (e.code === "EADDRINUSE" ? done(null) : fail(e)));
    server.listen({ port: LOCK_PORT, host: "127.0.0.1", exclusive: true }, () => done(server));
  });
}
async function takeLock(maxWaitMs) {
  const started = Date.now();
  let told = false;
  for (;;) {
    const held = await tryLock();
    if (held) {
      // The lock must never be what keeps node alive after the work is done.
      held.unref();
      return held;
    }
    if (Date.now() - started > maxWaitMs) {
      throw new Error("another render held the browser lock (port " + LOCK_PORT + ") for " + Math.round(maxWaitMs / 1000) + "s");
    }
    if (!told) {
      console.error("render.mjs: another render is running, waiting for it to finish");
      told = true;
    }
    await new Promise((r) => setTimeout(r, 1500));
  }
}

// ---------------------------------------------------------------- arguments
// Anything that cannot be measured as asked is refused here, before the lock
// and the browser, with exit 2, and nothing is measured. Measured on
// 2026-10-20 against the file as it was: --widths abc exited 0, printed
// "measured" and wrote a report with zero runs, which reads as a clean page;
// a --storage file that did not exist was dropped without a word, so the run
// measured the sign-in page; --wait abc became NaN; and a flag given no value
// failed with "Cannot read properties of undefined".
const SCHEMES = ["light", "dark", "no-preference"];
function widthsOf(text) {
  const parts = text.split(",").map((s) => s.trim());
  const widths = parts.map(Number);
  if (widths.some((n) => !Number.isInteger(n) || n < 200 || n > 4000)) {
    throw new Error("--widths takes whole widths in pixels from 200 to 4000, comma separated, like 1440,390; got " + JSON.stringify(text));
  }
  return widths;
}
function schemesOf(text) {
  const schemes = text.split(",").map((s) => s.trim()).filter(Boolean);
  if (!schemes.length || schemes.some((s) => !SCHEMES.includes(s))) {
    throw new Error("--schemes takes " + SCHEMES.join(", ") + ", comma separated; got " + JSON.stringify(text));
  }
  return schemes;
}
function themeAttrOf(text) {
  const at = text.indexOf("=");
  const name = (at < 0 ? text : text.slice(0, at)).trim();
  const values = at < 0 ? [] : text.slice(at + 1).split(",").map((s) => s.trim()).filter(Boolean);
  if (!/^[A-Za-z_:][-A-Za-z0-9_:.]*$/.test(name) || !values.length) {
    throw new Error("--theme-attr takes name=value,value, like data-theme=light,dark; got " + JSON.stringify(text));
  }
  return { name, values };
}
function msOf(flag, text, max) {
  const n = Number(text);
  if (!Number.isFinite(n) || n < 0 || n > max) throw new Error(flag + " takes milliseconds from 0 to " + max + "; got " + JSON.stringify(text));
  return n;
}
function storageOf(path) {
  if (!existsSync(path)) throw new Error("--storage file not found: " + path + " (without it the run would measure the sign-in page)");
  return path;
}
function parseArgs(argv) {
  const out = { widths: [1440, 390], schemes: ["light", "dark"], wait: 900, loadTimeout: 15000, focus: true, snapshot: false };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    const next = () => {
      const value = argv[i + 1];
      if (value === undefined || value.startsWith("--")) throw new Error(a + " needs a value");
      i += 1;
      return value;
    };
    if (a === "--url") out.url = next();
    else if (a === "--file") out.file = next();
    else if (a === "--out") out.out = next();
    else if (a === "--widths") out.widths = widthsOf(next());
    else if (a === "--schemes") out.schemes = schemesOf(next());
    else if (a === "--theme-attr") out.themeAttr = themeAttrOf(next());
    else if (a === "--selector") out.selector = next();
    else if (a === "--wait") out.wait = msOf(a, next(), 60000);
    else if (a === "--load-timeout") out.loadTimeout = msOf(a, next(), 120000);
    else if (a === "--storage") out.storage = storageOf(next());
    else if (a === "--snapshot") out.snapshot = true;
    else if (a === "--no-focus") out.focus = false;
    else if (a === "--project") out.project = next();
    else throw new Error("unknown argument " + a);
  }
  if (!out.url && !out.file) throw new Error("give --url or --file");
  if (!out.out) throw new Error("give --out <dir>");
  return out;
}

// ---------------------------------------------------------------- browser
/** playwright-core from the project being measured first, then this skill's own copy. */
function loadPlaywright(projectDir) {
  const tries = [];
  if (projectDir) tries.push(join(resolve(projectDir), "package.json"));
  tries.push(join(process.cwd(), "package.json"));
  // fileURLToPath, not URL.pathname: a pathname keeps %20 for a space, and a
  // skill folder with a space in it then looked for its own copy in a folder
  // that does not exist (measured on a copy at "design it/scripts", 2026-10-20).
  tries.push(fileURLToPath(new URL("./package.json", import.meta.url)));
  for (const base of tries) {
    for (const name of ["playwright-core", "playwright"]) {
      try {
        return createRequire(base)(name);
      } catch (e) {
        /* try the next one */
      }
    }
  }
  throw new Error("no playwright-core found; run npm install inside the skill's scripts folder");
}

/** The cached Playwright Chromium first, then the system Chrome, then Edge. */
async function launch(pw) {
  const errors = [];
  for (const opts of [{}, { channel: "chrome" }, { channel: "msedge" }]) {
    try {
      const browser = await pw.chromium.launch(opts);
      return { browser, how: opts.channel || "bundled chromium" };
    } catch (e) {
      errors.push((opts.channel || "bundled") + ": " + String(e.message || e).split("\n")[0]);
    }
  }
  const err = new Error("no browser could start\n  " + errors.join("\n  "));
  err.code = 3;
  throw err;
}

// ---------------------------------------------------------------- in-page measurement
// Runs inside the page. Kept free of closures over Node state on purpose.
function measurePage(minTarget) {
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== "hidden" && cs.display !== "none" && Number(cs.opacity) > 0.01;
  };
  const describe = (el) => {
    const id = el.id ? "#" + el.id : "";
    const cls = typeof el.className === "string" && el.className.trim() ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".") : "";
    const text = (el.innerText || el.getAttribute("aria-label") || "").trim().replace(/\s+/g, " ").slice(0, 40);
    return el.tagName.toLowerCase() + id + cls + (text ? ' "' + text + '"' : "");
  };

  // Any CSS colour, including oklch and color(), to sRGB through one canvas pixel.
  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (css) => {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = "rgba(0,0,0,0)";
    ctx.fillStyle = css;
    ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data;
    return { r: d[0], g: d[1], b: d[2], a: d[3] / 255 };
  };
  const over = (top, under) => ({
    r: top.r * top.a + under.r * (1 - top.a),
    g: top.g * top.a + under.g * (1 - top.a),
    b: top.b * top.a + under.b * (1 - top.a),
    a: 1,
  });
  const lum = (c) => {
    const ch = (v) => {
      const s = v / 255;
      return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * ch(c.r) + 0.7152 * ch(c.g) + 0.0722 * ch(c.b);
  };
  const ratio = (a, b) => {
    const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  };
  // The colour the browser paints where no element paints anything: the
  // canvas. White unless the page asks for a dark scheme (color-scheme on the
  // root, or the color-scheme meta), and then dark. Read from the browser, not
  // assumed: measured on 2026-10-20, assuming white read light text on a dark
  // canvas at 1.25:1 when it is about 15:1, and failed a correct page.
  const canvasColour = (() => {
    const probe = document.createElement("div");
    probe.style.cssText = "position:absolute;width:0;height:0;background-color:Canvas";
    document.documentElement.appendChild(probe);
    const c = rgba(getComputedStyle(probe).backgroundColor);
    probe.remove();
    return c.a > 0 ? { r: c.r, g: c.g, b: c.b, a: 1 } : { r: 255, g: 255, b: 255, a: 1 };
  })();
  /** The colour actually behind an element, or null when an image or gradient is in the stack. */
  const backdrop = (el) => {
    const layers = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage && cs.backgroundImage !== "none") return null;
      const c = rgba(cs.backgroundColor);
      if (c.a > 0) layers.push(c);
      if (c.a >= 1) break;
    }
    return layers.reverse().reduce((acc, c) => over(c, acc), canvasColour);
  };

  // ---- which family is actually drawn
  // The first family in an element's stack the browser can use: a generic
  // family, a web font with a face that loaded, or a font installed here.
  // Declared is not drawn: measured on 2026-10-20, a page whose web font never
  // loaded still reported that font as its typography.
  const GENERIC = new Set(["serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-serif", "ui-sans-serif", "ui-monospace", "ui-rounded", "emoji", "math", "fangsong"]);
  const faces = [...document.fonts];
  const fctx = document.createElement("canvas").getContext("2d");
  const installedSeen = new Map();
  const installed = (family) => {
    if (installedSeen.has(family)) return installedSeen.get(family);
    const sample = "mmmmmmmmmmlli1WQ@#&";
    let differs = false;
    for (const base of ["monospace", "serif", "sans-serif"]) {
      fctx.font = "72px " + base;
      const plain = fctx.measureText(sample).width;
      fctx.font = '72px "' + family.replace(/"/g, "") + '", ' + base;
      if (fctx.measureText(sample).width !== plain) {
        differs = true;
        break;
      }
    }
    installedSeen.set(family, differs);
    return differs;
  };
  const stackSeen = new Map();
  const drawnFamily = (stack) => {
    if (stackSeen.has(stack)) return stackSeen.get(stack);
    let answer = { drawn: "(browser default)", missing: null };
    for (const raw of stack.split(",")) {
      const family = raw.trim().replace(/^["']|["']$/g, "");
      if (!family) continue;
      const key = family.toLowerCase();
      if (GENERIC.has(key)) {
        answer = { ...answer, drawn: family };
        break;
      }
      const own = faces.filter((f) => f.family.replace(/["']/g, "").toLowerCase() === key);
      if (own.length) {
        if (own.some((f) => f.status === "loaded")) {
          answer = { ...answer, drawn: family };
          break;
        }
        if (!answer.missing) answer = { ...answer, missing: family };
        continue;
      }
      if (installed(family)) {
        answer = { ...answer, drawn: family };
        break;
      }
    }
    stackSeen.set(stack, answer);
    return answer;
  };

  // ---- text: typography inventory and contrast
  const textEls = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (!node.textContent.trim()) continue;
    const el = node.parentElement;
    if (el && visible(el)) textEls.add(el);
  }
  const count = (map, key) => (map[key] = (map[key] || 0) + 1);
  const sizes = {};
  const families = {};
  const weights = {};
  const lineHeights = {};
  const textColors = {};
  const notLoaded = {};
  const contrastFails = [];
  const contrastUnknown = [];
  let contrastChecked = 0;
  for (const el of textEls) {
    const cs = getComputedStyle(el);
    count(sizes, cs.fontSize);
    const family = drawnFamily(cs.fontFamily);
    count(families, family.drawn);
    if (family.missing) notLoaded[family.missing] = family.drawn;
    count(weights, cs.fontWeight);
    count(lineHeights, cs.lineHeight);
    count(textColors, cs.color);
    const bg = backdrop(el);
    if (!bg) {
      contrastUnknown.push(describe(el));
      continue;
    }
    const fg = over(rgba(cs.color), bg);
    const px = parseFloat(cs.fontSize);
    const large = px >= 24 || (px >= 18.66 && Number(cs.fontWeight) >= 700);
    const need = large ? 3 : 4.5;
    const got = ratio(fg, bg);
    contrastChecked += 1;
    if (got < need) contrastFails.push({ el: describe(el), ratio: Math.round(got * 100) / 100, needs: need, size: cs.fontSize });
  }

  // ---- spacing, radius, shadow inventory over every visible element
  const spacing = {};
  const radii = {};
  const shadows = {};
  const bgColors = {};
  for (const el of document.body.querySelectorAll("*")) {
    if (!visible(el)) continue;
    const cs = getComputedStyle(el);
    for (const p of ["marginTop", "marginBottom", "paddingTop", "paddingBottom", "paddingLeft", "paddingRight", "rowGap", "columnGap"]) {
      const v = cs[p];
      if (v && v !== "0px" && v !== "normal" && v !== "auto") count(spacing, v);
    }
    if (cs.borderTopLeftRadius !== "0px") count(radii, cs.borderTopLeftRadius);
    if (cs.boxShadow !== "none") count(shadows, cs.boxShadow);
    if (rgba(cs.backgroundColor).a > 0) count(bgColors, cs.backgroundColor);
  }

  // ---- interactive elements: names and target size
  const interactive = [...document.querySelectorAll('a[href],button,input,select,textarea,summary,[role="button"],[role="link"],[tabindex]:not([tabindex="-1"])')].filter(visible);
  const smallTargets = [];
  const noName = [];
  let inlineExempt = 0;
  for (const el of interactive) {
    const r = el.getBoundingClientRect();
    // WCAG 2.5.8 exempts a target whose size is set by the line of text it
    // sits in. Measured on the known-good fixture: without this, an ordinary
    // text link was reported as a failure on a page with none.
    const inline = getComputedStyle(el).display === "inline";
    if (r.width < minTarget || r.height < minTarget) {
      if (inline) inlineExempt += 1;
      else smallTargets.push({ el: describe(el), w: Math.round(r.width), h: Math.round(r.height) });
    }
    const tag = el.tagName.toLowerCase();
    const named =
      (el.getAttribute("aria-label") || "").trim() ||
      (el.getAttribute("aria-labelledby") || "").trim() ||
      (el.getAttribute("title") || "").trim() ||
      (["input", "select", "textarea"].includes(tag)
        ? (el.id && document.querySelector('label[for="' + CSS.escape(el.id) + '"]')) || el.closest("label")
        : (el.innerText || "").trim() || [...el.querySelectorAll("img[alt]")].some((i) => i.alt.trim()));
    const hiddenInput = tag === "input" && ["hidden", "submit", "button", "reset"].includes(el.type) && (el.value || "").trim();
    if (!named && !hiddenInput) noName.push(describe(el));
  }
  const imgsNoAlt = [...document.querySelectorAll("img")].filter((i) => visible(i) && !i.hasAttribute("alt")).map((i) => (i.getAttribute("src") || "").slice(-60));

  // ---- headings
  const headings = [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].filter(visible).map((h) => ({ level: Number(h.tagName[1]), text: (h.innerText || "").trim().slice(0, 50) }));
  const skipped = headings.filter((h, i) => i > 0 && h.level > headings[i - 1].level + 1).map((h) => "h" + h.level + ' "' + h.text + '"');

  // ---- horizontal overflow
  const vw = window.innerWidth;
  const overflow = document.documentElement.scrollWidth > vw + 1;
  const offenders = overflow
    ? [...document.body.querySelectorAll("*")].filter((el) => visible(el) && el.getBoundingClientRect().right > vw + 1).slice(0, 8).map(describe)
    : [];

  // ---- motion that runs on its own
  const nonCompositor = [];
  const motion = document.getAnimations().map((a) => {
    const timing = a.effect && a.effect.getTiming ? a.effect.getTiming() : {};
    let props = [];
    if (a.transitionProperty) props = [a.transitionProperty];
    else if (a.effect && a.effect.getKeyframes) props = [...new Set(a.effect.getKeyframes().flatMap((k) => Object.keys(k)))].filter((k) => !["offset", "easing", "composite", "computedOffset"].includes(k));
    const bad = props.filter((p) => !["transform", "opacity", "translate", "scale", "rotate"].includes(p));
    const target = a.effect && a.effect.target ? describe(a.effect.target) : "?";
    if (bad.length) nonCompositor.push(target + " animates " + bad.join(", "));
    return { name: a.animationName || a.transitionProperty || a.id || "animation", duration: timing.duration, iterations: timing.iterations, target };
  });

  const top = (map, n) => Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => k + " x" + v);
  return {
    viewport: { width: vw, height: window.innerHeight },
    typography: {
      distinctSizes: Object.keys(sizes).length,
      sizes: top(sizes, 14),
      // The family DRAWN, per element; see drawnFamily.
      families: top(families, 6),
      webFontsNotLoaded: Object.entries(notLoaded).map(([family, shownIn]) => ({ family, shownIn })),
      weights: top(weights, 6),
      lineHeights: top(lineHeights, 8),
    },
    colour: { textColours: Object.keys(textColors).length, backgrounds: Object.keys(bgColors).length, topText: top(textColors, 6), topBackgrounds: top(bgColors, 6) },
    contrast: { checked: contrastChecked, fails: contrastFails.slice(0, 30), failCount: contrastFails.length, unknown: contrastUnknown.slice(0, 12), unknownCount: contrastUnknown.length },
    spacing: { distinctValues: Object.keys(spacing).length, top: top(spacing, 16), radii: top(radii, 8), shadows: Object.keys(shadows).length },
    targets: { interactive: interactive.length, belowMinimum: smallTargets.slice(0, 20), belowMinimumCount: smallTargets.length, minimumPx: minTarget, inlineTextLinksExempt: inlineExempt },
    names: { interactiveWithoutName: noName.slice(0, 20), count: noName.length, imagesWithoutAlt: imgsNoAlt },
    headings: { list: headings.slice(0, 20), h1Count: headings.filter((h) => h.level === 1).length, skipped },
    overflow: { horizontal: overflow, scrollWidth: document.documentElement.scrollWidth, offenders },
    motion: { running: motion.length, list: motion.slice(0, 15), nonCompositor },
  };
}

// ---------------------------------------------------------------- keyboard walk
async function walkFocus(page, stops) {
  await page.evaluate(() => {
    const snap = (el) => {
      const cs = getComputedStyle(el);
      return [cs.outlineStyle, cs.outlineWidth, cs.outlineColor, cs.boxShadow, cs.borderColor, cs.backgroundColor, cs.color, cs.textDecorationLine].join("|");
    };
    window.__designItRest = new WeakMap();
    document.querySelectorAll("*").forEach((el) => window.__designItRest.set(el, snap(el)));
    window.__designItSnap = snap;
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
  });
  const order = [];
  const seen = new Set();
  for (let i = 0; i < stops; i += 1) {
    await page.keyboard.press("Tab");
    const stop = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      const r = el.getBoundingClientRect();
      const label = (el.getAttribute("aria-label") || el.innerText || el.value || el.tagName).trim().replace(/\s+/g, " ").slice(0, 36);
      const rest = window.__designItRest.get(el);
      const now = window.__designItSnap(el);
      return { key: el.tagName + "|" + label + "|" + Math.round(r.top) + "|" + Math.round(r.left), label: el.tagName.toLowerCase() + ' "' + label + '"', y: Math.round(r.top + window.scrollY), visibleFocus: rest !== undefined && rest !== now };
    });
    if (!stop) break;
    if (seen.has(stop.key)) break; // wrapped around
    seen.add(stop.key);
    order.push(stop);
  }
  return {
    stops: order.length,
    withoutVisibleFocus: order.filter((s) => !s.visibleFocus).map((s) => s.label).slice(0, 20),
    order: order.map((s) => s.label).slice(0, 40),
    backwardsJumps: order.filter((s, i) => i > 0 && s.y < order[i - 1].y - 200).map((s) => s.label).slice(0, 10),
  };
}

// ---------------------------------------------------------------- one run
/**
 * One set of context options for every pass of a run. Built once and shared
 * since 2026-10-20: the reduced-motion pass used to build its own and left out
 * the storage state (behind a login it measured the sign-in page) and, under
 * --theme-attr, always emulated light while the main pass emulated the theme.
 */
function contextOptions(opts, width, theme, extra) {
  return {
    viewport: { width, height: width < 700 ? 844 : 900 },
    deviceScaleFactor: 1,
    colorScheme: opts.themeAttr ? (theme === "dark" ? "dark" : "light") : theme,
    storageState: opts.storage,
    ...extra,
  };
}

/**
 * Opens the page once its document is in, then gives the load event a bounded
 * wait. Answers null, or the sentence for a load that never finished. Measured
 * on 2026-10-20: waiting for load with a 45 s timeout let one stalled
 * third-party file fail the whole measurement of a page that was on screen.
 */
async function open(page, target, opts) {
  await page.goto(target, { waitUntil: "domcontentloaded", timeout: 45000 });
  try {
    await page.waitForLoadState("load", { timeout: opts.loadTimeout });
    return null;
  } catch (e) {
    return "the page's load event did not fire within " + opts.loadTimeout / 1000 + "s, so a resource never finished; measured what had rendered by then";
  }
}

/**
 * Runs in the page: the rendered DOM with its CSS and no scripts, for static
 * prototyping.
 *
 * ONE ELEMENT PER STYLESHEET, IN THE PAGE'S ORDER (2026-10-20). The first
 * version concatenated every readable rule into one <style> and turned an
 * unreadable cross-origin sheet into an @import inside it, after the page's
 * own rules, where the browser drops an @import: measured, a snapshot lost a
 * web font its page loaded. Now a readable sheet is a <style> of its rules and
 * an unreadable one stays a <link> to its absolute URL, so the cascade order
 * is the page's. url() values are made absolute against their own sheet,
 * because inlined they would otherwise resolve against the page. Readable
 * @imports are inlined where they stood, unreadable ones go first, where
 * @import is allowed. Constructed sheets come last, as they cascade. Open
 * shadow roots cannot be cloned into markup and are reported, not dropped in
 * silence.
 */
function buildSnapshot() {
  const notes = [];
  const absolute = (cssText, base) =>
    cssText.replace(/url\(\s*(['"]?)([^'")]*)\1\s*\)/g, (whole, quote, ref) => {
      if (!ref || /^(data:|blob:|#|about:)/i.test(ref)) return whole;
      try {
        return 'url("' + new URL(ref, base).href + '")';
      } catch (e) {
        return whole;
      }
    });
  const sheetParts = (sheet, depth) => {
    const base = sheet.href || location.href;
    const imports = [];
    const rules = [];
    for (const rule of [...sheet.cssRules]) {
      if (rule.type === CSSRule.IMPORT_RULE) {
        const media = rule.media && rule.media.mediaText;
        let inner = null;
        try {
          inner = depth < 8 && rule.styleSheet ? sheetParts(rule.styleSheet, depth + 1) : null;
        } catch (e) {
          inner = null;
        }
        if (inner === null) {
          imports.push('@import url("' + new URL(rule.href, base).href + '")' + (media ? " " + media : "") + ";");
        } else {
          imports.push(...inner.imports);
          rules.push(media ? "@media " + media + " {\n" + inner.rules.join("\n") + "\n}" : inner.rules.join("\n"));
        }
      } else {
        rules.push(absolute(rule.cssText, base));
      }
    }
    return { imports, rules };
  };
  const blocks = [];
  for (const sheet of [...document.styleSheets]) {
    if (sheet.disabled) continue;
    const media = sheet.media && sheet.media.mediaText;
    let parts = null;
    try {
      parts = sheetParts(sheet, 0);
    } catch (e) {
      parts = null;
    }
    if (parts) blocks.push({ css: parts.imports.concat(parts.rules).join("\n"), media });
    else if (sheet.href) blocks.push({ href: sheet.href, media });
  }
  for (const sheet of document.adoptedStyleSheets || []) {
    try {
      const parts = sheetParts(sheet, 0);
      blocks.push({ css: parts.imports.concat(parts.rules).join("\n") });
    } catch (e) {
      notes.push("a constructed stylesheet could not be read and is not in snapshot.html");
    }
  }
  const shadowHosts = [...document.querySelectorAll("*")].filter((n) => n.shadowRoot).length;
  if (shadowHosts) notes.push(shadowHosts + " open shadow roots are not in snapshot.html; a prototype built on it will be missing what they draw");

  const clone = document.documentElement.cloneNode(true);
  clone.querySelectorAll("script, link[rel=stylesheet], style").forEach((n) => n.remove());
  clone.querySelectorAll("*").forEach((n) => [...n.attributes].forEach((a) => a.name.startsWith("on") && n.removeAttribute(a.name)));
  const head = clone.querySelector("head") || clone.insertBefore(document.createElement("head"), clone.firstChild);
  const base = document.createElement("base");
  base.href = location.href;
  head.prepend(base);
  for (const block of blocks) {
    let node;
    if (block.css !== undefined) {
      node = document.createElement("style");
      // A "</style" inside a CSS string would end the element early once
      // serialised; "<\/style" is the same string to CSS.
      node.textContent = block.css.replace(/<\/style/gi, "<\\/style");
    } else {
      node = document.createElement("link");
      node.rel = "stylesheet";
      node.href = block.href;
    }
    if (block.media) node.setAttribute("media", block.media);
    head.appendChild(node);
  }
  return { html: "<!doctype html>\n" + clone.outerHTML, notes };
}

async function runOne(browser, opts, target, width, theme) {
  const context = await browser.newContext(contextOptions(opts, width, theme));
  const page = await context.newPage();
  const consoleErrors = [];
  page.on("pageerror", (e) => consoleErrors.push(String(e.message || e).slice(0, 160)));
  const loadNote = await open(page, target, opts);
  TRACE(width + " " + theme + ": loaded" + (loadNote ? " (load event never fired)" : ""));
  if (opts.themeAttr) {
    await page.evaluate(([n, v]) => document.documentElement.setAttribute(n, v), [opts.themeAttr.name, theme]);
  }
  await page.waitForTimeout(opts.wait);
  // Which family is drawn depends on fonts that finished loading, so they get
  // a bounded chance to; one that never settles is reported as not loaded.
  await page.evaluate(() => Promise.race([document.fonts.ready.then(() => true), new Promise((r) => setTimeout(() => r(false), 5000))]));
  const shot = join(opts.out, width + "-" + theme + ".png");
  if (opts.selector) await page.locator(opts.selector).first().screenshot({ path: shot });
  else await page.screenshot({ path: shot, fullPage: true });
  const metrics = await page.evaluate(measurePage, 24);
  TRACE(width + " " + theme + ": measured");
  metrics.focus = opts.focus ? await walkFocus(page, 40) : { skipped: true };
  TRACE(width + " " + theme + ": keyboard walk done");
  metrics.consoleErrors = consoleErrors;
  metrics.loadNote = loadNote;
  let snapshot = null;
  if (opts.snapshot) {
    snapshot = await page.evaluate(buildSnapshot);
    metrics.snapshotNotes = snapshot.notes;
  }
  await context.close();
  TRACE(width + " " + theme + ": context closed");

  // Reduced motion: does anything keep moving for someone who asked it not to?
  // A failure here is recorded on the run, never fatal to it: once this pass
  // waited out a full 45s load timeout and took the whole measurement with it.
  const rm = await browser.newContext(contextOptions(opts, width, theme, { reducedMotion: "reduce" }));
  try {
    const rmPage = await rm.newPage();
    await open(rmPage, target, opts);
    if (opts.themeAttr) await rmPage.evaluate(([n, v]) => document.documentElement.setAttribute(n, v), [opts.themeAttr.name, theme]);
    await rmPage.waitForTimeout(opts.wait);
    metrics.reducedMotion = await rmPage.evaluate(() => {
      const live = document.getAnimations().filter((a) => {
        const t = a.effect && a.effect.getTiming ? a.effect.getTiming() : {};
        return a.playState === "running" && (t.iterations === Infinity || Number(t.duration) > 200);
      });
      return { stillMoving: live.length, examples: live.slice(0, 6).map((a) => a.animationName || a.transitionProperty || "animation") };
    });
  } catch (e) {
    metrics.reducedMotion = { stillMoving: 0, error: "reduced-motion pass not measured: " + String(e.message || e).split("\n")[0] };
  } finally {
    await Promise.race([rm.close().catch(() => {}), new Promise((done) => setTimeout(done, 5000))]);
  }
  TRACE(width + " " + theme + ": reduced-motion pass done");
  return { shot, metrics, snapshot };
}

// ---------------------------------------------------------------- summary
function flags(m) {
  const out = [];
  if (m.contrast.failCount) out.push(m.contrast.failCount + " text contrast failures (WCAG AA)");
  if (m.contrast.unknownCount) out.push(m.contrast.unknownCount + " text elements over an image or gradient, contrast not measurable here");
  if (m.targets.belowMinimumCount) out.push(m.targets.belowMinimumCount + " interactive targets under " + m.targets.minimumPx + "px");
  if (m.names.count) out.push(m.names.count + " interactive elements with no accessible name");
  if (m.names.imagesWithoutAlt.length) out.push(m.names.imagesWithoutAlt.length + " images with no alt attribute");
  if (m.headings.h1Count !== 1) out.push(m.headings.h1Count + " h1 headings (expected 1)");
  if (m.headings.skipped.length) out.push("heading levels skipped: " + m.headings.skipped.join(", "));
  if (m.overflow.horizontal) out.push("horizontal scroll: page is " + m.overflow.scrollWidth + "px in a " + m.viewport.width + "px window");
  if (m.motion.nonCompositor.length) out.push(m.motion.nonCompositor.length + " animations on layout or paint properties");
  if (m.reducedMotion && m.reducedMotion.stillMoving) out.push(m.reducedMotion.stillMoving + " animations still running with reduced motion on");
  // Not measured is never reported as passed.
  if (m.reducedMotion && m.reducedMotion.error) out.push(m.reducedMotion.error);
  if (m.focus && m.focus.withoutVisibleFocus && m.focus.withoutVisibleFocus.length) out.push(m.focus.withoutVisibleFocus.length + " keyboard stops with no visible focus");
  if (m.focus && m.focus.backwardsJumps && m.focus.backwardsJumps.length) out.push(m.focus.backwardsJumps.length + " keyboard jumps backwards up the page");
  if (m.consoleErrors.length) out.push(m.consoleErrors.length + " page errors");
  for (const font of m.typography.webFontsNotLoaded || []) out.push("web font " + font.family + " did not load; that text shows in " + font.shownIn);
  if (m.loadNote) out.push(m.loadNote);
  for (const note of m.snapshotNotes || []) out.push("snapshot: " + note);
  return out;
}

async function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (e) {
    console.error("render.mjs: " + e.message);
    process.exit(2);
  }
  opts.out = resolve(opts.out);
  mkdirSync(opts.out, { recursive: true });
  const target = opts.url || pathToFileURL(resolve(opts.file)).href;
  const pw = loadPlaywright(opts.project);
  const lock = await takeLock(LOCK_WAIT_MS);
  let launched;
  try {
    launched = await launch(pw);
  } catch (e) {
    console.error("render.mjs: " + e.message);
    lock.close();
    process.exit(e.code || 1);
  }
  const themes = opts.themeAttr ? opts.themeAttr.values : opts.schemes;
  const report = { target, browser: launched.how, runs: [] };
  try {
    for (const width of opts.widths) {
      for (const theme of themes) {
        const { shot, metrics, snapshot } = await runOne(launched.browser, opts, target, width, theme);
        if (snapshot && !existsSync(join(opts.out, "snapshot.html"))) writeFileSync(join(opts.out, "snapshot.html"), snapshot.html);
        report.runs.push({ width, theme, screenshot: shot, flags: flags(metrics), metrics });
      }
    }
    // The results are on disk BEFORE the browser is asked to close, so a close
    // that never returns can no longer cost the measurement.
    writeFileSync(join(opts.out, "metrics.json"), JSON.stringify(report, null, 2));
  } finally {
    // A BOUNDED close. Measured on 2026-10-19: every page was measured in under
    // a second and then browser.close() never returned, run after run, with no
    // orphaned browser left to blame. Unbounded, that held the machine-wide
    // lock forever and every later render waited behind it. Three seconds, then
    // move on; main() exits explicitly and Playwright kills its own browser on
    // process exit.
    TRACE("closing browser");
    const closed = await Promise.race([
      launched.browser.close().then(() => true, () => true),
      new Promise((done) => setTimeout(() => done(false), 3000)),
    ]);
    TRACE(closed ? "browser closed" : "browser did not close within 3s; exiting anyway");
    // The port frees itself when this process exits; closing it here lets the
    // next render in line start the moment this one is done, not after exit.
    lock.close();
  }
  console.log("measured " + target + " with " + launched.how);
  for (const r of report.runs) {
    const m = r.metrics;
    console.log("\n[" + r.width + " " + r.theme + "] " + r.screenshot);
    console.log("  type: " + m.typography.distinctSizes + " sizes, families " + m.typography.families.join("; "));
    console.log("  spacing: " + m.spacing.distinctValues + " distinct values; colour: " + m.colour.textColours + " text colours, " + m.colour.backgrounds + " backgrounds");
    console.log("  contrast checked on " + m.contrast.checked + " text elements; keyboard stops: " + (m.focus.stops === undefined ? "skipped" : m.focus.stops));
    if (r.flags.length) r.flags.forEach((f) => console.log("  FLAG " + f));
    else console.log("  no flags");
  }
  console.log("\nmetrics: " + join(opts.out, "metrics.json"));
}

// Explicit exits: a browser handle that never closed must not keep node, and
// with it the lock, alive.
main().then(
  () => process.exit(0),
  (e) => {
    console.error("render.mjs failed: " + (e && e.stack ? e.stack.split("\n").slice(0, 3).join(" | ") : e));
    process.exit(1);
  }
);
