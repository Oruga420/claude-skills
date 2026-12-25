// Positioned text for the scenes: a block centred on (cx, cy) in the display or mono face, with
// the double text shadow, plus sizing helpers.
import React from 'react';
import {CENTRE, FONT, PAL, Rgb, rgba, textShadow} from './theme';

/** Font size that fits text into width, given the face average advance in em. */
export const fit = (text: string, width: number, max: number, em = 0.56): number =>
  Math.min(max, width / Math.max(1, Array.from(text).length * em));

/** Splits a camelCase hashtag into its words for a stacked set, keeping the hash on the first. */
export const splitCamel = (text: string): string[] => text.split(/(?<=[\p{Ll}\d])(?=\p{Lu})/u);

/** Splits a phrase into two lines of words, as even as possible by characters. */
export const twoLines = (text: string): string[] => {
  const words = text.split(/\s+/).filter(Boolean);
  if (words.length < 2) return words;
  const total = text.length;
  const cut = words.reduce(
    (best, _, i) => {
      if (i === 0) return best;
      const left = words.slice(0, i).join(' ').length;
      const score = Math.abs(total - 2 * left);
      return score < best.score ? {i, score} : best;
    },
    {i: 1, score: Number.POSITIVE_INFINITY},
  ).i;
  return [words.slice(0, cut).join(' '), words.slice(cut).join(' ')];
};

type Props = {
  cx: number;
  cy: number;
  size: number;
  mono?: boolean;
  color?: Rgb;
  opacity?: number;
  transform?: string;
  spacing?: number;
  upper?: boolean;
  children: React.ReactNode;
};

export const Text: React.FC<Props> = ({
  cx,
  cy,
  size,
  mono = false,
  color = PAL.text,
  opacity = 1,
  transform = '',
  spacing = 0,
  upper = true,
  children,
}) => (
  <div
    style={{
      position: 'absolute',
      left: cx,
      top: cy,
      transform: CENTRE + ' ' + transform,
      opacity,
      fontFamily: mono ? FONT.mono : FONT.display,
      fontWeight: mono ? 700 : 400,
      fontSize: size,
      lineHeight: mono ? 1.2 : 0.95,
      letterSpacing: spacing,
      textTransform: upper ? 'uppercase' : 'none',
      whiteSpace: 'nowrap',
      textAlign: 'center',
      color: rgba(color),
      textShadow: textShadow(size > 120 ? 1.4 : 1),
    }}
  >
    {children}
  </div>
);
