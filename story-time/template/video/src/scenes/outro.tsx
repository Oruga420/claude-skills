// Outro, no plate: the LAST scene. EPISODE EDIT: replace 's3' and copy.s3 with this episode's last
// scene id, as a literal (scripts/check-cues.mjs reads cue() arguments statically).
// The logo lockup: the logo redraws as the scene opens, the hashtag pops on
// StoryTime, the name on Oruga, and the whole lockup breathes gently until the last frame.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {Logo} from '../kit/logo';
import {easeOut, pop, prog} from '../kit/motion';
import {PAL, W, px, rgba} from '../kit/theme';
import {Text, fit} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const BREATH = 84;

const beats = (story: StoryProps, start: number) => ({
  story: cue(story, 's3', 'StoryTime') - start,
  oruga: cue(story, 's3', 'Oruga') - start,
});

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {hashtag, name} = story.copy.s3;
  const tagIn = pop(frame, t.story, 10);
  const nameIn = pop(frame, t.oruga, 10);
  const settle = easeOut(prog(frame, 6, 30));
  const breath = 1 + 0.018 * settle * Math.sin((2 * Math.PI * frame) / BREATH);
  const rule = easeOut(prog(frame, t.oruga + 6, 12));
  return (
    <AbsoluteFill>
      <Band top={300} bottom={1150} feather={150} />
      <AbsoluteFill style={{transform: 'scale(' + breath + ')'}}>
        {tagIn > 0 ? (
          <Text cx={W / 2} cy={410} size={fit(hashtag, 900, 160)} transform={'scale(' + tagIn + ')'}>
            <span style={{color: rgba(PAL.accent)}}>{hashtag.slice(0, 1)}</span>
            {hashtag.slice(1)}
          </Text>
        ) : null}
        <Logo id="outro-logo" cx={W / 2} top={530} height={460} drawAt={0} drawDur={16} fillAt={10} />
        {nameIn > 0 ? (
          <Text cx={W / 2} cy={1066} size={92} spacing={8} opacity={Math.min(1, nameIn)} transform={'scale(' + nameIn + ')'}>
            {name}
          </Text>
        ) : null}
        <div
          style={{
            position: 'absolute',
            left: W / 2 - 170 * rule,
            width: 340 * rule,
            top: 1124,
            height: 5,
            background: rgba(PAL.accent),
            boxShadow: [px(0), px(0), px(16), rgba(PAL.accent, 0.7)].join(' '),
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const outro: SceneDef = {Body};
