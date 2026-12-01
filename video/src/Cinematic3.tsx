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
import timing from './timing2.json';
import fontPick from './fontPick.json';
import sizes from './reel/sizes.json';
import gap from './gap.json';
import credits from './credits.json';

/* ------------------------------------------------------------------ */
/* fonts: Bebas Neue (display), Cormorant Garamond (serif), IBM Plex Mono (data) */
const FP = fontPick.fonts;
loadFont({family: 'F Display', url: staticFile(`fonts/${FP.display.file}`), weight: '400'});
loadFont({family: 'F Serif', url: staticFile(`fonts/${FP.serif.file}`), weight: '400', style: 'italic'});
loadFont({family: 'F Mono', url: staticFile(`fonts/${FP.mono.file}`), weight: '400'});
loadFont({family: 'F Caption', url: staticFile(`fonts/${FP.caption.file}`), weight: '400'});

const DISPLAY = '"F Display", Impact, sans-serif';
const SERIF = '"F Serif", Georgia, serif';
const MONO = '"F Mono", Menlo, monospace';
const CAPTION = '"F Caption", Impact, sans-serif';
const DS = 0.58; // the display face is much wider than a condensed one, so its sizes are scaled down

/* flat, cinematic teal-and-orange palette. No gradients anywhere. */
const P = {
  ink: '#07141a',
  panel: '#0e232b',
  bar: '#030a0d',
  teal: '#5bb8b2',
  tealD: '#2c6f73',
  orange: '#e9a35e',
  cream: '#efe3cb',
  mute: '#7c9094',
  line: '#28434b',
};

const W = 1920;
const H = 1080;
const FPS = 30;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const SLOW = 1.7; // every reveal takes 1.7x as long as before; start times still follow the narration
const prog = (f: number, a: number, b: number) =>
  interpolate(f, [a, a + (b - a) * SLOW], [0, 1], {...clamp, easing: ease});
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/* ------------------------------------------------------------------ */
/* timing, straight from the narration                                  */
const lines = timing.lines;
const secF = (s: number) => Math.round(s * FPS);
const TRANS = 30; // slower, softer scene changes
const TOTAL = secF(timing.duration);
const S: number[] = lines.map((l, i) => (i === 0 ? 0 : secF(l.start) - TRANS / 2));
const D: number[] = lines.map((_, i) => (i < lines.length - 1 ? S[i + 1] - S[i] + TRANS : TOTAL - S[i]));
export const CINEMATIC3_FRAMES = TOTAL;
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
    <filter id="duoCine" colorInterpolationFilters="sRGB">
      <feColorMatrix type="matrix" values="0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0 0 0 1 0" />
      <feComponentTransfer>
        <feFuncR type="table" tableValues="0.03 0.33 0.94" />
        <feFuncG type="table" tableValues="0.08 0.52 0.83" />
        <feFuncB type="table" tableValues="0.11 0.52 0.64" />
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
          filter: `url(#duoCine) contrast(1.1)`,
        }}
      />
    </AbsoluteFill>
  );
};

const Scene: React.FC<{children: React.ReactNode; bg?: string}> = ({children, bg = P.ink}) => (
  <AbsoluteFill style={{background: bg, color: P.cream, fontFamily: SERIF}}>{children}<Dust /></AbsoluteFill>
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
  const s = spring({frame: f - delay, fps, config: {damping: 22, stiffness: 60, mass: 1.3}});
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
/* stabilised camera: smootherstep glides between waypoints (zero velocity and acceleration at every stop),
   then a centred moving average removes any remaining jerk. No shake, no rotation. */
type Key = {t: number; x: number; y: number; z: number};
const sstep = (u: number) => u * u * u * (u * (6 * u - 15) + 10);
const camRaw = (keys: Key[], f: number): Key => {
  if (f <= keys[0].t) return keys[0];
  const L = keys[keys.length - 1];
  if (f >= L.t) return L;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f < b.t) {
      const u = sstep((f - a.t) / Math.max(1, b.t - a.t));
      return {t: f, x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, z: a.z + (b.z - a.z) * u};
    }
  }
  return L;
};
const camAt = (keys: Key[], f: number) => {
  let x = 0, y = 0, z = 0, n = 0;
  for (let k = -12; k <= 12; k += 3) { const r = camRaw(keys, f + k); x += r.x; y += r.y; z += r.z; n++; }
  return {x: x / n, y: y / n, z: z / n};
};

/** scene camera: the view is clamped so the frame can never show past the edge of the scene */
const Cam: React.FC<{keys: Key[]; children: React.ReactNode}> = ({keys, children}) => {
  const f = useCurrentFrame();
  const c = camAt(keys, f);
  const x = Math.min(W - W / (2 * c.z), Math.max(W / (2 * c.z), c.x));
  const y = Math.min(H - H / (2 * c.z), Math.max(H / (2 * c.z), c.y));
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: `translate(${(W / 2 - x * c.z).toFixed(2)}px, ${(H / 2 - y * c.z).toFixed(2)}px) scale(${c.z.toFixed(4)})`}}>
      {children}
    </div>
  );
};

/** photo camera: waypoints are focal points on the picture itself (0..1), so the move traces a real subject */
const SZ = sizes as unknown as Record<string, [number, number, string]>;
const Photo2: React.FC<{img: string; keys: Key[]; opacity?: number; vw?: number; vh?: number}> = ({img, keys, opacity = 1, vw = W, vh = H}) => {
  const f = useCurrentFrame();
  const [iw, ih, ext] = SZ[img];
  const c = camAt(keys, f);
  const s0 = Math.max(vw / iw, vh / ih);
  const w = iw * s0 * c.z, h = ih * s0 * c.z;
  const fx = Math.min(1 - vw / (2 * w), Math.max(vw / (2 * w), c.x));
  const fy = Math.min(1 - vh / (2 * h), Math.max(vh / (2 * h), c.y));
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', opacity}}>
      <Img src={staticFile(`img/${img}.${ext}`)} style={{position: 'absolute', width: w, height: h, left: vw / 2 - fx * w, top: vh / 2 - fy * h, filter: 'url(#duoCine) contrast(1.1)'}} />
    </div>
  );
};

/** slow drifting dust: flat specks, no blur, no gradients */
const Dust: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {Array.from({length: 34}, (_, i) => {
        const sz = 2 + random('ds' + i) * 3.5;
        const sp = 0.12 + random('dv' + i) * 0.3;
        const x = (random('dx' + i) * W + f * sp * (0.6 + random('dd' + i))) % W;
        const y = (((random('dy' + i) * H - f * sp * 0.45) % H) + H) % H;
        const tw = 0.5 + 0.5 * Math.sin(f / (40 + random('dt' + i) * 50) + i);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: sz, height: sz, borderRadius: sz, background: P.cream, opacity: 0.1 + 0.2 * tw}} />;
      })}
    </AbsoluteFill>
  );
};

/** halo: crisp rings that expand and fade from a point */
const Halo: React.FC<{x: number; y: number; t0: number; color: string; r?: number; rings?: number; gap?: number}> = ({x, y, t0, color, r = 60, rings = 3, gap = 14}) => {
  const f = useCurrentFrame();
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
      {Array.from({length: rings}, (_, i) => {
        const u = (f - t0 - i * gap) / 60;
        if (u < 0 || u > 1) return null;
        const e = 1 - Math.pow(1 - u, 2);
        return <circle key={i} cx={x} cy={y} r={r * (0.5 + 1.6 * e)} fill="none" stroke={color} strokeWidth={1 + 3 * (1 - u)} opacity={0.85 * (1 - u)} />;
      })}
    </svg>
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
      <Photo2 img="aisle" keys={[{t: 0, x: 0.2, y: 0.58, z: 1.3}, {t: D[0] * 0.6, x: 0.46, y: 0.52, z: 1.55}, {t: D[0], x: 0.5, y: 0.5, z: 1.7}]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.45}} />
      <div style={{position: 'absolute', left: 150, top: 230, clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0)`}}>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(300 * DS), lineHeight: 0.86, color: P.teal, letterSpacing: 6}}>SIGNAL</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 96, color: P.cream, margin: '-6px 0 -6px 12px'}}>versus</div>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(300 * DS), lineHeight: 0.86, color: P.orange, letterSpacing: 6}}>RECORD</div>
      </div>
      <div
        style={{
          position: 'absolute', left: 156, top: 836, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500,
          fontSize: 48, color: P.cream, opacity: sub, transform: `translateY(${(1 - sub) * 14}px)`,
        }}
      >
        Do lab screens and the scientific record agree?
      </div>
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
      <div style={{position: 'absolute', left: 0, top: 0, width: W / 2, height: H, overflow: 'hidden', transform: `translateY(${(1 - left) * -H}px)`}}>
        <Photo2 img="plate" vw={W / 2} keys={[{t: 0, x: 0.5, y: 0.78, z: 1.25}, {t: Math.max(10, tox), x: 0.5, y: 0.6, z: 1.5}, {t: D[1], x: 0.5, y: 0.56, z: 1.9}]} />
        <AbsoluteFill style={{background: P.ink, opacity: 0.35 + leftDim}} />
      </div>
      <div style={{position: 'absolute', left: W / 2, top: 0, width: W / 2, height: H, overflow: 'hidden', transform: `translateY(${(1 - right) * H}px)`}}>
        <Photo2 img="library" vw={W / 2} keys={[{t: 0, x: 0.8, y: 0.22, z: 1.25}, {t: Math.max(20, ctd), x: 0.66, y: 0.42, z: 1.45}, {t: D[1], x: 0.62, y: 0.5, z: 1.8}]} />
        <AbsoluteFill style={{background: P.ink, opacity: 0.35 + rightDim}} />
      </div>
      <div style={{position: 'absolute', left: W / 2 - 2, top: 0, width: 4, height: H, background: P.cream, transform: `scaleY(${prog(f, 20, 44)})`, transformOrigin: 'top'}} />
      <div style={{position: 'absolute', left: 130, top: 330, opacity: prog(f, 24, 44)}}>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(190 * DS), lineHeight: 0.9, color: P.teal, letterSpacing: 4}}>EPA<br />TOXCAST</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 44, marginTop: 10, color: P.cream}}>robot-run lab tests on human genes</div>
      </div>
      <div style={{position: 'absolute', right: 130, top: 330, textAlign: 'right', opacity: prog(f, 30, 50)}}>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(190 * DS), lineHeight: 0.9, color: P.orange, letterSpacing: 4}}>CTD</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 44, marginTop: 10, color: P.cream}}>what published studies have found</div>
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
  const gates = [t523 - 72, t523 - 48, t523 - 24];
  const fr = FUNNEL.map((n) => n / FUNNEL[0]);
  const stage = gates.filter((g) => f >= g).length;
  const prev = stage === 0 ? 0 : FUNNEL[stage - 1];
  const tStage = stage === 0 ? 6 : gates[stage - 1];
  const val = interpolate(f, [tStage, tStage + 30], [stage === 0 ? 0 : FUNNEL[stage - 1], FUNNEL[stage]], {...clamp, easing: ease});
  void prev;
  const cols = 25;
  return (
    <Scene>
      <Photo2 img="pipette" opacity={0.4} keys={[{t: 0, x: 0.42, y: 0.3, z: 1.2}, {t: D[2] * 0.55, x: 0.27, y: 0.52, z: 1.45}, {t: D[2], x: 0.3, y: 0.55, z: 1.6}]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.62}} />
      <Cam keys={[{t: 0, x: 900, y: 520, z: 1.0}, {t: Math.max(10, t523 - 60), x: 900, y: 500, z: 1.06}, {t: t523 - 6, x: 1209, y: 470, z: 1.3}, {t: t292 + 24, x: 1209, y: 520, z: 1.3}, {t: D[2] - 8, x: 960, y: 540, z: 1.0}]}>
      {Array.from({length: 400}, (_, i) => {
        const r = random('d' + i);
        let ds = -1;
        for (let s2 = 1; s2 < 4; s2++) if (r >= fr[s2]) { ds = s2; break; }
        const bx = 150 + (i % cols) * 28;
        const by = 250 + Math.floor(i / cols) * 28;
        const tFall = ds > 0 ? gates[ds - 1] + random('dl' + i) * 10 : 1e9;
        const st = (ff: number) => {
          const enter = prog(ff, 4 + (i % cols) * 0.5 + Math.floor(i / cols) * 0.8, 30);
          let x = bx, y = by, o = enter, fill: string = P.teal;
          if (ds > 0 && ff >= tFall) {
            const d = ff - tFall;
            fill = d < 8 ? P.orange : P.mute;
            y = by + d * d * 0.16;
            x = bx + (random('dx' + i) - 0.5) * d * 1.2;
            o = enter * Math.max(0, 1 - d / 48);
          }
          return {x, y, o, fill};
        };
        const cur = st(f);
        return (
          <React.Fragment key={i}>
            {f >= tFall && [4, 8, 12].map((lag, k) => {
              const g = st(f - lag);
              return <div key={k} style={{position: 'absolute', left: g.x, top: g.y, width: 15 - k * 3, height: 15 - k * 3, borderRadius: 8, background: g.fill, opacity: g.o * (0.42 - k * 0.12)}} />;
            })}
            <div style={{position: 'absolute', left: cur.x, top: cur.y, width: 15, height: 15, borderRadius: 8, background: cur.fill, opacity: cur.o}} />
          </React.Fragment>
        );
      })}
      {stage === 3 && <Halo x={1180} y={340} t0={gates[2]} color={P.teal} r={150} />}
      {f < gates[1] + 20 && <Tag text="ONE PAIR = ONE CHEMICAL + ONE GENE" x={150} y={800} color={P.cream} at={30} />}
      <div style={{position: 'absolute', left: 940, top: 230}}>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(300 * DS), lineHeight: 0.9, color: stage === 3 ? P.teal : P.cream, letterSpacing: 2}}>
          {fmt(val)}
        </div>
        <div style={{fontFamily: MONO, fontSize: 24, letterSpacing: 3, color: P.mute, marginTop: 4}}>
          {['FDA FOOD-SUBSTANCE RECORDS', 'CONFIDENTLY IDENTIFIED', 'WITH TOXCAST RESULTS', 'CHEMICALS IN THE ANALYSIS'][stage]}
        </div>
      </div>
      <div style={{position: 'absolute', left: 940, top: 680, opacity: prog(f, t292 - 4, t292 + 16), transform: `translateX(${(1 - prog(f, t292 - 4, t292 + 16)) * 40}px)`, display: 'flex', gap: 60}}>
        <div>
          <div style={{fontFamily: DISPLAY, fontSize: Math.round(150 * DS), lineHeight: 0.9, color: P.orange}}>292</div>
          <div style={{fontFamily: MONO, fontSize: 22, letterSpacing: 3, color: P.cream}}>GENE TESTS</div>
        </div>
        <div>
          <div style={{fontFamily: DISPLAY, fontSize: Math.round(150 * DS), lineHeight: 0.9, color: P.orange}}>198</div>
          <div style={{fontFamily: MONO, fontSize: 22, letterSpacing: 3, color: P.cream}}>HUMAN GENES</div>
        </div>
      </div>
      </Cam>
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
      <Photo2 img="cdc" opacity={0.33} keys={[{t: 0, x: 0.3, y: 0.35, z: 1.25}, {t: D[3] * 0.6, x: 0.14, y: 0.72, z: 1.5}, {t: D[3], x: 0.3, y: 0.8, z: 1.6}]} />
      <AbsoluteFill style={{background: P.ink, opacity: 0.66}} />
      <Cam keys={[{t: 0, x: 960, y: 540, z: 1.0}, {t: Math.round(D[3] * 0.5), x: 960, y: 520, z: 1.06}, {t: D[3] - 6, x: 960, y: 540, z: 1.0}]}>
      <div style={{position: 'absolute', left: 150, top: 568, height: 4, width: 1620 * line, background: P.cream}} />
      {[0, 4, 8, 12].map((lag, k) => <div key={k} style={{position: 'absolute', left: 150 + 1620 * prog(f - lag, 4, 60) - 7, top: 563, width: 14, height: 14, borderRadius: 7, background: P.orange, opacity: 0.9 - k * 0.22}} />)}
      <div style={{position: 'absolute', left: 150, top: 230, fontFamily: SERIF, fontStyle: 'italic', fontSize: 70, color: P.cream, opacity: prog(f, 6, 26)}}>Rules locked in <span style={{color: P.orange}}>before</span> any result was seen.</div>
      {TAGS.map((_, i) => <Halo key={'h' + i} x={200 + i * 217} y={470} t0={10 + i * 9 + 6} r={50} rings={2} color={i < 4 ? P.teal : P.orange} />)}
      {TAGS.map(([name, tag], i) => {
        const t = 10 + i * 9;
        const p = prog(f, t, t + 10);
        const lock = prog(f, t + 6, t + 14);
        const x = 200 + i * 217;
        const col = i < 4 ? P.teal : P.orange;
        return (
          <div key={tag} style={{position: 'absolute', left: x - 90, top: 420, width: 180, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
            <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 32, color: P.cream, height: 40, marginBottom: 12}}>{name}</div>
            <div style={{height: 70, display: 'flex', justifyContent: 'center', alignItems: 'flex-end'}}><Lock p={lock} color={col} /></div>
            <div style={{marginTop: 70, fontFamily: MONO, fontSize: 16, color: col, whiteSpace: 'nowrap', marginLeft: -20, marginRight: -20}}>{tag}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 150, top: 740, fontFamily: MONO, fontSize: 24, letterSpacing: 3, color: P.cream, opacity: prog(f, 60, 80), background: P.panel, padding: '12px 22px'}}>
        HITS THAT HARM THE CELL WERE CHECKED SEPARATELY
      </div>
      </Cam>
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
  const leftFocus = 1 - 0.92 * prog(f, tNone - 10, tNone + 20); // the side the camera leaves behind dims, so nothing reads as a cut-off mistake
  return (
    <Scene>
      <Cam keys={[{t: 0, x: 960, y: 540, z: 1.0}, {t: Math.max(10, tSix - 30), x: 960, y: 540, z: 1.0}, {t: tSix + 10, x: 738, y: 600, z: 1.3}, {t: tNone - 24, x: 738, y: 600, z: 1.3}, {t: tNone + 14, x: 1182, y: 600, z: 1.3}, {t: D[4] - 30, x: 1182, y: 600, z: 1.3}, {t: D[4] - 6, x: 960, y: 540, z: 1.0}]}>
      <div style={{position: 'absolute', left: 150, top: 205, opacity: prog(f, tSix - 6, tSix + 10) * leftFocus, transform: `translateY(${(1 - prog(f, tSix - 6, tSix + 10)) * 30}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(260 * DS), color: P.orange, letterSpacing: 2}}>6</span>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(130 * DS), color: P.cream, marginLeft: 12}}>/ 104</span>
      </div>
      <div style={{position: 'absolute', left: 1070, top: 205, opacity: prog(f, tNone - 6, tNone + 10), transform: `translateY(${(1 - prog(f, tNone - 6, tNone + 10)) * 30}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(260 * DS), color: P.mute, letterSpacing: 2}}>0</span>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(130 * DS), color: P.mute, marginLeft: 12}}>/ 350</span>
      </div>
      <div style={{position: 'absolute', left: 150, top: 480, opacity: leftFocus}}>
        {Array.from({length: 104}, (_, i) => {
          const {x, y} = gridPos(i, 13, 48);
          const k = LIT6.indexOf(i);
          return <Dot key={i} x={x} y={y} r={34} delay={4 + i * 0.2} lit={k >= 0 && f > tSix + k * 9} color={P.orange} />;
        })}
      </div>
      <div style={{position: 'absolute', left: 1070, top: 480}}>
        {Array.from({length: 350}, (_, i) => {
          const {x, y} = gridPos(i, 25, 26);
          return <Dot key={i} x={x} y={y} r={18} delay={10 + i * 0.05} />;
        })}
      </div>
      {LIT6.map((idx, k) => { const {x, y} = gridPos(idx, 13, 48); return <Halo key={k} x={150 + x + 17} y={480 + y + 17} t0={tSix + k * 9} color={P.orange} r={30} rings={2} gap={10} />; })}
      <Halo x={215} y={290} t0={tSix} r={90} color={P.orange} />
      <div style={{opacity: leftFocus}}><Tag text="ACTIVE PAIRS · 6 HAVE A RECORD" x={150} y={846} color={P.cream} at={tSix} /></div>
      <Tag text="INACTIVE PAIRS · 0 HAVE A RECORD" x={1070} y={846} color={P.cream} at={tNone} />
      <Tag text="RISK DIFFERENCE 0.058 · 95% CI 0.000 TO 0.127" x={1070} y={884} color={P.mute} at={tNone + 20} size={18} />
      </Cam>
    </Scene>
  );
};

/* 5. Broader match + kappa */
const BANDS: [string, number, string][] = [
  ['SLIGHT', 0.2, '#1c3a47'], ['FAIR', 0.2, '#244b5a'], ['MODERATE', 0.2, '#2d5f70'], ['SUBSTANTIAL', 0.2, '#377586'], ['NEAR-PERFECT', 0.2, '#418b9d'],
];
const S5: React.FC = () => {
  const f = useCurrentFrame();
  const tk = rel(5, 'point');
  const statDim = 1 - 0.96 * prog(f, tk - 24, tk + 6);
  const marker = prog(f, tk - 8, tk + 22);
  const gx = 150, gw = 1620;
  const mx = gx + gw * 0.1 * marker;
  return (
    <Scene>
      <Cam keys={[{t: 0, x: 960, y: 540, z: 1.0}, {t: Math.max(10, tk - 30), x: 960, y: 540, z: 1.0}, {t: tk + 10, x: 711, y: 680, z: 1.35}, {t: D[5] - 30, x: 711, y: 680, z: 1.35}, {t: D[5] - 6, x: 960, y: 540, z: 1.0}]}>
      {[
        {x: 150, big: '17', small: '/ 222', c: P.orange, lab: 'ACTIVE WITH A RECORD', at: 6},
        {x: 780, big: '59', small: '/ 5,893', c: P.cream, lab: 'NOT ACTIVE WITH A RECORD', at: 14},
      ].map((b) => (
        <div key={b.lab} style={{position: 'absolute', left: b.x, top: 210, opacity: prog(f, b.at, b.at + 14) * statDim, transform: `translateY(${(1 - prog(f, b.at, b.at + 14)) * 24}px)`}}>
          <span style={{fontFamily: DISPLAY, fontSize: Math.round(200 * DS), color: b.c}}>{b.big}</span>
          <span style={{fontFamily: DISPLAY, fontSize: Math.round(100 * DS), color: P.cream, marginLeft: 10}}>{b.small}</span>
          <div style={{fontFamily: MONO, fontSize: 20, letterSpacing: 3, color: P.mute}}>{b.lab}</div>
        </div>
      ))}
      <div style={{position: 'absolute', left: 1330, top: 210, opacity: prog(f, 22, 36) * statDim}}>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(200 * DS), color: P.teal}}>0.067</div>
        <div style={{fontFamily: MONO, fontSize: 20, letterSpacing: 3, color: P.mute}}>RISK DIFF. · CI 0.033–0.115</div>
      </div>
      <div style={{position: 'absolute', left: gx, top: 640, display: 'flex', width: gw, opacity: prog(f, 20, 40)}}>
        {BANDS.map(([n, w, c]) => (
          <div key={n} style={{width: gw * w - 4, marginRight: 4, height: 70, background: c, fontFamily: MONO, fontSize: 17, letterSpacing: 2, color: P.cream, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{n}</div>
        ))}
      </div>
      {[16, 12, 8, 4].map((lag, k) => (
        <div key={k} style={{position: 'absolute', left: gx + gw * 0.1 * prog(f - lag, tk - 8, tk + 22) - 3, top: 600, width: 6, height: 150, background: P.orange, opacity: 0.12 + (3 - k) * 0.07}} />
      ))}
      <div style={{position: 'absolute', left: mx - 3, top: 600, width: 6, height: 150, background: P.orange}} />
      <Halo x={mx} y={675} t0={tk + 24} r={60} color={P.orange} />
      <div style={{position: 'absolute', left: mx + 20, top: 770, opacity: marker, fontFamily: DISPLAY, fontSize: Math.round(130 * DS), color: P.orange, whiteSpace: 'nowrap'}}>
        AGREEMENT SCORE 0.10
      </div>
      <Tag text="0 = AGREEMENT BY CHANCE" x={gx} y={884} color={P.mute} at={30} size={18} />
      <Tag text="1 = PERFECT AGREEMENT" x={gx + gw - 330} y={884} color={P.mute} at={30} size={18} />
      </Cam>
    </Scene>
  );
};

/* 6. What predicts a record, then 85% */
const FX = (v: number) => 560 + ((Math.log(v) - Math.log(0.5)) / (Math.log(5) - Math.log(0.5))) * 880;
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
      <Cam keys={[{t: 0, x: 900, y: 500, z: 1.0}, {t: Math.max(8, tGene - 12), x: 900, y: 500, z: 1.08}, {t: tGene + 20, x: 860, y: 470, z: 1.15}, {t: tPub - 8, x: 860, y: 470, z: 1.15}, {t: tPub + 30, x: 950, y: 600, z: 1.15}, {t: t85 - 24, x: 950, y: 600, z: 1.15}, {t: t85, x: 960, y: 540, z: 1.0}]}>
      <div style={{opacity: 1 - out}}>
        <div style={{position: 'absolute', left: FX(1) - 1.5, top: 300, width: 3, height: 470, background: P.cream, opacity: 0.6}} />
        {[0.5, 1, 2, 5].map((v) => (
          <div key={v} style={{position: 'absolute', left: FX(v) - 30, top: 780, width: 60, textAlign: 'center', fontFamily: MONO, fontSize: 22, color: P.mute}}>{v}</div>
        ))}
        {row(430, 'Which gene a chemical hit', 1.1, 0.97, 1.23, P.teal, tGene - 6)}
        {row(640, 'How much has been published', 3.19, 2.21, 4.6, P.orange, tPub - 6)}
        <Halo x={FX(1.1)} y={430} t0={tGene} r={34} color={P.teal} rings={2} />
        <Halo x={FX(3.19)} y={640} t0={tPub} r={34} color={P.orange} rings={3} />
        <Tag text="NO RECORD LESS LIKELY  ←    1    →  RECORD MORE LIKELY" x={560} y={826} color={P.mute} at={tPub + 10} size={18} />
      </div>
      <div style={{position: 'absolute', inset: 0, background: P.ink, clipPath: `inset(0 ${(1 - panel) * 100}% 0 0)`}}>
        {[[-22, P.teal], [22, P.cream]].map(([dx, c], k) => (
          <div key={k} style={{position: 'absolute', left: 130 + (dx as number) * interpolate(f, [t85, t85 + 50], [1, 0], clamp), top: 90, fontFamily: DISPLAY, fontSize: Math.round(690 * DS), lineHeight: 1, color: c as string, letterSpacing: 4, opacity: 0.55 * interpolate(f, [t85, t85 + 50], [1, 0], clamp)}}>85%</div>
        ))}
        <div style={{position: 'absolute', left: 130, top: 90, fontFamily: DISPLAY, fontSize: Math.round(690 * DS), lineHeight: 1, color: P.orange, letterSpacing: 4}}>85%</div>
        <div style={{position: 'absolute', left: 150, top: 790, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 70, color: P.cream}}>
          of active pairs had no record at all
        </div>
        <div style={{position: 'absolute', left: 156, top: 896, fontFamily: MONO, fontWeight: 500, fontSize: 24, letterSpacing: 3, color: P.mute}}>
          84.6% STRICT · 86.0% PRIMARY + RELATED
        </div>
      </div>
      <Halo x={720} y={400} t0={t85 + 4} r={300} color={P.orange} rings={3} gap={16} />
      </Cam>
    </Scene>
  );
};

/* 7. Follow-up tests */
const S7: React.FC = () => {
  const f = useCurrentFrame();
  const done = prog(f, 62, 78);
  return (
    <Scene>
      <Cam keys={[{t: 0, x: 960, y: 450, z: 1.2}, {t: 4 + 9 * 2.4, x: 960, y: 470, z: 1.25}, {t: 4 + 19 * 2.4, x: 960, y: 560, z: 1.25}, {t: 78, x: 960, y: 540, z: 1.0}]}>
      <div style={{position: 'absolute', left: 270, top: 240}}>
        {Array.from({length: 29}, (_, i) => {
          const x = (i % 10) * 138, y = Math.floor(i / 10) * 138;
          const at = 4 + i * 2.4;
          const glow = f < at ? 0 : Math.max(0, 1 - (f - at) / 30);
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y, width: 122, height: 122, background: P.panel, opacity: prog(f, 2 + i * 0.8, 14 + i * 0.8)}}>
              <div style={{position: 'absolute', inset: 0, background: P.teal, opacity: glow}} />
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 270, top: 700, opacity: done, transform: `translateY(${(1 - done) * 20}px)`}}>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(150 * DS), color: P.cream}}>29 TESTS </span>
        <span style={{fontFamily: DISPLAY, fontSize: Math.round(150 * DS), color: P.orange}}>· 0 SIGNIFICANT</span>
      </div>
      <Tag text="MODEST EFFECTS CANNOT BE EXCLUDED · DETECTABLE RISK DIFFERENCE ≈ 0.03–0.08" x={270} y={846} color={P.mute} at={72} size={18} />
      </Cam>
    </Scene>
  );
};

/* 8. Takeaway and credits */
const S8: React.FC = () => {
  const f = useCurrentFrame();
  const rows = (gap as {dtxsid: string; gid: number; pm: number; ep: number}[]).slice(0, 6);
  const tAtt = rel(8, 'missing');
  const tSafe = rel(8, 'safety');
  const tQ = rel(8, 'gap');
  const creditsAt = D[8] - 100;
  const cp = prog(f, creditsAt, creditsAt + 20);
  const c = credits as Record<string, {author: string; license: string}>;
  return (
    <Scene>
      <Cam keys={[{t: 0, x: 889, y: 520, z: 1.08}, {t: Math.max(8, tAtt - 12), x: 1031, y: 500, z: 1.08}, {t: creditsAt - 14, x: 960, y: 540, z: 1.0}]}>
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
      <Halo x={1190} y={600} t0={tQ} r={110} color={P.teal} rings={2} />
      <div style={{position: 'absolute', left: 1010, top: 250, width: 760}}>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: 84, lineHeight: 1.02, opacity: prog(f, tAtt - 6, tAtt + 12)}}>
          A <span style={{color: P.orange}}>missing</span> record
        </div>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(120 * DS), lineHeight: 1.05, marginTop: 30, color: P.cream, opacity: prog(f, tSafe - 6, tSafe + 12)}}>
          ISN'T SAFETY.
        </div>
        <div style={{fontFamily: DISPLAY, fontSize: Math.round(150 * DS), lineHeight: 1.05, marginTop: 20, color: P.teal, opacity: prog(f, tQ - 6, tQ + 12)}}>
          IT'S A GAP.
        </div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 46, lineHeight: 1.2, marginTop: 26, color: P.cream, opacity: prog(f, rel(8, 'look') - 6, rel(8, 'look') + 12)}}>
          Our list shows scientists where to look next.
        </div>
      </div>
      <div style={{position: 'absolute', inset: 0, background: P.ink, opacity: cp, pointerEvents: 'none'}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', transform: `translateY(${(1 - cp) * 24}px)`}}>
          <span style={{fontFamily: DISPLAY, fontSize: Math.round(210 * DS), color: P.teal, letterSpacing: 4}}>SIGNAL </span>
          <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, color: P.cream}}>vs </span>
          <span style={{fontFamily: DISPLAY, fontSize: Math.round(210 * DS), color: P.orange, letterSpacing: 4}}>RECORD</span>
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
      </Cam>
    </Scene>
  );
};

/* ------------------------------------------------------------------ */
/* global overlays: letterbox, chapter bar, captions, grain             */

const KEY = new Set(['six','hundred','none','point','one','weak','twenty-nine','gap','safety','locked','published','eighty-five','percent','active','nothing','toxcast','ctd','five','two','changed']);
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
  const p = interpolate(age, [0, 9], [0, 1], clamp);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 34, height: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22}}>
      {c.words.map((w, i) => {
        const clean = w.replace(/[.,;:?!]/g, '');
        const hot = KEY.has(clean.toLowerCase());
        return (
          <span key={i} style={{fontFamily: CAPTION, fontSize: 58, letterSpacing: 1, textShadow: '0 3px 16px rgba(0,0,0,0.92), 0 0 4px #000', color: hot ? P.orange : P.cream, opacity: p, transform: `translateY(${(1 - p) * 10}px)`}}>
            {clean.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

const Overlays: React.FC = () => {
  const f = useCurrentFrame();
  const g = Math.floor(f / 2) % 4;
  return (
    <>
      <Captions />
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile(`grain/f${g}.png`)})`,
          backgroundSize: '100% 100%',
          mixBlendMode: 'overlay',
          opacity: 0.12,
          pointerEvents: 'none',
        }}
      />
    </>
  );
};

/* ------------------------------------------------------------------ */

export const Cinematic3: React.FC = () => {
  const t = linearTiming({durationInFrames: TRANS});
  const scenes = [S0, S1, S2, S3, S4, S5, S6, S7, S8];
  const pres = [
    wipe({direction: 'from-left'}),
    slide({direction: 'from-bottom'}),
    fade(),
    wipe({direction: 'from-right'}),
    slide({direction: 'from-left'}),
    slide({direction: 'from-bottom'}),
    slide({direction: 'from-right'}),
    fade(),
  ];
  return (
    <AbsoluteFill style={{background: P.ink}}>
      <DuoFilters />
      <Audio src={staticFile('audio2.mp3')} />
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
