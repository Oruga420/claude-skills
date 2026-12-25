// Which media actually sit in video/public. The bundler writes the file list into the page for
// both studio and render, so a missing plate or voice degrades gracefully instead of crashing.
import {getStaticFiles} from 'remotion';

const SEP = /\\/g;

let cache: Set<string> | null = null;

const files = (): Set<string> => {
  if (cache === null) {
    cache = new Set(getStaticFiles().map((f) => f.name.replace(SEP, '/')));
  }
  return cache;
};

export const hasStatic = (name: string | null | undefined): name is string =>
  typeof name === 'string' && name.length > 0 && files().has(name.replace(SEP, '/'));
