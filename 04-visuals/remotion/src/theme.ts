// LOCKED design system: "B · Paper & Ink" (chosen by user 2026-11-11).
// Semantic colors are Okabe-Ito based and fixed for the whole series.
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

// Fonts are vendored in public/fonts (OFL, from @fontsource): renders never depend on the network.
// loadFont() blocks rendering until each face is ready, so no fallback-font frames.
const face = (family: string, file: string, weight: string) =>
  loadFont({family, url: staticFile(`fonts/${file}`), weight, format: 'woff2'});
face('Space Grotesk', 'space-grotesk-latin-500-normal.woff2', '500');
face('Space Grotesk', 'space-grotesk-latin-700-normal.woff2', '700');
face('JetBrains Mono', 'jetbrains-mono-latin-400-normal.woff2', '400');
face('JetBrains Mono', 'jetbrains-mono-latin-700-normal.woff2', '700');

export const font = {sans: 'Space Grotesk', mono: 'JetBrains Mono'};
export const color = {
  paper: '#F5EFE3', card: '#FFFDF8', ink: '#1E2230', muted: '#5D6272',
  fact: '#B86E00', factText: '#9E5E00', factFill: '#F4C46A', // facts (factText = text-safe shade)
  dim: '#0072B2', dimFill: '#9FD3F2',        // dimensions
  key: '#6B7080',                            // keys / joins
  wrong: '#C24E00', wrongFill: '#F6C3A6',    // contrasting case: wrong (always paired with ✗)
  right: '#007A5A', rightFill: '#A8DCC9',    // contrasting case: right (always paired with ✓)
};
export const shape = {stroke: 5, radius: 18, shadowOffset: 10};
export const motion = {fps: 30, enter: 12, move: 15}; // frames: 400 ms / 500 ms, ease-in-out only
