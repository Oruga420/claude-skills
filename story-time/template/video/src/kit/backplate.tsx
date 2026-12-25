// Scene background: the Seedance plate full bleed (object fit cover, playback rate from props,
// picking up where the previous scene left a shared plate), or, when the plate file is not in
// public/ yet or the scene has none, the fallback field: a moving bg and field-colour
// gradient with scope rings and an accent sweep. Both get the same warm grade and vignette.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {hasStatic} from './media';
import {clamp01, rnd} from './motion';
import {H, PAL, W, deg, px, rgba} from './theme';
import {Row} from './timeline';

const RING_STEP = 150;

const gradientAt = (cx: number, cy: number, color: string, clear: string, radius: number): string =>
  'radial-gradient(circle at ' + px(cx) + ' ' + px(cy) + ', ' + color + ' ' + px(0) + ', ' + clear + ' ' + px(radius) + ')';

export const RadarField: React.FC<{t: number; seed: string; quiet: boolean; cx?: number; cy?: number}> = ({
  t,
  seed,
  quiet,
  cx = W / 2,
  cy = 780,
}) => {
  const a = rnd(seed, 0, Math.PI * 2);
  const x1 = W * (0.3 + 0.22 * Math.sin(t / 70 + a));
  const y1 = H * (0.32 + 0.14 * Math.cos(t / 90 + a));
  const x2 = W * (0.72 + 0.2 * Math.cos(t / 80 + a));
  const y2 = H * (0.7 + 0.12 * Math.sin(t / 60 + a));
  const layers = [
    gradientAt(x1, y1, rgba(PAL.field, quiet ? 0.5 : 0.85), rgba(PAL.field, 0), 820),
    gradientAt(x2, y2, rgba(PAL.fieldLight, quiet ? 0.22 : 0.45), rgba(PAL.fieldLight, 0), 700),
    'linear-gradient(to bottom, ' + rgba(PAL.bg) + ', ' + rgba(PAL.bgDeep) + ')',
  ];
  const sweep = (t * 2.6) % 360;
  const rings = [1, 2, 3, 4, 5, 6].map((i) => i * RING_STEP);
  return (
    <AbsoluteFill style={{background: layers.join(', ')}}>
      <AbsoluteFill
        style={{
          background:
            'conic-gradient(from ' + deg(sweep) + ' at ' + px(cx) + ' ' + px(cy) + ', ' +
            [
              rgba(PAL.accent, 0) + ' ' + deg(0),
              rgba(PAL.accent, quiet ? 0.1 : 0.16) + ' ' + deg(64),
              rgba(PAL.accent, 0) + ' ' + deg(64.5),
              rgba(PAL.accent, 0) + ' ' + deg(360),
            ].join(', ') +
            ')',
        }}
      />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {rings.map((r) => (
          <circle key={r} cx={cx} cy={cy} r={r} fill="none" stroke={rgba(PAL.line, 0.1)} strokeWidth={2} />
        ))}
        <line x1={cx} y1={cy - 900} x2={cx} y2={cy + 900} stroke={rgba(PAL.line, 0.07)} strokeWidth={2} />
        <line x1={0} y1={cy} x2={W} y2={cy} stroke={rgba(PAL.line, 0.07)} strokeWidth={2} />
        {Array.from({length: 72}, (_, i) => {
          const ang = (i / 72) * Math.PI * 2;
          const r0 = RING_STEP * 3;
          const r1 = r0 + (i % 6 === 0 ? 26 : 12);
          return (
            <line
              key={i}
              x1={cx + Math.cos(ang) * r0}
              y1={cy + Math.sin(ang) * r0}
              x2={cx + Math.cos(ang) * r1}
              y2={cy + Math.sin(ang) * r1}
              stroke={rgba(PAL.line, 0.16)}
              strokeWidth={2}
            />
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Warm grade plus vignette, so five generated plates read as one world. */
const Grade: React.FC = () => (
  <>
    <AbsoluteFill style={{background: rgba(PAL.bg, 0.22), mixBlendMode: 'multiply'}} />
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(ellipse at center, ' +
          rgba(PAL.bgDeep, 0) +
          ' ' +
          px(420) +
          ', ' +
          rgba(PAL.bgDeep, 0.7) +
          ' ' +
          px(1150) +
          ')',
      }}
    />
  </>
);

export const Backplate: React.FC<{row: Row}> = ({row}) => {
  const frame = useCurrentFrame();
  const {scene} = row;
  const plateLocal = row.start - row.plateStart + frame;
  const zoom = 1.03 + 0.06 * clamp01(plateLocal / Math.max(1, row.plateSpan));
  const file = scene.plate;
  return (
    <AbsoluteFill style={{background: rgba(PAL.bg), overflow: 'hidden'}}>
      {hasStatic(file) ? (
        <AbsoluteFill style={{transform: 'scale(' + zoom + ')'}}>
          <OffthreadVideo
            src={staticFile(file)}
            startFrom={row.plateFrom}
            playbackRate={scene.plateRate}
            muted
            style={{width: W, height: H, objectFit: 'cover'}}
          />
        </AbsoluteFill>
      ) : (
        <RadarField t={row.start + frame} seed={file ?? scene.id} quiet={file === null} />
      )}
      <Grade />
    </AbsoluteFill>
  );
};
