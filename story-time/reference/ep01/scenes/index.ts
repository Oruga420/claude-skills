// Scene registry, keyed by the scene id that cue() and words.json use.
import React from 'react';
import {Row} from '../kit/timeline';
import {StoryProps} from '../types';
import {calls} from './calls';
import {context} from './context';
import {hook} from './hook';
import {lead} from './lead';
import {outro} from './outro';
import {parameters} from './parameters';
import {payback} from './payback';
import {secret} from './secret';

export type SceneProps = {story: StoryProps; row: Row};

/** Effects that hit the whole screen, plate included: shake, RGB split and an amber flash. */
export type ScreenFx = {shake: {x: number; y: number}; split: number; flash: number};

export type SceneDef = {
  Body: React.FC<SceneProps>;
  fx?: (story: StoryProps, row: Row, local: number) => Partial<ScreenFx>;
};

export const NO_FX: ScreenFx = {shake: {x: 0, y: 0}, split: 0, flash: 0};

export const SCENES: Record<string, SceneDef> = {
  s1: hook,
  s2: context,
  s3: parameters,
  s4: lead,
  s5: calls,
  s6: payback,
  s7: secret,
  s8: outro,
};
