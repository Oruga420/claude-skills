// Scene rows with their neighbours and plate continuity (a plate may span several scenes).
import {Scene, StoryProps} from '../types';

export type Row = {
  scene: Scene;
  index: number;
  start: number;
  end: number;
  prev: Scene | null;
  next: Scene | null;
  /** Source frame (at 1x) where this scene picks the plate up: where the previous scene left it. */
  plateFrom: number;
  /** Absolute frame where the plate first shows, and how long it stays across its scenes. */
  plateStart: number;
  plateSpan: number;
};

const samePlate = (a: Scene, b: Scene): boolean => a.plate !== null && a.plate === b.plate;

export const rows = (story: StoryProps): Row[] =>
  story.scenes.map((scene, index) => {
    const sharing = story.scenes.filter((s) => samePlate(scene, s));
    const before = story.scenes.slice(0, index).filter((s) => samePlate(scene, s));
    return {
      scene,
      index,
      start: scene.start,
      end: scene.start + scene.frames,
      prev: story.scenes[index - 1] ?? null,
      next: story.scenes[index + 1] ?? null,
      plateFrom: before.reduce((acc, s) => acc + Math.round(s.frames * s.plateRate), 0),
      plateStart: sharing.length ? sharing[0].start : scene.start,
      plateSpan: sharing.length ? sharing.reduce((acc, s) => acc + s.frames, 0) : scene.frames,
    };
  });

/** True when the background changes across the boundary, so the plate whips with the scene. */
export const plateChanges = (a: Scene | null, b: Scene | null): boolean =>
  a === null || b === null || a.plate === null || a.plate !== b.plate;
