// Registers the single composition. Duration, fps and size come from the input props
// (video/props.json passed with the props flag); the committed sample is only the default.
import React from 'react';
import {CalculateMetadataFunction, Composition} from 'remotion';
import {parseProps, storyFrames} from './props';
import sample from './sample-props.json';
import {StoryTime} from './story-time';
import {StoryProps} from './types';

const defaults = parseProps(sample);

const calculateMetadata: CalculateMetadataFunction<StoryProps> = ({props}) => {
  const story = parseProps(props);
  return {
    durationInFrames: storyFrames(story),
    fps: story.fps,
    width: story.width,
    height: story.height,
    props: story,
  };
};

export const Root: React.FC = () => (
  <Composition
    id="StoryTime"
    component={StoryTime}
    width={defaults.width}
    height={defaults.height}
    fps={defaults.fps}
    durationInFrames={storyFrames(defaults)}
    defaultProps={defaults}
    calculateMetadata={calculateMetadata}
  />
);
