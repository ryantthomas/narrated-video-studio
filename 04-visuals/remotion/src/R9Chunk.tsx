import React from 'react';
import {AbsoluteFill, Audio, Freeze, OffthreadVideo, staticFile, useVideoConfig, interpolate, Easing} from 'remotion';
import {color as C, font, shape} from './theme';
import {FPS, LIGHT, HEAVY, breath, n, ramp, roughRect, sp, wind, useFrame30} from './alive';
import timeline from './data/r9-timeline.json';
import rec from './data/r9-marks.json';
import rows from './data/r9-rows.json';

// Chunk R9 (Rule 9: conformed dimensions). Everything is timed from the voice timeline (lines L[i])
// and the recorder's marks/boxes, so a new voice take or re-recording re-times the chunk automatically.
type Ev = {kind: string; start: number; end?: number; idx?: number; text?: string; words?: number[]};
const LINES = (timeline.events as Ev[]).filter(e => e.kind === 'line');
const L = (i: number) => LINES[i];
const idx = (prefix: string) => {
  const i = LINES.findIndex(e => ((e as Ev).text ?? '').startsWith(prefix));
  if (i < 0) throw new Error(`R9: no narration line starts with "${prefix}"`);   // fail the render, never mis-time silently
  return i;
};
// Lines by their opening words, NOT by number (user R9 v4 inserted lines; numbers shift, text doesn't).
const N = {pre: idx('Before we start'), shared: idx('For example, our coffee'), second: idx('It will involve'), matrix: idx('You can plan'),
  mistakeIntro: idx("Now, I'm going"), mistake: idx('After this'), finish: idx("…I'll finish"), truth: idx('The true answer'),
  wrongRes: idx('The query returns'), fan: idx('So each of the 2'), refund: idx('You might notice'), fix: idx('The fix for this'),
  sql2: idx("I'm going to go through"), dur1: idx('One detail first'), dur2: idx('Grouped by customer key'),
  refs: idx('…then total the refunds'), select: idx("I'm now selecting"), full: idx('I used a full join'), filter: idx("…and I'm filtering"),
  run: idx("Let's run"), out: idx('So in conclusion')};
const PAUSE = (timeline.events as Ev[]).find(e => e.kind === 'pause')!;
const M = rec.marks as Record<string, number>;
const B = rec.boxes as Record<string, {x: number; y: number; width: number; height: number}>;
export const R9_FRAMES = Math.ceil((timeline.duration + 1.2) * FPS);
const F = (s: number) => Math.round(s * FPS);
// frame where word k of line i starts (Whisper word onsets from the voice build); falls back to the line start
const W_ = (i: number, k: number) => F(L(i).words?.[k] ?? L(i).start);
const JOIN_LINE = 'JOIN fact_returns r USING (customer_key, product_key)';   // == its [SQL] line in 02-script/v2/r9.md
const ease = Easing.bezier(0.45, 0, 0.25, 1);

// ---------- paper card ----------
const Card: React.FC<{x: number; y: number; w: number; h: number; id: string; head: string; title: string; enter: number; f: number;
  sub?: string; children?: React.ReactNode; op?: number}> = ({x, y, w, h, id, head, title, enter, f, sub, children, op = 1}) => {
  const s = sp(f, enter, LIGHT), b = breath(f, id.length * 0.7, id);
  const r = shape.radius, ink = 1.1, lift = (1 - Math.min(1, s)) * 36;
  // Readable cards hold STILL once landed (runbook M3/M6): no sub-pixel drift, so text never shimmers.
  // Life comes from the breathing shadow and the flowing ink outline instead.
  const dy = Math.abs(lift) < 0.25 ? 0 : lift;
  return (
    <g opacity={Math.min(1, s * 2) * op} transform={`translate(0 ${dy})`} style={{textRendering: 'geometricPrecision'}}>
      <path d={roughRect(x + 10 + 1.6 * b, y + 10 + 1.6 * b, w, h, [r, r, r, r], id + 's', f, ink)} fill={C.ink} />
      <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill={C.card} />
      <clipPath id={`c-${id}`}><path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} /></clipPath>
      <rect x={x - 6} y={y - 6} width={w + 12} height={68} fill={head} clipPath={`url(#c-${id})`} />
      <line x1={x} y1={y + 62} x2={x + w} y2={y + 62} stroke={C.ink} strokeWidth={shape.stroke} clipPath={`url(#c-${id})`} />
      <path d={roughRect(x, y, w, h, [r, r, r, r], id, f, ink)} fill="none" stroke={C.ink} strokeWidth={shape.stroke} />
      <text x={x + 26} y={y + 43} fontFamily={font.mono} fontWeight={700} fontSize={28} fill={C.ink}>{title}</text>
      {sub && <text x={x + 26} y={y + 112} fontFamily={font.sans} fontSize={30} fill={C.muted}>{sub}</text>}
      {children}
    </g>);
};

// thread between two points: gentle sag + slow wind (alive)
const Thread: React.FC<{x1: number; y1: number; x2: number; y2: number; id: string; f: number; start: number; dur?: number; color?: string; w?: number}> =
({x1, y1, x2, y2, id, f, start, dur = 18, color = C.key, w = 4}) => {
  const draw = ramp(f, start, dur), sway = wind(f, id) * 12, mx = (x1 + x2) / 2;
  return <path d={`M${x1} ${y1} C${mx} ${y1 + 16 + sway} ${mx} ${y2 + 16 + sway} ${x2} ${y2}`} pathLength={1}
    strokeDasharray="1 1" strokeDashoffset={1 - draw} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" />;
};

// ---------- scene 1: rule card → shared dimensions → bus matrix ----------
const Intro: React.FC<{f: number}> = ({f}) => {
  const tShared = F(L(N.shared).start), tMatrix = F(L(N.matrix).start);
  const toMatrix = ramp(f, tMatrix - 6, 24);
  const facts = [{id: 'fs', t: 'fact_sales', y: 330}, {id: 'fr', t: 'fact_returns', y: 610}];
  const dims = [{id: 'dd', t: 'dim_date', y: 250}, {id: 'dc', t: 'dim_customer', y: 450}, {id: 'dp', t: 'dim_product', y: 650}];
  const procs = ['Sales', 'Returns'], cols = ['Date', 'Customer', 'Product', 'Store'];
  return (
    <g>
      {/* rule card */}
      <g opacity={1 - ramp(f, tShared - 10, 14)}>
        <Card x={560} y={300} w={800} h={330} id="rule9" head={C.factFill} title="RULE 9 OF 10" enter={4} f={f}>
          <text x={960} y={470} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={58} fill={C.ink}>Conform your dimensions</text>
          <text x={960} y={540} textAnchor="middle" fontFamily={font.sans} fontSize={30} fill={C.muted}
            opacity={ramp(f, F(L(0).start + 0.38 * (L(0).end! - L(0).start)), 14)}>
            Same meaning across every fact table</text>
        </Card>
      </g>
      {/* two fact tables wired to the SAME dimension cards = conformance */}
      <g opacity={ramp(f, tShared - 4, 12) * (1 - toMatrix)}>
        {facts.map((fc, i) => <Card key={fc.id} x={300} y={fc.y} w={420} h={140} id={fc.id} head={C.factFill} title={fc.t} enter={tShared + i * F(L(N.second).start - L(N.shared).start)} f={f} sub={i ? 'refunds per return line' : 'sales per order line'} />)}
        {dims.map((d, j) => <Card key={d.id} x={1200} y={d.y} w={420} h={110} id={d.id} head={C.dimFill} title={d.t} enter={tShared + 8 + j * 6} f={f} />)}
        {facts.map((fc, i) => dims.map((d, j) => (
          <Thread key={fc.id + d.id} id={fc.id + d.id} f={f} x1={720} y1={fc.y + 90} x2={1200} y2={d.y + 60}
            start={tShared + i * F(L(N.second).start - L(N.shared).start) + 16 + j * 4} color={i ? C.fact : C.key} />)))}
      </g>
      {/* bus matrix */}
      <g opacity={toMatrix}>
        <text x={960} y={190} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={50} fill={C.ink}>Bus matrix</text>
        {cols.map((c, j) => <text key={c} x={760 + j * 230} y={330} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={34} fill={C.dim}
          opacity={ramp(f, tMatrix + 8 + j * 5, 10)}>{c}</text>)}
        {procs.map((p, i) => <g key={p}>
          <text x={560} y={460 + i * 150} textAnchor="end" fontFamily={font.sans} fontWeight={700} fontSize={38} fill={C.fact}
            opacity={ramp(f, tMatrix + 4 + i * 6, 10)}>{p}</text>
          <line x1={580} y1={470 + i * 150 - 50} x2={1660} y2={470 + i * 150 - 50} stroke={C.key} strokeWidth={2} opacity={0.35 * toMatrix} />
          {cols.map((c, j) => {
            const t = tMatrix + 30 + (i * 4 + j) * 4, s = sp(f, t, LIGHT);
            return <text key={c} x={760 + j * 230} y={472 + i * 150} textAnchor="middle" fontSize={60} fill={C.right}
              opacity={Math.min(1, s * 2)} transform={`translate(${(760 + j * 230) * (1 - s)} ${(450 + i * 150) * (1 - s)}) scale(${s})`}>✓</text>;
          })}
        </g>)}
        <text x={960} y={820} textAnchor="middle" fontFamily={font.sans} fontSize={30} fill={C.muted} opacity={ramp(f, tMatrix + 60, 15)}>
          Processes down the side · shared dimensions across the top</text>
      </g>
    </g>);
};

// ---------- the IDE stage: footage in a paper card + virtual camera (runbook A2/A3) ----------
const SX = 90, SY = 60, SW = 1740, SH = 979, SC = SW / 1920;
export type Cam = {s: number; x: number; y: number};             // scale + center, in recording pixels
const clampCam = (c: Cam): Cam => ({s: c.s, x: Math.min(Math.max(c.x, 960 / c.s), 1920 - 960 / c.s), y: Math.min(Math.max(c.y, 540 / c.s), 1080 - 540 / c.s)});
const camAt = (f: number, keys: [number, Cam][]): Cam => {
  if (f <= keys[0][0]) return clampCam(keys[0][1]);
  for (let i = 1; i < keys.length; i++) {
    const [f0, a] = keys[i - 1], [f1, b] = keys[i];
    if (f <= f1) {
      const t = interpolate(f, [f0, f1], [0, 1], {easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const A = clampCam(a), Bc = clampCam(b);
      return {s: A.s + (Bc.s - A.s) * t, x: A.x + (Bc.x - A.x) * t, y: A.y + (Bc.y - A.y) * t};
    }
  }
  return clampCam(keys[keys.length - 1][1]);
};
const toScreen = (c: Cam, px: number, py: number) => [SX + SW / 2 + (px - c.x) * SC * c.s, SY + SH / 2 + (py - c.y) * SC * c.s];

const IdeStage: React.FC<{f: number; cam: Cam; children?: React.ReactNode}> = ({f, cam, children}) => {
  const b = breath(f, 2.1, 'ide') * 0.35;  // code mode: the stage breathes (shadow), the code never moves
  const k = SC * cam.s;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <path d={roughRect(SX + 12 + b, SY + 12 + b, SW, SH, [18, 18, 18, 18], 'ide-s', f, 0.6)} fill={C.ink} />
      </svg>
      <div style={{position: 'absolute', left: SX, top: SY, width: SW, height: SH, overflow: 'hidden', borderRadius: 18, border: `5px solid ${C.ink}`, background: C.card}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transformOrigin: '0 0',
          transform: `translate(${SW / 2 - cam.x * k}px, ${SH / 2 - cam.y * k}px) scale(${k})`}}>{children}</div>
      </div>
    </AbsoluteFill>);
};

// highlight the right-aligned number at the cell's right end; badge sits LEFT of the number (runbook A3)
const Highlight: React.FC<{box: {x: number; y: number; width: number; height: number}; f: number; at: number; good: boolean; cam: Cam}> =
({box, f, at, good, cam}) => {
  const w = 110, [x0, y0] = toScreen(cam, box.x + box.width - w, box.y - 2), [x1, y1] = toScreen(cam, box.x + box.width + 8, box.y + box.height + 2);
  const s = sp(f, at, LIGHT), col = good ? C.right : C.wrong;
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}} opacity={Math.min(1, s * 2)}>
      <path d={roughRect(x0, y0, x1 - x0, y1 - y0, [10, 10, 10, 10], 'hl' + box.x, f, 1.2)} fill={good ? C.rightFill : C.wrongFill} opacity={0.4} />
      <path d={roughRect(x0, y0, x1 - x0, y1 - y0, [10, 10, 10, 10], 'hl' + box.x, f, 1.2)} fill="none" stroke={col} strokeWidth={6} />
      <g transform={`translate(${x0 - 44} ${(y0 + y1) / 2}) scale(${s})`}>
        <circle r={30} fill={col} />
        <text y={13} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={38} fill="#fff">{good ? '✓' : '✗'}</text>
      </g>
    </svg>);
};

// ---------- fan-out: the JOIN's actual result rows (a spreadsheet, deliberately unlike the star-schema cards: user R9 v3) ----------
// Real rows (r9-rows.json): 2 sales x 3 returns = 6 joined rows; every sale repeats 3x.
const JoinResult: React.FC<{f: number; at: number; tSix: number; tSum: number; tRet: number}> = ({f, at, tSix, tSum, tRet}) => {
  const pairs = rows.sales.flatMap(sr => rows.returns.map(rr => [sr, rr] as const));
  const x = 300, y = 120, w = 1220, rh = 58, cols = [x + 40, x + 470, x + 740, x + 1180];   // left, right-aligned, left, right-aligned
  const head = ['sales order', 'net', 'return', 'refund'];
  const nSum = pairs.reduce((t, [s]) => t + s.net_amount, 0), rSum = pairs.reduce((t, [, r]) => t + r.refund_amount, 0);
  const h = 70 + 56 + pairs.length * rh + 96, yT = y + 176 + pairs.length * rh;
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}}>
      <rect width={1920} height={1080} fill={C.paper} opacity={0.94 * ramp(f, at, 12)} />
      <Card x={x} y={y} w={w} h={h} id="join" head={C.wrongFill} title="what the join returned · fan-out" enter={at + 2} f={f}>
        {head.map((c, j) => <text key={c} x={cols[j]} y={y + 108} textAnchor={j % 2 ? 'end' : 'start'} fontFamily={font.mono} fontSize={24} fill={C.muted}>{c}</text>)}
        {pairs.map(([sr, rr], i) => {
          const o = Math.min(1, sp(f, at + 14 + i * 12, LIGHT) * 1.5), yy = y + 160 + i * rh;
          return <g key={i} opacity={o}>
            {i % 3 === 0 && i > 0 && <line x1={x + 20} y1={yy - 38} x2={x + w - 20} y2={yy - 38} stroke={C.key} strokeWidth={1.5} strokeDasharray="6 8" />}
            <text x={cols[0]} y={yy} fontFamily={font.mono} fontSize={28} fill={C.ink}>{sr.order_number}</text>
            <text x={cols[1]} y={yy} textAnchor="end" fontFamily={font.mono} fontSize={28} fill={C.ink}>${sr.net_amount}</text>
            <text x={cols[2]} y={yy} fontFamily={font.mono} fontSize={28} fill={C.ink}>{rr.return_number}</text>
            <text x={cols[3]} y={yy} textAnchor="end" fontFamily={font.mono} fontSize={28} fill={C.ink}>${rr.refund_amount}</text>
          </g>;
        })}
        <g opacity={ramp(f, tSix, 12)}>
          <path d={roughRect(x + w + 30, y + 150, 170, 76, [14, 14, 14, 14], 'six', f, 1)} fill={C.card} stroke={C.wrong} strokeWidth={4} />
          <text x={x + w + 115} y={y + 200} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={36} fill={C.wrong}>6 rows</text>
        </g>
        <line x1={x + 20} y1={y + 126 + pairs.length * rh} x2={x + w - 20} y2={y + 126 + pairs.length * rh} stroke={C.ink} strokeWidth={2} />
        <g opacity={ramp(f, tSum, 12)}>
          <text x={cols[0]} y={yT} fontFamily={font.sans} fontWeight={700} fontSize={28} fill={C.wrong}>✗ each sale counted 3×</text>
          <text x={cols[2]} y={yT} fontFamily={font.sans} fontWeight={700} fontSize={28} fill={C.wrong} opacity={ramp(f, tSum + 20, 12)}>✗ each return 2×</text>
          <text x={cols[1]} y={yT} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={32} fill={C.wrong}>${nSum}</text>
          <text x={cols[3]} y={yT} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={32} fill={C.wrong}>${rSum}</text>
        </g>
      </Card>
    </svg>);
};

// ---------- drill across pop-up (user R9 v3: "pop-up visuals where the viewer might get confused") ----------
// Each fact table is totaled on its own, then the totals line up on the shared (conformed) dimension values.
const DrillAcross: React.FC<{f: number; at: number; tSep: number; tJoin: number; out: number}> = ({f, at, tSep, tJoin, out}) => {
  const fade = 1 - ramp(f, out - 12, 12), who = 'Customer A · Ethiopia Yirgacheffe 12oz';
  const total = (x: number, id: string, title: string, val: string, enter: number) => (
    <Card x={x} y={290} w={640} h={200} id={id} head={C.factFill} title={title} enter={enter} f={f}>
      <text x={x + 26} y={392} fontFamily={font.sans} fontSize={26} fill={C.muted}>{who}</text>
      <text x={x + 614} y={456} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={40} fill={C.ink}>{val}</text>
    </Card>);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}} opacity={fade}>
      <rect width={1920} height={1080} fill={C.paper} opacity={0.94 * ramp(f, at, 12)} />
      <text x={960} y={190} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={64} fill={C.ink} opacity={ramp(f, at + 4, 14)}>Drilling across</text>
      {total(260, 'da1', 'fact_sales · totaled alone', `$${rows.sales_total}`, tSep)}
      {total(1020, 'da2', 'fact_returns · totaled alone', `$${rows.refund_total}`, tSep + 10)}
      <Thread id="dl" f={f} x1={580} y1={500} x2={820} y2={690} start={tJoin} dur={16} color={C.dim} w={5} />
      <Thread id="dr" f={f} x1={1340} y1={500} x2={1100} y2={690} start={tJoin} dur={16} color={C.dim} w={5} />
      <Card x={460} y={690} w={1000} h={200} id="da3" head={C.dimFill} title="lined up on the shared dimensions" enter={tJoin + 14} f={f}>
        <text x={486} y={792} fontFamily={font.sans} fontSize={26} fill={C.muted}>{who}</text>
        <text x={1160} y={856} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={40} fill={C.ink}>${rows.sales_total}</text>
        <text x={1420} y={856} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={40} fill={C.ink}>${rows.refund_total}</text>
        <g transform={`translate(520 842) scale(${sp(f, tJoin + 30, LIGHT)})`}>
          <circle r={28} fill={C.right} /><text y={12} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={34} fill="#fff">✓</text>
        </g>
      </Card>
    </svg>);
};

// ---------- "before you start" refresher (user R9 v4: say what viewers should already know) ----------
const Prereq: React.FC<{f: number; at: number; tDim: number; tEp0: number; out: number}> = ({f, at, tDim, tEp0, out}) => {
  const fade = 1 - ramp(f, out - 12, 12);
  return (
    <g opacity={fade}>
      <rect width={1920} height={1080} fill={C.paper} opacity={ramp(f, at - 6, 12)} />
      <text x={960} y={200} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={64} fill={C.ink} opacity={ramp(f, at, 14)}>Before you start</text>
      <Card x={260} y={300} w={640} h={300} id="pf" head={C.factFill} title="fact table" enter={at + 10} f={f}>
        <text x={290} y={420} fontFamily={font.sans} fontSize={32} fill={C.ink}>one row per business event</text>
        <text x={290} y={470} fontFamily={font.sans} fontSize={32} fill={C.muted}>e.g. each sale</text>
        <text x={290} y={540} fontFamily={font.sans} fontSize={32} fill={C.factText}>+ the numbers we add up</text>
      </Card>
      <Card x={1020} y={300} w={640} h={300} id="pd" head={C.dimFill} title="dimension table" enter={tDim} f={f}>
        <text x={1050} y={420} fontFamily={font.sans} fontSize={32} fill={C.ink}>the who and the what</text>
        <text x={1050} y={470} fontFamily={font.sans} fontSize={32} fill={C.muted}>e.g. customer, product</text>
      </Card>
      <g opacity={ramp(f, tEp0, 14)}>
        <path d={roughRect(660, 690, 600, 90, [18, 18, 18, 18], 'ep0', f, 1)} fill={C.card} stroke={C.ink} strokeWidth={4} />
        <text x={960} y={748} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={36} fill={C.ink}>New to these? → Episode 0</text>
      </g>
    </g>);
};

// ---------- durable key pop-up: Customer A moved -> 2 versions, 2 customer_keys, 1 durable key (real rows) ----------
const DurableKey: React.FC<{f: number; at: number; tSplit: number; tJoin: number; out: number}> = ({f, at, tSplit, tJoin, out}) => {
  const fade = 1 - ramp(f, out - 12, 12), x = 300, y = 170, w = 1320, rh = 64, cols = [x + 40, x + 300, x + 560, x + 860];
  const head = ['customer_key', 'durable key', 'city', 'row'];
  const byKey = Object.fromEntries(rows.sales_by_key.map(r => [r.customer_key, r.sales]));
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}} opacity={fade}>
      <rect width={1920} height={1080} fill={C.paper} opacity={0.94 * ramp(f, at, 12)} />
      <Card x={x} y={y} w={w} h={70 + 56 + rows.versions.length * rh + 30} id="dk" head={C.dimFill} title="dim_customer · Customer A" enter={at + 4} f={f}>
        {head.map((c, j) => <text key={c} x={cols[j]} y={y + 108} fontFamily={font.mono} fontSize={24} fill={C.muted}>{c}</text>)}
        {rows.versions.map((v, i) => {
          const yy = y + 166 + i * rh;
          return <g key={i} opacity={Math.min(1, sp(f, at + 16 + i * 14, LIGHT) * 1.5)}>
            <text x={cols[0]} y={yy} fontFamily={font.mono} fontWeight={700} fontSize={30} fill={C.ink}>{v.customer_key}</text>
            <text x={cols[1]} y={yy} fontFamily={font.mono} fontWeight={700} fontSize={30} fill={C.dim}>{v.customer_durable_key}</text>
            <text x={cols[2]} y={yy} fontFamily={font.mono} fontSize={30} fill={C.ink}>{v.city}</text>
            <text x={cols[3]} y={yy} fontFamily={font.mono} fontSize={30} fill={C.muted}>{v.row}</text>
            <g opacity={ramp(f, tSplit + 10 + i * 10, 12)}>
              <text x={x + w - 40} y={yy} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={30} fill={C.wrong}>${byKey[v.customer_key]}</text>
            </g>
          </g>;
        })}
        <ellipse cx={cols[1] + 22} cy={y + 166 + rh / 2 - 10} rx={56} ry={rh} fill="none" stroke={C.dim} strokeWidth={4} opacity={ramp(f, tJoin, 12)} />
      </Card>
      <g opacity={ramp(f, tSplit, 12)}>
        <text x={x + w - 40} y={y + 108} textAnchor="end" fontFamily={font.mono} fontSize={24} fill={C.wrong}>sales ✗</text>
      </g>
      <g opacity={ramp(f, tJoin + 12, 14)}>
        <path d={roughRect(560, 560, 800, 110, [18, 18, 18, 18], 'dkt', f, 1)} fill={C.card} stroke={C.right} strokeWidth={4} />
        <text x={960} y={630} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={40} fill={C.right}>✓ durable key 1 → all ${rows.all_sales} together</text>
      </g>
    </svg>);
};

// Column spotlight: dims everything in the IDE except one result column (header + value). The grid left-aligns headers
// and right-aligns numbers, so a close-up on "342" sat right under the NEXT column's header ("refunds"): audit, R9 v3.
const Spotlight: React.FC<{box: {x: number; y: number; width: number; height: number}; f: number; at: number; cam: Cam}> = ({box, f, at, cam}) => {
  const [x0, y0] = toScreen(cam, box.x - 14, box.y - 54), [x1, y1] = toScreen(cam, box.x + box.width + 12, box.y + box.height + 8);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}}>
      <path fillRule="evenodd" fill={C.paper} opacity={0.72 * ramp(f, at, 14)}
        d={`M${SX} ${SY}h${SW}v${SH}h${-SW}Z M${x0} ${y0}H${x1}V${y1}H${x0}Z`} />
    </svg>);
};

// Foreshadow mark: vermillion box around a WHOLE code line + label above it (no ✓/✗ yet: the reveal comes later).
// box = bbox of `word` starting at column `col` -> char width -> exact line start/end. (User R9 v3: the box used to be
// clamped shorter than the code while zoomed in, so the code ran past it.)
const LineMark: React.FC<{box: {x: number; y: number; width: number; height: number}; f: number; at: number; cam: Cam; label: string;
  showLabel?: boolean; word: string; col: number; chars: number}> = ({box, f, at, cam, label, showLabel = true, word, col, chars}) => {
  const cw = box.width / word.length, lx0 = box.x - col * cw, lx1 = lx0 + chars * cw;
  const [rx0, y0] = toScreen(cam, lx0 - 14, box.y - 6), [rx1, y1] = toScreen(cam, lx1 + 14, box.y + box.height + 6);
  const x0 = Math.max(SX + 10, rx0), x1 = Math.min(SX + SW - 10, rx1);
  const s = sp(f, at, LIGHT);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}} opacity={Math.min(1, s * 2)}>
      <path d={roughRect(x0, y0, x1 - x0, y1 - y0, [10, 10, 10, 10], 'lm', f, 1.2)} fill={C.wrongFill} opacity={0.25} />
      <path d={roughRect(x0, y0, x1 - x0, y1 - y0, [10, 10, 10, 10], 'lm', f, 1.2)} fill="none" stroke={C.wrong} strokeWidth={6} />
      {showLabel && <g transform={`translate(${x1 - 330} ${y0 - 46})`}>
        <path d={roughRect(0, -34, 330, 68, [14, 14, 14, 14], 'lml', f, 1)} fill={C.card} stroke={C.wrong} strokeWidth={4} />
        <text x={165} y={12} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={32} fill={C.wrong}>{label}</text>
      </g>}
    </svg>);
};

// Real data rows (exported from the demo DB, totals asserted = $114 / $57). Text never moves once landed (M3/M6).
const MiniTable: React.FC<{x: number; y: number; w: number; id: string; title: string; head: string; cols: string[];
  data: (string | number)[][]; total: string; f: number; enter: number; mark?: boolean}> = ({x, y, w, id, title, head, cols, data, total, f, enter, mark}) => {
  const rh = 46, h = 70 + 50 + data.length * rh + 58;
  const cw = (w - 40) / cols.length;
  return (
    <Card x={x} y={y} w={w} h={h} id={id} head={head} title={title} enter={enter} f={f}>
      {cols.map((c, j) => <text key={c} x={x + 24 + j * cw + (j ? cw - 16 : 0)} y={y + 108} textAnchor={j ? 'end' : 'start'}
        fontFamily={font.mono} fontSize={22} fill={C.muted}>{c}</text>)}
      {data.map((r, i) => {
        const s2 = sp(f, enter + 10 + i * 6, LIGHT);
        return <g key={i} opacity={Math.min(1, s2 * 1.5)}>
          {r.map((v, j) => <text key={j} x={x + 24 + j * cw + (j ? cw - 16 : 0)} y={y + 152 + i * rh} textAnchor={j ? 'end' : 'start'}
            fontFamily={font.mono} fontSize={26} fill={C.ink}>{v}</text>)}
        </g>;
      })}
      <line x1={x + 20} y1={y + 126 + data.length * rh} x2={x + w - 20} y2={y + 126 + data.length * rh} stroke={C.ink} strokeWidth={2} />
      <text x={x + w - 40} y={y + 166 + data.length * rh} textAnchor="end" fontFamily={font.mono} fontWeight={700} fontSize={30}
        fill={mark ? C.right : C.ink} opacity={ramp(f, enter + 10 + data.length * 6 + 6, 10)}>{total}</text>
      {mark && <ellipse cx={x + w - 128} cy={y + 156 + data.length * rh} rx={122} ry={32} fill="none" stroke={C.right} strokeWidth={4}
        opacity={ramp(f, enter + 40, 12)} />}
    </Card>);
};

export const R9Chunk: React.FC<{review?: boolean; draft?: boolean}> = ({review = false, draft = false}) => {
  const f = useFrame30(), t = f / FPS, vfps = useVideoConfig().fps;   // draft = test renders only (15 fps, light effects)
  const shotNo = LINES.filter(e => e.start <= t + 0.05).length || 1;   // review-only label
  const IDE0 = L(N.mistakeIntro).start, T0 = IDE0;   // anchor = where the code segment starts in the CURRENT narration (survives re-recorded earlier lines)
  const at = (i: number, frac = 0) => F(L(i).start + frac * (L(i).end! - L(i).start));
  // where "but I made a mistake" lands inside line 10 (by text position)
  const l9 = L(N.mistake) as Ev & {text?: string}, butFrac = Math.max(0.3, ((l9.text ?? '').toLowerCase().indexOf('but i made') + 1) / Math.max(1, (l9.text ?? 'x').length));
  const tMistake = at(N.mistake, butFrac), tPredict = F(PAUSE.start), tWrongRes = at(N.wrongRes), tFan = at(N.fan), tRefund = at(N.refund),
        tFix = at(N.fix), tRightRes = W_(N.run, 3), tOut = at(N.out);
  const tRunWrong = T0 + (M['run_wrong.sql'] - M.sync0);              // narration time when the recorder pressed Run
  const synced = M.sync0 + (t - T0);                                     // footage is voice-synced 1:1
  // no spoilers: from the run until the reveal line, hold the finished query (results stay hidden during "pause and predict")
  const recT = t >= tRunWrong - 0.3 && t < L(N.wrongRes).start ? M['run_wrong.sql'] - 0.3 : synced;
  const W = {s: 1, x: 960, y: 540};
  const code = (y: number) => ({s: 1.3, x: 640, y});                    // push-in on the code being typed
  const lineY = (k: number) => 88 + (k - 1) * 38;                       // editor line k centre (recording px)
  const end = (k: string) => B[k].x + B[k].width, rowY = (B.wrong_sales?.y ?? 762) + 18;
  const jr = B.join_returns_line;
  const colCam = (k: string) => ({s: 1.3, x: B[k].x + B[k].width / 2, y: rowY - 14});   // whole column incl. its header (clamped)
  const cam = camAt(f, [
    [F(IDE0) - 8, W], [F(IDE0) + 30, code(lineY(3))],
    [tMistake - 4, code(lineY(5))], [tMistake + 14, jr ? {s: 1.6, x: 600, y: jr.y + 10} : code(lineY(4))],
    [at(N.finish) - 2, jr ? {s: 1.6, x: 600, y: jr.y + 10} : code(lineY(4))], [at(N.finish) + 16, code(lineY(6))],
    [at(N.truth) - 2, code(lineY(6))], [at(N.truth) + 16, W],   // tables up -> wide, code left / data right
    [tWrongRes - 6, W], [tWrongRes + 20, colCam('wrong_sales')],
    [tFan - 6, colCam('wrong_sales')], [tFan + 8, W],
    [tRefund, W], [tRefund + 20, colCam('wrong_refunds')],
    [tFix - 4, colCam('wrong_refunds')], [tFix + 14, W],
    [at(N.sql2), W], [at(N.sql2) + 18, code(lineY(3))], [at(N.refs), code(lineY(4))], [at(N.refs) + 30, code(lineY(8))],
    [at(N.select), code(lineY(9))], [at(N.select) + 24, code(lineY(11))], [at(N.full), code(lineY(11))], [at(N.full) + 20, code(lineY(13))],
    [at(N.filter), code(lineY(13))], [at(N.filter) + 16, code(lineY(15))],
    [tRightRes - 6, code(lineY(15))], [tRightRes + 22, W],   // wide: the whole query AND its result together (user R9 v4)
  ]);
  const ideIn = ramp(f, F(IDE0) - 8, 14), ideOut = ramp(f, tOut, 20);

  return (
    <AbsoluteFill style={{background: C.paper}}>
      <Audio src={staticFile('r9/narration.wav')} />
      <Audio src={staticFile('r9/typing.wav')} volume={0.35} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {!draft && <circle cx={960 + n('lx', f / FPS * 0.03) * 400} cy={480 + n('ly', f / FPS * 0.03) * 200} r={900} fill="url(#light9)" />}
        <defs><radialGradient id="light9"><stop offset="0%" stopColor="#FFF6DF" stopOpacity={0.5} /><stop offset="100%" stopColor="#FFF6DF" stopOpacity={0} /></radialGradient></defs>
        {f < F(IDE0) + 10 && <g opacity={1 - ideIn}><Intro f={f} /></g>}
        {f >= at(N.pre) - 6 && f < at(N.shared) && <Prereq f={f} at={at(N.pre)} tDim={at(N.pre + 1)} tEp0={W_(N.pre + 1, 22)} out={at(N.shared)} />}
      </svg>

      {f >= F(IDE0) - 8 && (
        <AbsoluteFill style={{opacity: ideIn * (1 - ideOut), transform: `scale(${1 - 0.08 * ideOut})`}}>
          <IdeStage f={f} cam={cam}>
            <Freeze frame={Math.max(0, Math.round(recT * vfps))}><OffthreadVideo src={staticFile(draft ? 'r9/ide_intra.mp4' : 'r9/ide.mp4')} muted /></Freeze>
          </IdeStage>
          {jr && f >= tMistake && f < tWrongRes && <LineMark box={jr} f={f} at={tMistake + 10} cam={cam} label="watch this join" showLabel={f < at(N.truth)} word="fact_returns" col={5} chars={JOIN_LINE.length} />}
          {f >= tWrongRes && f < tFan && <Spotlight box={B.wrong_sales} f={f} at={tWrongRes + 16} cam={cam} />}
          {f >= tRefund && f < tFix && <Spotlight box={B.wrong_refunds} f={f} at={tRefund + 14} cam={cam} />}
          {f >= tWrongRes && f < tFan && <Highlight box={B.wrong_sales} f={f} at={tWrongRes + 22} good={false} cam={cam} />}
          {f >= tRefund && f < tFix && <Highlight box={B.wrong_refunds} f={f} at={tRefund + 20} good={false} cam={cam} />}
          {f >= tRightRes && <>
            <Highlight box={B.right_sales} f={f} at={tRightRes + 24} good cam={cam} />
            <Highlight box={B.right_refunds} f={f} at={tRightRes + 34} good cam={cam} /></>}
          {f >= tPredict && f < tWrongRes && (
            <svg width={1920} height={1080} style={{position: 'absolute'}}>
              <Card x={560} y={760} w={560} h={250} id="predict" head={C.factFill} title="PAUSE AND PREDICT" enter={tPredict} f={f}>
                <text x={840} y={910} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={40} fill={C.ink}>Sales = $114 … or?</text>
                <text x={840} y={970} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={44} fill={C.muted}>
                  {Math.max(1, Math.ceil((PAUSE.end! * FPS - f) / FPS))}</text>
              </Card>
            </svg>)}
          {f >= tFan && f < tRefund && <JoinResult f={f} at={tFan} tSix={W_(N.fan, 17)} tSum={W_(N.fan, 21)} tRet={at(N.refund) - 1} />}
          {f >= tFix && f < at(N.dur1) && <DrillAcross f={f} at={tFix + 4} tSep={W_(N.fix, 17)} tJoin={W_(N.fix, 26)} out={at(N.dur1)} />}
          {f >= at(N.dur1) && f < at(N.sql2) && <DurableKey f={f} at={at(N.dur1)} tSplit={W_(N.dur2, 0)} tJoin={W_(N.dur2, 15)} out={at(N.sql2)} />}
          {f >= at(N.truth) && f < tWrongRes && (
            <svg width={1920} height={1080} style={{position: 'absolute'}}>
              <MiniTable x={1130} y={120} w={640} id="tsales" head={C.factFill} title="fact_sales · Customer A" cols={['order', 'qty', 'net']}
                data={rows.sales.map(r => [r.order_number, r.quantity, `$${r.net_amount}`])} total={`total $${rows.sales_total}`} f={f} enter={at(N.truth) + 4} />
              <MiniTable x={1130} y={440} w={640} id="tret" head={C.factFill} title="fact_returns · Customer A" cols={['return', 'qty', 'refund']}
                data={rows.returns.map(r => [r.return_number, r.return_quantity, `$${r.refund_amount}`])} total={`total $${rows.refund_total}`} f={f} enter={at(N.truth, 0.5)} />
            </svg>)}
          {f >= tRefund + 10 && f < tFix && (
            <svg width={1920} height={1080} style={{position: 'absolute'}}>
              <MiniTable x={150} y={170} w={640} id="tret2" head={C.factFill} title="fact_returns · the truth" cols={['return', 'qty', 'refund']}
                data={rows.returns.map(r => [r.return_number, r.return_quantity, `$${r.refund_amount}`])} total={`total $${rows.refund_total}`} f={f} enter={tRefund + 10} mark />
            </svg>)}
        </AbsoluteFill>)}

      {f >= tOut && (
        <svg width={1920} height={1080} style={{position: 'absolute'}} opacity={ideOut}>
          <Card x={560} y={300} w={800} h={330} id="rule9b" head={C.factFill} title="RULE 9 OF 10" enter={tOut + 6} f={f}>
            <text x={960} y={470} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={58} fill={C.ink}>Conform your dimensions</text>
            <text x={960} y={540} textAnchor="middle" fontFamily={font.sans} fontSize={30} fill={C.muted}>Drill across. Never join fact tables.</text>
            <g transform={`translate(1290 330) rotate(-12) scale(${sp(f, tOut + 40, HEAVY)})`}>
              <circle r={56} fill="none" stroke={C.right} strokeWidth={7} /><text y={22} textAnchor="middle" fontSize={64} fill={C.right} fontWeight={700}>✓</text>
            </g>
          </Card>
        </svg>)}
      {review && <div style={{position: 'absolute', left: 24, bottom: 18, padding: '4px 12px', borderRadius: 10, background: '#1E2230cc',
        color: '#fff', fontFamily: font.mono, fontSize: 26}}>shot {shotNo}</div>}
      {!draft && <AbsoluteFill style={{pointerEvents: 'none'}}>
        <img src={staticFile('grain.png')} style={{width: '100%', height: '100%', opacity: 0.08, mixBlendMode: 'multiply'}} />
      </AbsoluteFill>}
    </AbsoluteFill>);
};
