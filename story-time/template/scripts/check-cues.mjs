#!/usr/bin/env node
// AC CUES: every cue() trigger in video/src must resolve to a real
// spoken word in script/words.json.
//
// 1. Self check of the normaliser: this file keeps an identical copy of the one in
//    video/src/normalize.ts (same STRIP regex, same pipeline, verified textually below) and
//    asserts it on the case lines listed in that file comment (also listed here in CASES).
// 2. Finds every cue(<props>, '<scene>', '<word>'[, <nth>]) call in video/src statically.
//    A cue( call whose scene and word are not plain literals cannot be checked and fails.
// 3. Resolves each call: the nth word (zero based) of that scene whose normalised form equals
//    the normalised cue word.
//
// Prints exactly `OK n/n cues resolved` (n >= min_cues from episode.json, default 4; exit 0)
// or `CUES_BAD <what>` (exit 1).
import {readFileSync, readdirSync, statSync} from 'node:fs';
import {dirname, join, relative} from 'node:path';
import {fileURLToPath} from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = join(ROOT, 'video', 'src');
const WORDS = join(ROOT, 'script', 'words.json');
const NORMALIZE_TS = join(SRC, 'normalize.ts');
const EPISODE = JSON.parse(readFileSync(join(ROOT, 'episode.json'), 'utf8'));
const MIN_CUES = Number(EPISODE.min_cues ?? 4);

// Identical copy of video/src/normalize.ts.
const STRIP = /[\p{P}\p{S}\s]/gu;
const normalize = (word) => word.normalize('NFC').toLowerCase().replace(STRIP, '');

// The same cases as the comment in video/src/normalize.ts (input => expected).
const CASES = [
  ['¡LEAD!', 'lead'],
  ['¡Leads!', 'leads'],
  ['leads.', 'leads'],
  ['parámetros:', 'parámetros'],
  ['#StoryTime', 'storytime'],
  ['StoryTime,', 'storytime'],
  ['Oruga.', 'oruga'],
  ['¿Qué?', 'qué'],
  ['clientes,', 'clientes'],
  ['OpenAI,', 'openai'],
  ['mínimo.', 'mínimo'],
  ['“eso”;', 'eso'],
  ['pagó', 'pagó'],
  ['300%', '300'],
];

const bad = (what) => {
  console.log(`CUES_BAD ${what}`);
  process.exit(1);
};

const selfCheck = () => {
  const ts = readFileSync(NORMALIZE_TS, 'utf8');
  const strip = ts.match(/^const STRIP = (\/.+\/[a-z]*);\s*$/m);
  if (!strip || strip[1] !== STRIP.toString()) {
    bad(`normaliser drift: STRIP in video/src/normalize.ts is ${strip ? strip[1] : 'missing'}, expected ${STRIP}`);
  }
  if (!ts.includes(".normalize('NFC').toLowerCase().replace(STRIP, '')")) {
    bad('normaliser drift: video/src/normalize.ts no longer runs NFC, lower case, STRIP in that order');
  }
  const listed = [...ts.matchAll(/^\/\/\s+case:\s+(\S+)\s+=>\s+(\S+)\s*$/gmu)].map((m) => [m[1], m[2]]);
  if (listed.length < 10) bad(`normaliser self check: only ${listed.length} case lines in normalize.ts (need 10)`);
  const key = ([a, b]) => `${a.normalize('NFC')}\u0000${b.normalize('NFC')}`;
  const listedKeys = new Set(listed.map(key));
  const missing = CASES.filter((c) => !listedKeys.has(key(c)));
  if (missing.length || listed.length !== CASES.length) {
    bad(`normaliser self check: case lists differ between check-cues.mjs and normalize.ts (${missing.map((c) => c[0]).join(', ') || 'count'})`);
  }
  for (const [input, expected] of listed) {
    const got = normalize(input);
    if (got !== expected.normalize('NFC')) bad(`normaliser self check: ${input} gave ${got}, expected ${expected}`);
  }
};

const sourceFiles = (dir) =>
  readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return sourceFiles(path);
    return /\.tsx?$/.test(name) ? [path] : [];
  });

const stripComments = (code) => code.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:\\'"])\/\/.*$/gm, '$1');

const CALL = /\bcue\(\s*[A-Za-z_$][\w$.]*\s*,\s*(['"])([^'"]+)\1\s*,\s*(['"])([^'"]+)\3\s*(?:,\s*(\d+)\s*)?\)/g;
const ANY_CALL = /\bcue\s*\(/g;

const findCues = () => {
  const cues = [];
  const unparsable = [];
  for (const file of sourceFiles(SRC)) {
    const code = stripComments(readFileSync(file, 'utf8'));
    const found = [...code.matchAll(CALL)].map((m) => ({scene: m[2], word: m[4], nth: Number(m[5] ?? 0), file}));
    const total = (code.match(ANY_CALL) ?? []).length;
    if (total !== found.length) unparsable.push(`${relative(ROOT, file).replace(/\\/g, '/')} (${total - found.length} non literal cue call)`);
    cues.push(...found);
  }
  return {cues, unparsable};
};

const main = () => {
  selfCheck();
  let words;
  try {
    words = JSON.parse(readFileSync(WORDS, 'utf8'));
  } catch (err) {
    bad(`cannot read script/words.json: ${err.message}`);
  }
  const byScene = new Map((words.scenes ?? []).map((s) => [s.id, (s.words ?? []).map((w) => normalize(w.w))]));
  const {cues, unparsable} = findCues();
  if (unparsable.length) bad(`unparsable cue calls in ${unparsable.join(', ')}`);
  const missing = cues
    .filter(({scene, word, nth}) => {
      const list = byScene.get(scene);
      if (!list) return true;
      return list.filter((w) => w === normalize(word)).length <= nth;
    })
    .map(({scene, word, nth}) => `${scene}:${word}${nth ? `#${nth}` : ''}`);
  if (missing.length) bad(missing.join(', '));
  if (cues.length < MIN_CUES) bad(`only ${cues.length} cue calls found (need at least ${MIN_CUES})`);
  console.log(`OK ${cues.length}/${cues.length} cues resolved`);
};

main();
