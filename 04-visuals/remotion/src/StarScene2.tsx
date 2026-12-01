import React from 'react';
import {AbsoluteFill, interpolate, interpolateColors, staticFile, useCurrentFrame} from 'remotion';
import {color as C, font, shape} from './theme';
import {FPS, HEAVY, LIGHT, SOFT, breath, cam, n, punch, ramp, roughRect, sp, squash, twang, wind} from './alive';

// Motion test v2: Disney's 12 principles + flow into "code mode".
// Teaching motion is bold; ambient life is scaled by the attention envelope `amb`.
const HH = 76, RH = 50;
const T = {fact: 18, dims: [46, 54, 62, 70], lines: 108, lineGap: 12, lineDur: 16, caption: 168, settle: 185, morph: 300, type: 348, end: 450};
const TERM = {x: 210, y: 150, w: 1500, h: 760};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

type Col = {n: string; k?: boolean; m?: boolean};
type Spec = {id: string; x: number; y: number; title: string; icon: string; cols: Col[]; enter: number; from: [number, number]; rotIn: number; exit: [number, number]; fact?: boolean};
const DW = 400, FW = 400;
const DIMS: Spec[] = [
  {id: 'date', x: 150, y: 150, title: 'dim_date', icon: 'calendar', cols: [{n: 'date_key', k: true}, {n: 'month_name'}, {n: 'holiday_name'}], enter: T.dims[0], from: [-180, -150], rotIn: -5, exit: [-60, -30]},
  {id: 'cust', x: 1370, y: 150, title: 'dim_customer', icon: 'person', cols: [{n: 'customer_key', k: true}, {n: 'customer_city'}, {n: 'row_effective_date'}], enter: T.dims[1], from: [180, -150], rotIn: 5, exit: [60, -30]},
  {id: 'prod', x: 150, y: 640, title: 'dim_product', icon: 'bag', cols: [{n: 'product_key', k: true}, {n: 'product_name'}, {n: 'category_name'}], enter: T.dims[2], from: [-180, 150], rotIn: 4, exit: [-60, 30]},
  {id: 'store', x: 1370, y: 640, title: 'dim_store', icon: 'store', cols: [{n: 'store_key', k: true}, {n: 'store_city'}, {n: 'store_region'}], enter: T.dims[3], from: [180, 150], rotIn: -4, exit: [60, 30]},
];
const FACT: Spec = {id: 'fact', x: 760, y: 330, title: 'fact_sales', icon: 'receipt', fact: true, enter: T.fact, from: [0, -60], rotIn: -3, exit: [0, 0],
  cols: [{n: 'order_date_key', k: true}, {n: 'customer_key', k: true}, {n: 'product_key', k: true}, {n: 'store_key', k: true}, {n: 'quantity', m: true}, {n: 'net_amount', m: true}]};

const Icon: React.FC<{kind: string}> = ({kind}) => {
  const p = {fill: 'none', stroke: C.ink, strokeWidth: 2.2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const d: Record<string, React.ReactNode> = {
    calendar: <><rect x={3} y={5} width={18} height={16} rx={3} {...p} /><path d="M3 10h18M8 3v4M16 3v4" {...p} /></>,
    person: <><circle cx={12} cy={8} r={4} {...p} /><path d="M4 21c1.5-4.5 4.5-6 8-6s6.5 1.5 8 6" {...p} /></>,
    bag: <><path d="M6 7h12l-1 14H7L6 7z" {...p} /><path d="M9 7V5a3 3 0 0 1 6 0v2" {...p} /></>,
    store: <><path d="M4 10h16v11H4z" {...p} /><path d="M3 10l2-6h14l2 6M10 21v-6h4v6" {...p} /></>,
    receipt: <><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z" {...p} /><path d="M9 8h6M9 12h6" {...p} /></>,
    terminal: <><rect x={3} y={4} width={18} height={16} rx={3} {...p} /><path d="M7 10l3 2-3 2M12 15h5" {...p} /></>,
  };
  return <g transform={`scale(${40 / 24})`}>{d[kind]}</g>;
};

// Physical state of a card this frame (position, z-height, squash, breath...)
// still: 0..1. When 1 (code mode), the card body holds still so code text never moves; its shadow keeps breathing.
const cardState = (s: Spec, f: number, amb: number, phase: number, still = 0) => {
  const mk = 1 - still;
  const cfg = s.fact ? HEAVY : LIGHT;                       // #9 timing: weight
  const z = sp(f, s.enter, cfg);                            // drop toward the paper
  const height = 1 - z;                                     // >0 above paper, <0 pressed in (overshoot)
  const t = sp(f, s.enter, {damping: 20, stiffness: 40, mass: 1.2});
  const b = breath(f, phase, s.id) * (0.85 + 0.15 * amb);   // #8 breathing: always on, from frame 0
  let x = s.x + s.from[0] * (1 - t) + n(s.id + 'x', (f / FPS) * 0.04) * 2 * amb * mk;
  let y = s.y + s.from[1] * (1 - t) ** 2 + n(s.id + 'y', (f / FPS) * 0.04) * 2 * amb * mk - 1.2 * b * mk;  // #7 arc: x linear, y quadratic
  const {sx, sy} = squash(z, s.fact ? 0.55 : 0.35);         // #1 squash, volume-preserving
  let scale = (1 + 0.16 * Math.max(height, 0)) * (1 + 0.004 * b * mk);
  const rot = height * s.rotIn + n(s.id + 'r', (f / FPS) * 0.05) * 0.4 * amb * mk;
  const lift = Math.max(height, 0);
  let shadowOff = shape.shadowOffset + 40 * lift + (2 + still) * b;   // #11 solid drawing: higher = longer, softer shadow
  let shadowOp = (1 - 0.65 * lift) * ramp(f, s.enter - 8, 10); // #2 anticipation: shadow arrives first
  let op = ramp(f, s.enter, 4);
  // staging for code mode: dims step back and fade (#3 staging)
  const e = ramp(f, T.morph, 18);
  if (!s.fact) { x += s.exit[0] * e; y += s.exit[1] * e; scale *= 1 - 0.06 * e; op *= 1 - e; shadowOp *= 1 - e; }
  return {x, y, sx, sy, scale, rot, shadowOff, shadowOp, op, b};
};

const CardShape: React.FC<{x: number; y: number; w: number; h: number; head: string; title: string; icon: string; st: ReturnType<typeof cardState>;
  rows?: React.ReactNode; body?: React.ReactNode; f: number; amb: number; id: string; boil: boolean}> =
({x, y, w, h, head, title, icon, st, rows, body, f, amb, id, boil}) => {
  const r = shape.radius, cx = x + w / 2, cy = y + h / 2, ink = boil ? 0.35 + 1.0 * amb : 0;  // ink wobble px
  const iconRot = wind(f, id) * 3 * amb, iconScale = 1 + 0.05 * st.b;          // #8 icon life
  const tf = `translate(${cx} ${cy}) rotate(${st.rot}) scale(${st.scale * st.sx} ${st.scale * st.sy}) translate(${-cx} ${-cy})`;
  return (
    <g opacity={st.op}>
      <path d={roughRect(x + st.shadowOff, y + st.shadowOff, w, h, [r, r, r, r], id + 's', f, ink)} fill={C.ink} opacity={st.shadowOp} transform={tf} />
      <g transform={tf}>
        <g>
          {/* one ink outline over fills (no double lines): fill -> header fill (clipped) -> divider -> outline */}
          <clipPath id={`clip-${id}`}><path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} /></clipPath>
          <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill={C.card} />
          <rect x={x - 10} y={y - 10} width={w + 20} height={HH + 10} fill={head} clipPath={`url(#clip-${id})`} />
          <path d={`M${x} ${y + HH + n(id + 'd0', f / 4 | 0) * ink} C${x + w / 3} ${y + HH + n(id + 'd1', (f / 4 | 0) + 0.5) * ink} ${x + (2 * w) / 3} ${y + HH + n(id + 'd2', (f / 4 | 0) + 0.9) * ink} ${x + w} ${y + HH + n(id + 'd3', f / 4 | 0) * ink}`}
            fill="none" stroke={C.ink} strokeWidth={shape.stroke} strokeLinecap="round" clipPath={`url(#clip-${id})`} />
          <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill="none" stroke={C.ink} strokeWidth={shape.stroke} strokeLinejoin="round" />
          <g transform={`translate(${x + 42} ${y + 38}) rotate(${iconRot}) scale(${iconScale}) translate(-20 -20)`}><Icon kind={icon} /></g>
        </g>
        {/* text never boils: readability first */}
        <text x={x + 76} y={y + 50} fontFamily={font.mono} fontWeight={700} fontSize={30} fill={C.ink}>{title}</text>
        {rows}{body}
      </g>
    </g>);
};

export const StarScene2: React.FC = () => {
  const f = useCurrentFrame();
  // Attention envelope: low during teaching beats, full when settled, near-zero in code mode.
  // Life never switches on/off: 0.7 during teaching beats -> 1.0 settled -> 0.35 in code mode, all eased.
  const amb = 0.7 + 0.3 * ramp(f, T.settle, 30) - 0.65 * ramp(f, T.morph, 25);
  const codeMode = ramp(f, T.morph + 20, 20);
  const dimStates = DIMS.map((d, i) => cardState(d, f, amb, i * 1.9));
  const fst = cardState(FACT, f, amb, 0.7, ramp(f, T.morph + 20, 20));

  // Fact card -> terminal (flow / object constancy). #2 anticipation crouch, then spring into place.
  const crouch = ramp(f, T.morph, 6) * (1 - ramp(f, T.morph + 6, 8));
  const m = sp(f, T.morph + 6, {damping: 15, stiffness: 80, mass: 1.1});
  const mc = Math.min(Math.max(m, 0), 1);
  const fh0 = HH + 6 * RH + 18;
  const fx = lerp(FACT.x, TERM.x, m) + fst.x - FACT.x, fy = lerp(FACT.y, TERM.y, m) + fst.y - FACT.y;
  const fw = lerp(FW, TERM.w, m), fh = lerp(fh0, TERM.h, m);
  fst.scale *= 1 - 0.035 * crouch;
  const hits = DIMS.map((_, i) => T.lines + i * T.lineGap + T.lineDur);
  fst.scale *= 1 + 0.012 * punch(f, hits);            // game-style impact feedback as each join snaps on
  // parallax camera: far layers move less, near more; mid (content) pinned in code mode so code never moves
  const [cx0, cy0] = cam(f), camK = 0.6 + 0.4 * amb;
  const layer = (depth: number, pin = 0) => `translate(${cx0 * depth * camK * (1 - pin)} ${cy0 * depth * camK * (1 - pin)})`;
  fst.shadowOff += 26 * Math.sin(Math.PI * mc);            // #11 lifts while it travels
  const headCol = interpolateColors(mc, [0, 1], [C.factFill, '#EFE6D3']);

  const rowsOp = 1 - ramp(f, T.morph, 8);
  const lit = (i: number) => ramp(f, T.lines + i * T.lineGap + T.lineDur - 2, 5) * (1 - ramp(f, T.caption + 15, 20));
  const rowsFor = (s: Spec, x: number, y: number, w: number, litFn?: (i: number) => number) => s.cols.map((c, i) => {
    const rs = sp(f, s.enter + 5 + i * 2, LIGHT);           // #5 follow-through: rows settle after the card
    const cy = y + HH + 34 + i * RH, l = litFn ? litFn(i) : 0;
    return <g key={c.n} opacity={Math.min(1, rs * 1.5)} transform={`translate(${-16 * (1 - rs)} 0)`}>
      {l > 0 && <rect x={x + 14} y={cy - 22} width={w - 28} height={44} rx={10} fill={C.dimFill} opacity={0.6 * l} />}
      <circle cx={x + 34} cy={cy} r={7 + 3 * l} fill={c.k ? (l > 0 ? C.dim : C.key) : c.m ? C.fact : C.dim} />
      <text x={x + 56} y={cy + 10} fontFamily={font.mono} fontSize={27} fill={c.k && !l ? C.muted : C.ink}>{c.n}</text>
    </g>;
  });

  // Terminal body (final pipeline composites the real VHS/DuckDB recording here)
  const typed = 'SELECT * FROM fact_sales LIMIT 5;';
  const nChars = Math.max(0, Math.min(typed.length, Math.floor((f - T.type) / 1.4)));
  const cursorOn = nChars < typed.length || Math.floor(f / 16) % 2 === 0;
  const termBody = (
    <g opacity={ramp(f, T.morph + 28, 12)}>
      <text x={fx + 56} y={fy + HH + 80} fontFamily={font.mono} fontSize={36}>
        <tspan fill="#9E5E00" fontWeight={700}>demo D </tspan><tspan fill={C.ink}>{typed.slice(0, nChars)}</tspan>
      </text>
      {cursorOn && <rect x={fx + 56 + (7 + nChars) * 21.7} y={fy + HH + 50} width={18} height={40} fill={C.ink} />}
    </g>);

  const dimH = HH + 3 * RH + 18;

  return (
    <AbsoluteFill style={{background: C.paper}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={3} /><feColorMatrix type="saturate" values="0" /></filter>
          <radialGradient id="light"><stop offset="0%" stopColor="#FFF6DF" stopOpacity={0.55} /><stop offset="100%" stopColor="#FFF6DF" stopOpacity={0} /></radialGradient>
          <radialGradient id="mote"><stop offset="0%" stopColor="#A8916A" stopOpacity={0.22} /><stop offset="100%" stopColor="#A8916A" stopOpacity={0} /></radialGradient>
          <radialGradient id="vig" cx="50%" cy="48%" r="75%">
            <stop offset="55%" stopColor="#5A3C14" stopOpacity={0} /><stop offset="100%" stopColor="#5A3C14" stopOpacity={0.16} />
          </radialGradient>
        </defs>

        {/* living light: soft warm pool drifting slowly across the paper */}
        <circle cx={960 + n('lx', (f / FPS) * 0.04) * 420} cy={480 + n('ly', (f / FPS) * 0.04) * 220} r={900} fill="url(#light)" />
        {/* FAR layer (depth 0.4): dust motes drifting in the light (#8) */}
        <g transform={layer(0.4)}>
        {Array.from({length: 26}, (_, i) => {
          const speed = 0.10 + (i % 5) * 0.03;
          const y = 1100 - ((i * 197 + f * speed) % 1180);
          const x = ((i * 263.7) % 1920) + n('m' + i, (f / FPS) * 0.15) * 40;
          const o = (0.10 + 0.06 * n('mo' + i, (f / FPS) * 0.3)) * (0.35 + 0.65 * amb) * (1 - 0.85 * codeMode);
          return <circle key={i} cx={x} cy={y} r={1.5 + (i % 4) * 0.9} fill="#A8916A" opacity={o} />;
        })}

        </g>
        {/* MID layer (depth 1.0, pinned in code mode): content */}
        <g transform={layer(1, codeMode)}>
        {/* join lines: threads with gravity sag, shared wind, twang on arrival */}
        {DIMS.map((d, i) => {
          const s = dimStates[i];
          const sx = (d.x < FACT.x ? s.x + DW : s.x), sy = s.y + HH + 34;
          const ex = d.x < FACT.x ? fst.x : fst.x + FW, ey = fst.y + HH + 34 + i * RH;
          const start = T.lines + i * T.lineGap, arrive = start + T.lineDur;
          const draw = ramp(f, start, T.lineDur) * (1 - ramp(f, T.morph, 12));
          const sway = wind(f, d.id) * 20 * amb, tw = twang(f, arrive) * 22, sag = 14;
          const mx = (sx + ex) / 2;
          const p = Math.min(1, Math.max(0, (f - arrive) / 14));
          return <g key={d.id}>
            <path d={`M${sx} ${sy} C${mx + sway * 0.4} ${sy + sag + sway + tw} ${mx - sway * 0.4} ${ey + sag + sway - tw} ${ex} ${ey}`}
              pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} fill="none" stroke={C.key} strokeWidth={4} strokeLinecap="round"
              />
            {f >= arrive && p < 1 && <circle cx={ex} cy={ey} r={6 + 26 * p} fill="none" stroke={C.dim} strokeWidth={3} opacity={1 - p} />}
          </g>;
        })}

        {DIMS.map((d, i) => <CardShape key={d.id} id={d.id} x={dimStates[i].x} y={dimStates[i].y} w={DW} h={dimH} head={C.dimFill}
          title={d.title} icon={d.icon} st={dimStates[i]} f={f} amb={amb} boil rows={rowsFor(d, dimStates[i].x, dimStates[i].y, DW)} />)}

        <CardShape id="fact" x={fx} y={fy} w={fw} h={fh} head={headCol} st={fst} f={f} amb={amb} boil
          title={mc > 0.5 ? 'duckdb · demo.duckdb' : 'fact_sales'} icon={mc > 0.5 ? 'terminal' : 'receipt'}
          rows={<g opacity={rowsOp}>{rowsFor(FACT, fx, fy, fw, lit)}</g>} body={termBody} />

        <text x={960} y={112} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={56} fill={C.ink}
          opacity={ramp(f, 0, 12) * (1 - ramp(f, T.morph, 10))}>The star schema</text>
        <text x={960} y={945} textAnchor="middle" fontFamily={font.sans} fontSize={30} fill={C.muted}
          opacity={ramp(f, T.caption, 15) * (1 - ramp(f, T.morph, 10))} transform={`translate(0 ${(1 - sp(f, T.caption, SOFT)) * 14})`}>
          Numbers about events in the middle. Descriptions you slice them by around the edge.</text>

        </g>
        {/* NEAR layer (depth 1.8): a few large, soft, out-of-focus motes */}
        <g transform={layer(1.8)}>
          {Array.from({length: 7}, (_, i) => {
            const y = 1150 - ((i * 331 + f * (0.25 + (i % 3) * 0.08)) % 1300);
            const x = ((i * 547.3) % 1920) + n('fm' + i, (f / FPS) * 0.12) * 70;
            return <circle key={i} cx={x} cy={y} r={14 + (i % 3) * 7} fill="url(#mote)" opacity={(0.5 + 0.2 * n('fo' + i, f / FPS * 0.3)) * (1 - 0.7 * codeMode)} />;
          })}
        </g>
        {/* paper grain + breathing vignette */}
        <image href={staticFile('grain.png')} width={1920} height={1080} opacity={0.08} style={{mixBlendMode: 'multiply'}} />
        <rect width={1920} height={1080} fill="url(#vig)" opacity={0.85 + 0.15 * breath(f, 0, 'vig') * amb} />
      </svg>
    </AbsoluteFill>);
};
