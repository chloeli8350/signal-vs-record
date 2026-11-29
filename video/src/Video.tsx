import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  random,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {iris} from '@remotion/transitions/iris';
import {clockWipe} from '@remotion/transitions/clock-wipe';
import {C, FONT, MONO} from './theme';
import gap from './gap.json';

const W = 1920;
const H = 1080;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const prog = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {...clamp, easing: ease});
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/* ---------- shared pieces ---------- */

const Backdrop: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(900px 600px at ${30 + 10 * Math.sin(f / 90)}% ${
            35 + 8 * Math.cos(f / 110)
          }%, rgba(46,196,255,0.11), transparent 70%), radial-gradient(900px 600px at ${
            75 + 8 * Math.cos(f / 100)
          }% ${70 + 6 * Math.sin(f / 80)}%, rgba(255,171,64,0.09), transparent 70%)`,
        }}
      />
      <AbsoluteFill
        style={{
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)',
          backgroundSize: '64px 64px',
          backgroundPosition: `${f * 0.3}px ${f * 0.2}px`,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

const Scene: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{fontFamily: FONT, color: C.text}}>
    <Backdrop />
    {children}
  </AbsoluteFill>
);

const Eyebrow: React.FC<{n: string; text: string; color?: string}> = ({
  n,
  text,
  color = C.cyan,
}) => {
  const f = useCurrentFrame();
  const p = prog(f, 4, 24);
  return (
    <div
      style={{
        position: 'absolute',
        left: 120,
        top: 80,
        opacity: p,
        transform: `translateX(${(1 - p) * -24}px)`,
        fontSize: 24,
        letterSpacing: 6,
        color,
        fontWeight: 600,
      }}
    >
      <span style={{color: C.dim, marginRight: 16}}>{n}</span>
      {text}
    </div>
  );
};

const Caption: React.FC<{text: string; at?: number}> = ({text, at = 12}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 20);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 64,
        textAlign: 'center',
        fontSize: 34,
        lineHeight: 1.35,
        color: C.text,
        opacity: p,
        transform: `translateY(${(1 - p) * 16}px)`,
        padding: '0 220px',
      }}
    >
      {text}
    </div>
  );
};

/* ---------- 1. Hook ---------- */

const WORDS = [
  'BHA', 'Red 40', 'Citric acid', 'Sodium benzoate', 'Titanium dioxide', 'Caffeine',
  'Vanillin', 'Aspartame', 'Guar gum', 'Carmine', 'Annatto', 'Sorbic acid', 'Lecithin',
  'Propylene glycol', 'Xanthan gum', 'Menthol', 'Limonene', 'Tartrazine',
];

const SceneHook: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dimWords = interpolate(f, [110, 150], [1, 0.35], clamp);
  const line1 = prog(f, 10, 34) * (1 - prog(f, 100, 126));
  const title = spring({frame: f - 135, fps, config: {damping: 16, stiffness: 90}});
  const sub = prog(f, 178, 210);
  return (
    <Scene>
      {Array.from({length: 46}, (_, i) => {
        const x = random('x' + i) * W;
        const y0 = random('y' + i) * (H + 200);
        const sp = 0.4 + random('s' + i) * 1.1;
        const size = 22 + random('z' + i) * 28;
        const o = 0.12 + random('o' + i) * 0.3;
        const y = ((((y0 - f * sp) % (H + 200)) + (H + 200)) % (H + 200)) - 100;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              fontSize: size,
              color: i % 3 === 0 ? C.amber : C.cyan,
              opacity: o * dimWords * prog(f, 0, 30),
              fontWeight: 500,
              whiteSpace: 'nowrap',
            }}
          >
            {WORDS[i % WORDS.length]}
          </div>
        );
      })}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div
          style={{
            position: 'absolute',
            fontSize: 58,
            fontWeight: 600,
            textAlign: 'center',
            opacity: line1,
            transform: `translateY(${(1 - line1) * 20}px)`,
            maxWidth: 1300,
            lineHeight: 1.25,
          }}
        >
          Thousands of chemicals are allowed in our food.
          <div style={{color: C.dim, fontSize: 44, marginTop: 18}}>
            What do we actually know about them?
          </div>
        </div>
        <div
          style={{
            display: 'flex',
            alignItems: 'baseline',
            gap: 36,
            opacity: title,
            transform: `scale(${0.88 + 0.12 * title})`,
          }}
        >
          <span
            style={{
              fontSize: 150,
              fontWeight: 800,
              color: C.cyan,
              letterSpacing: interpolate(title, [0, 1], [40, 4]),
              textShadow: `0 0 50px ${C.cyan}66`,
            }}
          >
            SIGNAL
          </span>
          <span style={{fontSize: 56, color: C.dim, fontStyle: 'italic'}}>vs</span>
          <span
            style={{
              fontSize: 150,
              fontWeight: 800,
              color: C.amber,
              letterSpacing: interpolate(title, [0, 1], [40, 4]),
              textShadow: `0 0 50px ${C.amber}66`,
            }}
          >
            RECORD
          </span>
        </div>
        <div
          style={{
            position: 'absolute',
            top: 640,
            fontSize: 32,
            color: C.dim,
            letterSpacing: 3,
            opacity: sub,
          }}
        >
          EPA ToxCast bioactivity &nbsp;×&nbsp; CTD curated evidence &nbsp;·&nbsp; FDA food-use chemicals
        </div>
      </AbsoluteFill>
    </Scene>
  );
};

/* ---------- 2. Funnel ---------- */

const STAGES = [
  {n: 3970, l: 'FDA food-substance records'},
  {n: 2720, l: 'Confidently identified chemicals'},
  {n: 831, l: 'With ToxCast results'},
  {n: 523, l: 'In the final comparison'},
];
const GATES = [75, 145, 215];

const SceneFunnel: React.FC = () => {
  const f = useCurrentFrame();
  const cols = 25;
  const N = 400;
  const fr = STAGES.map((s) => s.n / STAGES[0].n);
  const stage = GATES.filter((g) => f >= g).length;
  return (
    <Scene>
      <Eyebrow n="01" text="THE FUNNEL" />
      {Array.from({length: N}, (_, i) => {
        const r = random('d' + i);
        let ds = -1;
        for (let s = 1; s < 4; s++) {
          if (r >= fr[s]) {
            ds = s;
            break;
          }
        }
        const bx = 150 + (i % cols) * 31;
        const by = 250 + Math.floor(i / cols) * 31;
        const enter = prog(f, 8 + (i % cols) * 0.5 + Math.floor(i / cols) * 0.8, 40);
        let x = bx;
        let y = by;
        let o = enter;
        let fill: string = C.cyan;
        if (ds > 0) {
          const t = GATES[ds - 1] + random('dl' + i) * 14;
          if (f >= t) {
            const d = f - t;
            fill = d < 6 ? C.amber : C.grey;
            y = by + d * d * 0.5;
            x = bx + (random('dx' + i) - 0.5) * d * 2;
            o = enter * Math.max(0, 1 - d / 26);
          }
        }
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: 16,
              height: 16,
              borderRadius: 8,
              background: fill,
              opacity: o,
              boxShadow: fill === C.cyan ? `0 0 10px ${C.cyan}88` : 'none',
            }}
          />
        );
      })}
      <div style={{position: 'absolute', left: 1050, top: 230}}>
        {STAGES.map((s, i) => {
          const t = i === 0 ? 10 : GATES[i - 1];
          const prev = i === 0 ? 0 : STAGES[i - 1].n;
          const shown = f >= t;
          const val = interpolate(f, [t, t + 36], [prev, s.n], {...clamp, easing: ease});
          const active = stage === i;
          const op = shown ? (active ? 1 : 0.5) : 0.1;
          return (
            <div
              key={i}
              style={{
                height: 150,
                opacity: op,
                transform: `translateX(${active ? 10 : 0}px)`,
                transition: 'none',
              }}
            >
              <div
                style={{
                  fontSize: 86,
                  fontWeight: 800,
                  color: active ? C.cyan : C.text,
                  textShadow: active ? `0 0 30px ${C.cyan}66` : 'none',
                  lineHeight: 1,
                }}
              >
                {fmt(shown ? val : prev)}
              </div>
              <div style={{fontSize: 30, color: C.dim, marginTop: 6}}>{s.l}</div>
            </div>
          );
        })}
      </div>
      <Caption text="We matched food chemicals across databases and counted every loss." at={30} />
    </Scene>
  );
};

/* ---------- 3. Two worlds ---------- */

const SceneWorlds: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const thread = prog(f, 110, 190);
  const q = prog(f, 190, 215);
  return (
    <Scene>
      <Eyebrow n="02" text="TWO WORLDS, ONE QUESTION" />
      <div style={{position: 'absolute', left: 150, top: 200, opacity: prog(f, 6, 26)}}>
        <div style={{fontSize: 46, fontWeight: 800, color: C.cyan, letterSpacing: 3}}>TOXCAST</div>
        <div style={{fontSize: 28, color: C.dim}}>what a lab robot measured</div>
      </div>
      <div style={{position: 'absolute', right: 150, top: 200, textAlign: 'right', opacity: prog(f, 20, 40)}}>
        <div style={{fontSize: 46, fontWeight: 800, color: C.amber, letterSpacing: 3}}>CTD</div>
        <div style={{fontSize: 28, color: C.dim}}>what scientists wrote down</div>
      </div>
      {Array.from({length: 48}, (_, i) => {
        const cx = 170 + (i % 8) * 70;
        const cy = 360 + Math.floor(i / 8) * 70;
        const hit = random('h' + i) > 0.68;
        const inten = hit ? 0.55 + 0.45 * Math.sin(f / 7 + i) : 0.16;
        const s = spring({frame: f - 10 - i * 1.2, fps, config: {damping: 14}});
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: cx,
              top: cy,
              width: 46,
              height: 46,
              borderRadius: 23,
              border: `2px solid ${C.cyan}`,
              background: `rgba(46,196,255,${inten})`,
              boxShadow: hit ? `0 0 ${18 * inten}px ${C.cyan}` : 'none',
              transform: `scale(${s})`,
            }}
          />
        );
      })}
      {Array.from({length: 5}, (_, k) => {
        const s = spring({frame: f - 25 - k * 8, fps, config: {damping: 15}});
        return (
          <div
            key={k}
            style={{
              position: 'absolute',
              left: 1200 + k * 22,
              top: 380 + k * -14 + 40,
              width: 360,
              height: 260,
              borderRadius: 14,
              background: '#101c2e',
              border: `2px solid ${C.amber}`,
              transform: `translateX(${(1 - s) * 500}px) rotate(${(k - 2) * 2.2}deg)`,
              padding: 26,
              boxSizing: 'border-box',
              opacity: 0.35 + k * 0.16,
            }}
          >
            {[0.9, 0.7, 0.8, 0.5].map((w, j) => (
              <div
                key={j}
                style={{height: 12, borderRadius: 6, background: C.amber, opacity: 0.45, width: `${w * 100}%`, marginBottom: 20}}
              />
            ))}
          </div>
        );
      })}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <linearGradient id="thr" x1="0" x2="1">
            <stop offset="0" stopColor={C.cyan} />
            <stop offset="1" stopColor={C.amber} />
          </linearGradient>
        </defs>
        <path
          d="M 740 540 C 880 330, 1020 760, 1180 520"
          fill="none"
          stroke="url(#thr)"
          strokeWidth={6}
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - thread}
          style={{filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.5))'}}
        />
        <circle cx={740} cy={540} r={12} fill={C.cyan} opacity={prog(f, 100, 115)} />
        <circle cx={1180} cy={520} r={12} fill={C.amber} opacity={thread > 0.98 ? 1 : 0} />
      </svg>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 800,
          textAlign: 'center',
          fontSize: 54,
          fontWeight: 700,
          opacity: q,
          transform: `scale(${0.94 + 0.06 * q})`,
        }}
      >
        Same chemical. Same gene.{' '}
        <span style={{background: `linear-gradient(90deg, ${C.cyan}, ${C.amber})`, WebkitBackgroundClip: 'text', color: 'transparent'}}>
          Do they agree?
        </span>
      </div>
    </Scene>
  );
};

/* ---------- 4. Frozen rules ---------- */

const TAGS = [
  ['Identity', 'tier1_v1'],
  ['Assays', 'assay_elig_v1'],
  ['Cytotoxicity', 'cytotox_v1'],
  ['CTD link', 'chem_link_v2'],
  ['Compatibility', 'compat_v1'],
  ['Observations', 'obs_table_v1'],
  ['Descriptive', 'step13_results_v1'],
  ['Model', 'step14_results_v1'],
];

const Lock: React.FC<{p: number; color: string}> = ({p, color}) => (
  <svg width={48} height={58} viewBox="0 0 48 58">
    <path
      d="M13 26 V16 a11 11 0 0 1 22 0 V26"
      fill="none"
      stroke={color}
      strokeWidth={5}
      strokeLinecap="round"
      style={{transform: `translateY(${(1 - p) * -9}px)`}}
    />
    <rect x={6} y={26} width={36} height={28} rx={7} fill={color} />
    <circle cx={24} cy={40} r={4} fill={C.bg} />
  </svg>
);

const SceneFreeze: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const line = prog(f, 10, 170);
  return (
    <Scene>
      <Eyebrow n="03" text="RULES FIRST, RESULTS LATER" />
      <div style={{position: 'absolute', left: 120, top: 190, fontSize: 52, fontWeight: 700, opacity: prog(f, 6, 26)}}>
        Every stage was <span style={{color: C.cyan}}>frozen</span> before the next was examined.
      </div>
      <div style={{position: 'absolute', left: 150, top: 536, height: 4, width: 1620 * line, background: `linear-gradient(90deg, ${C.cyan}, ${C.amber})`, borderRadius: 2}} />
      {TAGS.map(([stageName, tag], i) => {
        const t = 22 + i * 15;
        const s = spring({frame: f - t, fps, config: {damping: 13, stiffness: 120}});
        const lock = prog(f, t + 8, t + 18);
        const x = 150 + i * 231;
        const col = i < 4 ? C.cyan : C.amber;
        return (
          <div key={tag} style={{position: 'absolute', left: x - 90, top: 400, width: 180, textAlign: 'center', transform: `scale(${s})`, opacity: s}}>
            <div style={{fontSize: 25, color: C.dim, marginBottom: 14, height: 30}}>{stageName}</div>
            <div style={{height: 70, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', filter: `drop-shadow(0 0 ${16 * lock}px ${col})`}}>
              <Lock p={lock} color={col} />
            </div>
            <div style={{marginTop: 62, fontFamily: MONO, fontSize: 17, color: col, whiteSpace: 'nowrap', marginLeft: -18, marginRight: -18}}>
              {tag}
            </div>
          </div>
        );
      })}
      <Caption text="Rules were written down, and frozen as git tags, before the next stage's results were examined." at={60} />
    </Scene>
  );
};

/* ---------- 5. Reveal ---------- */

const ROWS = [
  {a: 'Strict level', b: 'ToxCast-active · n=104', seg: [5.8, 9.6, 84.6]},
  {a: 'Strict level', b: 'not active · n=350', seg: [0, 2, 98]},
  {a: 'Primary + Related', b: 'ToxCast-active · n=222', seg: [7.7, 6.3, 86]},
  {a: 'Primary + Related', b: 'not active · n=5,893', seg: [1, 1.2, 97.8]},
];
const SEGC = [C.cyan, C.amber, C.grey];

const SceneReveal: React.FC = () => {
  const f = useCurrentFrame();
  const big = interpolate(f, [150, 230], [0, 85], {...clamp, easing: ease});
  const bigOp = prog(f, 140, 165);
  return (
    <Scene>
      <Eyebrow n="04" text="THE RESULT" />
      {Array.from({length: 4}, (_, i) => {
        const r = ROWS[i];
        const t = 20 + i * 28;
        const p = prog(f, t, t + 55);
        const y = 320 + i * 118;
        const left = 520;
        const total = 1180;
        let acc = 0;
        return (
          <div key={i}>
            <div style={{position: 'absolute', left: 120, top: y - 6, width: 380, opacity: prog(f, t, t + 15)}}>
              <div style={{fontSize: 30, fontWeight: 700}}>{r.a}</div>
              <div style={{fontSize: 24, color: C.dim}}>{r.b}</div>
            </div>
            {r.seg.map((v, k) => {
              const w = (v / 100) * total * p;
              const x = left + acc;
              acc += w;
              if (v <= 0) return null;
              return (
                <div
                  key={k}
                  style={{
                    position: 'absolute',
                    left: x,
                    top: y,
                    width: Math.max(0, w - 3),
                    height: 64,
                    background: SEGC[k],
                    borderRadius: 6,
                    boxShadow: k < 2 ? `0 0 22px ${SEGC[k]}55` : 'none',
                    color: k === 0 ? C.bg : k === 1 ? C.bg : C.text,
                    fontSize: 30,
                    fontWeight: 700,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    overflow: 'hidden',
                    opacity: k === 2 && i === 0 ? 0.55 + 0.3 * Math.sin(f / 10) * prog(f, 150, 180) : 1,
                  }}
                >
                  {v >= 5 && p > 0.9 ? `${Math.round(v)}%` : ''}
                </div>
              );
            })}
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 120, top: 790, display: 'flex', gap: 48, fontSize: 24, color: C.dim, opacity: prog(f, 110, 130)}}>
        {[
          [C.cyan, 'CTD record, same relationship'],
          [C.amber, 'CTD record, other relationship only'],
          [C.grey, 'no CTD record for the pair'],
        ].map(([c, l]) => (
          <div key={l} style={{display: 'flex', alignItems: 'center', gap: 14}}>
            <div style={{width: 26, height: 26, background: c, borderRadius: 5}} />
            {l}
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', right: 120, top: 70, textAlign: 'right', opacity: bigOp}}>
        <div style={{fontSize: 170, fontWeight: 800, lineHeight: 0.95, color: C.text, textShadow: `0 0 40px ${C.grey}`}}>
          {Math.round(big)}%
        </div>
        <div style={{fontSize: 30, color: C.dim, maxWidth: 560, marginLeft: 'auto', lineHeight: 1.3}}>
          of ToxCast-active pairs have no matching CTD record
        </div>
      </div>
      <Caption text="Where ToxCast sees activity, most pairs have no matching record. Where it sees none, there is almost never one." at={240} />
    </Scene>
  );
};

/* ---------- 6. Twist ---------- */

const LIT = [
  {l: 'Low', sub: 'little published', hit: 0, n: 22},
  {l: 'Mid', sub: 'some published', hit: 0, n: 13},
  {l: 'High', sub: 'heavily studied', hit: 17, n: 187},
];

const SceneTwist: React.FC = () => {
  const f = useCurrentFrame();
  const base = 770;
  const scale = 31;
  return (
    <Scene>
      <Eyebrow n="05" text="THE TWIST" color={C.amber} />
      <div style={{position: 'absolute', left: 120, top: 160, fontSize: 40, fontWeight: 700, opacity: prog(f, 6, 26), maxWidth: 1500, lineHeight: 1.25}}>
        Share of ToxCast-active observations with a matching CTD record,
        <span style={{color: C.dim, fontWeight: 500}}> by how much has been published about the chemical</span>
      </div>
      <div style={{position: 'absolute', left: 300, top: base, width: 1320, height: 3, background: C.grey}} />
      {LIT.map((d, i) => {
        const cx = 560 + i * 400;
        const t = 30 + i * 22;
        const p = prog(f, t, t + 60);
        const pct = (d.hit / d.n) * 100;
        const h = Math.max(4, pct * scale * p);
        const high = i === 2;
        const glow = high ? 0.5 + 0.5 * Math.sin(f / 9) : 0;
        return (
          <div key={i}>
            <div
              style={{
                position: 'absolute',
                left: cx - 90,
                top: base - h,
                width: 180,
                height: h,
                borderRadius: '10px 10px 0 0',
                background: high ? `linear-gradient(180deg, ${C.cyan}, #1b6fa0)` : C.grey,
                opacity: high ? 1 : 0.5,
                boxShadow: high ? `0 0 ${30 + 30 * glow}px ${C.cyan}88` : 'none',
              }}
            />
            <div style={{position: 'absolute', left: cx - 150, width: 300, textAlign: 'center', top: base - h - 64, fontSize: 48, fontWeight: 800, color: high ? C.cyan : C.dim, opacity: p}}>
              {(pct * p).toFixed(pct > 0 ? 1 : 0)}%
            </div>
            <div style={{position: 'absolute', left: cx - 150, width: 300, textAlign: 'center', top: base + 22, fontSize: 36, fontWeight: 700}}>
              {d.l} literature
            </div>
            <div style={{position: 'absolute', left: cx - 150, width: 300, textAlign: 'center', top: base + 70, fontSize: 24, color: C.dim}}>
              {d.hit} of {d.n} observations
            </div>
          </div>
        );
      })}
      <div style={{position: 'absolute', right: 150, top: 330, width: 380, fontSize: 34, color: C.amber, fontWeight: 600, opacity: prog(f, 150, 180), transform: `translateX(${(1 - prog(f, 150, 180)) * 30}px)`, lineHeight: 1.3}}>
        Agreement shows up only where the literature is deep.
      </div>
      <Caption text="The record tracks attention, not just biology. Primary + Related level, exploratory." at={170} />
    </Scene>
  );
};

/* ---------- 7. Gap map ---------- */

const SceneGap: React.FC = () => {
  const f = useCurrentFrame();
  const rows = gap as {dtxsid: string; gid: number; pm: number; ep: number}[];
  return (
    <Scene>
      <Eyebrow n="06" text="WHERE TO LOOK FIRST" />
      <div style={{position: 'absolute', right: 120, top: 76, fontSize: 22, letterSpacing: 4, color: C.amber, border: `2px solid ${C.amber}`, padding: '8px 18px', borderRadius: 8, opacity: prog(f, 10, 30)}}>
        PRELIMINARY
      </div>
      <div style={{position: 'absolute', left: 120, top: 150, fontSize: 46, fontWeight: 700, opacity: prog(f, 6, 26)}}>
        Strong signal, thin record
      </div>
      <div style={{position: 'absolute', left: 640, top: 232, fontSize: 22, letterSpacing: 3, color: C.cyan, opacity: prog(f, 16, 36)}}>
        SIGNAL · ASSAY ENDPOINTS
      </div>
      <div style={{position: 'absolute', left: 1180, top: 232, fontSize: 22, letterSpacing: 3, color: C.amber, opacity: prog(f, 16, 36)}}>
        RECORD · PUBMED ARTICLES
      </div>
      {rows.map((r, i) => {
        const t = 24 + i * 12;
        const p = prog(f, t, t + 40);
        const y = 285 + i * 76;
        const cw = r.ep * 150 * p;
        const aw = Math.max(6, (Math.log10(1 + r.pm) / Math.log10(300)) * 520) * p;
        return (
          <div key={i} style={{opacity: prog(f, t, t + 14)}}>
            <div style={{position: 'absolute', left: 120, top: y + 10, fontFamily: MONO, fontSize: 21, color: C.dim}}>
              {r.dtxsid} · gene {r.gid}
            </div>
            <div style={{position: 'absolute', left: 640, top: y, height: 42, width: cw, background: C.cyan, borderRadius: 6, boxShadow: `0 0 20px ${C.cyan}66`}} />
            <div style={{position: 'absolute', left: 1180, top: y, height: 42, width: aw, background: C.amber, borderRadius: 6, boxShadow: `0 0 16px ${C.amber}55`}} />
            <div style={{position: 'absolute', left: 1180 + aw + 14, top: y + 6, fontSize: 24, color: C.text, opacity: p}}>
              {fmt(r.pm)}
            </div>
          </div>
        );
      })}
      <Caption text="A gap in the record is not a safe result. It is a question." at={110} />
    </Scene>
  );
};

/* ---------- 8. End ---------- */

const SceneEnd: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - 6, fps, config: {damping: 16, stiffness: 90}});
  return (
    <Scene>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 28, opacity: s, transform: `scale(${0.9 + 0.1 * s})`}}>
          <span style={{fontSize: 110, fontWeight: 800, color: C.cyan}}>SIGNAL</span>
          <span style={{fontSize: 44, color: C.dim, fontStyle: 'italic'}}>vs</span>
          <span style={{fontSize: 110, fontWeight: 800, color: C.amber}}>RECORD</span>
        </div>
        <div style={{marginTop: 36, fontSize: 36, maxWidth: 1250, lineHeight: 1.4, opacity: prog(f, 30, 55)}}>
          This project makes no safety claim about any single chemical.
          <br />
          <span style={{color: C.dim}}>It shows what has been measured, and what has been written down.</span>
        </div>
        <div style={{marginTop: 34, fontSize: 26, color: C.dim, maxWidth: 1200, lineHeight: 1.4, opacity: prog(f, 70, 95)}}>
          AI (Claude) assisted with disclosed review and drafting steps. Every analysis decision and adjudication is the student's own.
        </div>
        <div style={{marginTop: 44, fontFamily: MONO, fontSize: 28, color: C.cyan, opacity: prog(f, 110, 135)}}>
          github.com/chloeli8350/signal-vs-record
        </div>
      </AbsoluteFill>
    </Scene>
  );
};

/* ---------- assembly ---------- */

const D = [240, 300, 280, 250, 450, 300, 240, 220];
const T = 22;
export const TOTAL_FRAMES = D.reduce((a, b) => a + b, 0) - T * (D.length - 1);

export const SignalVsRecord: React.FC = () => {
  const t = linearTiming({durationInFrames: T});
  return (
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={D[0]}><SceneHook /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={iris({width: W, height: H})} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[1]}><SceneFunnel /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-left'})} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[2]}><SceneWorlds /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[3]}><SceneFreeze /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[4]}><SceneReveal /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={clockWipe({width: W, height: H})} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[5]}><SceneTwist /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[6]}><SceneGap /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={t} />
      <TransitionSeries.Sequence durationInFrames={D[7]}><SceneEnd /></TransitionSeries.Sequence>
    </TransitionSeries>
  );
};
