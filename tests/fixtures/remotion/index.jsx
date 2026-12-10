// Remotion render test: 1080x1920, 2 s. Spring-in title + interpolated bar, SevenOS colours.
import React from 'react';
import { registerRoot, Composition, AbsoluteFill, useCurrentFrame, useVideoConfig, spring, interpolate } from 'remotion';

const Hello = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14 } });
  const w = interpolate(frame, [10, 50], [0, 760], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: '#080F20', alignItems: 'center', justifyContent: 'center', fontFamily: 'sans-serif' }}>
      <div style={{ color: '#fff', fontSize: 110, fontWeight: 900, transform: `scale(${0.6 + 0.4 * s})`, opacity: s }}>REMOTION</div>
      <div style={{ position: 'absolute', top: 1100, left: 160, height: 24, width: w, background: '#06B6D4', borderRadius: 12 }} />
    </AbsoluteFill>
  );
};

registerRoot(() => (
  <Composition id="Hello" component={Hello} durationInFrames={60} fps={30} width={1080} height={1920} />
));
