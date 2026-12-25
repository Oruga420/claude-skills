// s4 lead, plate p2. A horizontal amber scan beam sweeps the frame on encontro; the LEADS! stamp
// lands on the second, exclaimed leads with a shake; the bigger LEAD! stamp lands on LEAD with an
// amber flash and a brief RGB split of the whole screen.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {cue} from '../cue';
import {Band} from '../kit/band';
import {easeInOut, flash, prog, shake} from '../kit/motion';
import {Stamp} from '../kit/stamp';
import {PAL, W, px, rgba} from '../kit/theme';
import {StoryProps} from '../types';
import type {SceneDef, SceneProps} from './index';

const BEAM_FROM = 290;
const BEAM_TO = 1150;
const BEAM_DUR = 16;

const beats = (story: StoryProps, start: number) => ({
  encontro: cue(story, 's4', 'encontró') - start,
  leads: cue(story, 's4', 'Leads', 1) - start,
  lead: cue(story, 's4', 'LEAD') - start,
});

const Beam: React.FC<{frame: number; at: number}> = ({frame, at}) => {
  const p = prog(frame, at, BEAM_DUR);
  if (frame < at || p >= 1) return null;
  const y = BEAM_FROM + (BEAM_TO - BEAM_FROM) * easeInOut(p);
  const fade = p > 0.85 ? (1 - p) / 0.15 : 1;
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: 0,
          width: W,
          top: y - 240,
          height: 240,
          opacity: fade,
          background: 'linear-gradient(to bottom, ' + rgba(PAL.accent, 0) + ', ' + rgba(PAL.accent, 0.24) + ')',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 0,
          width: W,
          top: y - 3,
          height: 6,
          opacity: fade,
          background: rgba(PAL.accent),
          boxShadow: [px(0), px(0), px(36), rgba(PAL.accent, 0.95)].join(' '),
        }}
      />
    </>
  );
};

const Body: React.FC<SceneProps> = ({story, row}) => {
  const frame = useCurrentFrame();
  const t = beats(story, row.start);
  const [small, big] = story.copy.s4.stamps;
  return (
    <AbsoluteFill>
      <Band top={420} bottom={1060} />
      <Beam frame={frame} at={t.encontro} />
      {small ? (
        <Stamp id="lead-small" text={small} at={t.leads} x={470} y={600} size={170} rotate={-9} color={PAL.text} seed={4} />
      ) : null}
      {big ? (
        <Stamp id="lead-big" text={big} at={t.lead} x={560} y={880} size={250} rotate={5} color={PAL.accent} seed={9} />
      ) : null}
    </AbsoluteFill>
  );
};

const fx: SceneDef['fx'] = (story, row, local) => {
  const t = beats(story, row.start);
  const first = shake(local, t.leads, 6, 16, 'leads');
  const second = shake(local, t.lead, 8, 26, 'lead');
  const split = local >= t.lead && local < t.lead + 6 ? 24 * (1 - (local - t.lead) / 6) : 0;
  return {
    shake: {x: first.x + second.x, y: first.y + second.y},
    flash: flash(local, t.lead, 7, 0.5),
    split,
  };
};

export const lead: SceneDef = {Body, fx};
