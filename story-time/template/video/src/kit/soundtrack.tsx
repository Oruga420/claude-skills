// Audio for studio preview only: the pod render runs muted and scripts/mix.py builds the real
// mix. Each scene voice plays at its voice offset, the music under everything with fades, and
// every sfx at its absolute frame from props. Files missing from public/ are skipped.
import React from 'react';
import {Audio, Sequence, staticFile} from 'remotion';
import {storyFrames} from '../props';
import {StoryProps} from '../types';
import {hasStatic} from './media';
import {clamp01} from './motion';

/** Same level as sfx_volume in script/audio.json. */
const SFX_VOLUME = 0.5;

export const Soundtrack: React.FC<{story: StoryProps}> = ({story}) => {
  const total = storyFrames(story);
  const {music} = story;
  return (
    <>
      {story.scenes.map((s) =>
        hasStatic(s.voice) ? (
          <Sequence
            key={'voice-' + s.id}
            from={s.start + s.voiceOffset}
            durationInFrames={s.frames - s.voiceOffset}
            name={'voice ' + s.id}
          >
            <Audio src={staticFile(s.voice)} />
          </Sequence>
        ) : null,
      )}
      {hasStatic(music.file) ? (
        <Audio
          src={staticFile(music.file)}
          volume={(f) => music.volume * clamp01(Math.min(f / 20, (total - f) / 45))}
        />
      ) : null}
      {story.sfx.map((x, i) =>
        hasStatic(x.file) ? (
          <Sequence key={'sfx-' + i} from={x.frame} name={'sfx ' + x.id}>
            <Audio src={staticFile(x.file)} volume={SFX_VOLUME} />
          </Sequence>
        ) : null,
      )}
    </>
  );
};
