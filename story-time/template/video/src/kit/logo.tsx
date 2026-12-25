// The Profe Oruga logo drawing itself: every traced outline of logo/logo.svg strokes in the text colour
// (stroke dash offset), then the filled silhouette (logo/logo-mask.png tinted in the text colour) fades in
// under the lines. Missing files degrade: no svg means fill only, no mask means logo.png.
import React, {useEffect, useState} from 'react';
import {Img, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {TintDef} from './filters';
import {hasStatic} from './media';
import {easeInOut, easeOut, prog} from './motion';
import {PAL, rgba} from './theme';

const SVG = 'logo/logo.svg';
const MASK = 'logo/logo-mask.png';
const PNG = 'logo/logo.png';
const SIDE = 1024;

type Sub = {d: string; len: number; minX: number; minY: number; maxX: number; maxY: number};
type Box = {x: number; y: number; w: number; h: number};

/** Silhouette bounds inside the square artwork, measured from the mask alpha; used without the svg. */
const FALLBACK_BOX: Box = {x: 356, y: 90, w: 326, h: 841};

const D_ATTR = /\sd=\x22([^\x22]+)\x22/g;
const PAIR = /(-?\d+(?:\.\d+)?)[\s,]+(-?\d+(?:\.\d+)?)/g;

const toSubs = (d: string): Sub[] =>
  d
    .split(/(?=M)/)
    .map((chunk) => Array.from(chunk.matchAll(PAIR)).map((p) => [Number(p[1]), Number(p[2])] as const))
    .filter((pts) => pts.length >= 2)
    .map((pts) => {
      const closed = [...pts, pts[0]];
      const len = closed.slice(1).reduce((acc, p, i) => acc + Math.hypot(p[0] - closed[i][0], p[1] - closed[i][1]), 0);
      const xs = pts.map((p) => p[0]);
      const ys = pts.map((p) => p[1]);
      return {
        d: 'M' + pts.map((p) => p[0] + ',' + p[1]).join(' L ') + ' Z',
        len,
        minX: Math.min(...xs),
        minY: Math.min(...ys),
        maxX: Math.max(...xs),
        maxY: Math.max(...ys),
      };
    });

const parseSvg = (text: string): Sub[] =>
  Array.from(text.matchAll(D_ATTR))
    .flatMap((a) => toSubs(a[1]))
    .sort((a, b) => b.len - a.len);

let pending: Promise<Sub[]> | null = null;
const loadSubs = (): Promise<Sub[]> => {
  if (pending === null) {
    pending = fetch(staticFile(SVG))
      .then((r) => {
        if (!r.ok) throw new Error('logo svg request failed with status ' + r.status);
        return r.text();
      })
      .then(parseSvg);
  }
  return pending;
};

const useSubs = (): Sub[] => {
  const [subs, setSubs] = useState<Sub[]>([]);
  const [handle] = useState(() => (hasStatic(SVG) ? delayRender('Loading logo outlines') : null));
  useEffect(() => {
    if (handle === null) return undefined;
    let live = true;
    loadSubs()
      .then((s) => {
        if (live) setSubs(s);
        continueRender(handle);
      })
      .catch((err: unknown) => {
        // Decorative layer: the filled logo still renders, so warn and carry on.
        console.warn('Logo outlines unavailable, drawing the fill only:', err);
        continueRender(handle);
      });
    return () => {
      live = false;
    };
  }, [handle]);
  return subs;
};

const boundsOf = (subs: Sub[]): Box => {
  if (subs.length === 0) return FALLBACK_BOX;
  const x = Math.min(...subs.map((s) => s.minX));
  const y = Math.min(...subs.map((s) => s.minY));
  return {x, y, w: Math.max(...subs.map((s) => s.maxX)) - x, h: Math.max(...subs.map((s) => s.maxY)) - y};
};

type Props = {
  id: string;
  cx: number;
  top: number;
  height: number;
  drawAt: number;
  drawDur?: number;
  fillAt: number;
  fillDur?: number;
};

export const Logo: React.FC<Props> = ({id, cx, top, height, drawAt, drawDur = 18, fillAt, fillDur = 10}) => {
  const frame = useCurrentFrame();
  const subs = useSubs();
  if (frame < drawAt) return null;
  const box = boundsOf(subs);
  const k = height / box.h;
  const side = SIDE * k;
  const fill = easeOut(prog(frame, fillAt, fillDur));
  const n = Math.max(1, subs.length);
  const tintId = id + '-tint';
  const fillSrc = hasStatic(MASK) ? MASK : hasStatic(PNG) ? PNG : null;
  const glow = easeOut(prog(frame, drawAt, drawDur + fillDur));
  return (
    <div
      style={{
        position: 'absolute',
        left: cx - (box.x + box.w / 2) * k,
        top: top - box.y * k,
        width: side,
        height: side,
      }}
    >
      <TintDef id={tintId} color={PAL.text} />
      <div
        style={{
          position: 'absolute',
          left: (box.x + box.w / 2) * k - height * 0.6,
          top: (box.y + box.h * 0.35) * k - height * 0.6,
          width: height * 1.2,
          height: height * 1.2,
          borderRadius: height,
          background:
            'radial-gradient(closest-side, ' + rgba(PAL.accent, 0.22 * glow) + ', ' + rgba(PAL.accent, 0) + ')',
        }}
      />
      {fillSrc ? (
        <Img
          src={staticFile(fillSrc)}
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: side,
            height: side,
            opacity: fill,
            filter: fillSrc === MASK ? 'url(#' + tintId + ')' : undefined,
            mixBlendMode: fillSrc === MASK ? undefined : 'lighten',
          }}
        />
      ) : null}
      <svg
        viewBox={[0, 0, SIDE, SIDE].join(' ')}
        width={side}
        height={side}
        style={{position: 'absolute', left: 0, top: 0, opacity: 1 - fill}}
      >
        {subs.map((s, i) => {
          const start = drawAt + (i / n) * drawDur * 0.4;
          const p = easeInOut(prog(frame, start, drawDur * 0.6));
          return (
            <path
              key={i}
              d={s.d}
              fill="none"
              stroke={rgba(PAL.text)}
              strokeWidth={3 / k}
              strokeLinejoin="round"
              strokeDasharray={s.len}
              strokeDashoffset={s.len * (1 - p)}
            />
          );
        })}
      </svg>
    </div>
  );
};
