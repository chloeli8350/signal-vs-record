/* Edit decision data for the 9:16 "edit breakdown" reel about the paper.
   Frame numbers are 1-based (f = frame + 1) so they line up with the measurements taken from the reference reel. */
import words from './words.json';

export type Look = 'bw' | 'bwd' | 'warm' | 'blue' | 'frost' | 'color' | 'dark' | 'red';
export type Shot =
  | {s: number; e: number; t: 'photo'; img: string; a: [number, number, number]; b: [number, number, number]; look: Look; blur?: number; zb?: number; neg?: number[]; strobe?: boolean; bright?: [number, number]; overlay?: 'boxes'}
  | {s: number; e: number; t: 'gfx'; name: string; neg?: number[]; strobe?: boolean}
  | {s: number; e: number; t: 'silh'; img: string; neg?: number[]}
  | {s: number; e: number; t: 'white'}
  | {s: number; e: number; t: 'flash'; img: string}
  | {s: number; e: number; t: 'black'}
  | {s: number; e: number; t: 'tiled'; img: string};

export const TOTAL = 524;

export const SHOTS: Shot[] = [
  {s: 1, e: 14, t: 'photo', img: 'plate', a: [0.62, 0.58, 3.0], b: [0.62, 0.58, 3.5], look: 'bw', neg: [1, 7]},
  {s: 15, e: 23, t: 'silh', img: 'plate', neg: [16, 18, 20, 22]},
  {s: 24, e: 33, t: 'photo', img: 'library', a: [0.65, 0.42, 2.2], b: [0.62, 0.4, 2.7], look: 'bw', blur: 1.5},
  {s: 34, e: 44, t: 'photo', img: 'keyboard', a: [0.55, 0.5, 1.5], b: [0.5, 0.5, 1.9], look: 'bwd'},
  {s: 45, e: 51, t: 'photo', img: 'plate', a: [0.3, 0.4, 2.2], b: [0.3, 0.4, 2.5], look: 'bw', strobe: true},
  {s: 52, e: 55, t: 'photo', img: 'pipette', a: [0.3, 0.52, 3.0], b: [0.3, 0.52, 3.4], look: 'bwd'},
  {s: 56, e: 64, t: 'photo', img: 'aisle', a: [0.27, 0.62, 3.4], b: [0.27, 0.62, 3.9], look: 'bw'},
  {s: 65, e: 83, t: 'photo', img: 'keyboard', a: [0.45, 0.45, 2.4], b: [0.52, 0.5, 3.0], look: 'bw'},
  {s: 84, e: 86, t: 'photo', img: 'plate', a: [0.5, 0.58, 4.0], b: [0.5, 0.58, 4.2], look: 'bwd'},
  {s: 87, e: 128, t: 'photo', img: 'pipette', a: [0.4, 0.3, 3.4], b: [0.42, 0.34, 3.9], look: 'bwd'},
  {s: 129, e: 131, t: 'white'},
  {s: 132, e: 146, t: 'photo', img: 'keyboard', a: [0.3, 0.55, 1.7], b: [0.34, 0.6, 2.0], look: 'dark', bright: [0.35, 1.0]},
  {s: 147, e: 158, t: 'photo', img: 'keyboard', a: [0.4, 0.5, 2.0], b: [0.44, 0.5, 2.2], look: 'bw'},
  {s: 159, e: 181, t: 'photo', img: 'aisle', a: [0.58, 0.52, 1.5], b: [0.55, 0.5, 1.7], look: 'warm'},
  {s: 182, e: 193, t: 'photo', img: 'aisle', a: [0.55, 0.5, 1.7], b: [0.52, 0.5, 1.8], look: 'blue'},
  {s: 194, e: 205, t: 'photo', img: 'aisle', a: [0.52, 0.5, 1.8], b: [0.5, 0.5, 1.9], look: 'frost'},
  {s: 206, e: 223, t: 'gfx', name: 'blob', neg: [218, 219, 220, 221, 222, 223]},
  {s: 224, e: 224, t: 'black'},
  {s: 225, e: 237, t: 'gfx', name: 'scroll'},
  {s: 238, e: 241, t: 'gfx', name: 'bars'},
  {s: 242, e: 247, t: 'gfx', name: 'streak'},
  {s: 248, e: 252, t: 'photo', img: 'plate', a: [0.55, 0.55, 6], b: [0.55, 0.55, 6.6], look: 'bw'},
  {s: 253, e: 258, t: 'gfx', name: 'readout', strobe: true},
  {s: 259, e: 262, t: 'gfx', name: 'pastel'},
  {s: 263, e: 272, t: 'gfx', name: 'forest'},
  {s: 273, e: 276, t: 'gfx', name: 'ring'},
  {s: 277, e: 288, t: 'gfx', name: 'iris'},
  {s: 289, e: 303, t: 'photo', img: 'cdc', a: [0.5, 0.52, 1.15], b: [0.5, 0.52, 1.3], look: 'bw'},
  {s: 304, e: 315, t: 'flash', img: 'keyboard'},
  {s: 316, e: 321, t: 'photo', img: 'keyboard', a: [0.6, 0.4, 2.5], b: [0.6, 0.4, 2.9], look: 'red', zb: 1.2},
  {s: 322, e: 329, t: 'photo', img: 'keyboard', a: [0.62, 0.42, 2.4], b: [0.62, 0.42, 2.7], look: 'red'},
  {s: 330, e: 335, t: 'photo', img: 'keyboard', a: [0.45, 0.45, 2.2], b: [0.45, 0.45, 2.5], look: 'bw'},
  {s: 336, e: 345, t: 'photo', img: 'pipette', a: [0.3, 0.52, 3.2], b: [0.3, 0.52, 3.5], look: 'warm'},
  {s: 346, e: 349, t: 'white'},
  {s: 350, e: 358, t: 'gfx', name: 'lights'},
  {s: 359, e: 365, t: 'gfx', name: 'smoke', strobe: true},
  {s: 366, e: 382, t: 'flash', img: 'library'},
  {s: 383, e: 389, t: 'photo', img: 'aisle', a: [0.5, 0.5, 1.6], b: [0.5, 0.5, 1.8], look: 'warm', blur: 3},
  {s: 390, e: 401, t: 'photo', img: 'aisle', a: [0.4, 0.5, 1.8], b: [0.7, 0.5, 2.2], look: 'blue', blur: 10, zb: 0.8},
  {s: 402, e: 417, t: 'photo', img: 'library', a: [0.5, 0.45, 2.4], b: [0.5, 0.45, 2.8], look: 'bw', bright: [1.5, 1.0]},
  {s: 418, e: 441, t: 'photo', img: 'plate', a: [0.4, 0.45, 2.0], b: [0.4, 0.45, 2.7], look: 'bwd'},
  {s: 442, e: 459, t: 'photo', img: 'keyboard', a: [0.3, 0.55, 1.8], b: [0.32, 0.55, 2.2], look: 'bw', overlay: 'boxes'},
  {s: 460, e: 476, t: 'tiled', img: 'keyboard'},
  {s: 477, e: 524, t: 'photo', img: 'cdc', a: [0.52, 0.52, 1.25], b: [0.52, 0.52, 1.5], look: 'bw'},
];

/* narration word times (from the speech recogniser), in seconds */
const W = words as [string, number][];
const wt = (i: number) => W[i][1] + 0.15; // captions land a beat after the word starts, as in the reference

export type CapWord = {txt: string; t: number};
export type CapLine = {x: number; y: number; words: CapWord[]; big?: boolean; color?: string};
export type Phrase = {start: number; end: number; lines: CapLine[]};

export const PHRASES: Phrase[] = [
  {
    start: wt(0), end: wt(6),
    lines: [
      {x: 299, y: 333, words: [{txt: 'WHAT', t: wt(0)}]},
      {x: 358, y: 370, words: [{txt: 'IF', t: wt(1)}]},
      {x: 386, y: 409, words: [{txt: 'THE', t: wt(2)}, {txt: 'LAB', t: wt(3)}]},
      {x: 317, y: 448, words: [{txt: 'SAYS', t: wt(4)}]},
      {x: 389, y: 483, words: [{txt: 'ACTIVE', t: wt(5)}]},
    ],
  },
  {
    start: wt(6), end: wt(11),
    lines: [
      {x: 188, y: 329, words: [{txt: 'BUT', t: wt(6)}]},
      {x: 187, y: 368, words: [{txt: 'THE', t: wt(7)}, {txt: 'RECORD', t: wt(8)}, {txt: 'SAYS', t: wt(9)}]},
      {x: 188, y: 408, big: true, color: '#8c0b10', words: [{txt: 'NOTHING?', t: wt(10)}]},
    ],
  },
  {
    start: wt(11), end: wt(16),
    lines: [
      {x: 138, y: 486, words: [{txt: 'THAT', t: wt(11)}]},
      {x: 164, y: 448, words: [{txt: "DOESN'T", t: wt(12)}]},
      {x: 242, y: 413, words: [{txt: 'EVEN', t: wt(13)}, {txt: 'ENTER', t: wt(14)}]},
      {x: 442, y: 379, words: [{txt: 'THE', t: wt(15)}]},
    ],
  },
];
export const KEYWORD = {txt: 'LITERATURE', t: wt(16)};

/* short stat flashes, in the same caption style, so the montage carries the paper's numbers */
export const STATS: {s: number; e: number; x: number; y: number; lines: string[]; red?: boolean}[] = [
  {s: 226, e: 237, x: 176, y: 372, lines: ['523 CHEMICALS', '292 ASSAYS']},
  {s: 264, e: 272, x: 150, y: 420, lines: ['ODDS RATIO', 'LITERATURE 3.19', 'GENE ACTIVITY 1.10']},
  {s: 281, e: 288, x: 260, y: 560, lines: ['KAPPA 0.10']},
  {s: 443, e: 459, x: 210, y: 330, lines: ['6 OF 104', 'VS 0 OF 350']},
];

/* ---------------- timeline panel ---------------- */
export const TL = {x0: 10, y0: 710, w: 699, h: 322, t0: 33, pxPerSec: 36.5};
export const tx = (sec: number) => TL.t0 + sec * TL.pxPerSec;
export const frameToSec = (f: number) => (f - 1) / 30;

export type Sfx = {s: number; e: number; row: number; label: string};
export const SFX: Sfx[] = [
  {s: 3.84, e: 7.45, row: 0, label: 'Riser_Flicker.wav'},
  {s: 7.5, e: 8.9, row: 0, label: 'Impact_Boom.wav'},
  {s: 7.2, e: 8.96, row: 2, label: 'Whoosh_Charge.wav'},
  {s: 6.75, e: 7.4, row: 3, label: 'Tremolo.wav'},
  {s: 9.2, e: 9.6, row: 0, label: 'Click.wav'},
  {s: 10.1, e: 10.9, row: 0, label: 'Whoosh.wav'},
  {s: 10.9, e: 13.0, row: 2, label: 'Whoosh_Long.wav'},
  {s: 12.4, e: 15.1, row: 0, label: 'Impact_Hit.wav'},
  {s: 12.0, e: 12.5, row: 3, label: 'Hiss.wav'},
  {s: 13.1, e: 13.6, row: 3, label: 'Click.wav'},
  {s: 13.5, e: 13.9, row: 2, label: 'Flick'},
  {s: 14.1, e: 14.5, row: 2, label: 'Flick'},
  {s: 14.9, e: 15.9, row: 2, label: 'Clicks.wav'},
];

export type Arrow = {x1: number; y1: number; cx: number; cy: number; x2: number; y2: number; c?: string; w?: number};
export type Note = {txt: string[]; x: number; y: number; c?: string; size?: number; align?: 'left' | 'center'};

export const NOTES: Note[] = [
  {txt: ['flash cuts'], x: 89, y: 806},
  {txt: ['b&w', 'colour'], x: 82, y: 846},
  {txt: ['text'], x: 133, y: 767},
  {txt: ['slow', 'zoom'], x: 136, y: 965},
  {txt: ['data', 'graphic'], x: 302, y: 800, c: '#8bd22a'},
  {txt: ['radial', 'blur +', 'match', 'cut'], x: 360, y: 790},
  {txt: ['text'], x: 408, y: 806},
  {txt: ['flash', 'cuts'], x: 460, y: 810},
  {txt: ['data', 'graphic'], x: 510, y: 828, c: '#8bd22a'},
  {txt: ['zoom', '+blur'], x: 528, y: 788},
  {txt: ['data', 'graphic'], x: 578, y: 832, c: '#8bd22a'},
  {txt: ['tiled', 'colour', '+zoom'], x: 634, y: 785},
  {txt: ['masking', 'flash'], x: 661, y: 842},
  {txt: ['riser'], x: 180, y: 985},
  {txt: ['charge'], x: 250, y: 978},
  {txt: ['whoosh'], x: 350, y: 1005},
  {txt: ['tremolo'], x: 231, y: 1021},
  {txt: ['clicks'], x: 411, y: 1000},
  {txt: ['hiss'], x: 441, y: 1021},
  {txt: ['whoosh'], x: 448, y: 951},
  {txt: ['impact'], x: 488, y: 977},
  {txt: ['page flick'], x: 556, y: 1003},
  {txt: ['click'], x: 535, y: 1022},
  {txt: ['clicks'], x: 612, y: 993},
];

export const ARROWS: Arrow[] = [
  {x1: 30, y1: 820, cx: 22, cy: 850, x2: 40, y2: 862},
  {x1: 108, y1: 852, cx: 120, cy: 868, x2: 112, y2: 888},
  {x1: 150, y1: 772, cx: 172, cy: 780, x2: 168, y2: 806},
  {x1: 118, y1: 948, cx: 120, cy: 912, x2: 146, y2: 905},
  {x1: 285, y1: 818, cx: 282, cy: 880, x2: 268, y2: 898, c: '#8bd22a', w: 4},
  {x1: 300, y1: 822, cx: 310, cy: 870, x2: 297, y2: 888, c: '#8bd22a', w: 4},
  {x1: 372, y1: 828, cx: 382, cy: 852, x2: 373, y2: 873},
  {x1: 410, y1: 812, cx: 396, cy: 830, x2: 394, y2: 866},
  {x1: 450, y1: 822, cx: 424, cy: 840, x2: 428, y2: 876},
  {x1: 500, y1: 838, cx: 452, cy: 860, x2: 455, y2: 902, c: '#8bd22a', w: 4},
  {x1: 548, y1: 798, cx: 540, cy: 830, x2: 513, y2: 858},
  {x1: 575, y1: 846, cx: 520, cy: 850, x2: 504, y2: 894, c: '#8bd22a', w: 4},
  {x1: 640, y1: 802, cx: 640, cy: 850, x2: 596, y2: 868},
  {x1: 650, y1: 856, cx: 640, cy: 864, x2: 622, y2: 874},
  {x1: 198, y1: 978, cx: 212, cy: 975, x2: 216, y2: 958},
  {x1: 282, y1: 975, cx: 300, cy: 968, x2: 302, y2: 952},
  {x1: 322, y1: 1002, cx: 310, cy: 995, x2: 313, y2: 984},
  {x1: 262, y1: 1017, cx: 276, cy: 1012, x2: 274, y2: 995},
  {x1: 405, y1: 996, cx: 380, cy: 985, x2: 362, y2: 958},
  {x1: 436, y1: 1014, cx: 456, cy: 1018, x2: 466, y2: 1010},
  {x1: 482, y1: 976, cx: 492, cy: 968, x2: 495, y2: 960},
  {x1: 540, y1: 998, cx: 524, cy: 992, x2: 521, y2: 976},
  {x1: 527, y1: 1020, cx: 510, cy: 1022, x2: 503, y2: 1012},
  {x1: 600, y1: 988, cx: 592, cy: 982, x2: 591, y2: 966},
  {x1: 624, y1: 988, cx: 626, cy: 975, x2: 622, y2: 964},
];

/* white outline boxes drawn around clusters on the timeline (frame coords) */
export const BOXES = [
  {x: 30, y: 864, w: 82, h: 14},
  {x: 30, y: 880, w: 82, h: 17},
  {x: 351, y: 876, w: 24, h: 24},
  {x: 393, y: 866, w: 134, h: 20},
  {x: 559, y: 866, w: 38, h: 20},
  {x: 607, y: 878, w: 54, h: 20},
  {x: 609, y: 938, w: 54, h: 25},
];
