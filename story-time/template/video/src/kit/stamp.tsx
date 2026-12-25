// Rubber stamp: lands too big, bites, settles; double border; speckled ink texture.
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {InkDef} from './filters';
import {clamp01} from './motion';
import {CENTRE, FONT, PAL, Rgb, deg, px, rgba, textShadow} from './theme';

type Props = {
  id: string;
  text: string;
  at: number;
  x: number;
  y: number;
  size: number;
  rotate: number;
  color?: Rgb;
  seed?: number;
};

export const Stamp: React.FC<Props> = ({id, text, at, x, y, size, rotate, color = PAL.accent, seed = 3}) => {
  const frame = useCurrentFrame();
  if (frame < at) return null;
  const scale = interpolate(frame, [at, at + 3, at + 5, at + 8], [2.3, 0.94, 1.03, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const o = clamp01((frame - at + 1) / 2);
  const line = Math.max(4, Math.round(size * 0.055));
  return (
    <>
      <InkDef id={id} seed={seed} />
      <div
        style={{
          position: 'absolute',
          left: x,
          top: y,
          opacity: o,
          transform: CENTRE + ' rotate(' + deg(rotate) + ') scale(' + scale + ')',
          filter: 'url(#' + id + ')',
        }}
      >
        <div
          style={{
            border: px(line) + ' solid ' + rgba(color),
            outline: px(Math.max(2, line * 0.5)) + ' solid ' + rgba(color),
            outlineOffset: line * 1.1,
            borderRadius: size * 0.08,
            paddingTop: size * 0.12,
            paddingBottom: size * 0.06,
            paddingLeft: size * 0.3,
            paddingRight: size * 0.3,
            fontFamily: FONT.display,
            fontSize: size,
            lineHeight: 1,
            letterSpacing: size * 0.03,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            color: rgba(color),
            textShadow: textShadow(0.5),
            background: rgba(PAL.ink, 0.25),
          }}
        >
          {text}
        </div>
      </div>
    </>
  );
};
