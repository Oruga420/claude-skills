// s7 secret, plate p5. The line appears on no; black redaction bars swipe across it on decir;
// a tilted CLASIFICADO rubber stamp lands on eso.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {backOut, easeOut, flash, prog, shake} from '../kit/motion';
import {Stamp} from '../kit/stamp';
import {CENTRE, FONT, H, PAL, W, px, rgba, textShadow} from '../kit/theme';
import {fit, twoLines} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const LINE_Y = 640;
const LINE_STEP = 150;
const BAR_DUR = 7;
const BAR_STAGGER = 4;

const beats = (story: StoryProps, start: number) => ({
  no: cue(story, 's7', 'no') - start,
  decir: cue(story, 's7', 'decir') - start,
  eso: cue(story, 's7', 'eso') - start,
});

const RedactedLine: React.FC<{text: string; size: number; y: number; frame: number; barAt: number; seed: number}> = ({
  text,
  size,
  y,
  frame,
  barAt,
  seed,
}) => {
  const bar = frame < barAt ? 0 : Math.min(1.03, backOut(prog(frame, barAt, BAR_DUR), 1.2));
  return (
    <div style={{position: 'absolute', left: W / 2, top: y, transform: CENTRE}}>
      <div
        style={{
          position: 'relative',
          fontFamily: FONT.display,
          fontSize: size,
          lineHeight: 1,
          paddingTop: size * 0.08,
          textTransform: 'uppercase',
          whiteSpace: 'nowrap',
          color: rgba(PAL.text),
          textShadow: textShadow(1.3),
        }}
      >
        {text}
        <div
          style={{
            position: 'absolute',
            left: -18,
            right: -18,
            top: size * 0.06,
            bottom: size * -0.02,
            transformOrigin: 'left center',
            transform: 'scale(' + bar + ',' + 1 + ') rotate(' + (seed % 2 === 0 ? -0.6 : 0.5) + 'deg)',
            background: rgba(PAL.ink, 0.97),
            borderTop: px(2) + ' solid ' + rgba(PAL.line, 0.18),
            boxShadow: [px(0), px(6), px(18), rgba(PAL.ink, 0.55)].join(' '),
          }}
        />
      </div>
    </div>
  );
};

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {line, stamp} = story.copy.s7;
  const lines = twoLines(line);
  const size = Math.min(...lines.map((l) => fit(l, 900, 132)));
  const appear = easeOut(prog(frame, t.no, 5));
  return (
    <AbsoluteFill>
      <Band top={440} bottom={1060} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: W,
          height: H,
          opacity: appear,
          transform: 'translate(' + px(0) + ',' + px((1 - appear) * 24) + ')',
        }}
      >
        {lines.map((l, i) => (
          <RedactedLine
            key={l + i}
            text={l}
            size={size}
            y={LINE_Y + (i - (lines.length - 1) / 2) * LINE_STEP}
            frame={frame}
            barAt={t.decir + i * BAR_STAGGER}
            seed={i}
          />
        ))}
      </div>
      <Stamp id="secret-stamp" text={stamp} at={t.eso} x={W / 2} y={LINE_Y + 40} size={126} rotate={-13} color={PAL.accent} seed={11} />
    </AbsoluteFill>
  );
};

const fx: SceneDef['fx'] = (story, row, local) => {
  const t = beats(story, row.start);
  return {shake: shake(local, t.eso, 7, 20, 'secret'), flash: flash(local, t.eso, 6, 0.25)};
};

export const secret: SceneDef = {Body, fx};
