// The StoryTime composition: one sequence per scene (plate, body, captions, whips), then the
// chrome every frame wears (grain, drawn frame, catalogue plate, progress thread) and the
// preview soundtrack.
import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {CatalogPlate} from './kit/catalog-plate';
import {DrawnFrame} from './kit/drawn-frame';
import {Grain} from './kit/grain';
import {Soundtrack} from './kit/soundtrack';
import {PAL, rgba} from './kit/theme';
import {Thread} from './kit/thread';
import {rows} from './kit/timeline';
import {parseProps, storyFrames} from './props';
import {SceneShell} from './scene-shell';
import {StoryProps} from './types';

export const StoryTime: React.FC<StoryProps> = (input) => {
  const story = useMemo(() => parseProps(input), [input]);
  const scenes = useMemo(() => rows(story), [story]);
  const total = storyFrames(story);
  return (
    <AbsoluteFill style={{background: rgba(PAL.bg)}}>
      {scenes.map((row) => (
        <Sequence
          key={row.scene.id}
          from={row.start}
          durationInFrames={row.scene.frames}
          name={row.scene.id + ' ' + row.scene.kind}
        >
          <SceneShell story={story} row={row} />
        </Sequence>
      ))}
      <Grain />
      <DrawnFrame />
      <CatalogPlate text={story.copy.plate} />
      <Thread total={total} marks={scenes.slice(1).map((r) => r.start)} />
      <Soundtrack story={story} />
    </AbsoluteFill>
  );
};
