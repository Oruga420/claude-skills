// EPISODE-OWNED: every on-screen string of this episode, its type and its boundary check.
// Mirrors script/copy.json key by key. Scenes read story.copy.<scene id>.<field>; nothing on
// screen is typed inline in a scene. Add one shape per scene that shows text.
import {listOf, lockup, shape, str} from './check';

export const copyShape = shape({
  plate: str, // catalogue plate, top left, every frame (e.g. STORYTIME · EP 02)
  s1: lockup, // hook: {hashtag: '#StoryTime', name: 'Profe Oruga'}
  s2: shape({stamps: listOf(str)}), // example scene, replace with the episode's scenes
  s3: lockup, // outro: same lockup as the hook (the LAST scene id)
});

export type Copy = ReturnType<typeof copyShape>;
