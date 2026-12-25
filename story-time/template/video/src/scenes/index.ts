// Scene registry, keyed by the scene id that cue() and words.json use.
// EPISODE EDIT: one entry per scene in script/narration.json. s1 is always the hook and the
// last id is always the outro (see outro.tsx).
import React from 'react';
import {Row} from '../kit/timeline';
import {StoryProps} from '../types';
import {example} from './example';
import {hook} from './hook';
import {outro} from './outro';

export type SceneProps = {story: StoryProps; row: Row};

/** Effects that hit the whole screen, plate included: shake, RGB split and an accent flash. */
export type ScreenFx = {shake: {x: number; y: number}; split: number; flash: number};

export type SceneDef = {
  Body: React.FC<SceneProps>;
  fx?: (story: StoryProps, row: Row, local: number) => Partial<ScreenFx>;
};

export const NO_FX: ScreenFx = {shake: {x: 0, y: 0}, split: 0, flash: 0};

export const SCENES: Record<string, SceneDef> = {
  s1: hook,
  s2: example,
  s3: outro,
};
