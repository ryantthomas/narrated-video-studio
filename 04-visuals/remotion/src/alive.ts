// "Alive" motion toolkit: the reusable life layer for every scene.
// Built on Disney's 12 principles (Thomas & Johnston, 1981); see 01-plan/elements.md #14.
// Ambient amplitude is always scaled by an attention envelope so life never competes with teaching.
import {noise2D} from '@remotion/noise';
import {spring, interpolate, Easing, useCurrentFrame, useVideoConfig} from 'remotion';

export const FPS = 30;
/** Organic noise in [-1, 1], two octaves so it never reads as a sine loop. (#4 straight-ahead secondary) */
export const n = (seed: string, t: number) => 0.7 * noise2D(seed, t, 0) + 0.3 * noise2D(seed + '~', t * 2.3, 7);

/** Weighted landing springs. (#6 slow in/out, #9 timing: heavy vs light objects) */
// Slow, flowing (user: 'like breath and blowing in the wind'): softer springs, gentle settle.
export const HEAVY = {damping: 14, stiffness: 60, mass: 1.6};
export const LIGHT = {damping: 14, stiffness: 95, mass: 1.0};
export const SOFT = {damping: 16, stiffness: 120, mass: 1};
export const sp = (f: number, at: number, cfg = SOFT) => (f < at ? 0 : spring({frame: f - at, fps: FPS, config: cfg}));

/** Eased 0..1 ramp for non-physical fades. */
export const ramp = (f: number, a: number, dur: number) =>
  interpolate(f, [a, a + dur], [0, 1], {easing: Easing.bezier(0.45, 0, 0.25, 1), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

/** Breathing idle, ~5.5 s period (calm resting breath), slightly irregular. (#8 secondary action) */
export const breath = (f: number, phase: number, seed: string) =>
  Math.sin((2 * Math.PI * f) / (FPS * 5.5) + phase) * (0.85 + 0.15 * n(seed + 'b', f / FPS / 4));

/** One coherent breeze for the whole scene + small per-object variation. (#8) */
export const wind = (f: number, seed: string) => 0.75 * n('wind', (f / FPS) * 0.08) + 0.25 * n(seed + 'w', (f / FPS) * 0.18);

/** Decaying wobble after a line snaps on. (#5 follow-through) */
export const twang = (f: number, at: number) => (f < at ? 0 : Math.sin((f - at) * 0.45) * Math.exp(-(f - at) / 16));

/** Volume-preserving squash from spring overshoot. (#1 squash & stretch, #11 solid drawing) */
export const squash = (s: number, k: number) => {
  const sx = 1 + Math.max(0, s - 1) * k;
  return {sx, sy: 1 / sx};
};

/** Re-randomize ink outlines on fours (~7.5 fps), the classic hand-drawn cadence. */
export const boilSeed = (f: number) => Math.floor(f / 4);

/** Vector-native line boil: rounded rect whose outline jitters along its normals.
 *  Smooth by construction: dense sampling, full 90° corner arcs, and jitter driven by noise over
 *  perimeter distance (neighbors move together -> no kinks/angles). Re-seeded on fours.
 *  radii = [tl, tr, br, bl]; amp in px (0 = perfectly clean). */
export const roughRect = (x: number, y: number, w: number, h: number, radii: [number, number, number, number],
                          seed: string, f: number, amp: number) => {
  const [tl, tr, br, bl] = radii, pts: [number, number, number, number, number][] = []; // x, y, nx, ny, s
  let s = 0, last: [number, number] | null = null;
  const push = (px: number, py: number, nx: number, ny: number) => {
    if (last) s += Math.hypot(px - last[0], py - last[1]);
    pts.push([px, py, nx, ny, s]); last = [px, py];
  };
  const edge = (x0: number, y0: number, x1: number, y1: number, nx: number, ny: number) => {
    const k = Math.max(1, Math.round(Math.hypot(x1 - x0, y1 - y0) / 24));
    for (let i = 0; i < k; i++) push(x0 + ((x1 - x0) * i) / k, y0 + ((y1 - y0) * i) / k, nx, ny);
  };
  const arc = (cx: number, cy: number, r: number, a0: number) => {
    if (r <= 0) return push(cx, cy, Math.cos(a0 + Math.PI / 4), Math.sin(a0 + Math.PI / 4));
    for (let i = 0; i < 8; i++) { const a = a0 + (i * Math.PI) / 16; push(cx + r * Math.cos(a), cy + r * Math.sin(a), Math.cos(a), Math.sin(a)); }
  };
  arc(x + tl, y + tl, tl, Math.PI);            edge(x + tl, y, x + w - tr, y, 0, -1);
  arc(x + w - tr, y + tr, tr, -Math.PI / 2);   edge(x + w, y + tr, x + w, y + h - br, 1, 0);
  arc(x + w - br, y + h - br, br, 0);          edge(x + w - br, y + h, x + bl, y + h, 0, 1);
  arc(x + bl, y + h - bl, bl, Math.PI / 2);    edge(x, y + h - bl, x, y + tl, -1, 0);
  const total = s + Math.hypot(pts[0][0] - last![0], pts[0][1] - last![1]);
  const flow = (f / FPS) * 0.12;  // continuous: the ink drifts like cloth, never jitters
  // periodic noise around the loop (sample on a circle) so the seam is seamless too
  const P = pts.map(([px, py, nx, ny, si]) => {
    const a = (2 * Math.PI * si) / total, R = total / (2 * Math.PI) / 70;   // ~70px wavelength
    const d = amp * noise2D(seed, R * Math.cos(a), R * Math.sin(a) + flow);
    return [px + nx * d, py + ny * d];
  });
  const N = P.length; let d = `M${P[0][0].toFixed(2)} ${P[0][1].toFixed(2)}`;
  for (let i = 0; i < N; i++) {
    const p0 = P[(i - 1 + N) % N], p1 = P[i], p2 = P[(i + 1) % N], p3 = P[(i + 2) % N];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(2)} ${c1[1].toFixed(2)} ${c2[0].toFixed(2)} ${c2[1].toFixed(2)} ${p2[0].toFixed(2)} ${p2[1].toFixed(2)}`;
  }
  return d + 'Z';
};

/** Impact punch (game "hit" feedback): sharp rise, quick decay. Sum over impact frames. */
export const punch = (f: number, hits: number[]) => hits.reduce((acc, h) => acc + (f < h ? 0 : Math.exp(-(f - h) / 5) * Math.min(1, (f - h + 1) / 2)), 0);

/** Slow camera drift for parallax; multiply by layer depth (far < 1 < near). */
export const cam = (f: number) => [n('camx', (f / FPS) * 0.03) * 16, n('camy', (f / FPS) * 0.03) * 10];

/** Frame number in 30-fps units regardless of the composition's fps, so a 15-fps DRAFT plays the exact same timing. */
export const useFrame30 = () => { const f = useCurrentFrame(); const {fps} = useVideoConfig(); return (f * FPS) / fps; };
