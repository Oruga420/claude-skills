// Hand drawn trembling border that boils on threes. Idea copied from ruche
// remotion/src/worlds/chrome.tsx (DrawnFrame and Rule), redrawn as wobbly polylines with
// accent corner brackets, like the bezel of a radar scope.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {boil} from './motion';
import {H, PAL, W, rgba} from './theme';

type Pt = {x: number; y: number};

const SEGMENTS = 9;

const edge = (a: Pt, b: Pt, frame: number, seed: string, amp: number): Pt[] =>
  Array.from({length: SEGMENTS}, (_, i) => {
    const t = i / SEGMENTS;
    return {
      x: a.x + (b.x - a.x) * t + boil(frame, seed + 'x' + i, amp),
      y: a.y + (b.y - a.y) * t + boil(frame, seed + 'y' + i, amp),
    };
  });

const loop = (inset: number, frame: number, seed: string, amp: number): string => {
  const tl = {x: inset, y: inset};
  const tr = {x: W - inset, y: inset};
  const br = {x: W - inset, y: H - inset};
  const bl = {x: inset, y: H - inset};
  const pts = [
    ...edge(tl, tr, frame, seed + 'a', amp),
    ...edge(tr, br, frame, seed + 'b', amp),
    ...edge(br, bl, frame, seed + 'c', amp),
    ...edge(bl, tl, frame, seed + 'd', amp),
  ];
  return pts.map((p) => p.x.toFixed(1) + ',' + p.y.toFixed(1)).join(' ');
};

const bracket = (cx: number, cy: number, dx: number, dy: number, frame: number, seed: string): string => {
  const j = (k: string) => boil(frame, seed + k, 1.4);
  const len = 54;
  return [
    [cx + dx * len + j('a'), cy + j('b')],
    [cx + j('c'), cy + j('d')],
    [cx + j('e'), cy + dy * len + j('f')],
  ]
    .map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1))
    .join(' ');
};

export const DrawnFrame: React.FC = () => {
  const frame = useCurrentFrame();
  const inset = 26;
  const c = inset - 8;
  const corners: [number, number, number, number][] = [
    [c, c, 1, 1],
    [W - c, c, -1, 1],
    [W - c, H - c, -1, -1],
    [c, H - c, 1, -1],
  ];
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
      <polygon points={loop(inset, frame, 'outer', 2.2)} fill="none" stroke={rgba(PAL.line, 0.55)} strokeWidth={3} />
      <polygon
        points={loop(inset + 11, frame, 'inner', 1.6)}
        fill="none"
        stroke={rgba(PAL.line, 0.28)}
        strokeWidth={1.4}
      />
      {corners.map(([x, y, dx, dy], i) => (
        <polyline
          key={i}
          points={bracket(x, y, dx, dy, frame, 'corner' + i)}
          fill="none"
          stroke={rgba(PAL.accent, 0.9)}
          strokeWidth={5}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      ))}
    </svg>
  );
};
