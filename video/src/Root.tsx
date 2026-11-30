import React from 'react';
import {Composition} from 'remotion';
import {SignalVsRecord, TOTAL_FRAMES} from './Video';
import {Cinematic, CINEMATIC_FRAMES} from './Cinematic';
import {Cinematic2, CINEMATIC2_FRAMES} from './Cinematic2';
import {Cinematic3, CINEMATIC3_FRAMES} from './Cinematic3';
import {Reel, REEL_FRAMES} from './Reel';

export const Root: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={REEL_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="Cinematic3" component={Cinematic3} durationInFrames={CINEMATIC3_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="Cinematic2" component={Cinematic2} durationInFrames={CINEMATIC2_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="Cinematic" component={Cinematic} durationInFrames={CINEMATIC_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="SignalVsRecord" component={SignalVsRecord} durationInFrames={TOTAL_FRAMES} fps={30} width={1920} height={1080} />
  </>
);
