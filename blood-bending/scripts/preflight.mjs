#!/usr/bin/env node
// Checks that Blood can test a program and build it to WebAssembly on this machine.
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { delimiter, dirname, join } from 'node:path';

const WIN = process.platform === 'win32';
const EXE = WIN ? '.exe' : '';
const local = process.env.LOCALAPPDATA ?? '';
const say = (ok, label, detail) => console.log(`${ok ? 'ok  ' : 'FAIL'} ${label}: ${detail}`);

function find(name, places) {
  const dirs = [...(process.env.PATH ?? '').split(delimiter), ...places];
  return dirs.filter(Boolean).map((d) => join(d, name + EXE)).find((f) => existsSync(f));
}

function stop(detail) {
  console.log(`NOT READY: ${detail}`);
  process.exit(1);
}

const blood = find('blood', [join(homedir(), '.blood', 'bin'), join(homedir(), '.local', 'blood'), local && join(local, 'Programs', 'Blood', 'bin')]);
if (!blood) stop('blood is not installed. See references/install.md');
say(true, 'blood', `${execFileSync(blood, ['--version'], { encoding: 'utf8' }).trim()} at ${blood}`);

const root = dirname(dirname(blood));
const skill = [join(root, 'share', 'blood', 'skill', 'SKILL.md'), join(root, 'skill', 'SKILL.md')].find(existsSync);
say(Boolean(skill), 'official skill', skill ?? 'not found here, read skills/blood/SKILL.md in the repo at the installed tag');

const env = { ...process.env };
const llvm = ['C:\\Program Files\\LLVM\\bin', '/usr/lib/llvm-18/bin', '/opt/homebrew/opt/llvm/bin'];
env.BLOOD_CC ||= find('clang', llvm) ?? '';
env.BLOOD_WASM_LD ||= find('wasm-ld', [...llvm, '/opt/homebrew/opt/lld/bin']) ?? '';
for (const key of ['BLOOD_CC', 'BLOOD_WASM_LD']) {
  say(Boolean(env[key]), key, env[key] || 'not found');
  if (!env[key]) delete env[key];
}

const dir = mkdtempSync(join(tmpdir(), 'blood-preflight-'));
let failed = false;
try {
  writeFileSync(join(dir, 'package.blood'), 'Package {\n    name: "probe"\n    src: "."\n    entry: "probe.root"\n    deps: []\n    caps: []\n    ffi: Ffi { symbols: ["probe_*"] }\n}\n');
  writeFileSync(join(dir, 'main.blood'), 'namespace probe\n\n@export("probe_add")\npub fn add(a: u32, b: u32) -> u32 { a + b }\n\npub fn root() -> u32 { 0 }\n\ntest "adds" { assert add(2, 3) == 5 }\n');
  const run = (label, args, good) => {
    const r = spawnSync(blood, args, { cwd: dir, env, encoding: 'utf8', timeout: 120000 });
    const out = `${r.stdout ?? ''}${r.stderr ?? ''}`.trim();
    const ok = r.status === 0 && good(out);
    say(ok, label, out.split('\n').at(-1) || r.error?.message || `exit ${r.status}`);
    return ok;
  };
  const passed = (out) => /executed=1 passed=1/.test(out);
  failed = !run('check', ['check'], () => true);
  failed = !run('test (vm)', ['test', '--engine', 'vm'], passed) || failed;
  if (!run('test (native)', ['test', '--engine', 'native'], passed)) console.log('     native tests do not run here; use `blood test --engine vm`');
  const wasm = join(dir, 'probe.wasm');
  if (run('wasm build', ['build', 'probe.root', '--target', 'wasm32-unknown-unknown', '--emit', 'cdylib', '-o', wasm], () => existsSync(wasm))) {
    const { instance } = await WebAssembly.instantiate(readFileSync(wasm), {});
    const sum = instance.exports.probe_add(2, 3);
    say(sum === 5, 'wasm run', `probe_add(2, 3) = ${sum}`);
    failed ||= sum !== 5;
  } else failed = true;
} finally {
  rmSync(dir, { recursive: true, force: true });
}
if (failed) stop('fix the FAIL lines above');
console.log('READY');
