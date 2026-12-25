// One scene on screen: plate, scene body and karaoke captions, wrapped in the whip transitions
// and the screen effects the scene asks for. The plate only whips when it changes across the
// boundary, so a plate shared by two scenes keeps running under the cut.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Backplate} from './kit/backplate';
import {Captions} from './kit/captions';
import {RgbSplitDef} from './kit/filters';
import {PAL, px, rgba} from './kit/theme';
import {Row, plateChanges} from './kit/timeline';
import {WhipLayer, whipAt} from './kit/whip';
import {NO_FX, SCENES, ScreenFx} from './scenes';
import {StoryProps} from './types';

type Props = {story: StoryProps; row: Row};

const SHAKE_COVER = 1.06;

export const SceneShell: React.FC<Props> = ({story, row}) => {
  const frame = useCurrentFrame();
  const {scene, prev, next} = row;
  const def = SCENES[scene.id];
  if (!def) {
    throw new Error('No scene body registered for scene ' + scene.id);
  }
  const fx: ScreenFx = {...NO_FX, ...(def.fx ? def.fx(story, row, frame) : {})};
  const fgWhip = whipAt(frame, scene.frames, prev !== null, next !== null);
  const bgWhip = whipAt(
    frame,
    scene.frames,
    prev !== null && plateChanges(prev, scene),
    next !== null && plateChanges(scene, next),
  );
  const shaking = fx.shake.x !== 0 || fx.shake.y !== 0;
  const splitId = 'split-' + scene.id;
  const {Body} = def;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      {fx.split > 0 ? <RgbSplitDef id={splitId} amount={fx.split} /> : null}
      <AbsoluteFill
        style={{
          transform: shaking
            ? 'translate(' + px(fx.shake.x) + ',' + px(fx.shake.y) + ') scale(' + SHAKE_COVER + ')'
            : undefined,
          filter: fx.split > 0 ? 'url(#' + splitId + ')' : undefined,
        }}
      >
        <WhipLayer whip={bgWhip} id={'whip-bg-' + scene.id}>
          <Backplate row={row} />
        </WhipLayer>
        <WhipLayer whip={fgWhip} id={'whip-fg-' + scene.id}>
          <Body story={story} row={row} />
          <Captions story={story} scene={scene} fadeOutAfterVoice={next === null} />
        </WhipLayer>
      </AbsoluteFill>
      {fx.flash > 0 ? (
        <AbsoluteFill style={{background: rgba(PAL.accent, fx.flash), mixBlendMode: 'screen'}} />
      ) : null}
    </AbsoluteFill>
  );
};
