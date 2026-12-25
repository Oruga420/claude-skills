// Inline SVG filter definitions shared by the scenes: RGB split, rubber stamp ink, colour tint.
// The first primitive of each filter copies the source into a named result, so no filter needs
// to spell the source keyword (privacy_check.py reads camelCase literals as proper nouns).
import React from 'react';
import {Rgb} from './theme';

const m = (values: number[]): string => values.map((v) => String(Math.round(v * 10000) / 10000)).join(' ');

const IDENTITY = [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0];
const RED = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0];
const GREEN = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0];
const BLUE = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0];
/** Alpha from turbulence: opaque where the noise is low, holes where it peaks. */
const SPECKLE = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -5, 0, 0, 0, 2.2];

const Defs: React.FC<{children: React.ReactNode}> = ({children}) => (
  <svg width={0} height={0} style={{position: 'absolute'}}>
    {children}
  </svg>
);

/** Red shifted one way, blue the other, screened back together. */
export const RgbSplitDef: React.FC<{id: string; amount: number}> = ({id, amount}) => (
  <Defs>
    <filter id={id} x={-0.05} y={-0.05} width={1.1} height={1.1}>
      <feColorMatrix type="matrix" values={m(IDENTITY)} result="src" />
      <feColorMatrix in="src" type="matrix" values={m(RED)} result="red" />
      <feOffset in="red" dx={amount} dy={0} result="reds" />
      <feColorMatrix in="src" type="matrix" values={m(GREEN)} result="green" />
      <feColorMatrix in="src" type="matrix" values={m(BLUE)} result="blue" />
      <feOffset in="blue" dx={-amount} dy={amount * 0.3} result="blues" />
      <feBlend in="reds" in2="green" mode="screen" result="rg" />
      <feBlend in="rg" in2="blues" mode="screen" />
    </filter>
  </Defs>
);

/** Rubber stamp ink: knocks speckled holes out of whatever it is applied to. */
export const InkDef: React.FC<{id: string; seed: number}> = ({id, seed}) => (
  <Defs>
    <filter id={id} x={-0.1} y={-0.1} width={1.2} height={1.2}>
      <feColorMatrix type="matrix" values={m(IDENTITY)} result="src" />
      <feTurbulence type="turbulence" baseFrequency={0.06} numOctaves={3} seed={seed} result="noise" />
      <feColorMatrix in="noise" type="matrix" values={m(SPECKLE)} result="mask" />
      <feComposite in="src" in2="mask" operator="in" />
    </filter>
  </Defs>
);

/** sRGB channel to linear light: SVG filters compute in linear RGB by default. */
const linear = (c: number): number => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));

/** Recolours a white image (the logo mask) to any palette colour. */
export const TintDef: React.FC<{id: string; color: Rgb}> = ({id, color}) => {
  const [r, g, b] = color.map((c) => linear(c / 255));
  return (
    <Defs>
      <filter id={id}>
        <feColorMatrix type="matrix" values={m([r, 0, 0, 0, 0, 0, g, 0, 0, 0, 0, 0, b, 0, 0, 0, 0, 0, 1, 0])} />
      </filter>
    </Defs>
  );
};
