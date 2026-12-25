// Shapes of video/props.json, as fixed by script/props-schema.md.
// Written by scripts/build_props.py; read here, by scripts/mix.py and by the AC scripts.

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

export type Copy = {
  plate: string;
  s1: {hashtag: string; name: string};
  s2: {chip: string; sub: string; goal: string};
  s3: {code: string[]};
  s4: {stamps: string[]};
  s5: {count: string; label: string; chips: string[]; bar: string};
  s6: {pre: string; value: string; post: string; line: string};
  s7: {stamp: string; line: string};
  s8: {hashtag: string; name: string};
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
