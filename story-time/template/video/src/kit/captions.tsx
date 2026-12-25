// Karaoke captions: the current scene words, at most two lines, centred between y 1180 and 1420
// (clear of the platform bottom 380 px and right 160 px), on a 0.8 black rounded plate.
// A word lights accent the frame it is spoken and pops while it is being said.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {voiceFrame} from '../cue';
import {Scene, StoryProps, Word} from '../types';
import {backOut, easeOut, prog} from './motion';
import {CAPTION_ALPHA, FONT, PAL, SAFE, W, px, rgba, textShadow} from './theme';

const FS = 64;
const PLATE_W = 2 * (SAFE.right - W / 2);
const PAD_X = 34;
const INNER_W = PLATE_W - PAD_X * 2;
/** Conservative average advance of the display face in caps, so two estimated lines never wrap to three. */
const EM = 0.58;
const GAP_EM = 0.28;

type Page = {first: number; last: number};

const shown = (w: string): string => w.replace(/[.,;:]+$/u, '');
const wordW = (w: string): number => Array.from(shown(w)).length * EM * FS;
const endsPhrase = (w: string): boolean => /[.,;:!?]$/u.test(w);

/** True when the words wrap (greedily, like the browser) into at most two lines. */
const fitsTwoLines = (words: Word[]): boolean =>
  words.reduce(
    (acc, w) => {
      const add = (acc.used > 0 ? GAP_EM * FS : 0) + wordW(w.w);
      return acc.used > 0 && acc.used + add > INNER_W
        ? {lines: acc.lines + 1, used: wordW(w.w)}
        : {lines: acc.lines, used: acc.used + add};
    },
    {lines: 1, used: 0},
  ).lines <= 2;

/** Index ranges of the phrases: a phrase ends on a word carrying punctuation. */
const phrases = (words: Word[]): Page[] =>
  words.reduce<Page[]>((acc, _, i) => {
    const open = acc.length > 0 && !endsPhrase(words[acc[acc.length - 1].last].w);
    return open ? [...acc.slice(0, -1), {...acc[acc.length - 1], last: i}] : [...acc, {first: i, last: i}];
  }, []);

/** Splits a phrase too long for one page into the fewest balanced chunks that each fit. */
const splitPhrase = (words: Word[], p: Page): Page[] => {
  const count = p.last - p.first + 1;
  for (let n = 2; n <= count; n++) {
    const size = Math.ceil(count / n);
    const chunks = Array.from({length: Math.ceil(count / size)}, (_, k) => ({
      first: p.first + k * size,
      last: Math.min(p.last, p.first + (k + 1) * size - 1),
    }));
    if (chunks.every((c) => fitsTwoLines(words.slice(c.first, c.last + 1)))) return chunks;
  }
  return Array.from({length: count}, (_, k) => ({first: p.first + k, last: p.first + k}));
};

/** Two line pages built from whole phrases; a phrase that cannot fit is split evenly. */
export const paginate = (words: Word[]): Page[] =>
  phrases(words).reduce<Page[]>((pages, ph) => {
    const prev = pages[pages.length - 1];
    if (prev && fitsTwoLines(words.slice(prev.first, ph.last + 1))) {
      return [...pages.slice(0, -1), {first: prev.first, last: ph.last}];
    }
    return fitsTwoLines(words.slice(ph.first, ph.last + 1)) ? [...pages, ph] : [...pages, ...splitPhrase(words, ph)];
  }, []);

type Props = {story: StoryProps; scene: Scene; fadeOutAfterVoice?: boolean};

export const Captions: React.FC<Props> = ({story, scene, fadeOutAfterVoice = false}) => {
  const frame = useCurrentFrame();
  const {words} = scene;
  if (words.length === 0) return null;
  const at = (s: number) => voiceFrame(story, scene, s) - scene.start;
  const pages = paginate(words);
  const starts = pages.map((p, i) => at(words[p.first].s) - (i === 0 ? 3 : 2));
  if (frame < starts[0]) return null;
  const pi = starts.reduce((acc, s, i) => (frame >= s ? i : acc), 0);
  const page = pages[pi];
  const pageStart = starts[pi];
  const lastEnd = at(words[words.length - 1].e);
  const out = fadeOutAfterVoice ? 1 - easeOut(prog(frame, lastEnd + 10, 12)) : 1;
  const o = easeOut(prog(frame, pageStart, 5)) * out;
  if (o <= 0) return null;
  const slice = words.slice(page.first, page.last + 1);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: W,
        top: SAFE.capTop,
        height: SAFE.capBottom - SAFE.capTop,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        opacity: o,
      }}
    >
      <div
        style={{
          maxWidth: PLATE_W,
          paddingTop: 18,
          paddingBottom: 20,
          paddingLeft: PAD_X,
          paddingRight: PAD_X,
          borderRadius: 30,
          background: rgba(PAL.ink, CAPTION_ALPHA),
          boxShadow: [px(0), px(10), px(40), rgba(PAL.ink, 0.5)].join(' '),
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          columnGap: GAP_EM * FS,
          rowGap: 2,
          transform: 'translate(' + px(0) + ',' + px((1 - o) * 14) + ')',
        }}
      >
        {slice.map((w, j) => {
          const s = at(w.s);
          const e = Math.max(at(w.e), s + 4);
          const active = frame >= s && frame < e;
          const spoken = frame >= s;
          const enter = easeOut(prog(frame, pageStart + j, 5));
          const popScale = active ? 1 + 0.12 * (1 - backOut(prog(frame, s, 6))) + 0.06 : 1;
          return (
            <span
              key={page.first + j}
              style={{
                display: 'inline-block',
                fontFamily: FONT.display,
                fontSize: FS,
                lineHeight: 1.12,
                textTransform: 'uppercase',
                letterSpacing: 1,
                color: spoken ? rgba(PAL.accent) : rgba(PAL.text),
                textShadow: active
                  ? textShadow(0.8) + ', ' + [px(0), px(0), px(22), rgba(PAL.accent, 0.55)].join(' ')
                  : textShadow(0.8),
                opacity: enter,
                transform: 'translate(' + px(0) + ',' + px((1 - enter) * 10) + ') scale(' + popScale + ')',
                borderBottom: px(5) + ' solid ' + rgba(PAL.accent, active ? 1 : 0),
              }}
            >
              {shown(w.w)}
            </span>
          );
        })}
      </div>
    </div>
  );
};
