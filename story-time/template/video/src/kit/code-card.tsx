// Mono code card that types itself line by line (lifted from ep 01 s3 parameters). Each line
// starts at its own frame (pass cue frames for the spoken beats; lines without a start follow
// the previous one). Strings take the accent colour, `key:` and `KEY=` names the line colour,
// the rest the text colour; runs of █ inside a string become shimmering redaction bars.
// A cursor blinks on the active line and the border flares at flareAt.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {blink, easeOut, flash, prog, typed} from './motion';
import {FONT, PAL, Rgb, W, px, rgba, textShadow} from './theme';

const MONO_EM = 0.6;
/** Characters typed per frame once a line starts. */
const CPF = 2;

const QUOTE = String.fromCharCode(34);
const STRING = /(\x22[^\x22]*\x22?)/u;
const KEY = /([\p{L}_][\p{L}\d_.]*)(?=\s*[:=])/u;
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
          [PAL.field, PAL.field, PAL.line, PAL.text, PAL.line, PAL.field, PAL.field].map((c) => rgba(c)).join(', ') +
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

const withBlocks = (text: string, frame: number, seed: number): React.ReactNode[] =>
  text
    .split(BLOCKS)
    .map((bit, j) =>
      bit.startsWith('█') ? <Redacted key={j} n={Array.from(bit).length} frame={frame} seed={seed + j} /> : bit,
    );

/** Colours a (possibly half typed) code line. */
const CodeLine: React.FC<{text: string; frame: number; line: number}> = ({text, frame, line}) => (
  <>
    {text.split(STRING).map((part, i) => {
      if (part.startsWith(QUOTE)) {
        return (
          <Span key={i} color={PAL.accent}>
            {withBlocks(part, frame, line * 7 + i * 3)}
          </Span>
        );
      }
      return part.split(KEY).map((bit, j) => (
        <Span key={i + '-' + j} color={j % 2 === 1 ? PAL.line : PAL.text}>
          {withBlocks(bit, frame, line * 11 + j)}
        </Span>
      ));
    })}
  </>
);

type Props = {
  lines: string[];
  /** Frame (scene local) each line starts typing; missing entries chain after the previous line. */
  starts: number[];
  top: number;
  flareAt?: number;
  inAt?: number;
  maxFont?: number;
  x?: number;
};

export const CodeCard: React.FC<Props> = ({lines, starts, top, flareAt = -1, inAt = 2, maxFont = 40, x = 44}) => {
  const frame = useCurrentFrame();
  const cardW = W - x * 2;
  const pad = 38;
  const lens = lines.map((l) => Array.from(l).length);
  const fontSize = Math.min(maxFont, (cardW - pad * 2) / (Math.max(1, ...lens) * MONO_EM));
  const lineH = fontSize * 1.6;
  const at = lines.reduce<number[]>((acc, _, i) => {
    if (i < starts.length) return [...acc, starts[i]];
    const prev = acc[i - 1] ?? inAt;
    return [...acc, prev + Math.ceil((lens[i - 1] ?? 0) / CPF) + 3];
  }, []);
  const shown = lines.map((l, i) => typed(l, frame, at[i], 1 / CPF));
  const active = shown.reduce((acc, s, i) => (s.length > 0 ? i : acc), 0);
  const typing = shown[active].length < lines[active].length;
  const cardIn = easeOut(prog(frame, inAt, 10));
  const flare = flareAt >= 0 ? flash(frame, flareAt, 18, 1) : 0;
  const bodyH = lines.length * lineH;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top,
        width: cardW,
        opacity: cardIn,
        transform: 'translate(' + px(0) + ',' + px((1 - cardIn) * 60) + ') scale(' + (1 + 0.02 * flare) + ')',
        borderRadius: 24,
        background: rgba(PAL.ink, 0.84),
        border: px(2 + 3 * flare) + ' solid ' + rgba(flare > 0.02 ? PAL.accent : PAL.line, 0.4 + 0.6 * flare),
        boxShadow:
          [px(0), px(20), px(60), rgba(PAL.ink, 0.6)].join(' ') +
          ', ' +
          [px(0), px(0), px(80 * flare), rgba(PAL.accent, 0.6 * flare)].join(' '),
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          display: 'flex',
          gap: 14,
          paddingLeft: pad,
          paddingTop: 22,
          paddingBottom: 20,
          borderBottom: px(2) + ' solid ' + rgba(PAL.line, 0.18),
        }}
      >
        {[PAL.accent, PAL.line, PAL.fieldLight].map((c, i) => (
          <div key={i} style={{width: 20, height: 20, borderRadius: 10, background: rgba(c)}} />
        ))}
      </div>
      <div style={{position: 'relative', boxSizing: 'border-box', paddingTop: 26, paddingBottom: 30, height: bodyH + 56}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            width: cardW,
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
              left: pad,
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
  );
};

/** Height the card takes for n lines at a given font size (to stack things under it). */
export const codeCardHeight = (n: number, fontSize: number): number => 66 + 56 + n * fontSize * 1.6;
