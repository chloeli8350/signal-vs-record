import React from 'react';
import {Composition} from 'remotion';
import {SignalVsRecord, TOTAL_FRAMES} from './Video';
import {Cinematic, CINEMATIC_FRAMES} from './Cinematic';

export const Root: React.FC = () => (
  <>
    <Composition
      id="Cinematic"
      component={Cinematic}
      durationInFrames={CINEMATIC_FRAMES}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="SignalVsRecord"
      component={SignalVsRecord}
      durationInFrames={TOTAL_FRAMES}
      fps={30}
      width={1920}
      height={1080}
    />
  </>
);
