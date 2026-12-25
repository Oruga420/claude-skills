// Small catalogue plate, top left, with a pulsing accent dot. Idea copied from ruche
// remotion/src/worlds/chrome.tsx (Plate); the text is copy.plate, nothing invented.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, prog} from './motion';
import {FONT, PAL, SAFE, px, rgba, textShadow} from './theme';

export const CatalogPlate: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const o = easeOut(prog(frame, 4, 14));
  const pulse = 0.55 + 0.45 * Math.abs(Math.sin(frame / 9));
  return (
    <div
      style={{
        position: 'absolute',
        left: SAFE.left,
        top: 150,
        opacity: o,
        transform: 'translate(' + px((1 - o) * -24) + ',' + px(0) + ')',
        display: 'flex',
        alignItems: 'center',
        gap: 14,
        paddingTop: 12,
        paddingBottom: 12,
        paddingLeft: 18,
        paddingRight: 22,
        background: rgba(PAL.ink, 0.72),
        border: px(2) + ' solid ' + rgba(PAL.line, 0.5),
        borderRadius: 40,
      }}
    >
      <div
        style={{
          width: 16,
          height: 16,
          borderRadius: 8,
          background: rgba(PAL.accent, 1),
          boxShadow: [px(0), px(0), px(14 * pulse), rgba(PAL.accent, 0.9)].join(' '),
        }}
      />
      <div
        style={{
          fontFamily: FONT.mono,
          fontWeight: 700,
          fontSize: 26,
          letterSpacing: 4,
          color: rgba(PAL.text),
          textShadow: textShadow(0.6),
          whiteSpace: 'pre',
        }}
      >
        {text}
      </div>
    </div>
  );
};
