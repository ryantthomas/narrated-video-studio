import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {color as C, font, shape} from './theme';

// Motion tiers (see 01-plan/elements.md #14):
//  1. Teaching motion: cards land, joins draw key -> FK row, FK row lights up when its join arrives.
//  2. Ambient life: tiny idle drift after everything has settled; never during a teaching beat.
const ease = Easing.bezier(0.45, 0, 0.25, 1);
const tween = (f: number, start: number, dur: number) =>
  interpolate(f, [start, start + dur], [0, 1], {easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

const Icon: React.FC<{kind: string; x: number; y: number}> = ({kind, x, y}) => {
  const p = {fill: 'none', stroke: C.ink, strokeWidth: 2.2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const d: Record<string, React.ReactNode> = {
    calendar: <><rect x={3} y={5} width={18} height={16} rx={3} {...p} /><path d="M3 10h18M8 3v4M16 3v4" {...p} /></>,
    person: <><circle cx={12} cy={8} r={4} {...p} /><path d="M4 21c1.5-4.5 4.5-6 8-6s6.5 1.5 8 6" {...p} /></>,
    bag: <><path d="M6 7h12l-1 14H7L6 7z" {...p} /><path d="M9 7V5a3 3 0 0 1 6 0v2" {...p} /></>,
    store: <><path d="M4 10h16v11H4z" {...p} /><path d="M3 10l2-6h14l2 6M10 21v-6h4v6" {...p} /></>,
    receipt: <><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z" {...p} /><path d="M9 8h6M9 12h6" {...p} /></>,
  };
  return <g transform={`translate(${x},${y}) scale(${40 / 24})`}>{d[kind]}</g>;
};

type Col = {n: string; k?: boolean; m?: boolean; lit?: number};
const HH = 76, RH = 50;
const Card: React.FC<{x: number; y: number; w: number; title: string; icon: string; cols: Col[]; fact?: boolean; t: number; drift: number}> =
({x, y, w, title, icon, cols, fact, t, drift}) => {
  const h = HH + cols.length * RH + 18, r = shape.radius, sw = shape.stroke;
  // Land on the paper: rise in, then the offset shadow "drops" into place.
  const dy = (1 - t) * 40 + drift, sh = shape.shadowOffset * tween(t * 20, 10, 10);
  return (
    <g transform={`translate(0 ${dy})`} opacity={Math.min(1, t * 2)}>
      <rect x={x + sh} y={y + sh} width={w} height={h} rx={r} fill={C.ink} />
      <rect x={x} y={y} width={w} height={h} rx={r} fill={C.card} stroke={C.ink} strokeWidth={sw} />
      <path d={`M${x} ${y + HH} V${y + r} Q${x} ${y} ${x + r} ${y} H${x + w - r} Q${x + w} ${y} ${x + w} ${y + r} V${y + HH} Z`}
        fill={fact ? C.factFill : C.dimFill} stroke={C.ink} strokeWidth={sw} />
      <Icon kind={icon} x={x + 22} y={y + 18} />
      <text x={x + 76} y={y + 50} fontFamily={font.mono} fontWeight={700} fontSize={30} fill={C.ink}>{title}</text>
      {cols.map((c, i) => {
        const cy = y + HH + 34 + i * RH, lit = c.lit ?? 0;
        return <g key={c.n}>
          {lit > 0 && <rect x={x + 14} y={cy - 22} width={w - 28} height={44} rx={10} fill={C.dimFill} opacity={0.55 * lit} />}
          <circle cx={x + 34} cy={cy} r={7 + 3 * lit} fill={c.k ? (lit > 0 ? C.dim : C.key) : c.m ? C.fact : C.dim} />
          <text x={x + 56} y={cy + 10} fontFamily={font.mono} fontSize={27} fill={c.k && !lit ? C.muted : C.ink}>{c.n}</text>
        </g>;
      })}
    </g>);
};

export const StarScene: React.FC = () => {
  const f = useCurrentFrame();
  const fx = 760, fy = 330, fw = 400, dw = 400;
  const dims = [
    {x: 150, y: 150, title: 'dim_date', icon: 'calendar', cols: [{n: 'date_key', k: true}, {n: 'month_name'}, {n: 'holiday_name'}]},
    {x: 1370, y: 150, title: 'dim_customer', icon: 'person', cols: [{n: 'customer_key', k: true}, {n: 'customer_city'}, {n: 'row_effective_date'}]},
    {x: 150, y: 640, title: 'dim_product', icon: 'bag', cols: [{n: 'product_key', k: true}, {n: 'product_name'}, {n: 'category_name'}]},
    {x: 1370, y: 640, title: 'dim_store', icon: 'store', cols: [{n: 'store_key', k: true}, {n: 'store_city'}, {n: 'store_region'}]},
  ];
  // Timeline (frames @30fps)
  const T = {title: 0, fact: 10, dims: 30, dimGap: 8, lines: 75, lineGap: 10, lineDur: 18, caption: 130, settle: 150};
  const idle = (phase: number) => (f < T.settle ? 0 : Math.sin((f - T.settle) / 38 + phase) * 2.5 * tween(f, T.settle, 30));
  const lineT = (i: number) => tween(f, T.lines + i * T.lineGap, T.lineDur);
  const factCols: Col[] = ['order_date_key', 'customer_key', 'product_key', 'store_key'].map((n, i) => ({n, k: true, lit: tween(f, T.lines + i * T.lineGap + T.lineDur - 4, 6) * (1 - tween(f, T.caption + 10, 20))}))
    .concat([{n: 'quantity', m: true}, {n: 'net_amount', m: true}]);
  return (
    <AbsoluteFill style={{background: C.paper}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        {dims.map((d, i) => {
          const sx = d.x < fx ? d.x + dw : d.x, sy = d.y + HH + 34, ex = d.x < fx ? fx : fx + fw, ey = fy + HH + 34 + i * RH;
          return <path key={d.title} d={`M${sx} ${sy + idle(i)} C${(sx + ex) / 2} ${sy} ${(sx + ex) / 2} ${ey} ${ex} ${ey + idle(9)}`}
            pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - lineT(i)} fill="none" stroke={C.key} strokeWidth={4} strokeLinecap="round" />;
        })}
        {dims.map((d, i) => <Card key={d.title} w={dw} {...d} t={tween(f, T.dims + i * T.dimGap, 16)} drift={idle(i * 1.7)} />)}
        <Card x={fx} y={fy} w={fw} title="fact_sales" icon="receipt" fact cols={factCols} t={tween(f, T.fact, 18)} drift={idle(9)} />
        <text x={960} y={112} textAnchor="middle" fontFamily={font.sans} fontWeight={700} fontSize={56} fill={C.ink}
          opacity={tween(f, T.title, 12)}>The star schema</text>
        <text x={960} y={945} textAnchor="middle" fontFamily={font.sans} fontSize={30} fill={C.muted}
          opacity={tween(f, T.caption, 15)} transform={`translate(0 ${(1 - tween(f, T.caption, 15)) * 12})`}>
          Numbers about events in the middle. Descriptions you slice them by around the edge.</text>
      </svg>
    </AbsoluteFill>);
};
