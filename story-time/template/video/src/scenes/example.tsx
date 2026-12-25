// s2 example scene (template only: replace it with the episode's own scenes). Shows the pattern
// every scene follows: beats() turns spoken words into scene-local frames with cue() (literal
// scene id and word, so scripts/check-cues.mjs can check them), Body draws on a Band for
// contrast, and fx() hits the whole screen (shake, RGB split, accent flash) on the same beats.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {flash, shake} from '../kit/motion';
import {Stamp} from '../kit/stamp';
import {PAL} from '../kit/theme';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const beats = (story: StoryProps, start: number) => ({
  paso: cue(story, 's2', 'pasó') - start,
  grande: cue(story, 's2', 'grande') - start,
});

const Body: React.FC<SceneProps> = ({story, row}) => {
  const t = beats(story, row.start);
  const [small, big] = story.copy.s2.stamps;
  return (
    <AbsoluteFill>
      <Band top={420} bottom={1060} />
      {small ? <Stamp id="ex-small" text={small} at={t.paso} x={470} y={600} size={150} rotate={-9} color={PAL.text} seed={4} /> : null}
      {big ? <Stamp id="ex-big" text={big} at={t.grande} x={560} y={880} size={230} rotate={5} color={PAL.accent} seed={9} /> : null}
    </AbsoluteFill>
  );
};

const fx: SceneDef['fx'] = (story, row, local) => {
  const t = beats(story, row.start);
  const split = local >= t.grande && local < t.grande + 6 ? 24 * (1 - (local - t.grande) / 6) : 0;
  return {shake: shake(local, t.grande, 8, 26, 'grande'), flash: flash(local, t.grande, 7, 0.5), split};
};

export const example: SceneDef = {Body, fx};
