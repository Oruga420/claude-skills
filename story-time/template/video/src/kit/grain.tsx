// Film grain: seeded SVG turbulence that re-seeds every two frames. Idea copied from ruche
// remotion/src/worlds/chrome.tsx (Grain), made to move instead of sitting still.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {H, W} from './theme';

export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.2}) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2);
  const id = 'grain-' + seed;
  return (
    <svg
      width={W}
      height={H}
      style={{position: 'absolute', left: 0, top: 0, opacity, mixBlendMode: 'overlay', pointerEvents: 'none'}}
    >
      <filter id={id}>
        <feTurbulence type="turbulence" baseFrequency={0.86} numOctaves={2} seed={seed} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values={String(0)} />
      </filter>
      <rect width={W} height={H} filter={'url(#' + id + ')'} />
    </svg>
  );
};
