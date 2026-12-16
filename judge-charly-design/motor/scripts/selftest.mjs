#!/usr/bin/env node
/**
 * The measurement is believed only after it has been watched failing on a
 * known-bad page and staying quiet on a known-good one. Run this after any
 * change to render.mjs:  node selftest.mjs
 *
 * Two local servers on two ports stand in for two origins, so the snapshot's
 * handling of cross-origin and relative stylesheets, a page behind a cookie,
 * and a resource that never answers are all measured against real HTTP, not
 * assumed. Every render has a timeout, every temp folder is removed at the
 * end, and nothing here runs two browsers at once: renders go one after the
 * other, and render.mjs's own lock would serialise them anyway.
 *
 * The 2026-10-20 cases each reproduce a defect /bughunter measured on the
 * render.mjs of 2026-10-19, and each was watched failing on that file first.
 */
import { execFile, spawn } from "node:child_process";
import { createServer } from "node:http";
import { readFileSync, mkdtempSync, rmSync, writeFileSync, mkdirSync, cpSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname, extname, isAbsolute } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const FIX = join(here, "fixtures");
const RENDER_TIMEOUT_MS = 120000;
const temps = [];
const tempDir = (tag) => {
  const dir = mkdtempSync(join(tmpdir(), "design-it-selftest-" + tag + "-"));
  temps.push(dir);
  return dir;
};

/** Runs render.mjs, never throwing: the exit code and the output are the evidence. */
function render(args, { env = {}, script = join(here, "render.mjs"), cwd = here, timeout = RENDER_TIMEOUT_MS } = {}) {
  return new Promise((resolve) => {
    execFile(process.execPath, [script, ...args], { cwd, timeout, env: { ...process.env, ...env } }, (err, stdout, stderr) => {
      const code = err ? (typeof err.code === "number" ? err.code : err.killed ? "timeout" : 1) : 0;
      resolve({ code, out: String(stdout) + String(stderr) });
    });
  });
}
async function measure(fixtureOrUrl, extra = [], opts = {}) {
  // dir, not out: out is the process's own output, and a field named out for
  // the folder hid it (measured: two cases printed a path where the error was).
  const dir = tempDir("run");
  // A URL, a fixture name, or an absolute path (the snapshot a run wrote). Joining an absolute
  // Windows path onto fixtures/ made "fixtures\C:\..." and rendered nothing at all.
  const target = /^https?:/.test(fixtureOrUrl) ? ["--url", fixtureOrUrl]
    : ["--file", isAbsolute(fixtureOrUrl) ? fixtureOrUrl : join(FIX, fixtureOrUrl)];
  const res = await render([...target, "--out", dir, "--wait", "300", ...extra], opts);
  const file = join(dir, "metrics.json");
  return { ...res, dir, report: existsSync(file) ? JSON.parse(readFileSync(file, "utf8")) : null };
}
const at = (report, width, theme) => report && report.runs.find((r) => r.width === width && (theme === undefined || r.theme === theme));

// ---------------------------------------------------------------- two origins
const TYPES = { ".html": "text/html", ".css": "text/css", ".svg": "image/svg+xml" };
const seen = [];
function serve(root, transform, extra) {
  const server = createServer((req, res) => {
    const path = decodeURIComponent(req.url.split("?")[0]);
    seen.push(path);
    if (extra && extra(req, res, path)) return;
    const file = join(root, path);
    if (!file.startsWith(root) || !existsSync(file) || extname(file) === "") {
      res.writeHead(404).end("not here");
      return;
    }
    const body = transform ? transform(readFileSync(file, "utf8")) : readFileSync(file);
    res.writeHead(200, { "content-type": TYPES[extname(file)] || "application/octet-stream" }).end(body);
  });
  return new Promise((resolve) => server.listen(0, "127.0.0.1", () => resolve(server)));
}
const other = await serve(join(FIX, "other"));
const otherPort = other.address().port;
const stalled = [];
const site = await serve(join(FIX, "site"), (text) => text.replaceAll("{{OTHER_PORT}}", String(otherPort)), (req, res, path) => {
  if (path === "/private.html") {
    const signedIn = /(^|;\s*)session=ok(;|$)/.test(req.headers.cookie || "");
    res.writeHead(200, { "content-type": "text/html" }).end(signedIn
      ? '<!doctype html><html lang="en"><head><title>Private</title><style>.m{width:20px;height:20px;background:#333;animation:s 1s linear infinite}@keyframes s{to{transform:rotate(1turn)}}</style></head><body><h1>Private board</h1><div class="m"></div></body></html>'
      : '<!doctype html><html lang="en"><head><title>Sign in</title></head><body><h1>Sign in</h1></body></html>');
    return true;
  }
  if (path === "/stall.html") {
    res.writeHead(200, { "content-type": "text/html" }).end('<!doctype html><html lang="en"><head><title>Stall</title></head><body><h1>Waiting on an image</h1><img src="/stall.png" alt="never arrives" width="10" height="10"></body></html>');
    return true;
  }
  if (path === "/stall.png") {
    stalled.push(res); // never answered: the load event can never fire
    return true;
  }
  return false;
});
const sitePort = site.address().port;
const SITE = "http://127.0.0.1:" + sitePort;

const expectations = [];
const expect = (name, ok, detail) => expectations.push([name, !!ok, detail]);

try {
  // ---------------------------------------------------------------- the original contract
  const bad = (await measure("bad.html", ["--widths", "1440,390", "--schemes", "light"])).report;
  const good = (await measure("good.html", ["--widths", "1440,390", "--schemes", "light"])).report;
  expect("bad: low contrast caught", at(bad, 1440).metrics.contrast.failCount >= 1);
  expect("bad: text over a gradient reported as unknown", at(bad, 1440).metrics.contrast.unknownCount >= 1);
  expect("bad: tiny target caught", at(bad, 1440).metrics.targets.belowMinimumCount >= 1);
  expect("bad: icon button with no name caught", at(bad, 1440).metrics.names.interactiveWithoutName.some((s) => s.includes("button.icon")));
  expect("bad: unlabelled input caught", at(bad, 1440).metrics.names.interactiveWithoutName.some((s) => s.startsWith("input")));
  expect("bad: image with no alt caught", at(bad, 1440).metrics.names.imagesWithoutAlt.length >= 1);
  expect("bad: two h1 caught", at(bad, 1440).metrics.headings.h1Count === 2);
  expect("bad: skipped heading level caught", at(bad, 1440).metrics.headings.skipped.length >= 1);
  expect("bad: horizontal scroll at phone width caught", at(bad, 390).metrics.overflow.horizontal === true);
  expect("bad: no horizontal scroll at desktop width", at(bad, 1440).metrics.overflow.horizontal === false);
  expect("bad: animation on a layout property caught", at(bad, 1440).metrics.motion.nonCompositor.length >= 1);
  expect("bad: motion ignoring reduced motion caught", at(bad, 1440).metrics.reducedMotion.stillMoving >= 1);
  expect("bad: keyboard stops with no visible focus caught", at(bad, 1440).metrics.focus.withoutVisibleFocus.length >= 1);
  for (const w of [1440, 390]) expect("good @" + w + ": no flags at all", at(good, w).flags.length === 0, JSON.stringify(at(good, w).flags));

  // ---------------------------------------------------------------- contrast on a dark canvas
  // Measured 2026-10-20: light text on a page that sets no background but asks
  // for the dark scheme read 1.23:1 against an imagined white canvas, when the
  // browser paints it dark and the real ratio is about 15.
  for (const page of ["dark.html", "dark-meta.html"]) {
    const run = at((await measure(page, ["--widths", "1440", "--schemes", "dark"])).report, 1440);
    expect(page + ": light text on the dark canvas is not a contrast failure", run && run.metrics.contrast.checked >= 2 && run.metrics.contrast.failCount === 0,
      run && JSON.stringify(run.metrics.contrast.fails));
  }

  // ---------------------------------------------------------------- the snapshot keeps every stylesheet
  // Measured 2026-10-20: a cross-origin sheet became an @import placed after
  // the page's own rules, which the browser drops, so the snapshot lost it.
  const original = await measure(SITE + "/pages/index.html", ["--widths", "1440", "--schemes", "light", "--snapshot"]);
  const snapPath = join(original.dir, "snapshot.html");
  expect("site: the original page picks up the other origin's sheet", at(original.report, 1440)?.metrics.typography.sizes.some((s) => s.startsWith("61px")),
    original.dir + " " + original.code);
  seen.length = 0;
  const rerender = await measure(snapPath, ["--widths", "1440", "--schemes", "light"]);
  expect("snapshot: the other origin's sheet still applies", at(rerender.report, 1440)?.metrics.typography.sizes.some((s) => s.startsWith("61px")),
    JSON.stringify(at(rerender.report, 1440)?.metrics.typography.sizes));
  expect("snapshot: a url() relative to its stylesheet still reaches the file", seen.includes("/css/img/dot.svg"), JSON.stringify(seen));

  // ---------------------------------------------------------------- a page behind a sign-in
  const storageDir = tempDir("storage");
  const storage = join(storageDir, "state.json");
  writeFileSync(storage, JSON.stringify({
    cookies: [{ name: "session", value: "ok", domain: "127.0.0.1", path: "/", expires: -1, httpOnly: false, secure: false, sameSite: "Lax" }],
    origins: [],
  }));
  const priv = at((await measure(SITE + "/private.html", ["--widths", "1440", "--schemes", "light", "--storage", storage])).report, 1440);
  expect("storage: the main pass is signed in", priv && priv.metrics.headings.list.some((h) => h.text === "Private board"));
  // Read from the code on 2026-10-20: the reduced-motion pass opened its own
  // context without the session and measured the sign-in page instead.
  expect("storage: the reduced-motion pass is signed in too", priv && priv.metrics.reducedMotion.stillMoving >= 1, priv && JSON.stringify(priv.metrics.reducedMotion));

  // ---------------------------------------------------------------- the colour-scheme twin
  const twin = at((await measure("theme-motion.html", ["--widths", "1440", "--theme-attr", "data-theme=dark"])).report, 1440, "dark");
  expect("theme-attr dark: the reduced-motion pass sees the dark scheme the main pass saw", twin && twin.metrics.reducedMotion.stillMoving >= 1,
    twin && JSON.stringify(twin.metrics.reducedMotion));

  // ---------------------------------------------------------------- fonts actually drawn
  const font = at((await measure("missing-font.html", ["--widths", "1440", "--schemes", "light"])).report, 1440);
  expect("fonts: a web font that never loaded is flagged", font && font.flags.some((f) => /Nope Web/.test(f) && /did not load/.test(f)), font && JSON.stringify(font.flags));
  expect("fonts: families names what was drawn, not what was asked for", font && font.metrics.typography.families.every((f) => !f.startsWith("Nope Web")),
    font && JSON.stringify(font.metrics.typography.families));

  // ---------------------------------------------------------------- one stalled resource
  // Measured 2026-10-20: waiting for the load event with a 45 s timeout let one
  // slow third-party file fail the whole measurement.
  const stall = await measure(SITE + "/stall.html", ["--widths", "1440", "--schemes", "light", "--load-timeout", "2000"], { timeout: 90000 });
  const stallRun = at(stall.report, 1440);
  expect("stall: a resource that never answers does not fail the run", stall.code === 0 && !!stallRun, stall.code + " " + stall.out.slice(-300));
  expect("stall: and the run says the load never finished", stallRun && stallRun.flags.some((f) => /load event did not fire/.test(f)));

  // ---------------------------------------------------------------- bad arguments never measure
  const argCases = [
    ["--widths abc", ["--widths", "abc"]],
    ["--schemes with nothing in it", ["--schemes", ","]],
    ["--theme-attr with no values", ["--theme-attr", "data-theme="]],
    ["--wait abc", ["--wait", "abc"]],
    ["--storage that does not exist", ["--storage", join(tmpdir(), "design-it-no-such-state.json")]],
  ];
  for (const [label, args] of argCases) {
    const res = await measure("good.html", args);
    expect("args: " + label + " exits 2 and measures nothing", res.code === 2 && !res.report, res.code + " " + res.out.slice(-200));
  }
  const noValue = await measure("good.html", ["--widths"]);
  expect("args: a flag with no value says which flag", noValue.code === 2 && /--widths needs a value/.test(noValue.out), noValue.out.slice(-200));

  // ---------------------------------------------------------------- the browser lock
  // Read from the code on 2026-10-20: a lock decided by "is the owner's PID
  // alive" waits ten minutes on Windows whenever that PID was handed to some
  // other process, which this machine does.
  const lockPort = 18000 + Math.floor(Math.random() * 700);
  const holder = spawn(process.execPath, ["-e", `require("net").createServer().listen(${lockPort}, "127.0.0.1"); setInterval(() => {}, 1000);`], { stdio: "ignore" });
  await new Promise((r) => setTimeout(r, 800));
  const blocked = await measure("good.html", ["--widths", "1440", "--schemes", "light"], { env: { DESIGN_IT_LOCK_PORT: String(lockPort), DESIGN_IT_LOCK_WAIT_MS: "3000" }, timeout: 60000 });
  expect("lock: a held lock makes a second render wait and then refuse", blocked.code !== 0 && /lock/.test(blocked.out), blocked.code + " " + blocked.out.slice(-200));
  holder.kill();
  await new Promise((r) => setTimeout(r, 800));
  const freed = await measure("good.html", ["--widths", "1440", "--schemes", "light"], { env: { DESIGN_IT_LOCK_PORT: String(lockPort), DESIGN_IT_LOCK_WAIT_MS: "3000" }, timeout: 60000 });
  expect("lock: the moment its holder is gone the lock is free", freed.code === 0, freed.code + " " + freed.out.slice(-200));
  const staleDir = join(tmpdir(), "design-it-render.lock");
  const hadStale = existsSync(staleDir);
  if (!hadStale) {
    mkdirSync(staleDir);
    writeFileSync(join(staleDir, "owner"), String(process.pid)); // alive, and not a render: a reused PID
  }
  const reused = await measure("good.html", ["--widths", "1440", "--schemes", "light"], { timeout: 60000 });
  if (!hadStale) rmSync(staleDir, { recursive: true, force: true });
  expect("lock: a leftover lock naming some other live process blocks nothing", reused.code === 0, reused.code + " " + reused.out.slice(-200));

  // ---------------------------------------------------------------- a folder with a space in it
  const spaced = join(tempDir("path"), "design it", "scripts");
  mkdirSync(spaced, { recursive: true });
  for (const name of ["render.mjs", "package.json", "node_modules"]) cpSync(join(here, name), join(spaced, name), { recursive: true });
  const fromSpace = await render(["--file", join(FIX, "good.html"), "--out", tempDir("space-out"), "--widths", "1440", "--schemes", "light", "--wait", "300"],
    { script: join(spaced, "render.mjs"), cwd: tmpdir() });
  expect("path: render.mjs finds its own playwright from a folder with a space", fromSpace.code === 0, fromSpace.code + " " + fromSpace.out.slice(-200));
} finally {
  stalled.forEach((res) => res.destroy());
  site.closeAllConnections();
  other.closeAllConnections();
  site.close();
  other.close();
  for (const dir of temps) rmSync(dir, { recursive: true, force: true });
}

let failed = 0;
for (const [name, ok, detail] of expectations) {
  if (!ok) failed += 1;
  console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "\n     " + String(detail).slice(0, 400)));
}
console.log("\n" + (expectations.length - failed) + "/" + expectations.length + " expectations hold");
process.exit(failed ? 1 : 0);
