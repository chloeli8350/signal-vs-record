import React from 'react';
import {Composition} from 'remotion';
import {SignalVsRecord, TOTAL_FRAMES} from './Video';

export const Root: React.FC = () => (
  <Composition
    id="SignalVsRecord"
    component={SignalVsRecord}
    durationInFrames={TOTAL_FRAMES}
    fps={30}
    width={1920}
    height={1080}
  />
);
