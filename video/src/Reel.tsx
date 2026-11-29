import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import audio from './reel/audio_data.json';
import sizes from './reel/sizes.json';
import gap from './gap.json';
import {
  ARROWS, BOXES, KEYWORD, NOTES, PHRASES, SFX, SHOTS, STATS, TL, TOTAL, frameToSec, tx,
  type Look, type Shot, type Arrow,
} from './reel/data';

export const REEL_FRAMES = TOTAL;

loadFont({family: 'Fredericka the Great', url: staticFile('fonts/fredericka-the-great-latin-400-normal.woff2'), weight: '400'});
loadFont({family: 'Bebas Neue', url: staticFile('fonts/bebas-neue-latin-400-normal.woff2'), weight: '400'});
loadFont({family: 'IBM Plex Mono', url: staticFile('fonts/ibm-plex-mono-latin-400-normal.woff2'), weight: '400'});

const BEBAS = '"Bebas Neue", Impact, sans-serif';
const SANS = '"DejaVu Sans", Verdana, "Segoe UI", Arial, sans-serif';
const MONO = '"IBM Plex Mono", Menlo, monospace';
const HAND = '"Fredericka the Great", "Cormorant Garamond", serif';

const BAND = {y: 222, h: 408, w: 720};
const clampX = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);

const LOOK: Record<Look, string> = {
  bw: 'grayscale(1) contrast(1.25) brightness(0.92)',
  bwd: 'grayscale(1) contrast(1.3) brightness(0.82)',
  warm: 'sepia(0.55) saturate(1.8) hue-rotate(-12deg) contrast(1.1) brightness(1.02)',
  blue: 'sepia(0.4) hue-rotate(172deg) saturate(2.1) brightness(0.72) contrast(1.15)',
  frost: 'grayscale(0.7) brightness(1.3) contrast(0.95) hue-rotate(150deg) saturate(1.3)',
  color: 'saturate(1.2) contrast(1.1)',
  dark: 'grayscale(0.4) brightness(0.72) contrast(1.2)',
  red: 'sepia(0.5) saturate(2.4) hue-rotate(-35deg) contrast(1.15) brightness(0.9)',
};

type Sz = Record<string, [number, number, string]>;
const SZ = sizes as unknown as Sz;

/* ------------------------------------------------------------ photo with focal-point crop */
const Photo: React.FC<{img: string; a: [number, number, number]; b: [number, number, number]; p: number; look: Look; blur?: number; zb?: number; bright?: [number, number]}> = ({
  img, a, b, p, look, blur = 0, zb = 0, bright,
}) => {
  const [iw, ih, ext] = SZ[img];
  const lerp = (i: number) => a[i] + (b[i] - a[i]) * p;
  const s0 = Math.max(BAND.w / iw, BAND.h / ih);
  const soft = 0;
  const mk = (extra: number) => {
    const sc = s0 * (1 + (lerp(2) - 1) * 0.42) * extra;
    const w = iw * sc, h = ih * sc;
    return {w, h, left: BAND.w / 2 - lerp(0) * w, top: BAND.h / 2 - lerp(1) * h};
  };
  const br = bright ? bright[0] + (bright[1] - bright[0]) * p : 1;
  const copies = zb ? [1, 1.05, 1.1, 1.16, 1.22].map((k) => 1 + (k - 1) * zb) : [1];
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: '#000'}}>
      {copies.map((k, i) => {
        const g = mk(k);
        return (
          <Img
            key={i}
            src={staticFile(`img/${img}.${ext}`)}
            style={{
              position: 'absolute', width: g.w, height: g.h, left: g.left, top: g.top,
              opacity: copies.length > 1 ? (i === 0 ? 1 : 0.35) : 1,
              filter: `${LOOK[look]} brightness(${br})${blur || soft ? ` blur(${blur + soft}px)` : ''}`,
            }}
          />
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------ code-made graphics (the "data graphic" clips) */
const GRID_ROWS = (gap as {dtxsid: string; gid: number; pm: number; ep: number}[]);
const Scroll: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#06090c', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 60, top: -120, width: 900, transform: `rotate(-24deg) translateY(${-p * 140}px) skewX(-18deg) scale(1.5)`, filter: `blur(${(1 - p) * 3}px)`}}>
      {Array.from({length: 22}, (_, i) => {
        const r = GRID_ROWS[i % GRID_ROWS.length];
        const c = ['#3fd0a0', '#3b82f6', '#ef4444', '#f2c14e'][i % 4];
        return (
          <div key={i} style={{fontFamily: MONO, fontSize: 17, color: '#e8eef2', opacity: 0.85, marginBottom: 13, whiteSpace: 'nowrap'}}>
            <span style={{display: 'inline-block', width: 14, height: 14, background: c, marginRight: 14, verticalAlign: -2}} />
            {r.dtxsid} · gene {r.gid} · {r.ep} endpoints · {r.pm.toFixed(0)} pubmed
          </div>
        );
      })}
    </div>
  </div>
);

const Bars: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#0b0c0e', overflow: 'hidden', transform: `scale(${1.2 - 0.2 * p})`}}>
    {[0.1, 0.3, 0.5, 0.7, 0.9].map((y) => <div key={y} style={{position: 'absolute', left: 30, right: 0, top: BAND.h * y, height: 1, background: '#8a6d1d'}} />)}
    {['1023', '896', '768', '640', '512'].map((t, i) => <div key={t} style={{position: 'absolute', left: 4, top: BAND.h * (0.1 + i * 0.2) - 8, fontFamily: MONO, fontSize: 11, color: '#e0b84a'}}>{t}</div>)}
    {Array.from({length: 150}, (_, i) => {
      const grp = Math.floor(i / 50);
      const col = ['#f28c38', '#35b3ad', '#f3e7d0'][grp];
      const h = 70 + 190 * Math.abs(Math.sin(i * 0.37) * random('b' + i)) + 30 * random('c' + i);
      return <div key={i} style={{position: 'absolute', left: 36 + i * 4.5, bottom: 56, width: 3.4, height: h, background: col, opacity: 0.9}} />;
    })}
  </div>
);

const Streak: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#101214', overflow: 'hidden'}}>
    {['#ef4444', '#f59e0b', '#22c55e', '#3b82f6', '#6366f1'].map((c, i) => (
      <div key={i} style={{position: 'absolute', left: -200 + p * 260 + i * 120, top: 120 + (i % 2) * 36, width: 340, height: 120, background: c, transform: 'skewX(-25deg)', filter: 'blur(14px)', opacity: 0.95}} />
    ))}
  </div>
);

const Readout: React.FC = () => (
  <div style={{position: 'absolute', inset: 0, background: '#1b1d20', fontFamily: MONO}}>
    {[18, 78, 138].map((x) => <div key={x} style={{position: 'absolute', left: x, top: 22, width: 40, height: 32, borderRadius: 6, border: '3px solid #c9ced3'}} />)}
    <div style={{position: 'absolute', left: 54, top: 220, fontSize: 86, color: '#f1e8d8', letterSpacing: 2}}>6 / 104</div>
    <div style={{position: 'absolute', left: 58, top: 340, width: 54, height: 40, borderRadius: 8, background: '#c0392b', color: '#fff', fontSize: 22, textAlign: 'center', lineHeight: '40px'}}>V2</div>
  </div>
);

const Pastel: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#fbf7fb', overflow: 'hidden'}}>
    {[['#9fe3f2', 60], ['#f7a8d8', 150], ['#d9b8f0', 250]].map(([c, y], i) => (
      <div key={i} style={{position: 'absolute', left: -60 + p * 180 + i * 70, top: y as number, width: 380, height: 60, background: c as string, transform: 'skewX(-30deg)', filter: 'blur(9px)', opacity: 0.8}} />
    ))}
  </div>
);

const Forest: React.FC<{p: number}> = ({p}) => {
  const rows: [string, number, number, number, string][] = [['gene activity', 1.1, 0.97, 1.23, '#35b3ad'], ['literature volume', 3.19, 2.21, 4.6, '#f28c38'], ['chemical mean activity', 1.39, 1.12, 1.74, '#f3e7d0']];
  const X = (v: number) => 130 + ((Math.log(v) - Math.log(0.5)) / (Math.log(5) - Math.log(0.5))) * 520;
  return (
    <div style={{position: 'absolute', inset: 0, background: '#14171a', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: -40, top: 20, width: 800, height: 400, transform: `perspective(520px) rotateX(38deg) rotateZ(-9deg) scale(${1.25 + p * 0.45})`, filter: `blur(${(1 - p) * 3.5}px)`}}>
        <div style={{position: 'absolute', left: X(1), top: 30, width: 3, height: 330, background: '#ef4444'}} />
        {rows.map(([lab, v, lo, hi, c], i) => (
          <div key={lab}>
            <div style={{position: 'absolute', left: 14, top: 80 + i * 90, fontFamily: MONO, fontSize: 15, color: '#cfd6dc'}}>{lab}</div>
            <div style={{position: 'absolute', left: X(lo), top: 84 + i * 90 + 24, width: X(hi) - X(lo), height: 7, background: c}} />
            <div style={{position: 'absolute', left: X(v) - 11, top: 84 + i * 90 + 14, width: 22, height: 22, borderRadius: 11, background: c}} />
          </div>
        ))}
      </div>
    </div>
  );
};

const Ring: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#000', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 360, top: 204, transform: `rotate(${p * 70}deg) scale(${1.7 + p * 0.4})`}}>
      {[['#ff5fa8', 0], ['#c27bff', 1], ['#6aa6ff', 2], ['#4de0e8', 3], ['#5fe08a', 4], ['#ffd45f', 5], ['#ff9a4d', 6], ['#ff6a6a', 7]].map(([c, i]) => {
        const a = ((i as number) / 8) * Math.PI * 2;
        return <div key={i as number} style={{position: 'absolute', left: Math.cos(a) * 52 - 13, top: Math.sin(a) * 52 - 13, width: 26, height: 26, borderRadius: 13, background: c as string, filter: 'blur(1.2px)', boxShadow: `0 0 14px ${c}`}} />;
      })}
      <div style={{position: 'absolute', left: -13, top: -13, width: 26, height: 26, borderRadius: 13, background: '#ffd0f0', filter: 'blur(1.2px)', boxShadow: '0 0 14px #ff9fe0'}} />
    </div>
  </div>
);

const Iris: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#a9b7ba', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 360 - 170, top: 204 - 170, width: 340, height: 340, borderRadius: 170, background: '#12181c', border: '5px solid #f4f7f7', transform: `scale(${1 + p * 0.12}) rotate(${p * 25}deg)`, overflow: 'hidden'}}>
      {Array.from({length: 7}, (_, i) => <div key={i} style={{position: 'absolute', left: 170, top: 170, width: 190, height: 2, background: '#33414a', transformOrigin: '0 0', transform: `rotate(${i * (360 / 7)}deg)`}} />)}
      <div style={{position: 'absolute', left: 170 - 40 * p, top: 170 - 40 * p, width: 80 * p, height: 80 * p, borderRadius: 80, background: '#a9b7ba'}} />
    </div>
  </div>
);

const Lights: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#07090a', overflow: 'hidden'}}>
    {Array.from({length: 14}, (_, i) => {
      const y = 70 + random('l' + i) * 280;
      const c = ['#e8f6ff', '#39d3b0', '#ffffff', '#5aa9ff', '#f2c14e'][i % 5];
      return <div key={i} style={{position: 'absolute', left: -300 + p * 700 * (0.6 + random('s' + i)) + random('x' + i) * 500, top: y, width: 140 + random('w' + i) * 260, height: 3 + random('h' + i) * 5, background: c, filter: 'blur(1.6px)', opacity: 0.9}} />;
    })}
  </div>
);

const Smoke: React.FC<{f: number}> = ({f}) => (
  <div style={{position: 'absolute', inset: 0, background: '#050607', overflow: 'hidden'}}>
    <svg width={BAND.w} height={BAND.h} style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${-(f % 40) * 1.5}px) scale(1.25)`}}>
      <filter id="smk" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves={4} seed={Math.floor(f / 2) % 7} />
        <feColorMatrix type="matrix" values="0 0 0 0 0.92  0 0 0 0 0.94  0 0 0 0 0.96  2.2 0 0 0 -0.85" />
        <feGaussianBlur stdDeviation="2" />
      </filter>
      <rect width={BAND.w} height={BAND.h + 80} filter="url(#smk)" />
    </svg>
  </div>
);

const Blob: React.FC<{p: number}> = ({p}) => (
  <div style={{position: 'absolute', inset: 0, background: '#000', overflow: 'hidden', isolation: 'isolate'}}>
    <svg width={0} height={0} style={{position: 'absolute'}}>
      <filter id="rough" x="-30%" y="-30%" width="160%" height="160%">
        <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves={3} seed={4} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale="46" />
      </filter>
    </svg>
    <div style={{position: 'absolute', left: 105, top: -10, width: 350, height: 410, borderRadius: '50%', background: '#fff', filter: 'url(#rough)', transform: `scale(${1 + p * 0.06})`}} />
    <Img
      src={staticFile('img/cdc.png')}
      style={{position: 'absolute', width: 1000, left: -120 - p * 20, top: -90, mixBlendMode: 'multiply', filter: 'grayscale(1) contrast(2.4) brightness(1.15)'}}
    />
    <svg width={BAND.w} height={BAND.h} style={{position: 'absolute', left: 0, top: 0, mixBlendMode: 'screen', opacity: 0.6}}>
      {Array.from({length: 26}, (_, i) => {
        const y = 40 + i * 13;
        const ph = i * 0.5 + p * 3;
        const x1 = 280 + 46 * Math.sin(ph), x2 = 280 - 46 * Math.sin(ph);
        return (
          <g key={i} stroke="#dfeff4" strokeWidth={1.4} fill="none">
            <circle cx={x1} cy={y} r={3.5} />
            <circle cx={x2} cy={y} r={3.5} />
            <line x1={x1} y1={y} x2={x2} y2={y} opacity={0.5} />
          </g>
        );
      })}
    </svg>
  </div>
);

const Tiled: React.FC<{img: string; p: number}> = ({img, p}) => {
  const tints = ['#35b3ad', '#f28c38', '#f3e7d0', '#f28c38', '#35b3ad', '#c27bff', '#f3e7d0', '#35b3ad', '#f28c38'];
  return (
    <div style={{position: 'absolute', inset: 0, background: '#000', overflow: 'hidden', transform: `scale(${1 + p * 0.2})`}}>
      {tints.map((c, i) => (
        <div key={i} style={{position: 'absolute', left: (i % 3) * 240, top: Math.floor(i / 3) * 136, width: 240, height: 136, overflow: 'hidden'}}>
          <Photo img={img} a={[0.3 + (i % 3) * 0.12, 0.5, 1.4]} b={[0.3 + (i % 3) * 0.12, 0.5, 1.8]} p={p} look="bw" />
          <div style={{position: 'absolute', inset: 0, background: c, mixBlendMode: 'overlay', opacity: 0.85}} />
        </div>
      ))}
    </div>
  );
};

const Boxes: React.FC<{f: number; s: number}> = ({f, s}) => {
  const pos = [[310, 120], [150, 250], [470, 200], [90, 60], [380, 300], [250, 170]];
  return (
    <>
      {pos.map(([x, y], i) => {
        const t = f - s - i * 3;
        if (t < 0 || t > 9) return null;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 110, height: 58, background: 'rgba(0,160,205,0.78)', opacity: t < 7 ? 1 : 0.4}} />;
      })}
    </>
  );
};

/* ------------------------------------------------------------ one shot */
const ShotView: React.FC<{shot: Shot; f: number}> = ({shot, f}) => {
  const p = shot.e === shot.s ? 0 : (f - shot.s) / (shot.e - shot.s);
  const neg = ('neg' in shot && shot.neg?.includes(f)) || ('strobe' in shot && shot.strobe && (f - shot.s) % 2 === 0);
  let inner: React.ReactNode = null;
  switch (shot.t) {
    case 'photo':
      inner = (
        <>
          <Photo img={shot.img} a={shot.a} b={shot.b} p={p} look={shot.look} blur={shot.blur} zb={shot.zb} bright={shot.bright} />
          {shot.overlay === 'boxes' && <Boxes f={f} s={shot.s} />}
        </>
      );
      break;
    case 'silh':
      inner = (
        <div style={{position: 'absolute', inset: 0, background: '#fff', overflow: 'hidden'}}>
          <Img src={staticFile(`img/${shot.img}.jpg`)} style={{position: 'absolute', width: 1500, left: -480 - p * 30, top: -320, filter: 'grayscale(1) contrast(4.5) brightness(0.86)'}} />
        </div>
      );
      break;
    case 'white': inner = <div style={{position: 'absolute', inset: 0, background: '#fff'}} />; break;
    case 'black': inner = <div style={{position: 'absolute', inset: 0, background: '#000'}} />; break;
    case 'flash': {
      const show = (f - shot.s) % 4 === 0;
      inner = show ? <Photo img={shot.img} a={[0.5, 0.5, 2.2]} b={[0.5, 0.5, 2.6]} p={p} look="bw" blur={5} bright={[2.2, 2.2]} /> : <div style={{position: 'absolute', inset: 0, background: '#fdfcff'}} />;
      break;
    }
    case 'tiled': inner = <Tiled img={shot.img} p={p} />; break;
    case 'gfx':
      switch (shot.name) {
        case 'blob': inner = <Blob p={p} />; break;
        case 'scroll': inner = <Scroll p={p} />; break;
        case 'bars': inner = <Bars p={p} />; break;
        case 'streak': inner = <Streak p={p} />; break;
        case 'readout': inner = <Readout />; break;
        case 'pastel': inner = <Pastel p={p} />; break;
        case 'forest': inner = <Forest p={p} />; break;
        case 'ring': inner = <Ring p={p} />; break;
        case 'iris': inner = <Iris p={p} />; break;
        case 'lights': inner = <Lights p={p} />; break;
        case 'smoke': inner = <Smoke f={f} />; break;
      }
      break;
  }
  return <div style={{position: 'absolute', inset: 0, filter: neg ? 'invert(1)' : undefined}}>{inner}</div>;
};

/* ------------------------------------------------------------ captions in the band */
const cap: React.CSSProperties = {position: 'absolute', fontFamily: SANS, fontWeight: 700, fontSize: 34, color: '#fff', textShadow: '0 2px 7px rgba(0,0,0,0.55)', whiteSpace: 'nowrap', lineHeight: 1};

const TEAL = '#35d6c8', ORANGE = '#ff7a2b', CREAM = '#f6ecd9';
const WORD_COLOR: Record<string, string> = {ACTIVE: TEAL, 'NOTHING?': ORANGE, RECORD: CREAM};
const bz: React.CSSProperties = {position: 'absolute', fontFamily: BEBAS, whiteSpace: 'nowrap', lineHeight: 1, letterSpacing: 2};

/* big captions in the open space under the footage: legible on pure black, in Bebas Neue */
const Captions: React.FC<{t: number; f: number}> = ({t, f}) => {
  const ph = PHRASES.find((x) => t >= x.start && t < x.end);
  const kwShow = t >= KEYWORD.t && f < 224;
  const single = f >= 224 && f < 232;
  let minX = 9999, minY = 9999;
  ph?.lines.forEach((l) => { minX = Math.min(minX, l.x); minY = Math.min(minY, l.y); });
  return (
    <>
      {ph && ph.lines.map((ln, i) => {
        const vis = ln.words.filter((w) => t >= w.t);
        if (!vis.length) return null;
        const first = ln.words[0].t;
        const pop = interpolate(t, [first, first + 0.07], [0, 1], clampX);
        return (
          <div key={i} style={{...bz, left: 56 + (ln.x - minX) * 1.2, top: 735 + (ln.y - minY) * 2.2 - (ln.big ? 40 : 0), fontSize: ln.big ? 150 : 84, opacity: pop, transform: `translateY(${(1 - pop) * 14}px)`}}>
            {vis.map((w, k) => <span key={k} style={{color: WORD_COLOR[w.txt] ?? CREAM, marginRight: 18}}>{w.txt}</span>)}
          </div>
        );
      })}
      {kwShow && (
        <>
          <div style={{...bz, left: 60, top: 800, fontSize: 168, color: ORANGE, opacity: f >= 216 ? 0.9 : 0}}>{KEYWORD.txt}</div>
          <div style={{...bz, left: f >= 216 ? 54 : 60, top: 800, fontSize: 168, color: TEAL}}>{KEYWORD.txt}</div>
        </>
      )}
      {single && <div style={{...bz, left: 60, top: 800, fontSize: 168, color: ORANGE}}>{KEYWORD.txt}</div>}
      {STATS.filter((x) => f >= x.s && f <= x.e).map((x, i) => (
        <div key={i} style={{...bz, left: 56, top: 735, fontSize: 120, lineHeight: 1.02}}>
          {x.lines.map((l, k) => <div key={k} style={{color: k === 0 ? ORANGE : CREAM}}>{l}</div>)}
        </div>
      ))}
    </>
  );
};

/* the mirrored red glyph and cyan stroke that sit on the footage */
const BandGlyph: React.FC<{f: number}> = ({f}) => (
  <>
    {f >= 289 && f <= 303 && (
      <div style={{position: 'absolute', left: 150, top: 120, fontFamily: BEBAS, fontSize: 200, color: ORANGE, opacity: 0.95, transform: f < 298 ? 'scaleX(-1)' : 'none', lineHeight: 1}}>85%</div>
    )}
    {f >= 289 && f <= 297 && (
      <div style={{position: 'absolute', left: 250, top: 150, width: 150, height: 24, background: TEAL, opacity: 0.85, transform: `rotate(-14deg) scaleX(${Math.min(1, (f - 289) / 6)})`, transformOrigin: 'left center'}} />
    )}
  </>
);

/* ------------------------------------------------------------ timeline panel */
const SHOT_CLIP = (sh: Shot) => (sh.t === 'gfx' || sh.t === 'tiled' ? '#8fd11d' : sh.t === 'white' || sh.t === 'flash' ? '#9ab6c8' : '#3c83b3');
const Wave: React.FC<{x: number; y: number; w: number; h: number; from: number; to: number}> = ({x, y, w, h, from, to}) => {
  const env = audio.envelope as number[];
  const pts: string[] = [];
  const n = Math.floor(w / 1.2);
  for (let i = 0; i < n; i++) {
    const sec = from + (i / n) * (to - from);
    const v = env[Math.min(env.length - 1, Math.floor(sec / 0.05))] ?? 0;
    const a = Math.min(h / 2 - 1, v * h * 1.2);
    pts.push(`M${(x + i * 1.2).toFixed(1)} ${(y + h / 2 - a).toFixed(1)}V${(y + h / 2 + a).toFixed(1)}`);
  }
  return <path d={pts.join('')} stroke="#d4f7e1" strokeWidth={0.9} opacity={0.9} />;
};

const Timeline: React.FC<{f: number}> = ({f}) => {
  const px = 32 + 1.2155 * (f - 1);
  const clips: React.ReactNode[] = [];
  SHOTS.forEach((sh, i) => {
    const x = tx(frameToSec(sh.s)), w = Math.max(1.4, (sh.e - sh.s + 1) / 30 * TL.pxPerSec - 0.8);
    clips.push(<rect key={'v' + i} x={x} y={897} width={w} height={15} fill={SHOT_CLIP(sh)} stroke="#10161b" strokeWidth={0.4} />);
  });
  // text clips: one per caption word, stacked up the staircase per phrase
  const textClips: React.ReactNode[] = [];
  PHRASES.forEach((ph, pi) => {
    let row = 0;
    ph.lines.forEach((ln) => ln.words.forEach((w) => {
      const x = tx(w.t), width = Math.max(18, (ph.end - w.t) * TL.pxPerSec);
      textClips.push(
        <g key={`${pi}-${row}`}>
          <rect x={x} y={874 - row * 16.5} width={Math.min(width, 72)} height={14} fill="#cdbfa3" stroke="#6f6550" strokeWidth={0.4} />
          <text x={x + 3} y={884 - row * 16.5} fontSize={7} fill="#3b3426" fontFamily={MONO}>Text - {w.txt.slice(0, 7)}</text>
        </g>,
      );
      row += 1;
    }));
  });
  return (
    <>
      <div style={{position: 'absolute', left: TL.x0, top: TL.y0 + 2, width: TL.w, height: TL.h - 2, background: '#2a2b2f', borderRadius: 4, border: '1px solid #000'}} />
      <svg width={720} height={1280} style={{position: 'absolute', left: 0, top: 0}}>
        {[0, 4, 8, 12, 16].map((s) => (
          <g key={s}>
            <line x1={tx(s)} y1={716} x2={tx(s)} y2={724} stroke="#8d9299" strokeWidth={0.6} />
            <text x={tx(s) + 3} y={724} fontSize={6.5} fill="#9aa0a8" fontFamily={MONO}>{`01:00:${String(s).padStart(2, '0')}:00`}</text>
          </g>
        ))}
        <rect x={TL.x0 + 1} y={912} width={TL.w - 2} height={1} fill="#3a3b40" />
        {[941, 958, 975, 992, 1009].map((y, i) => <g key={i}><line x1={TL.x0 + 1} x2={TL.x0 + TL.w - 1} y1={y} y2={y} stroke="#25262a" strokeWidth={0.6} /><text x={14} y={y + 12} fontSize={6} fill="#aab0b8" fontFamily={MONO}>2.0</text></g>)}
        {clips}
        <rect x={tx(0)} y={882} width={82} height={14} fill="#237a95" stroke="#8fd0e4" strokeWidth={0.5} />
        <text x={tx(0) + 4} y={892} fontSize={6.5} fill="#e8f6fb" fontFamily={MONO}>Adjustment Clip</text>
        <rect x={tx(3.1)} y={884} width={42} height={12} fill="#237a95" stroke="#8fd0e4" strokeWidth={0.5} />
        {textClips}
        {/* narration track with the real waveform of the mix */}
        <rect x={tx(0)} y={918} width={tx(8.6) - tx(0)} height={21} fill="#2f9e63" stroke="#1b6b42" strokeWidth={0.5} />
        <rect x={tx(8.6)} y={918} width={tx(17.4) - tx(8.6)} height={21} fill="#2f9e63" stroke="#1b6b42" strokeWidth={0.5} />
        <Wave x={tx(0)} y={919} w={tx(17.4) - tx(0)} h={19} from={0} to={17.4} />
        <text x={tx(0) + 3} y={936} fontSize={6.5} fill="#e8fff2" fontFamily={MONO}>Narration_Mix_v7.wav</text>
        {SFX.map((s, i) => (
          <g key={'s' + i}>
            <rect x={tx(s.s)} y={941 + s.row * 17} width={(s.e - s.s) * TL.pxPerSec} height={15} fill="#2a9a5a" stroke="#176c3c" strokeWidth={0.5} />
            <text x={tx(s.s) + 3} y={951 + s.row * 17} fontSize={6.2} fill="#e8fff2" fontFamily={MONO}>{s.label.slice(0, Math.floor((s.e - s.s) * 7.5))}</text>
          </g>
        ))}
        {BOXES.map((b, i) => <rect key={'b' + i} x={b.x} y={b.y} width={b.w} height={b.h} fill="none" stroke="#fff" strokeWidth={1.4} />)}
        {/* playhead */}
        <line x1={px} y1={716} x2={px} y2={1029} stroke="#ef2f3c" strokeWidth={1.4} />
        <path d={`M${px - 4.5} 712 H${px + 4.5} L${px} 720 Z`} fill="#ef2f3c" />
      </svg>
    </>
  );
};

/* hand-drawn notes and arrows */
const arrowHead = (a: Arrow) => {
  const ang = Math.atan2(a.y2 - a.cy, a.x2 - a.cx);
  const L = 8;
  const p = (da: number) => `${a.x2 - Math.cos(ang + da) * L},${a.y2 - Math.sin(ang + da) * L}`;
  return `M${p(0.5)} L${a.x2},${a.y2} L${p(-0.5)}`;
};
const Annotations: React.FC = () => (
  <>
    <svg width={720} height={1280} style={{position: 'absolute', left: 0, top: 0}}>
      {ARROWS.map((a, i) => (
        <g key={i} stroke={a.c ?? '#fff'} strokeWidth={a.w ?? 2.2} fill="none" strokeLinecap="round" strokeLinejoin="round">
          <path d={`M${a.x1},${a.y1} Q${a.cx},${a.cy} ${a.x2},${a.y2}`} />
          <path d={arrowHead(a)} />
        </g>
      ))}
    </svg>
    {NOTES.map((n, i) => (
      <div key={i} style={{position: 'absolute', left: n.x - 60, width: 120, top: n.y - (n.txt.length * 17) / 2 - 3, textAlign: 'center', fontFamily: HAND, fontSize: n.size ?? 15.5, lineHeight: 1.08, color: n.c ?? '#fff', letterSpacing: 0.3, WebkitTextStroke: `0.7px ${n.c ?? '#fff'}`}}>
        {n.txt.map((l, k) => <div key={k}>{l}</div>)}
      </div>
    ))}
  </>
);

/* ------------------------------------------------------------ the reel */
export const Reel: React.FC = () => {
  const frame = useCurrentFrame();
  const f = frame + 1;
  const t = frame / 30;
  const shot = SHOTS.find((x) => f >= x.s && f <= x.e) ?? SHOTS[SHOTS.length - 1];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile('reel_audio.mp3')} />
      <div style={{...bz, left: 56, top: 120, fontSize: 40, letterSpacing: 7, color: TEAL}}>SIGNAL <span style={{color: CREAM}}>VS</span> <span style={{color: ORANGE}}>RECORD</span></div>
      <div style={{position: 'absolute', left: 0, top: 262, width: BAND.w, height: BAND.h, overflow: 'hidden', background: '#000'}}>
        <ShotView shot={shot} f={f} />
        <BandGlyph f={f} />
      </div>
      <Captions t={t} f={f} />
      <div style={{position: 'absolute', left: 0, top: 1250, height: 5, width: (f / TOTAL) * BAND.w, background: ORANGE}} />
    </AbsoluteFill>
  );
};
