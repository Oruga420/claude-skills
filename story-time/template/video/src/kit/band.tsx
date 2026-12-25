// The darkening band every text group sits on (HARD contrast rule: never under 0.6 black where
// text sits). Solid between top and bottom, feathered outside them so the plate breathes around it.
import React from 'react';
import {BAND_ALPHA, PAL, W, px, rgba} from './theme';

type Props = {
  top: number;
  bottom: number;
  alpha?: number;
  feather?: number;
};

export const Band: React.FC<Props> = ({top, bottom, alpha = BAND_ALPHA, feather = 90}) => {
  const a = Math.max(0.6, alpha);
  const h = bottom - top + feather * 2;
  const stops = [
    rgba(PAL.ink, 0) + ' ' + px(0),
    rgba(PAL.ink, a) + ' ' + px(feather),
    rgba(PAL.ink, a) + ' ' + px(h - feather),
    rgba(PAL.ink, 0) + ' ' + px(h),
  ];
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: W,
        top: top - feather,
        height: h,
        background: 'linear-gradient(to bottom, ' + stops.join(', ') + ')',
      }}
    />
  );
};
