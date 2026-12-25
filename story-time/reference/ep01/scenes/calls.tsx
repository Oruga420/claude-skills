// s5 calls, plate p3. A huge count rolls up and lands on cuatro; its label comes in word by word
// on llamadas and alineadas; the call chips stack one by one; a progress bar fills to about
// 92 percent with no number shown, and its label lands on cierra.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {backOut, boil, easeOut, pop, prog, slam} from '../kit/motion';
import {FONT, PAL, deg, pct, px, rgba, textShadow} from '../kit/theme';
import {Text} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const COL_X = 520;
const COL_W = 1000 - COL_X;
const BAR_X = 80;
const BAR_W = 920;
const BAR_Y = 1052;
const BAR_H = 34;
const FILL_TO = 0.92;
const ROLL = 2;
const CHIP_GAP = 7;

const beats = (story: StoryProps, start: number) => ({
  cuatro: cue(story, 's5', 'cuatro') - start,
  llamadas: cue(story, 's5', 'llamadas') - start,
  alineadas: cue(story, 's5', 'alineadas') - start,
  una: cue(story, 's5', 'una') - start,
  cierra: cue(story, 's5', 'cierra') - start,
});

/** Rolls 1, 2, 3 up to the target, two frames each; lands on the copy string itself. */
const Count: React.FC<{frame: number; at: number; text: string}> = ({frame, at, text}) => {
  if (frame < at) return null;
  const target = Number.parseInt(text, 10);
  const steps = Number.isFinite(target) && target > 0 ? target : 1;
  const k = Math.min(steps, 1 + Math.floor((frame - at) / ROLL));
  const land = at + (steps - 1) * ROLL;
  const landed = k >= steps;
  const scale = landed ? slam(frame, land, 1.35) : 0.9 + 0.1 * backOut(prog(frame, at + (k - 1) * ROLL, ROLL));
  return (
    <Text cx={290} cy={640} size={560} color={PAL.accent} transform={'scale(' + scale + ')'}>
      {landed ? text : String(k)}
    </Text>
  );
};

const Label: React.FC<{frame: number; words: string[]; ats: number[]}> = ({frame, words, ats}) => (
  <>
    {words.map((w, i) => {
      const p = pop(frame, ats[i] ?? ats[ats.length - 1], 9);
      return (
        <div
          key={w + i}
          style={{
            position: 'absolute',
            left: COL_X,
            top: 390 + i * 104,
            opacity: Math.min(1, p),
            transform: 'translate(' + px((1 - Math.min(1, p)) * 90) + ',' + px(0) + ')',
            fontFamily: FONT.display,
            fontSize: 100,
            lineHeight: 1,
            textTransform: 'uppercase',
            color: rgba(PAL.text),
            textShadow: textShadow(1.2),
            whiteSpace: 'nowrap',
          }}
        >
          {w}
        </div>
      );
    })}
  </>
);

const Chip: React.FC<{frame: number; at: number; text: string; index: number}> = ({frame, at, text, index}) => {
  const p = pop(frame, at, 9);
  if (p <= 0) return null;
  const ring = 0.5 + 0.5 * Math.abs(Math.sin((frame + index * 5) / 5));
  return (
    <div
      style={{
        position: 'absolute',
        left: COL_X,
        top: 630 + index * 74,
        width: COL_W,
        height: 60,
        opacity: Math.min(1, p),
        transform: 'translate(' + px((1 - Math.min(1, p)) * 120) + ',' + px(0) + ') rotate(' + deg(boil(frame, 'chip' + index, 0.6)) + ')',
        display: 'flex',
        alignItems: 'center',
        gap: 18,
        paddingLeft: 20,
        borderRadius: 14,
        background: rgba(PAL.ink, 0.78),
        border: px(2) + ' solid ' + rgba(PAL.line, 0.45),
        boxShadow: [px(0), px(8), px(18), rgba(PAL.ink, 0.5)].join(' '),
      }}
    >
      <div
        style={{
          width: 18,
          height: 18,
          borderRadius: 9,
          background: rgba(PAL.accent),
          boxShadow: [px(0), px(0), px(4 + 14 * ring), rgba(PAL.accent, 0.9)].join(' '),
        }}
      />
      <div
        style={{
          fontFamily: FONT.mono,
          fontWeight: 700,
          fontSize: 30,
          letterSpacing: 3,
          color: rgba(PAL.text),
          textShadow: textShadow(0.5),
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Bar: React.FC<{frame: number; at: number; land: number; label: string}> = ({frame, at, land, label}) => {
  const show = easeOut(prog(frame, at - 8, 8));
  if (show <= 0) return null;
  const fill = FILL_TO * easeOut(prog(frame, at, land - at + 8)) + (frame > land + 8 ? boil(frame, 'bar', 0.004) : 0);
  const labelIn = frame >= land ? slam(frame, land, 1.5) : 0;
  const hatch =
    'repeating-linear-gradient(' + deg(-45) + ', ' +
    [rgba(PAL.line, 0.22) + ' ' + px(0), rgba(PAL.line, 0.22) + ' ' + px(8), rgba(PAL.line, 0) + ' ' + px(8), rgba(PAL.line, 0) + ' ' + px(16)].join(', ') +
    ')';
  return (
    <>
      {labelIn > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: BAR_X,
            top: BAR_Y - 104,
            transformOrigin: 'left bottom',
            transform: 'scale(' + labelIn + ')',
            fontFamily: FONT.display,
            fontSize: 82,
            lineHeight: 1,
            textTransform: 'uppercase',
            color: rgba(PAL.accent),
            textShadow: textShadow(1.1),
            whiteSpace: 'nowrap',
          }}
        >
          {label}
        </div>
      ) : null}
      <div
        style={{
          position: 'absolute',
          left: BAR_X,
          top: BAR_Y,
          width: BAR_W,
          height: BAR_H,
          opacity: show,
          borderRadius: BAR_H / 2,
          background: hatch + ', ' + rgba(PAL.ink, 0.6),
          border: px(2) + ' solid ' + rgba(PAL.line, 0.5),
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: pct(fill * 100),
            height: BAR_H,
            borderRadius: BAR_H / 2,
            background: 'linear-gradient(to right, ' + rgba(PAL.accent, 0.75) + ', ' + rgba(PAL.accent) + ')',
            boxShadow: [px(0), px(0), px(24), rgba(PAL.accent, 0.8)].join(' '),
          }}
        />
      </div>
    </>
  );
};

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {count, label, chips, bar} = story.copy.s5;
  const words = label.split(/\s+/).filter(Boolean);
  const chipStart = t.alineadas + 4;
  return (
    <AbsoluteFill>
      <Band top={320} bottom={1110} />
      <Count frame={frame} at={t.cuatro} text={count} />
      <Label frame={frame} words={words} ats={[t.llamadas, t.alineadas]} />
      {chips.map((c, i) => (
        <Chip key={c + i} frame={frame} at={chipStart + i * CHIP_GAP} text={c} index={i} />
      ))}
      <Bar frame={frame} at={t.una} land={t.cierra} label={bar} />
    </AbsoluteFill>
  );
};

export const calls: SceneDef = {Body};
