// s1 hook, no plate. The hashtag types itself in mono from the first frame; on the spoken
// StoryTime it slams into the display face (overshoot, screen shake, accent flash, shockwave);
// on Oruga it lifts away and the logo draws itself with the name set under it.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {Logo} from '../kit/logo';
import {blink, easeInOut, easeOut, flash, pop, prog, shake, slam, typed} from '../kit/motion';
import {H, PAL, W, px, rgba} from '../kit/theme';
import {Text, splitCamel} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const CY = 800;

const beats = (story: StoryProps, start: number) => ({
  slam: cue(story, 's1', 'StoryTime') - start,
  logo: cue(story, 's1', 'Oruga') - start,
});

const Hashtag: React.FC<{lines: string[]; scale: number; lift: number}> = ({lines, scale, lift}) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      width: W,
      top: CY,
      transform: 'translate(' + px(0) + ',' + px(-lift * 330) + ') scale(' + scale * (1 - 0.4 * lift) + ')',
    }}
  >
    {lines.map((line, i) => (
      <Text key={line + i} cx={W / 2} cy={(i - (lines.length - 1) / 2) * 232} size={260}>
        {i === 0 && line.startsWith('#') ? (
          <>
            <span style={{color: rgba(PAL.accent)}}>#</span>
            {line.slice(1)}
          </>
        ) : (
          line
        )}
      </Text>
    ))}
  </div>
);

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {hashtag, name} = story.copy.s1;
  const perChar = Math.max(1.2, Math.min(4, (t.slam - 6) / Math.max(1, Array.from(hashtag).length)));
  const shown = typed(hashtag, frame, 2, perChar);
  const done = shown.length === hashtag.length;
  const slammed = frame >= t.slam;
  const lift = easeInOut(prog(frame, t.logo - 4, 12));
  const ring = prog(frame, t.slam, 14);
  const nameIn = pop(frame, t.logo + 8, 10);
  const rule = easeOut(prog(frame, t.logo + 12, 10));
  return (
    <AbsoluteFill>
      <Band top={300} bottom={1150} feather={150} />
      {slammed ? (
        <Hashtag lines={splitCamel(hashtag)} scale={slam(frame, t.slam)} lift={lift} />
      ) : (
        <Text cx={W / 2} cy={CY} size={96} mono upper={false}>
          <span style={{color: rgba(PAL.accent)}}>{shown.slice(0, 1)}</span>
          {shown.slice(1)}
          <span
            style={{
              display: 'inline-block',
              width: 52,
              height: 96,
              marginLeft: 8,
              verticalAlign: 'middle',
              background: rgba(PAL.accent, !done || blink(frame, 12) ? 1 : 0),
            }}
          />
        </Text>
      )}
      {ring > 0 && ring < 1 ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          <circle
            cx={W / 2}
            cy={CY}
            r={140 + 820 * easeOut(ring)}
            fill="none"
            stroke={rgba(PAL.accent, 0.85 * (1 - ring))}
            strokeWidth={14 * (1 - ring) + 1}
          />
        </svg>
      ) : null}
      <Logo id="hook-logo" cx={W / 2} top={640} height={400} drawAt={t.logo} drawDur={16} fillAt={t.logo + 12} />
      <Text cx={W / 2} cy={1100} size={84} spacing={6} opacity={Math.min(1, nameIn)} transform={'scale(' + nameIn + ')'}>
        {name}
      </Text>
      <div
        style={{
          position: 'absolute',
          left: W / 2 - 150 * rule,
          width: 300 * rule,
          top: 1150,
          height: 5,
          background: rgba(PAL.accent),
        }}
      />
    </AbsoluteFill>
  );
};

const fx: SceneDef['fx'] = (story, row, local) => {
  const t = beats(story, row.start);
  return {shake: shake(local, t.slam, 6, 22, 'hook'), flash: flash(local, t.slam, 7, 0.55)};
};

export const hook: SceneDef = {Body, fx};
