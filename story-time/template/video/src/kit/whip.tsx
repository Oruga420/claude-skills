// Whip transition at every scene boundary: 4 frames out plus 4 frames in, an upward feed swipe
// with directional (vertical only) motion blur. The layer scales up just enough that its edges
// never show while it slides. The element tree stays the same on every frame, so nothing under
// it remounts when the whip starts or ends.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {H, px} from './theme';

export type Whip = {offset: number; blur: number};

const HALF = 4;
const DIST = 560;
const BLUR = 46;

export const NO_WHIP: Whip = {offset: 0, blur: 0};

/** Whip state for a scene local frame. inOn and outOn say whether this side of the scene whips. */
export const whipAt = (local: number, frames: number, inOn: boolean, outOn: boolean): Whip => {
  if (inOn && local >= 0 && local < HALF) {
    const q = (HALF - local) / HALF;
    return {offset: DIST * q * q, blur: BLUR * q};
  }
  const fromEnd = frames - local;
  if (outOn && fromEnd >= 1 && fromEnd <= HALF) {
    const p = (HALF - fromEnd + 1) / HALF;
    return {offset: -DIST * p * p, blur: BLUR * p};
  }
  return NO_WHIP;
};

type Props = {whip: Whip; id: string; children: React.ReactNode};

export const WhipLayer: React.FC<Props> = ({whip, id, children}) => {
  const moving = whip.offset !== 0 || whip.blur !== 0;
  const scale = 1 + (2 * Math.abs(whip.offset)) / H + (moving ? 0.02 : 0);
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <filter id={id} x={-0.1} y={-0.4} width={1.2} height={1.8}>
          <feGaussianBlur stdDeviation={[0, whip.blur.toFixed(1)].join(' ')} />
        </filter>
      </svg>
      <AbsoluteFill
        style={{
          transform: moving ? 'translate(' + px(0) + ',' + px(whip.offset) + ') scale(' + scale + ')' : undefined,
          filter: moving ? 'url(#' + id + ')' : undefined,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
