import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {color as C, font, shape} from './theme';
import {FPS, breath, n, ramp, roughRect, sp, LIGHT} from './alive';
import {StarScene2} from './StarScene2';
import timeline from './data/timeline.json';

// Animatic: real temp narration + timing, placeholder visuals in the locked style.
// Purpose: judge pacing, beat density, and where visuals must land, before building final scenes.
type Ev = {kind: string; beat: number; start: number; end?: number; text?: string; cue?: string; title?: string; idx?: number};
const EV = timeline.events as Ev[];
export const ANIMATIC_FRAMES = Math.ceil((timeline.duration + 1.5) * FPS);

const STEPS = ['Business process', 'Grain', 'Dimensions', 'Facts'];
const stepFor = (beat: number) => (beat === 5 ? 0 : beat === 6 ? 1 : beat === 7 ? 2 : beat === 8 ? 3 : beat >= 9 && beat <= 11 ? 4 : beat === 13 ? 4 : -1);
const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

const Card: React.FC<{x: number; y: number; w: number; h: number; id: string; f: number; head: string; label: string; enter: number; children?: React.ReactNode}> =
({x, y, w, h, id, f, head, label, enter, children}) => {
  const s = sp(f, enter, LIGHT), b = breath(f, id.length, id);
  const lift = (1 - Math.min(s, 1)) * 30, sh = shape.shadowOffset + 1.5 * b;
  const r = shape.radius, ink = 1.1;
  return (
    <g opacity={Math.min(1, s * 2)} transform={`translate(0 ${lift - b})`}>
      <path d={roughRect(x + sh, y + sh, w, h, [r, r, r, r], id + 's', f, ink)} fill={C.ink} />
      <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill={C.card} />
      <clipPath id={`c-${id}`}><path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} /></clipPath>
      <rect x={x - 5} y={y - 5} width={w + 10} height={66} fill={head} clipPath={`url(#c-${id})`} />
      <line x1={x} y1={y + 61} x2={x + w} y2={y + 61} stroke={C.ink} strokeWidth={shape.stroke} clipPath={`url(#c-${id})`} />
      <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill="none" stroke={C.ink} strokeWidth={shape.stroke} />
      <text x={x + 28} y={y + 42} fontFamily={font.mono} fontWeight={700} fontSize={26} fill={C.ink}>{label}</text>
      {children}
    </g>);
};

// naive word wrap for SVG text
const wrap = (t: string, max: number) => t.split(' ').reduce<string[]>((ls, w) => {
  const last = ls[ls.length - 1];
  if (last && (last + ' ' + w).length <= max) ls[ls.length - 1] = last + ' ' + w; else ls.push(w);
  return ls;
}, []);

export const Animatic: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const past = EV.filter(e => e.start <= t);
  const beatEv = [...past].reverse().find(e => e.kind === 'beat') ?? EV[0];
  const line = [...past].reverse().find(e => e.kind === 'line' && (e.end ?? 0) >= t - 0.25);
  const cue = [...past].reverse().find(e => (e.kind === 'visual' || e.kind === 'code') && e.beat === beatEv.beat);
  const pause = past.find(e => e.kind === 'pause' && t <= (e.end ?? 0));
  const beat4 = EV.find(e => e.kind === 'beat' && e.beat === 4)!;
  const inStar = t >= beat4.start + 2.5 && t < beat4.start + 2.5 + 15;
  const step = stepFor(beatEv.beat);
  const cueEnter = cue ? Math.round(cue.start * FPS) : 0;

  return (
    <AbsoluteFill style={{background: C.paper}}>
      <Audio src={staticFile('narration.wav')} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <circle cx={960 + n('lx', t * 0.04) * 420} cy={480 + n('ly', t * 0.04) * 220} r={900} fill="url(#light)" />
        <defs><radialGradient id="light"><stop offset="0%" stopColor="#FFF6DF" stopOpacity={0.55} /><stop offset="100%" stopColor="#FFF6DF" stopOpacity={0} /></radialGradient></defs>

        {/* roadmap path (advance organizer / progress marker) */}
        {STEPS.map((s, i) => {
          const done = step > i || (step === 4), active = step === i;
          const x = 360 + i * 330, y = 70;
          return <g key={s}>
            {i > 0 && <line x1={x - 250} y1={y} x2={x - 40} y2={y} stroke={C.key} strokeWidth={4} strokeDasharray={done || active ? undefined : '8 10'} />}
            <circle cx={x} cy={y} r={active ? 26 + 2 * breath(f, i, 's' + i) : 22} fill={active ? C.factFill : done ? C.dimFill : C.card} stroke={C.ink} strokeWidth={4} />
            <text x={x} y={y + 9} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={24} fill={C.ink}>{done && !active ? '✓' : i + 1}</text>
            <text x={x} y={y + 58} textAnchor="middle" fontFamily={font.sans} fontSize={22} fill={active ? C.ink : C.muted}>{s}</text>
          </g>;
        })}

        {/* placeholder for the beat's current visual / code cue */}
        {!inStar && cue && !pause && (
          <Card key={cueEnter} x={260} y={190} w={1400} h={500} id={'cue' + cueEnter} f={f} enter={cueEnter}
            head={cue.kind === 'code' ? '#EFE6D3' : C.dimFill} label={cue.kind === 'code' ? 'CODE (typed in DuckDB)' : 'VISUAL'}>
            {wrap(cue.cue ?? '', 52).map((l, i) => (
              <text key={i} x={300} y={330 + i * 62} fontFamily={cue.kind === 'code' ? font.mono : font.sans} fontSize={44} fill={C.ink}>{l}</text>))}
          </Card>)}
        {pause && (
          <Card key={'p' + pause.start} x={460} y={260} w={1000} h={360} id={'pause' + pause.start} f={f} enter={Math.round(pause.start * FPS)} head={C.factFill} label="PAUSE AND PREDICT">
            <text x={960} y={480} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={64} fill={C.ink}>
              {Math.max(1, Math.ceil((pause.end ?? 0) - t))}</text>
          </Card>)}

        {/* beat label + timer */}
        <text x={60} y={1035} fontFamily={font.mono} fontSize={22} fill={C.muted}>ANIMATIC · Beat {beatEv.beat} · {beatEv.title}</text>
        <text x={1860} y={1035} textAnchor="end" fontFamily={font.mono} fontSize={22} fill={C.muted}>{mmss(t)}</text>

        {/* subtitle of the current narration line */}
        {line && wrap(line.text ?? '', 70).map((l, i, a) => (
          <text key={i} x={960} y={900 - (a.length - 1 - i) * 46} textAnchor="middle" fontFamily={font.sans} fontSize={36} fill={C.ink}
            opacity={ramp(f, Math.round(line.start * FPS), 4)}>{l}</text>))}
      </svg>
      <Sequence from={Math.round((beat4.start + 2.5) * FPS)} durationInFrames={15 * FPS}>
        <StarScene2 />
      </Sequence>
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        <img src={staticFile('grain.png')} style={{width: '100%', height: '100%', opacity: 0.08, mixBlendMode: 'multiply'}} />
      </AbsoluteFill>
    </AbsoluteFill>);
};
