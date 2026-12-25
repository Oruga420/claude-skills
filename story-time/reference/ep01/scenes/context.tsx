// s2 context, plate p1. A radar reticle hunts until Juka is named, then locks and the JUKA chip
// pops inside it with an amber glow ring; the bot line slides in on OpenAI; the goal rises on
// buscar and gets an amber underline swipe on clientes.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {backOut, easeOut, pop, prog} from '../kit/motion';
import {CENTRE, FONT, H, PAL, W, deg, px, rgba, textShadow} from '../kit/theme';
import {Text, fit} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const CHIP_Y = 590;

const beats = (story: StoryProps, start: number) => ({
  juka: cue(story, 's2', 'Juka') - start,
  openai: cue(story, 's2', 'OpenAI') - start,
  buscar: cue(story, 's2', 'buscar') - start,
  clientes: cue(story, 's2', 'clientes') - start,
});

const Reticle: React.FC<{frame: number; lockAt: number}> = ({frame, lockAt}) => {
  const locked = frame >= lockAt;
  const snap = locked ? 1 + 0.3 * (1 - backOut(prog(frame, lockAt, 8))) : 1;
  const spin = locked ? 0 : frame * 1.6;
  const r = 240 * snap;
  const color = locked ? rgba(PAL.accent, 0.9) : rgba(PAL.line, 0.55);
  const ticks = [0, 90, 180, 270];
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <g transform={'rotate(' + [spin, W / 2, CHIP_Y].join(' ') + ')'}>
        <circle cx={W / 2} cy={CHIP_Y} r={r} fill="none" stroke={color} strokeWidth={3} strokeDasharray={[18, 14].join(' ')} />
        {ticks.map((a) => {
          const rad = (a * Math.PI) / 180;
          return (
            <line
              key={a}
              x1={W / 2 + Math.cos(rad) * (r - 34)}
              y1={CHIP_Y + Math.sin(rad) * (r - 34)}
              x2={W / 2 + Math.cos(rad) * (r + 22)}
              y2={CHIP_Y + Math.sin(rad) * (r + 22)}
              stroke={color}
              strokeWidth={6}
              strokeLinecap="round"
            />
          );
        })}
      </g>
    </svg>
  );
};

const GlowRings: React.FC<{frame: number; at: number}> = ({frame, at}) => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {[0, 6].map((delay) => {
      const p = prog(frame, at + delay, 20);
      if (p <= 0 || p >= 1) return null;
      return (
        <circle
          key={delay}
          cx={W / 2}
          cy={CHIP_Y}
          r={160 + 460 * easeOut(p)}
          fill="none"
          stroke={rgba(PAL.accent, 0.9 * (1 - p))}
          strokeWidth={12 * (1 - p) + 2}
        />
      );
    })}
  </svg>
);

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {chip, sub, goal} = story.copy.s2;
  const chipIn = pop(frame, t.juka, 10);
  const subIn = easeOut(prog(frame, t.openai, 9));
  const goalIn = easeOut(prog(frame, t.buscar, 8));
  const swipe = easeOut(prog(frame, t.clientes, 8));
  const goalSize = fit(goal, 900, 124);
  return (
    <AbsoluteFill>
      <Band top={300} bottom={1090} />
      <Reticle frame={frame} lockAt={t.juka} />
      <GlowRings frame={frame} at={t.juka} />
      {chipIn > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: W / 2,
            top: CHIP_Y,
            transform: CENTRE + ' scale(' + chipIn + ')',
            paddingTop: 22,
            paddingBottom: 6,
            paddingLeft: 60,
            paddingRight: 60,
            borderRadius: 40,
            border: px(6) + ' solid ' + rgba(PAL.accent),
            background: rgba(PAL.ink, 0.72),
            boxShadow: [px(0), px(0), px(70), rgba(PAL.accent, 0.55)].join(' '),
            fontFamily: FONT.display,
            fontSize: 210,
            lineHeight: 1,
            letterSpacing: 8,
            color: rgba(PAL.text),
            textShadow: textShadow(1.4),
            whiteSpace: 'nowrap',
          }}
        >
          {chip}
        </div>
      ) : null}
      <Text
        cx={W / 2}
        cy={902}
        size={58}
        mono
        upper={false}
        color={PAL.line}
        opacity={subIn}
        transform={'translate(' + px((1 - subIn) * 180) + ',' + px(0) + ')'}
      >
        {sub}
      </Text>
      <div
        style={{
          position: 'absolute',
          left: W / 2,
          top: 1012,
          transform: CENTRE + ' translate(' + px(0) + ',' + px((1 - goalIn) * 30) + ')',
          opacity: goalIn,
        }}
      >
        <div
          style={{
            position: 'relative',
            fontFamily: FONT.display,
            fontSize: goalSize,
            lineHeight: 1,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            color: rgba(PAL.text),
            textShadow: textShadow(1.2),
          }}
        >
          {goal}
          <div
            style={{
              position: 'absolute',
              left: -12,
              right: -12,
              bottom: -18,
              height: 16,
              background: rgba(PAL.accent),
              boxShadow: [px(0), px(0), px(24), rgba(PAL.accent, 0.6)].join(' '),
              transformOrigin: 'left center',
              transform: 'skew(' + deg(-14) + ') scale(' + swipe + ',' + 1 + ')',
            }}
          />
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const context: SceneDef = {Body};
