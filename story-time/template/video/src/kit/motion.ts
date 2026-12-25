// Motion helpers. rnd, boil and clamp01 are copied from ruche remotion/src/worlds/kit.ts.
import {interpolate, random} from 'remotion';

export const clamp01 = (v: number): number => Math.max(0, Math.min(1, v));

/** Deterministic random in [lo, hi] for a seed. Same seed, same value, every render. */
export const rnd = (seed: string | number, lo = 0, hi = 1): number => lo + random(String(seed)) * (hi - lo);

/** Hand drawn things move on threes: the boil ticks every BOIL frames, never every frame. */
export const BOIL = 3;
export const boil = (frame: number, seed: string, amp = 1.6): number =>
  rnd(seed + ':' + Math.floor(frame / BOIL), -amp, amp);

/** Linear progress of a beat that starts at at and lasts dur frames, clamped to 0..1. */
export const prog = (frame: number, at: number, dur: number): number => clamp01((frame - at) / Math.max(1, dur));

export const easeOut = (t: number): number => 1 - Math.pow(1 - clamp01(t), 3);
export const easeIn = (t: number): number => Math.pow(clamp01(t), 3);
export const easeInOut = (t: number): number => {
  const c = clamp01(t);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};

/** Back out: overshoots past 1 and settles. s sets how far it overshoots. */
export const backOut = (t: number, s = 2.2): number => {
  const c = clamp01(t) - 1;
  return 1 + (s + 1) * c * c * c + s * c * c;
};

/** Pop in: 0 before at, overshoot, then 1. */
export const pop = (frame: number, at: number, dur = 10): number => (frame < at ? 0 : backOut(prog(frame, at, dur)));

/** Slam: arrives too big, undershoots, kicks back, lands. Returns a scale. */
export const slam = (frame: number, at: number, from = 1.9): number =>
  interpolate(frame, [at, at + 3, at + 6, at + 10], [from, 0.92, 1.04, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

/** Screen shake that decays to zero over dur frames after at. */
export const shake = (frame: number, at: number, dur: number, amp: number, seed: string): {x: number; y: number} => {
  if (frame < at || frame >= at + dur) return {x: 0, y: 0};
  const k = 1 - (frame - at) / dur;
  return {x: rnd(seed + 'x' + frame, -amp, amp) * k, y: rnd(seed + 'y' + frame, -amp, amp) * k};
};

/** A flash that peaks at at and fades over dur frames. */
export const flash = (frame: number, at: number, dur: number, peak: number): number =>
  frame < at ? 0 : peak * (1 - easeOut(prog(frame, at, dur)));

/** Characters of text visible when typing starts at at with perChar frames per char. */
export const typed = (text: string, frame: number, at: number, perChar: number): string => {
  if (frame < at) return '';
  const chars = Array.from(text);
  return chars.slice(0, Math.min(chars.length, Math.floor((frame - at) / perChar) + 1)).join('');
};

/** True on the visible half of a blink cycle of period frames. */
export const blink = (frame: number, period = 16): boolean => Math.floor(frame / (period / 2)) % 2 === 0;
