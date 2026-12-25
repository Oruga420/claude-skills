// s3 parameters, plate p1 (continues from s2). A mono code card types copy.s3.code one line per
// spoken beat: line 1 on parametros, the client line on clientes, the networks line on redes,
// the criteria line on criterios, the closing line right after. The redaction blocks shimmer,
// a cursor blinks, and the card border flares on importantes.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {blink, easeOut, flash, prog, typed} from '../kit/motion';
import {FONT, PAL, Rgb, W, px, rgba, textShadow} from '../kit/theme';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const CARD_X = 44;
const CARD_W = W - CARD_X * 2;
const CARD_TOP = 380;
const PAD = 38;
const MONO_EM = 0.6;
/** Characters typed per frame once a line starts. */
const CPF = 2;

const beats = (story: StoryProps, start: number) => ({
  parametros: cue(story, 's3', 'parámetros') - start,
  clientes: cue(story, 's3', 'clientes') - start,
  redes: cue(story, 's3', 'redes') - start,
  criterios: cue(story, 's3', 'criterios') - start,
  importantes: cue(story, 's3', 'importantes') - start,
});

const QUOTE = String.fromCharCode(34);
const STRING = /(\x22[^\x22]*\x22?)/u;
const KEY = /([\p{L}_]+)(?=\s*:)/u;
const BLOCKS = /(█+)/u;

const Redacted: React.FC<{n: number; frame: number; seed: number}> = ({n, frame, seed}) => {
  const phase = ((frame * 18 + seed * 37) % 300) - 100;
  return (
    <span
      style={{
        display: 'inline-block',
        width: n * MONO_EM + 'em',
        height: 0.92 + 'em',
        verticalAlign: 'middle',
        marginTop: -0.12 + 'em',
        borderRadius: 3,
        background:
          'linear-gradient(to right, ' +
          [rgba(PAL.field), rgba(PAL.field), rgba(PAL.line), rgba(PAL.text), rgba(PAL.line), rgba(PAL.field), rgba(PAL.field)].join(', ') +
          ')',
        backgroundSize: n * 3 + 'em ' + 1 + 'em',
        backgroundPosition: phase + '% ' + 0 + '%',
      }}
    />
  );
};

const Span: React.FC<{color: Rgb; children: React.ReactNode}> = ({color, children}) => (
  <span style={{color: rgba(color)}}>{children}</span>
);

/** Colours a (possibly half typed) code line: strings amber, keys khaki, the rest sand. */
const CodeLine: React.FC<{text: string; frame: number; line: number}> = ({text, frame, line}) => (
  <>
    {text.split(STRING).map((part, i) => {
      if (part.startsWith(QUOTE)) {
        return (
          <Span key={i} color={PAL.accent}>
            {part.split(BLOCKS).map((bit, j) =>
              bit.startsWith('█') ? (
                <Redacted key={j} n={Array.from(bit).length} frame={frame} seed={line * 7 + i * 3 + j} />
              ) : (
                bit
              ),
            )}
          </Span>
        );
      }
      return part.split(KEY).map((bit, j) => (
        <Span key={i + '-' + j} color={j % 2 === 1 ? PAL.line : PAL.text}>
          {bit}
        </Span>
      ));
    })}
  </>
);

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const code = story.copy.s3.code;
  const lens = code.map((l) => Array.from(l).length);
  const fontSize = Math.min(40, (CARD_W - PAD * 2) / (Math.max(...lens) * MONO_EM));
  const lineH = fontSize * 1.6;
  const cueStarts = [t.parametros, t.clientes, t.redes, t.criterios];
  const starts = code.reduce<number[]>((acc, _, i) => {
    if (i < cueStarts.length) return [...acc, cueStarts[i]];
    const prev = acc[i - 1];
    return [...acc, prev + Math.ceil(lens[i - 1] / CPF) + 3];
  }, []);
  const shown = code.map((l, i) => typed(l, frame, starts[i], 1 / CPF));
  const active = shown.reduce((acc, s, i) => (s.length > 0 ? i : acc), 0);
  const typing = shown[active].length < code[active].length;
  const cardIn = easeOut(prog(frame, 2, 10));
  const flare = flash(frame, t.importantes, 18, 1);
  const bodyH = code.length * lineH;
  return (
    <AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          left: CARD_X,
          top: CARD_TOP,
          width: CARD_W,
          opacity: cardIn,
          transform: 'translate(' + px(0) + ',' + px((1 - cardIn) * 60) + ') scale(' + (1 + 0.02 * flare) + ')',
          borderRadius: 24,
          background: rgba(PAL.ink, 0.84),
          border: px(2 + 3 * flare) + ' solid ' + rgba(flare > 0.02 ? PAL.accent : PAL.line, 0.4 + 0.6 * flare),
          boxShadow: [px(0), px(20), px(60), rgba(PAL.ink, 0.6)].join(' ') + ', ' + [px(0), px(0), px(80 * flare), rgba(PAL.accent, 0.6 * flare)].join(' '),
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            display: 'flex',
            gap: 14,
            paddingLeft: PAD,
            paddingTop: 22,
            paddingBottom: 20,
            borderBottom: px(2) + ' solid ' + rgba(PAL.line, 0.18),
          }}
        >
          {[PAL.accent, PAL.line, PAL.fieldLight].map((c, i) => (
            <div key={i} style={{width: 20, height: 20, borderRadius: 10, background: rgba(c)}} />
          ))}
        </div>
        <div style={{position: 'relative', paddingTop: 26, paddingBottom: 30, height: bodyH}}>
          <div
            style={{
              position: 'absolute',
              left: 0,
              width: CARD_W,
              top: 26 + active * lineH,
              height: lineH,
              background: rgba(PAL.accent, 0.08),
              borderLeft: px(6) + ' solid ' + rgba(PAL.accent, 0.9),
            }}
          />
          {shown.map((s, i) => (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: PAD,
                top: 26 + i * lineH,
                height: lineH,
                display: 'flex',
                alignItems: 'center',
                fontFamily: FONT.mono,
                fontWeight: 700,
                fontSize,
                whiteSpace: 'pre',
                textShadow: textShadow(0.5),
              }}
            >
              <CodeLine text={s} frame={frame} line={i} />
              {i === active && (typing || blink(frame, 16)) ? (
                <span
                  style={{
                    display: 'inline-block',
                    width: MONO_EM + 'em',
                    height: 1.1 + 'em',
                    marginLeft: 2,
                    background: rgba(PAL.accent),
                  }}
                />
              ) : null}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const parameters: SceneDef = {Body};
