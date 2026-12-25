// Progress thread along the bottom edge, with a notch at every scene boundary and an accent bead
// at the head. Idea copied from ruche remotion/src/worlds/chrome.tsx (Thread).
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {clamp01} from './motion';
import {H, PAL, W, rgba} from './theme';

export const Thread: React.FC<{total: number; marks: number[]}> = ({total, marks}) => {
  const frame = useCurrentFrame();
  const p = clamp01(frame / Math.max(1, total - 1));
  const y = H - 10;
  const x0 = 0;
  const span = W;
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
      <line x1={x0} y1={y} x2={x0 + span} y2={y} stroke={rgba(PAL.text, 0.16)} strokeWidth={6} />
      <line x1={x0} y1={y} x2={x0 + span * p} y2={y} stroke={rgba(PAL.accent, 0.95)} strokeWidth={6} />
      {marks.map((m, i) => (
        <line
          key={i}
          x1={x0 + (span * m) / total}
          y1={y - 9}
          x2={x0 + (span * m) / total}
          y2={y + 9}
          stroke={rgba(m <= frame ? PAL.accent : PAL.line, m <= frame ? 0.95 : 0.4)}
          strokeWidth={3}
        />
      ))}
      <circle cx={x0 + span * p} cy={y} r={9} fill={rgba(PAL.accent)} />
    </svg>
  );
};
