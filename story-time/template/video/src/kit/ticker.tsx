// Big number that runs from zero at `from` and locks with a slam at `lock` (lifted from ep 01
// s6 payback). The value keeps its prefix, suffix and thousands separators ("300%", "321,810",
// "+100"); digits sit in fixed-width cells so the number never jitters while it counts.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, prog, slam} from './motion';
import {FONT, PAL, Rgb, W, rgba, textShadow} from './theme';

const DIGIT_EM = 0.58;
const SEP_EM = 0.26;

type Parts = {pre: string; n: number; post: string; sep: string};

/** Splits "+321,810%" into prefix, integer, suffix and the thousands separator it used. */
export const splitValue = (value: string): Parts => {
  const m = /^(\D*?)(\d[\d.,]*\d|\d)(\D*)$/u.exec(value);
  if (!m) return {pre: '', n: 0, post: value, sep: ''};
  const sep = m[2].includes(',') ? ',' : m[2].includes('.') ? '.' : '';
  return {pre: m[1], n: Number(m[2].replace(/[.,]/g, '')), post: m[3], sep};
};

const group = (n: number, sep: string): string =>
  sep ? String(n).replace(/\B(?=(\d{3})+(?!\d))/g, sep) : String(n);

type Props = {
  value: string;
  from: number;
  lock: number;
  cy: number;
  size?: number;
  color?: Rgb;
};

export const Ticker: React.FC<Props> = ({value, from, lock, cy, size = 300, color = PAL.accent}) => {
  const frame = useCurrentFrame();
  if (frame < from) return null;
  const {pre, n, post, sep} = splitValue(value);
  const locked = frame >= lock;
  const v = locked ? n : Math.round(n * easeOut(prog(frame, from, Math.max(1, lock - from))));
  const final = group(n, sep);
  const now = group(v, sep).padStart(final.length, ' ');
  const scale = locked ? slam(frame, lock, 1.12) : 1;
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: W,
        top: cy - size / 2,
        display: 'flex',
        justifyContent: 'center',
        transform: 'scale(' + scale + ')',
        fontFamily: FONT.display,
        fontSize: size,
        lineHeight: 1,
        color: rgba(color),
        textShadow: textShadow(1.6),
      }}
    >
      {pre ? <span>{pre}</span> : null}
      {Array.from(now).map((d, i) => (
        <span
          key={i}
          style={{
            display: 'inline-block',
            width: (/\d| /u.test(final[i]) ? DIGIT_EM : SEP_EM) + 'em',
            textAlign: 'center',
          }}
        >
          {d.trim()}
        </span>
      ))}
      {post ? <span style={{opacity: locked ? 1 : 0.55}}>{post}</span> : null}
    </div>
  );
};
