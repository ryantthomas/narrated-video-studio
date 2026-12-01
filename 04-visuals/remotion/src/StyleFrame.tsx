import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as inter} from '@remotion/google-fonts/Inter';
import {loadFont as jbm} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as grotesk} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as plexSans} from '@remotion/google-fonts/IBMPlexSans';
import {loadFont as plexMono} from '@remotion/google-fonts/IBMPlexMono';

const w = {weights: ['400', '600', '700'], subsets: ['latin']} as const;
const F = {
  inter: inter('normal', w).fontFamily, jbm: jbm('normal', {weights: ['400', '700'], subsets: ['latin']}).fontFamily,
  grotesk: grotesk('normal', {weights: ['500', '700'], subsets: ['latin']}).fontFamily,
  plexSans: plexSans('normal', w).fontFamily, plexMono: plexMono('normal', {weights: ['400', '600'], subsets: ['latin']}).fontFamily,
};

// Semantic colors are Okabe-Ito based in every direction: facts = orange, dims = blue, keys = gray.
export type Theme = {
  name: string; bg: string; grid?: string; ink: string; muted: string; sans: string; mono: string;
  fact: string; factFill: string; dim: string; dimFill: string; key: string; cardFill: string;
  stroke: number; radius: number; shadow: 'none' | 'long' | 'offset' | 'glow'; filled: boolean;
};
export const THEMES: Record<string, Theme> = {
  midnight: {name: 'A · Midnight Flat', bg: '#0E1A2B', ink: '#F2F5FA', muted: '#93A4BC', sans: F.inter, mono: F.jbm,
    fact: '#E69F00', factFill: '#E69F00', dim: '#56B4E9', dimFill: '#56B4E9', key: '#8A97AB', cardFill: '#18283F',
    stroke: 0, radius: 28, shadow: 'long', filled: true},
  paper: {name: 'B · Paper & Ink', bg: '#F5EFE3', ink: '#1E2230', muted: '#5D6272', sans: F.grotesk, mono: F.jbm,
    fact: '#B86E00', factFill: '#F4C46A', dim: '#0072B2', dimFill: '#9FD3F2', key: '#6B7080', cardFill: '#FFFDF8',
    stroke: 5, radius: 18, shadow: 'offset', filled: true},
  blueprint: {name: 'C · Blueprint Line', bg: '#0B1220', grid: '#16223A', ink: '#E6EDF7', muted: '#8EA0BA', sans: F.plexSans, mono: F.plexMono,
    fact: '#F0A830', factFill: 'transparent', dim: '#5EC3F5', dimFill: 'transparent', key: '#7C8AA0', cardFill: '#0B1220',
    stroke: 3, radius: 14, shadow: 'glow', filled: false},
};

// ---- simple vector icons (24x24 grid, drawn as strokes) ----
const Icon: React.FC<{kind: string; x: number; y: number; s: number; c: string; sw: number}> = ({kind, x, y, s, c, sw}) => {
  const p = {fill: 'none', stroke: c, strokeWidth: sw, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const body: Record<string, React.ReactNode> = {
    calendar: <><rect x={3} y={5} width={18} height={16} rx={3} {...p} /><path d="M3 10h18M8 3v4M16 3v4" {...p} /></>,
    person: <><circle cx={12} cy={8} r={4} {...p} /><path d="M4 21c1.5-4.5 4.5-6 8-6s6.5 1.5 8 6" {...p} /></>,
    bag: <><path d="M6 7h12l-1 14H7L6 7z" {...p} /><path d="M9 7V5a3 3 0 0 1 6 0v2" {...p} /></>,
    store: <><path d="M4 10h16v11H4z" {...p} /><path d="M3 10l2-6h14l2 6M10 21v-6h4v6" {...p} /></>,
    receipt: <><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z" {...p} /><path d="M9 8h6M9 12h6" {...p} /></>,
  };
  return <g transform={`translate(${x},${y}) scale(${s / 24})`}>{body[kind]}</g>;
};

type Col = {n: string; k?: boolean; m?: boolean};
const Card: React.FC<{t: Theme; x: number; y: number; wd: number; title: string; icon: string; cols: Col[]; fact?: boolean}> =
({t, x, y, wd, title, icon, cols, fact}) => {
  const accent = fact ? t.fact : t.dim, head = fact ? t.factFill : t.dimFill;
  const hh = 76, rh = 50, h = hh + cols.length * rh + 18;
  const headInk = t.filled ? (t.name.startsWith('A') ? '#0E1A2B' : t.ink) : accent;
  return (
    <g>
      {t.shadow === 'long' && <rect x={x + 14} y={y + 14} width={wd} height={h} rx={t.radius} fill="#000" opacity={0.28} />}
      {t.shadow === 'offset' && <rect x={x + 10} y={y + 10} width={wd} height={h} rx={t.radius} fill={t.ink} />}
      <rect x={x} y={y} width={wd} height={h} rx={t.radius} fill={t.cardFill} stroke={t.filled ? (t.stroke ? t.ink : 'none') : accent}
        strokeWidth={t.stroke || 0} filter={t.shadow === 'glow' ? 'url(#glow)' : undefined} />
      <path d={`M${x} ${y + hh} V${y + t.radius} Q${x} ${y} ${x + t.radius} ${y} H${x + wd - t.radius} Q${x + wd} ${y} ${x + wd} ${y + t.radius} V${y + hh} Z`}
        fill={t.filled ? head : 'none'} stroke={t.filled && t.stroke ? t.ink : 'none'} strokeWidth={t.stroke} />
      {!t.filled && <line x1={x} y1={y + hh} x2={x + wd} y2={y + hh} stroke={accent} strokeWidth={t.stroke} />}
      <Icon kind={icon} x={x + 22} y={y + 18} s={40} c={headInk} sw={2.2} />
      <text x={x + 76} y={y + 50} fontFamily={t.mono} fontWeight={700} fontSize={30} fill={headInk}>{title}</text>
      {cols.map((c, i) => (
        <g key={c.n}>
          <circle cx={x + 34} cy={y + hh + 34 + i * rh} r={7} fill={c.k ? t.key : c.m ? t.fact : t.dim} />
          <text x={x + 56} y={y + hh + 44 + i * rh} fontFamily={t.mono} fontSize={27} fill={c.k ? t.muted : t.ink}>{c.n}</text>
        </g>))}
    </g>);
};

// Placeholder channel mark: three stacked bars = "stats on stats on stats". Replace with the user's own vector logo.
export const PlaceholderLogo: React.FC<{t: Theme; x: number; y: number}> = ({t, x, y}) => (
  <g transform={`translate(${x},${y})`}>
    {[0, 1, 2].map(i => <rect key={i} x={i * 10} y={36 - i * 16} width={44 - i * 8} height={12} rx={6}
      fill={[t.dim, t.fact, t.ink][i]} />)}
    <text x={66} y={44} fontFamily={t.sans} fontSize={30} fill={t.ink}>
      <tspan fontWeight={700}>Stats</tspan><tspan fill={t.muted}>On</tspan><tspan fontWeight={700}>Stats</tspan><tspan fill={t.muted}>On</tspan><tspan fontWeight={700}>Stats</tspan>
    </text>
    <text x={66} y={72} fontFamily={t.mono} fontSize={16} fill={t.muted}>PLACEHOLDER LOGO</text>
  </g>);

export const StyleFrame: React.FC<{theme: string}> = ({theme}) => {
  const t = THEMES[theme];
  const fx = 760, fy = 330, fw = 400;
  const dims = [
    {x: 150, y: 150, title: 'dim_date', icon: 'calendar', cols: [{n: 'date_key', k: true}, {n: 'month_name'}, {n: 'holiday_name'}]},
    {x: 1370, y: 150, title: 'dim_customer', icon: 'person', cols: [{n: 'customer_key', k: true}, {n: 'customer_city'}, {n: 'row_effective_date'}]},
    {x: 150, y: 640, title: 'dim_product', icon: 'bag', cols: [{n: 'product_key', k: true}, {n: 'product_name'}, {n: 'category_name'}]},
    {x: 1370, y: 640, title: 'dim_store', icon: 'store', cols: [{n: 'store_key', k: true}, {n: 'store_city'}, {n: 'store_region'}]},
  ];
  const dw = 400, dh = 76 + 3 * 50 + 18, fh = 76 + 6 * 50 + 18;
  return (
    <AbsoluteFill style={{background: t.bg}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          {t.grid && <pattern id="grid" width={48} height={48} patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke={t.grid} strokeWidth={1.5} /></pattern>}
        </defs>
        {t.grid && <rect width={1920} height={1080} fill="url(#grid)" />}
        {dims.map((d, i) => {  // join line: dimension's key row -> matching FK row in the fact
          const sx = d.x < fx ? d.x + dw : d.x, sy = d.y + 76 + 34, ex = d.x < fx ? fx : fx + fw, ey = fy + 76 + 34 + i * 50;
          return <path key={d.title} d={`M${sx} ${sy} C${(sx + ex) / 2} ${sy} ${(sx + ex) / 2} ${ey} ${ex} ${ey}`}
            fill="none" stroke={t.key} strokeWidth={4} strokeDasharray={t.filled ? undefined : '10 10'} />;
        })}
        {dims.map(d => <Card key={d.title} t={t} wd={dw} {...d} />)}
        <Card t={t} x={fx} y={fy} wd={fw} title="fact_sales" icon="receipt" fact
          cols={[{n: 'order_date_key', k: true}, {n: 'customer_key', k: true}, {n: 'product_key', k: true}, {n: 'store_key', k: true},
                 {n: 'quantity', m: true}, {n: 'net_amount', m: true}]} />
        <text x={960} y={92} textAnchor="middle" fontFamily={t.sans} fontWeight={700} fontSize={56} fill={t.ink} dy={20}>The star schema</text>
        <text x={960} y={945} textAnchor="middle" fontFamily={t.sans} fontSize={30} fill={t.muted}>
          Numbers about events in the middle. Descriptions you slice them by around the edge.</text>
        <PlaceholderLogo t={t} x={60} y={24} />
        <text x={1860} y={60} textAnchor="end" fontFamily={t.mono} fontSize={18} fill={t.muted}>{t.name}</text>
      </svg>
    </AbsoluteFill>);
};
