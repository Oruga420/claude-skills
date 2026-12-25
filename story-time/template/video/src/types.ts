// Shapes of video/props.json, as fixed by script/props-schema.md.
// Written by scripts/build_props.py; read here, by scripts/mix.py and by the AC scripts.
// The copy block is episode-owned: see copy.ts.
import type {Copy} from './copy';

export type {Copy};

export type Word = {
  w: string;
  s: number;
  e: number;
};

export type Scene = {
  id: string;
  kind: string;
  start: number;
  frames: number;
  voice: string;
  voiceOffset: number;
  words: Word[];
  plate: string | null;
  plateRate: number;
  logo: boolean;
};

export type Sfx = {
  id: string;
  frame: number;
  file: string;
};

export type StoryProps = {
  fps: number;
  width: number;
  height: number;
  totalFrames: number;
  scenes: Scene[];
  holds: number[][];
  sfx: Sfx[];
  music: {file: string; volume: number};
  copy: Copy;
};
