// Episode world: palette, type and layout. Oruga personal brand only, no client colours.
// EVERY EPISODE PICKS ITS OWN PALETTE HERE (the story decides the world); the keys are
// semantic so the kit and the scenes never change when the colours do. Type, layout, safe
// areas and the contrast rule stay the same across the series: they are the series identity.
// Default below is ep 01 "Radar de Juka" (espresso, olive, sand, amber).
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

export type Rgb = readonly [number, number, number];

export const PAL = {
  bg: [45, 31, 20], // the ground (ep 01 espresso 2d1f14)
  bgDeep: [26, 17, 10], // vignette and gradient floor
  field: [61, 74, 47], // big soft shapes in the fallback field (ep 01 olive)
  fieldLight: [90, 107, 60],
  line: [196, 181, 144], // hairlines, frame, secondary text (ep 01 khaki)
  text: [232, 220, 200], // main text and the logo tint (ep 01 sand)
  accent: [212, 160, 36], // the ONLY accent: spoken words, stamps, flashes (ep 01 amber)
  ink: [0, 0, 0], // bands, plates and redaction bars
} as const satisfies Record<string, Rgb>;

export const rgba = (c: Rgb, a = 1): string => 'rgba(' + c.join(',') + ',' + a + ')';
export const px = (n: number): string => n + 'px';
export const deg = (n: number): string => n + 'deg';
export const pct = (n: number): string => n + '%';

/** CSS transform that centres an absolutely positioned box on its anchor point. */
export const CENTRE = 'translate(' + pct(-50) + ',' + pct(-50) + ')';

type MonoOptions = NonNullable<Parameters<typeof loadMono>[1]>;
const monoWeights = [String(400), String(700)] as MonoOptions['weights'];

export const FONT = {
  display: loadAnton('normal', {subsets: ['latin', 'latin-ext']}).fontFamily,
  mono: loadMono('normal', {weights: monoWeights, subsets: ['latin', 'latin-ext']}).fontFamily,
};

export const W = 1080;
export const H = 1920;

/**
 * Safe areas for a vertical feed: the platform UI owns the bottom 380 px and the right
 * 160 px rail. Captions live in the band from 1180 to 1420; scene graphics above it.
 */
export const SAFE = {
  left: 64,
  right: W - 160,
  top: 260,
  stageBottom: 1130,
  capTop: 1180,
  capBottom: 1420,
};

/** Double text shadow every text element wears on top of its dark band (HARD contrast rule). */
export const textShadow = (k = 1): string =>
  [
    [px(0), px(3 * k), px(0), rgba(PAL.ink, 0.95)].join(' '),
    [px(0), px(0), px(26 * k), rgba(PAL.ink, 0.85)].join(' '),
  ].join(', ');

/** Minimum black alpha under any text that sits on a plate. */
export const BAND_ALPHA = 0.66;
export const CAPTION_ALPHA = 0.8;
