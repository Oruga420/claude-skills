// s6 payback, plate p4. The condition types small on Si; the payoff line slams on pago; a ticker
// runs from zero on trescientos and locks on ciento with a hit; the minimum stamp lands on minimo.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {easeOut, flash, prog, shake, slam, typed} from '../kit/motion';
import {Stamp} from '../kit/stamp';
import {FONT, PAL, W, rgba, textShadow} from '../kit/theme';
import {Text, fit} from '../kit/type';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const TICK_Y = 800;
const TICK_SIZE = 300;
const DIGIT_EM = 0.58;

const beats = (story: StoryProps, start: number) => ({
  si: cue(story, 's6', 'Si') - start,
  pago: cue(story, 's6', 'pagó') - start,
  tres: cue(story, 's6', 'trescientos') - start,
  ciento: cue(story, 's6', 'ciento') - start,
  minimo: cue(story, 's6', 'mínimo') - start,
});

/** Splits a value like 300% into its prefix, number and suffix. */
const splitValue = (value: string): {pre: string; n: number; post: string} => {
  const m = /^(\D*)(\d+)(\D*)$/u.exec(value);
  return m ? {pre: m[1], n: Number(m[2]), post: m[3]} : {pre: '', n: 0, post: value};
};

const Ticker: React.FC<{frame: number; from: number; lock: number; value: string}> = ({frame, from, lock, value}) => {
  if (frame < from) return null;
  const {pre, n, post} = splitValue(value);
  const locked = frame >= lock;
  const v = locked ? n : Math.round(n * easeOut(prog(frame, from, lock - from)));
  const digits = Array.from(String(n)).map((_, i, all) => String(v).padStart(all.length, ' ')[i]);
  const scale = locked ? slam(frame, lock, 1.12) : 1;
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: W,
        top: TICK_Y - TICK_SIZE / 2,
        display: 'flex',
        justifyContent: 'center',
        transform: 'scale(' + scale + ')',
        fontFamily: FONT.display,
        fontSize: TICK_SIZE,
        lineHeight: 1,
        color: rgba(PAL.accent),
        textShadow: textShadow(1.6),
      }}
    >
      {pre ? <span>{pre}</span> : null}
      {digits.map((d, i) => (
        <span key={i} style={{display: 'inline-block', width: DIGIT_EM + 'em', textAlign: 'center'}}>
          {d.trim()}
        </span>
      ))}
      {locked ? <span>{post}</span> : <span style={{opacity: 0.55}}>{post}</span>}
    </div>
  );
};

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const {pre, value, post, line} = story.copy.s6;
  const preShown = typed(pre, frame, t.si, 0.7);
  const lineIn = frame >= t.pago ? slam(frame, t.pago, 1.35) : 0;
  const ringP = prog(frame, t.ciento, 16);
  return (
    <AbsoluteFill>
      <Band top={340} bottom={1110} />
      <Text cx={W / 2} cy={410} size={46} mono upper={false} color={PAL.line}>
        {preShown}
      </Text>
      {lineIn > 0 ? (
        <Text cx={W / 2} cy={540} size={fit(line, 920, 134)} transform={'scale(' + lineIn + ')'}>
          {line}
        </Text>
      ) : null}
      {ringP > 0 && ringP < 1 ? (
        <div
          style={{
            position: 'absolute',
            left: W / 2 - (300 + 360 * easeOut(ringP)),
            top: TICK_Y - (300 + 360 * easeOut(ringP)),
            width: 2 * (300 + 360 * easeOut(ringP)),
            height: 2 * (300 + 360 * easeOut(ringP)),
            borderRadius: 2000,
            border: (10 * (1 - ringP) + 2).toFixed(1) + 'px solid ' + rgba(PAL.accent, 0.8 * (1 - ringP)),
          }}
        />
      ) : null}
      <Ticker frame={frame} from={t.tres} lock={t.ciento} value={value} />
      <Stamp id="payback-min" text={post} at={t.minimo} x={W / 2} y={1030} size={104} rotate={-8} color={PAL.accent} seed={6} />
    </AbsoluteFill>
  );
};

const fx: SceneDef['fx'] = (story, row, local) => {
  const t = beats(story, row.start);
  const hit = shake(local, t.ciento, 6, 14, 'lock');
  const stamp = shake(local, t.minimo, 5, 10, 'min');
  return {shake: {x: hit.x + stamp.x, y: hit.y + stamp.y}, flash: flash(local, t.ciento, 7, 0.38)};
};

export const payback: SceneDef = {Body, fx};
