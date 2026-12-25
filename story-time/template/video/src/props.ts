// Boundary check for the input props (video/props.json or the committed sample).
// Fails fast with a message that names the field, so a bad props file never renders silently.
// The copy block is checked by the episode's own shape in copy.ts.
import {fail, flag, int, kindStr, listOf, num, optStr, rate, shape, str} from './check';
import {copyShape} from './copy';
import {StoryProps} from './types';

const word = shape({w: str, s: num, e: num});

const scene = shape({
  id: str,
  kind: kindStr,
  start: int,
  frames: int,
  voice: str,
  voiceOffset: int,
  words: listOf(word),
  plate: optStr,
  plateRate: rate,
  logo: flag,
});

const sfx = shape({id: str, frame: int, file: str});

const root = shape({
  fps: int,
  width: int,
  height: int,
  totalFrames: int,
  scenes: listOf(scene),
  holds: listOf(listOf(int)),
  sfx: listOf(sfx),
  music: shape({file: str, volume: num}),
  copy: copyShape,
});

const checkTimeline = (p: StoryProps): void => {
  const {scenes} = p;
  if (scenes.length === 0) fail('scenes', 'no scenes');
  if (scenes[0].start !== 0) fail('scenes', 'the first scene must start at the first frame');
  scenes.forEach((s, i) => {
    const where = 'scenes[' + i + ']';
    if (s.frames < 1) fail(where, 'a scene needs at least one frame');
    if (s.voiceOffset < 0 || s.voiceOffset >= s.frames) fail(where, 'voice offset outside the scene');
    const prev = scenes[i - 1];
    if (prev && s.start !== prev.start + prev.frames) fail(where, 'start must equal the previous start plus its frames');
  });
};

export const parseProps = (input: unknown): StoryProps => {
  const parsed: StoryProps = root(input, 'props');
  checkTimeline(parsed);
  return parsed;
};

/** Frames the video lasts. The scene sum is the truth; totalFrames is informative only. */
export const storyFrames = (p: StoryProps): number => {
  const last = p.scenes[p.scenes.length - 1];
  return last.start + last.frames;
};
