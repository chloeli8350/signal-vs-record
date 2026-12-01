import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {iris} from '@remotion/transitions/iris';
import {clockWipe} from '@remotion/transitions/clock-wipe';
import timing from './timing.json';
import gap from './gap.json';
import credits from './credits.json';

/* ------------------------------------------------------------------ */
/* fonts: Bebas Neue (display), Cormorant Garamond (serif), IBM Plex Mono (data) */
loadFont({family: 'Bebas Neue', url: staticFile('fonts/bebas-neue-latin-400-normal.woff2'), weight: '400'});
loadFont({family: 'Cormorant Garamond', url: staticFile('fonts/cormorant-garamond-latin-500-italic.woff2'), weight: '500', style: 'italic'});
loadFont({family: 'Cormorant Garamond', url: staticFile('fonts/cormorant-garamond-latin-600-normal.woff2'), weight: '600'});
loadFont({family: 'IBM Plex Mono', url: staticFile('fonts/ibm-plex-mono-latin-400-normal.woff2'), weight: '400'});
loadFont({family: 'IBM Plex Mono', url: staticFile('fonts/ibm-plex-mono-latin-500-normal.woff2'), weight: '500'});

const DISPLAY = '"Bebas Neue", Impact, sans-serif';
const SERIF = '"Cormorant Garamond", Georgia, serif';
const MONO = '"IBM Plex Mono", Menlo, monospace';

/* flat, cinematic teal-and-orange palette. No gradients anywhere. */
const P = {
  ink: '#06121a',
  panel: '#0d212c',
  bar: '#020608',
  teal: '#35b3ad',
  tealD: '#1d6b72',
  orange: '#f28c38',
  cream: '#f3e7d0',
  mute: '#6f858c',
  line: '#2a4350',
};

const W = 1920;
const H = 1080;
const FPS = 30;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const prog = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {...clamp, easing: ease});
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/* ------------------------------------------------------------------ */
/* timing, straight from the narration                                  */
const lines = timing.lines;
const secF = (s: number) => Math.round(s * FPS);
const TRANS = 16;
const TOTAL = secF(timing.duration);
const S: number[] = lines.map((l, i) => (i === 0 ? 0 : secF(l.start) - TRANS / 2));
const D: number[] = lines.map((_, i) => (i < lines.length - 1 ? S[i + 1] - S[i] + TRANS : TOTAL - S[i]));
export const CINEMATIC_FRAMES = TOTAL;
/** frame (inside scene `si`) when the narrator says a word starting with `prefix` */
const rel = (si: number, prefix: string) => {
  const w = lines[si].words.find((x) => x.w.toLowerCase().startsWith(prefix));
  return secF(w ? w.s : lines[si].start) - S[si];
};

const CHAPTERS = [
  'THE QUESTION', 'TWO SOURCES', 'THE FUNNEL', 'FROZEN RULES', 'STRICT LEVEL',
  'BROADER MATCH', 'WHAT PREDICTS A RECORD', 'FOLLOW-UP TESTS', 'THE TAKEAWAY',
];

/* ------------------------------------------------------------------ */
/* building blocks                                                      */

const DuoFilters: React.FC = () => (
  <svg width={0} height={0} style={{position: 'absolute'}}>
    <filter id="duoTeal" colorInterpolationFilters="sRGB">
      <feColorMatrix type="matrix" values="0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0 0 0 1 0" />
      <feComponentTransfer>
        <feFuncR type="table" tableValues="0.02 0.21 0.95" />
        <feFuncG type="table" tableValues="0.07 0.70 0.91" />
        <feFuncB type="table" tableValues="0.10 0.68 0.82" />
      </feComponentTransfer>
    </filter>
    <filter id="duoWarm" colorInterpolationFilters="sRGB">
      <feColorMatrix type="matrix" values="0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0 0 0 1 0" />
      <feComponentTransfer>
        <feFuncR type="table" tableValues="0.02 0.95 0.97" />
        <feFuncG type="table" tableValues="0.07 0.55 0.91" />
        <feFuncB type="table" tableValues="0.10 0.22 0.82" />
      </feComponentTransfer>
    </filter>
  </svg>
);

const Photo: React.FC<{
  src: string;
  tone: 'teal' | 'warm';
  frames: number;
  zoom?: [number, number];
  pan?: [number, number];
  opacity?: number;
}> = ({src, tone, frames, zoom = [1.08, 1.18], pan = [0, -40], opacity = 1}) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, frames], [0, 1], clamp);
  return (
    <AbsoluteFill style={{overflow: 'hidden', opacity}}>
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoom[0] + (zoom[1] - zoom[0]) * k}) translateX(${pan[0] * k}px) translateY(${pan[1] * k}px)`,
          filter: `url(#${tone === 'teal' ? 'duoTeal' : 'duoWarm'}) contrast(1.12)`,
        }}
      />
    </AbsoluteFill>
  );
};

const Scene: React.FC<{children: React.ReactNode; bg?: string}> = ({children, bg = P.ink}) => (
  <AbsoluteFill style={{background: bg, color: P.cream, fontFamily: SERIF}}>{children}</AbsoluteFill>
);

const Tag: React.FC<{text: string; x: number; y: number; at?: number; color?: string; size?: number}> = ({
  text, x, y, at = 4, color = P.teal, size = 22,
}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 18);
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, fontFamily: MONO, fontWeight: 500, fontSize: size,
        letterSpacing: 4, color, opacity: p, transform: `translateY(${(1 - p) * 10}px)`, whiteSpace: 'nowrap',
      }}
    >
      {text}
    </div>
  );
};

const Dot: React.FC<{x: number; y: number; r: number; lit?: boolean; delay: number; color?: string}> = ({
  x, y, r, lit, delay, color = P.orange,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - delay, fps, config: {damping: 14, stiffness: 140}});
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: r, height: r, borderRadius: r,
        background: lit ? color : 'transparent',
        border: lit ? 'none' : `2px solid ${P.line}`,
        transform: `scale(${s})`,
      }}
    />
  );
};

/* ------------------------------------------------------------------ */
/* scenes                                                               */

/* 0. The question */
const S0: React.FC = () => {
  const f = useCurrentFrame();
  const reveal = prog(f, 14, 56);
  const sub = prog(f, 90, 120);
  return (
    <Scene>
      <Photo src="img/aisle.jpg" tone="warm" frames={D[0]} zoom={[1.05, 1.2]} pan={[-30, 0]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.45}} />
      <div style={{position: 'absolute', left: 150, top: 230, clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0)`}}>
        <div style={{fontFamily: DISPLAY, fontSize: 300, lineHeight: 0.86, color: P.teal, letterSpacing: 6}}>SIGNAL</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 96, color: P.cream, margin: '-6px 0 -6px 12px'}}>versus</div>
        <div style={{fontFamily: DISPLAY, fontSize: 300, lineHeight: 0.86, color: P.orange, letterSpacing: 6}}>RECORD</div>
      </div>
      <div
        style={{
          position: 'absolute', left: 156, top: 836, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500,
          fontSize: 48, color: P.cream, opacity: sub, transform: `translateY(${(1 - sub) * 14}px)`,
        }}
      >
        Do lab screens and the scientific record agree?
      </div>
      <Tag text="EPA TOXCAST × CTD · FDA FOOD-USE CHEMICALS" x={156} y={176} at={30} color={P.cream} />
    </Scene>
  );
};

/* 1. Two sources */
const S1: React.FC = () => {
  const f = useCurrentFrame();
  const tox = rel(1, 'toxcast');
  const ctd = rel(1, 'ctd');
  const left = prog(f, 4, 30);
  const right = prog(f, 12, 38);
  const leftDim = interpolate(f, [ctd - 6, ctd + 6], [0, 0.6], clamp) * (f > ctd - 6 ? 1 : 0);
  const rightDim = f < tox - 6 ? 0.6 : interpolate(f, [ctd - 6, ctd + 6], [0.6, 0], clamp);
  return (
    <Scene>
      <div style={{position: 'absolute', left: 0, top: 0, width: W / 2 - 3, height: H, overflow: 'hidden', transform: `translateY(${(1 - left) * -H}px)`}}>
        <Photo src="img/plate.jpg" tone="teal" frames={D[1]} zoom={[1.1, 1.25]} pan={[0, -20]} />
        <AbsoluteFill style={{background: P.ink, opacity: 0.35 + leftDim}} />
      </div>
      <div style={{position: 'absolute', left: W / 2 + 3, top: 0, width: W / 2 - 3, height: H, overflow: 'hidden', transform: `translateY(${(1 - right) * H}px)`}}>
        <Photo src="img/library.jpg" tone="warm" frames={D[1]} zoom={[1.1, 1.22]} pan={[20, 0]} />
        <AbsoluteFill style={{background: P.ink, opacity: 0.35 + rightDim}} />
      </div>
      <div style={{position: 'absolute', left: W / 2 - 3, top: 0, width: 6, height: H, background: P.cream, transform: `scaleY(${prog(f, 20, 44)})`, transformOrigin: 'top'}} />
      <div style={{position: 'absolute', left: 130, top: 330, opacity: prog(f, 24, 44)}}>
        <div style={{fontFamily: DISPLAY, fontSize: 190, lineHeight: 0.9, color: P.teal, letterSpacing: 4}}>EPA<br />TOXCAST</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 44, marginTop: 10, color: P.cream}}>activity against human genes</div>
      </div>
      <div style={{position: 'absolute', right: 130, top: 330, textAlign: 'right', opacity: prog(f, 30, 50)}}>
        <div style={{fontFamily: DISPLAY, fontSize: 190, lineHeight: 0.9, color: P.orange, letterSpacing: 4}}>CTD</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 44, marginTop: 10, color: P.cream}}>what published studies report</div>
      </div>
    </Scene>
  );
};

/* 2. The funnel */
const FUNNEL = [3970, 2720, 831, 523];
const S2: React.FC = () => {
  const f = useCurrentFrame();
  const t523 = rel(2, 'five');
  const t292 = rel(2, 'two');
  const gates = [t523 - 54, t523 - 34, t523 - 14];
  const fr = FUNNEL.map((n) => n / FUNNEL[0]);
  const stage = gates.filter((g) => f >= g).length;
  const prev = stage === 0 ? 0 : FUNNEL[stage - 1];
  const tStage = stage === 0 ? 6 : gates[stage - 1];
  const val = interpolate(f, [tStage, tStage + 16], [stage === 0 ? 0 : FUNNEL[stage - 1], FUNNEL[stage]], {...clamp, easing: ease});
  void prev;
  const cols = 25;
  return (
    <Scene>
      <Photo src="img/pipette.jpg" tone="teal" frames={D[2]} opacity={0.4} zoom={[1.05, 1.15]} pan={[0, 0]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.62}} />
      <Tag text="FROM FDA RECORDS TO THE ANALYSIS SET" x={150} y={170} />
      {Array.from({length: 400}, (_, i) => {
        const r = random('d' + i);
        let ds = -1;
        for (let s = 1; s < 4; s++) if (r >= fr[s]) { ds = s; break; }
        const bx = 150 + (i % cols) * 28;
        const by = 250 + Math.floor(i / cols) * 28;
        const enter = prog(f, 4 + (i % cols) * 0.4 + Math.floor(i / cols) * 0.6, 30);
        let x = bx, y = by, o = enter, fill: string = P.teal;
        if (ds > 0) {
          const t = gates[ds - 1] + random('dl' + i) * 8;
          if (f >= t) {
            const d = f - t;
            fill = d < 5 ? P.orange : P.mute;
            y = by + d * d * 0.5;
            x = bx + (random('dx' + i) - 0.5) * d * 2;
            o = enter * Math.max(0, 1 - d / 22);
          }
        }
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 15, height: 15, borderRadius: 8, background: fill, opacity: o}} />;
      })}
      <div style={{position: 'absolute', left: 940, top: 230}}>
        <div style={{fontFamily: DISPLAY, fontSize: 300, lineHeight: 0.9, color: stage === 3 ? P.teal : P.cream, letterSpacing: 2}}>
          {fmt(val)}
        </div>
        <div style={{fontFamily: MONO, fontSize: 24, letterSpacing: 3, color: P.mute, marginTop: 4}}>
          {['FDA FOOD-SUBSTANCE RECORDS', 'CONFIDENTLY IDENTIFIED', 'WITH TOXCAST RESULTS', 'CHEMICALS IN THE ANALYSIS'][stage]}
        </div>
      </div>
      <div style={{position: 'absolute', left: 940, top: 680, opacity: prog(f, t292 - 4, t292 + 16), transform: `translateX(${(1 - prog(f, t292 - 4, t292 + 16)) * 40}px)`, display: 'flex', gap: 60}}>
        <div>
          <div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 0.9, color: P.orange}}>292</div>
          <div style={{fontFamily: MONO, fontSize: 22, letterSpacing: 3, color: P.cream}}>GENE-SPECIFIC ASSAYS</div>
        </div>
        <div>
          <div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 0.9, color: P.orange}}>198</div>
          <div style={{fontFamily: MONO, fontSize: 22, letterSpacing: 3, color: P.cream}}>HUMAN GENES</div>
        </div>
      </div>
    </Scene>
  );
};

/* 3. Frozen rules */
const TAGS: [string, string][] = [
  ['Identity', 'tier1_v1'], ['Assays', 'assay_elig_v1'], ['Cytotox', 'cytotox_v1'], ['CTD link', 'chem_link_v2'],
  ['Compat.', 'compat_v1'], ['Obs.', 'obs_table_v1'], ['Describe', 'step13_results_v1'], ['Model', 'step14_results_v1'],
];
const Lock: React.FC<{p: number; color: string}> = ({p, color}) => (
  <svg width={52} height={64} viewBox="0 0 48 58">
    <path d="M13 26 V16 a11 11 0 0 1 22 0 V26" fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" style={{transform: `translateY(${(1 - p) * -9}px)`}} />
    <rect x={6} y={26} width={36} height={28} rx={7} fill={color} />
    <circle cx={24} cy={40} r={4} fill={P.ink} />
  </svg>
);
const S3: React.FC = () => {
  const f = useCurrentFrame();
  const line = prog(f, 4, 60);
  return (
    <Scene>
      <Photo src="img/cdc.png" tone="teal" frames={D[3]} opacity={0.33} zoom={[1.05, 1.14]} pan={[-20, 0]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.66}} />
      <Tag text="PRE-REGISTERED · FROZEN AS GIT TAGS BEFORE THE NEXT STAGE" x={150} y={170} color={P.orange} />
      <div style={{position: 'absolute', left: 150, top: 568, height: 4, width: 1620 * line, background: P.cream}} />
      {TAGS.map(([name, tag], i) => {
        const t = 10 + i * 6;
        const p = prog(f, t, t + 10);
        const lock = prog(f, t + 6, t + 14);
        const x = 150 + i * 231;
        const col = i < 4 ? P.teal : P.orange;
        return (
          <div key={tag} style={{position: 'absolute', left: x - 90, top: 420, width: 180, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
            <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 32, color: P.cream, height: 40, marginBottom: 12}}>{name}</div>
            <div style={{height: 70, display: 'flex', justifyContent: 'center', alignItems: 'flex-end'}}><Lock p={lock} color={col} /></div>
            <div style={{marginTop: 70, fontFamily: MONO, fontSize: 16, color: col, whiteSpace: 'nowrap', marginLeft: -20, marginRight: -20}}>{tag}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 150, top: 740, fontFamily: MONO, fontSize: 24, letterSpacing: 3, color: P.cream, opacity: prog(f, 60, 80), border: `2px solid ${P.cream}`, padding: '10px 18px'}}>
        CYTOTOXIC HITS FLAGGED AND ANALYSED SEPARATELY
      </div>
    </Scene>
  );
};

/* 4. Strict level */
const gridPos = (i: number, cols: number, step: number) => ({x: (i % cols) * step, y: Math.floor(i / cols) * step});
const LIT6 = [7, 19, 33, 50, 71, 90];
const S4: React.FC = () => {
  const f = useCurrentFrame();
  const tSix = rel(4, 'six');
  const tNone = rel(4, 'none');
  return (
    <Scene>
      <Tag text="STRICT LEVEL · ACTIVE PAIRS WITH A MATCHING CTD RECORD" x={150} y={170} />
      <div style={{position: 'absolute', left: 150, top: 205, opacity: prog(f, tSix - 6, tSix + 10), transform: `translateY(${(1 - prog(f, tSix - 6, tSix + 10)) * 30}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: 260, color: P.orange, letterSpacing: 2}}>6</span>
        <span style={{fontFamily: DISPLAY, fontSize: 130, color: P.cream, marginLeft: 12}}>/ 104</span>
      </div>
      <div style={{position: 'absolute', left: 1070, top: 205, opacity: prog(f, tNone - 6, tNone + 10), transform: `translateY(${(1 - prog(f, tNone - 6, tNone + 10)) * 30}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: 260, color: P.mute, letterSpacing: 2}}>0</span>
        <span style={{fontFamily: DISPLAY, fontSize: 130, color: P.mute, marginLeft: 12}}>/ 350</span>
      </div>
      <div style={{position: 'absolute', left: 150, top: 480}}>
        {Array.from({length: 104}, (_, i) => {
          const {x, y} = gridPos(i, 13, 48);
          const k = LIT6.indexOf(i);
          return <Dot key={i} x={x} y={y} r={34} delay={4 + i * 0.2} lit={k >= 0 && f > tSix + k * 5} color={P.orange} />;
        })}
      </div>
      <div style={{position: 'absolute', left: 1070, top: 480}}>
        {Array.from({length: 350}, (_, i) => {
          const {x, y} = gridPos(i, 25, 26);
          return <Dot key={i} x={x} y={y} r={18} delay={10 + i * 0.05} />;
        })}
      </div>
      <Tag text="ACTIVE · n = 104" x={150} y={880} color={P.cream} at={tSix} />
      <Tag text="NOT ACTIVE · n = 350" x={1070} y={880} color={P.cream} at={tNone} />
      <Tag text="RISK DIFFERENCE 0.058 · 95% CI 0.000 TO 0.127" x={1070} y={924} color={P.mute} at={tNone + 20} size={18} />
    </Scene>
  );
};

/* 5. Broader match + kappa */
const BANDS: [string, number, string][] = [
  ['SLIGHT', 0.2, '#1c3a47'], ['FAIR', 0.2, '#244b5a'], ['MODERATE', 0.2, '#2d5f70'], ['SUBSTANTIAL', 0.2, '#377586'], ['NEAR-PERFECT', 0.2, '#418b9d'],
];
const S5: React.FC = () => {
  const f = useCurrentFrame();
  const tk = rel(5, 'kappa');
  const marker = prog(f, tk - 8, tk + 22);
  const gx = 150, gw = 1620;
  const mx = gx + gw * 0.1 * marker;
  return (
    <Scene>
      <Tag text="PRIMARY + RELATED LEVEL · 6,115 OBSERVATIONS" x={150} y={170} color={P.orange} />
      {[
        {x: 150, big: '17', small: '/ 222', c: P.orange, lab: 'ACTIVE WITH A RECORD', at: 6},
        {x: 780, big: '59', small: '/ 5,893', c: P.cream, lab: 'NOT ACTIVE WITH A RECORD', at: 14},
      ].map((b) => (
        <div key={b.lab} style={{position: 'absolute', left: b.x, top: 210, opacity: prog(f, b.at, b.at + 14), transform: `translateY(${(1 - prog(f, b.at, b.at + 14)) * 24}px)`}}>
          <span style={{fontFamily: DISPLAY, fontSize: 200, color: b.c}}>{b.big}</span>
          <span style={{fontFamily: DISPLAY, fontSize: 100, color: P.cream, marginLeft: 10}}>{b.small}</span>
          <div style={{fontFamily: MONO, fontSize: 20, letterSpacing: 3, color: P.mute}}>{b.lab}</div>
        </div>
      ))}
      <div style={{position: 'absolute', left: 1330, top: 210, opacity: prog(f, 22, 36)}}>
        <div style={{fontFamily: DISPLAY, fontSize: 200, color: P.teal}}>0.067</div>
        <div style={{fontFamily: MONO, fontSize: 20, letterSpacing: 3, color: P.mute}}>RISK DIFF. · CI 0.033–0.115</div>
      </div>
      <div style={{position: 'absolute', left: gx, top: 640, display: 'flex', width: gw, opacity: prog(f, 20, 40)}}>
        {BANDS.map(([n, w, c]) => (
          <div key={n} style={{width: gw * w, height: 70, background: c, borderRight: `3px solid ${P.ink}`, fontFamily: MONO, fontSize: 17, letterSpacing: 2, color: P.cream, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{n}</div>
        ))}
      </div>
      <div style={{position: 'absolute', left: mx - 3, top: 600, width: 6, height: 150, background: P.orange}} />
      <div style={{position: 'absolute', left: mx + 20, top: 770, opacity: marker, fontFamily: DISPLAY, fontSize: 130, color: P.orange, whiteSpace: 'nowrap'}}>
        KAPPA 0.10
      </div>
      <Tag text="0 = AGREEMENT BY CHANCE" x={gx} y={880} color={P.mute} at={30} size={18} />
      <Tag text="1 = PERFECT AGREEMENT" x={gx + gw - 330} y={880} color={P.mute} at={30} size={18} />
    </Scene>
  );
};

/* 6. What predicts a record, then 85% */
const FX = (v: number) => 560 + ((Math.log(v) - Math.log(0.5)) / (Math.log(5) - Math.log(0.5))) * 1140;
const S6: React.FC = () => {
  const f = useCurrentFrame();
  const tGene = rel(6, 'gene');
  const tPub = rel(6, 'published');
  const t85 = rel(6, 'eighty');
  const out = prog(f, t85 - 10, t85 + 4);
  const panel = prog(f, t85 - 4, t85 + 14);
  const row = (y: number, label: string, v: number, lo: number, hi: number, c: string, at: number) => {
    const p = prog(f, at, at + 22);
    return (
      <div style={{opacity: p}}>
        <div style={{position: 'absolute', left: 150, top: y - 34, width: 380, fontFamily: SERIF, fontWeight: 600, fontSize: 38, lineHeight: 1.05}}>{label}</div>
        <div style={{position: 'absolute', left: FX(lo), top: y - 4, width: (FX(hi) - FX(lo)) * p, height: 8, background: c}} />
        <div style={{position: 'absolute', left: FX(v) - 18, top: y - 18, width: 36, height: 36, borderRadius: 18, background: c, transform: `scale(${p})`}} />
        <div style={{position: 'absolute', left: FX(hi) + 24, top: y - 16, fontFamily: MONO, fontSize: 24, color: c, whiteSpace: 'nowrap'}}>
          OR {v.toFixed(2)} ({lo.toFixed(2)}–{hi.toFixed(2)})
        </div>
      </div>
    );
  };
  return (
    <Scene>
      <div style={{opacity: 1 - out}}>
        <Tag text="WHAT PREDICTS A CURATED RECORD? · ODDS RATIOS" x={150} y={170} />
        <div style={{position: 'absolute', left: FX(1) - 1.5, top: 300, width: 3, height: 470, background: P.cream, opacity: 0.6}} />
        {[0.5, 1, 2, 5].map((v) => (
          <div key={v} style={{position: 'absolute', left: FX(v) - 30, top: 780, width: 60, textAlign: 'center', fontFamily: MONO, fontSize: 22, color: P.mute}}>{v}</div>
        ))}
        {row(430, 'Which gene a chemical hit', 1.1, 0.97, 1.23, P.teal, tGene - 6)}
        {row(640, 'How much has been published', 3.19, 2.21, 4.6, P.orange, tPub - 6)}
        <Tag text="NO RECORD LESS LIKELY  ←    1    →  RECORD MORE LIKELY" x={560} y={850} color={P.mute} at={tPub + 10} size={18} />
      </div>
      <div style={{position: 'absolute', inset: 0, background: P.orange, clipPath: `inset(0 ${(1 - panel) * 100}% 0 0)`}}>
        <div style={{position: 'absolute', left: 130, top: 90, fontFamily: DISPLAY, fontSize: 690, lineHeight: 1, color: P.ink, letterSpacing: 4}}>85%</div>
        <div style={{position: 'absolute', left: 150, top: 790, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 70, color: P.ink}}>
          of active pairs had no record at all
        </div>
        <div style={{position: 'absolute', left: 156, top: 896, fontFamily: MONO, fontWeight: 500, fontSize: 24, letterSpacing: 3, color: P.ink}}>
          84.6% STRICT · 86.0% PRIMARY + RELATED
        </div>
      </div>
    </Scene>
  );
};

/* 7. Follow-up tests */
const S7: React.FC = () => {
  const f = useCurrentFrame();
  const done = prog(f, 80, 100);
  return (
    <Scene>
      <Tag text="POST HOC · EXPLORATORY ANALYSES" x={150} y={170} color={P.orange} />
      <div style={{position: 'absolute', left: 270, top: 240}}>
        {Array.from({length: 29}, (_, i) => {
          const x = (i % 10) * 138, y = Math.floor(i / 10) * 138;
          const at = 6 + i * 2.2;
          const on = f >= at && f < at + 10;
          const after = f >= at + 10;
          return (
            <div key={i} style={{
              position: 'absolute', left: x, top: y, width: 118, height: 118,
              border: `3px solid ${on ? P.teal : P.line}`,
              background: on ? P.teal : after ? P.panel : 'transparent',
              opacity: prog(f, 2 + i * 0.8, 12 + i * 0.8),
            }} />
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 270, top: 700, opacity: done, transform: `translateY(${(1 - done) * 20}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: 150, color: P.cream}}>29 TESTS </span>
        <span style={{fontFamily: DISPLAY, fontSize: 150, color: P.orange}}>· 0 SIGNIFICANT</span>
      </div>
      <Tag text="MODEST EFFECTS CANNOT BE EXCLUDED · DETECTABLE RISK DIFFERENCE ≈ 0.03–0.08" x={270} y={886} color={P.mute} at={100} size={18} />
    </Scene>
  );
};

/* 8. Takeaway and credits */
const S8: React.FC = () => {
  const f = useCurrentFrame();
  const rows = (gap as {dtxsid: string; gid: number; pm: number; ep: number}[]).slice(0, 6);
  const tAtt = rel(8, 'attention');
  const tSafe = rel(8, 'safety');
  const tQ = rel(8, 'question');
  const creditsAt = D[8] - 100;
  const cp = prog(f, creditsAt, creditsAt + 20);
  const c = credits as Record<string, {author: string; license: string}>;
  return (
    <Scene>
      <Tag text="EVIDENCE-GAP LIST · STRONG SIGNAL, THIN RECORD · PRELIMINARY" x={150} y={170} color={P.orange} />
      <Tag text="SIGNAL · ASSAY ENDPOINTS" x={430} y={225} color={P.teal} at={10} size={16} />
      <Tag text="RECORD · PUBMED ARTICLES" x={430} y={252} color={P.orange} at={10} size={16} />
      {rows.map((r, i) => {
        const t = 12 + i * 5;
        const p = prog(f, t, t + 18);
        const y = 320 + i * 86;
        const aw = Math.max(8, (Math.log10(1 + r.pm) / Math.log10(300)) * 340);
        return (
          <div key={i} style={{opacity: p}}>
            <div style={{position: 'absolute', left: 150, top: y + 4, fontFamily: MONO, fontSize: 15, color: P.mute}}>{r.dtxsid.slice(6)}·{r.gid}</div>
            <div style={{position: 'absolute', left: 430, top: y, height: 26, width: r.ep * 110 * p, background: P.teal}} />
            <div style={{position: 'absolute', left: 430, top: y + 32, height: 26, width: aw * p, background: P.orange}} />
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 1010, top: 250, width: 760}}>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 84, lineHeight: 1.02, opacity: prog(f, tAtt - 6, tAtt + 12)}}>
          Overlap follows <span style={{color: P.orange}}>attention</span>, not biology.
        </div>
        <div style={{fontFamily: DISPLAY, fontSize: 120, lineHeight: 0.98, marginTop: 36, color: P.cream, opacity: prog(f, tSafe - 6, tSafe + 12)}}>
          A MISSING RECORD<br />IS NOT SAFETY.
        </div>
        <div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 1, marginTop: 16, color: P.teal, opacity: prog(f, tQ - 6, tQ + 12)}}>
          IT IS A QUESTION.
        </div>
      </div>
      <div style={{position: 'absolute', inset: 0, background: P.ink, opacity: cp, pointerEvents: 'none'}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', transform: `translateY(${(1 - cp) * 24}px)`}}>
          <span style={{fontFamily: DISPLAY, fontSize: 210, color: P.teal, letterSpacing: 4}}>SIGNAL </span>
          <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, color: P.cream}}>vs </span>
          <span style={{fontFamily: DISPLAY, fontSize: 210, color: P.orange, letterSpacing: 4}}>RECORD</span>
          <div style={{fontFamily: MONO, fontSize: 28, letterSpacing: 3, color: P.cream, marginTop: 20}}>github.com/chloeli8350/signal-vs-record</div>
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 34, color: P.mute, margin: '40px auto 0', maxWidth: 1250, lineHeight: 1.35}}>
            No safety claim is made about any single chemical. AI (Claude) assisted with disclosed review and drafting steps; every analysis decision is the student's own.
          </div>
          <div style={{fontFamily: MONO, fontSize: 17, letterSpacing: 1.5, color: P.mute, margin: '46px auto 0', maxWidth: 1400, lineHeight: 1.6}}>
            PHOTOS · WIKIMEDIA COMMONS · MR. SATTERLY ({c.aisle.license}) · DIANE A. REID ({c.pipette.license}) ·
            {' '}JAIME NETO ({c.plate.license}) · JAMES GATHANY, CDC ({c.cdc.license}) · LIBRARY STACKS ({c.library.license.toLowerCase()})
          </div>
        </div>
      </div>
    </Scene>
  );
};

/* ------------------------------------------------------------------ */
/* global overlays: letterbox, chapter bar, captions, grain             */

const KEY = new Set(['six', 'hundred', 'none', 'kappa', 'eighty-five', 'percent', 'weak', 'twenty-nine', 'attention', 'biology', 'safety', 'question', 'frozen', 'point', 'one']);
const WORDS = lines.flatMap((l) => l.words);
const CHUNKS: {s: number; e: number; words: string[]}[] = [];
(() => {
  let i = 0;
  while (i < WORDS.length) {
    const n = i + 1 < WORDS.length && WORDS[i].w.length + WORDS[i + 1].w.length <= 14 ? 2 : 1;
    const ws = WORDS.slice(i, i + n);
    CHUNKS.push({s: ws[0].s, e: ws[ws.length - 1].e, words: ws.map((x) => x.w)});
    i += n;
  }
})();

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  let k = -1;
  for (let i = 0; i < CHUNKS.length; i++) if (CHUNKS[i].s <= t + 0.04) k = i;
  if (k < 0) return null;
  const c = CHUNKS[k];
  const next = CHUNKS[k + 1];
  if (t > c.e + 0.45 && (!next || next.s > t)) return null;
  const age = (t - c.s) * FPS;
  const p = interpolate(age, [0, 5], [0, 1], clamp);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22}}>
      {c.words.map((w, i) => {
        const clean = w.replace(/[.,;:?!]/g, '');
        const hot = KEY.has(clean.toLowerCase());
        return (
          <span key={i} style={{fontFamily: DISPLAY, fontSize: 74, letterSpacing: 4, color: hot ? P.orange : P.cream, opacity: p, transform: `translateY(${(1 - p) * 10}px)`}}>
            {clean.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

const Overlays: React.FC = () => {
  const f = useCurrentFrame();
  let idx = 0;
  for (let i = 0; i < S.length; i++) if (f >= S[i] + TRANS / 2) idx = i;
  const g = Math.floor(f / 2) % 4;
  return (
    <>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 120, background: P.bar}}>
        <div style={{position: 'absolute', left: 150, top: 46, fontFamily: MONO, fontSize: 18, letterSpacing: 5, color: P.mute}}>SIGNAL VS RECORD</div>
        <div style={{position: 'absolute', right: 150, top: 46, fontFamily: MONO, fontSize: 18, letterSpacing: 5, color: P.cream}}>
          {String(idx + 1).padStart(2, '0')} / {String(CHAPTERS.length).padStart(2, '0')} · {CHAPTERS[idx]}
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, bottom: 0, width: W, height: 120, background: P.bar}} />
      <Captions />
      <div style={{position: 'absolute', left: 0, top: 120, height: 3, width: (f / TOTAL) * W, background: P.orange}} />
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile(`grain/g${g}.png`)})`,
          backgroundSize: '512px 512px',
          backgroundPosition: `${(f * 37) % 512}px ${(f * 91) % 512}px`,
          mixBlendMode: 'overlay',
          opacity: 0.2,
          pointerEvents: 'none',
        }}
      />
    </>
  );
};

/* ------------------------------------------------------------------ */

export const Cinematic: React.FC = () => {
  const t = linearTiming({durationInFrames: TRANS});
  const scenes = [S0, S1, S2, S3, S4, S5, S6, S7, S8];
  const pres = [
    wipe({direction: 'from-left'}),
    slide({direction: 'from-bottom'}),
    clockWipe({width: W, height: H}),
    wipe({direction: 'from-right'}),
    slide({direction: 'from-left'}),
    iris({width: W, height: H}),
    slide({direction: 'from-right'}),
    fade(),
  ];
  return (
    <AbsoluteFill style={{background: P.ink}}>
      <DuoFilters />
      <Audio src={staticFile('audio.mp3')} />
      <TransitionSeries>
        {scenes.flatMap((Sc, i) => {
          const items = [
            <TransitionSeries.Sequence key={`s${i}`} durationInFrames={D[i]}><Sc /></TransitionSeries.Sequence>,
          ];
          if (i < scenes.length - 1) items.push(<TransitionSeries.Transition key={`t${i}`} presentation={pres[i]} timing={t} />);
          return items;
        })}
      </TransitionSeries>
      <Overlays />
    </AbsoluteFill>
  );
};
