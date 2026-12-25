// Every animation trigger in this video goes through cue(): a spoken word, never a guessed frame.
// scripts/check-cues.mjs finds each call statically, so call it with literal scene and word
// arguments only (an optional literal occurrence index may follow).
import {normalize} from './normalize';
import {Scene, StoryProps} from './types';

/** Absolute frame of a moment given in seconds from the start of a scene voice. */
export const voiceFrame = (story: StoryProps, scene: Scene, seconds: number): number =>
  scene.start + scene.voiceOffset + Math.round(seconds * story.fps);

/**
 * Absolute frame where the nth occurrence (zero based) of a word starts in a scene.
 * Throws, naming the scene and the word, when either one is missing.
 */
export const cue = (story: StoryProps, sceneId: string, word: string, nth = 0): number => {
  const scene = story.scenes.find((s) => s.id === sceneId);
  if (!scene) {
    throw new Error('cue: scene ' + sceneId + ' does not exist (word ' + word + ')');
  }
  const key = normalize(word);
  const hit = scene.words.filter((w) => normalize(w.w) === key)[nth];
  if (!hit) {
    const spoken = scene.words.map((w) => w.w).join(' ');
    throw new Error(
      'cue: word ' + word + ' (occurrence ' + nth + ') not found in scene ' + sceneId + '; words: ' + spoken,
    );
  }
  return voiceFrame(story, scene, hit.s);
};
