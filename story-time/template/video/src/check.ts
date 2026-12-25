// Boundary check helpers for the input props: a tiny schema language that fails fast with a
// message naming the field, so a bad props file never renders silently. Field names come from
// the spec object keys, never from quoted strings.

export type Obj = Record<string, unknown>;
export type Check<T> = (v: unknown, where: string) => T;
export type Spec = Record<string, Check<unknown>>;
export type Out<S extends Spec> = {[K in keyof S]: S[K] extends Check<infer T> ? T : never};

export const fail = (where: string, what: string): never => {
  throw new Error('StoryTime props invalid at ' + where + ': ' + what);
};

export const obj: Check<Obj> = (v, where) =>
  v !== null && typeof v === 'object' && !Array.isArray(v) ? (v as Obj) : fail(where, 'expected an object');

export const arr: Check<unknown[]> = (v, where) => (Array.isArray(v) ? v : fail(where, 'expected an array'));

export const num: Check<number> = (v, where) =>
  typeof v === 'number' && Number.isFinite(v) ? v : fail(where, 'expected a finite number');

export const int: Check<number> = (v, where) =>
  Number.isInteger(v) ? (v as number) : fail(where, 'expected an integer');

export const str: Check<string> = (v, where) => (typeof v === 'string' ? v : fail(where, 'expected a string'));

export const optStr: Check<string | null> = (v, where) => (v === null || v === undefined ? null : str(v, where));
export const kindStr: Check<string> = (v, where) => (v === undefined ? '' : str(v, where));
export const rate: Check<number> = (v, where) => (v === undefined ? 1 : num(v, where));
export const flag: Check<boolean> = (v) => v === true;

export const listOf =
  <T,>(item: Check<T>): Check<T[]> =>
  (v, where) =>
    arr(v, where).map((x, i) => item(x, where + '[' + i + ']'));

export const shape =
  <S extends Spec>(spec: S): Check<Out<S>> =>
  (v, where) => {
    const o = obj(v, where);
    const entries = Object.keys(spec).map((k) => [k, spec[k](o[k], where + '.' + k)]);
    return Object.fromEntries(entries) as Out<S>;
  };

/** The hashtag lockup the hook (first scene) and the outro (last scene) both show. */
export const lockup = shape({hashtag: str, name: str});
