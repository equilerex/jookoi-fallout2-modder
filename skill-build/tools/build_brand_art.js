// Writes docs/banner.svg, logo.svg, divider.svg and icon-*.svg.
// Palette: greys, browns, ambers, creams. No teal, green or blue. All art is original, no external fonts or images.
// Usage: node skill-build/tools/build_brand_art.js
const fs = require('fs');
const path = require('path');
const docs = path.join(__dirname, '..', '..', 'docs');

// Seeded, so a rebuild gives the same file.
let seed = 2241;
const rand = (min, max) => {
  seed = (seed * 16807) % 2147483647;
  return +(min + (seed / 2147483647) * (max - min)).toFixed(1);
};

// Heavy condensed stencil letters on a 40x70 grid. The gaps between strokes are the stencil bridges.
const glyphs = {
  F: ['0,0 12,0 12,70 0,70', '15,0 40,0 38,13 15,13', '15,28 33,28 32,41 15,41'],
  A: ['0,70 0,12 10,0 18,0 18,13 12,16 12,70', '22,0 30,0 40,12 40,70 28,70 28,16 22,13', '14,38 26,38 26,50 14,50'],
  L: ['0,0 12,0 12,70 0,70', '15,57 38,57 40,70 15,70'],
  O: ['0,12 10,0 18,0 18,13 12,16 12,54 18,57 18,70 10,70 0,58', '22,0 30,0 40,12 40,58 30,70 22,70 22,57 28,54 28,16 22,13'],
  U: ['0,0 12,0 12,54 16,57 24,57 28,54 28,0 40,0 40,58 30,70 10,70 0,58'],
  T: ['0,0 18,0 18,13 0,13', '22,0 40,0 40,13 22,13', '14,16 26,16 26,70 14,70'],
  M: ['0,0 12,0 20,22 20,44 12,26 12,70 0,70', '28,0 40,0 40,70 28,70 28,26 22,40 22,18'],
  D: ['0,0 12,0 12,70 0,70', '15,0 30,0 40,12 40,58 30,70 15,70 15,57 28,54 28,16 15,13'],
  I: ['14,0 26,0 26,70 14,70'],
  N: ['0,0 12,0 12,70 0,70', '15,0 28,42 28,0 40,0 40,70 28,70 15,28'],
  G: ['0,12 10,0 40,0 38,13 16,13 12,16 12,54 16,57 18,57 18,70 10,70 0,58', '22,57 28,54 28,44 20,44 20,32 40,32 40,58 30,70 22,70'],
  K: ['0,0 12,0 12,70 0,70', '26,0 40,0 24,33 15,33', '15,37 25,37 40,70 26,70'],
  2: ['0,12 10,0 30,0 40,12 40,28 34,36 26,30 28,26 28,16 24,13 16,13 12,16 12,22 0,22', '32,39 12,57 40,57 40,70 0,70 0,56 23,34'],
};

function word(text, x, y, size, gap = 9) {
  const scale = size / 70;
  let cursor = 0;
  let shapes = '';
  for (const letter of text) {
    if (letter !== ' ') {
      for (const points of glyphs[letter]) shapes += `<polygon transform="translate(${cursor} 0)" points="${points}"/>`;
    }
    cursor += letter === ' ' ? 24 : 40 + gap;
  }
  return `<g transform="translate(${x} ${y}) scale(${scale.toFixed(3)})">${shapes}</g>`;
}

const rivet = (x, y, r = 6) =>
  `<circle cx="${x}" cy="${y + 1.5}" r="${r}" fill="#000" opacity=".6"/><circle cx="${x}" cy="${y}" r="${r}" fill="url(#rivet)"/>`;

// Shared gradients and grime filters.
const defs = `<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a5446"/><stop offset=".5" stop-color="#3b372e"/><stop offset="1" stop-color="#24211b"/></linearGradient>
<linearGradient id="amber" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d467"/><stop offset=".55" stop-color="#c99a24"/><stop offset="1" stop-color="#8a5a14"/></linearGradient>
<radialGradient id="rivet" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#b0a68c"/><stop offset=".5" stop-color="#5f5747"/><stop offset="1" stop-color="#1d1a14"/></radialGradient>
<filter id="rust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".018 .03" numOctaves="5" seed="7"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .22  0 0 0 0 .08  5 0 0 0 -2.4"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="3" seed="3"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.6 0 0 0 -1.15"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="worn" x="-5%" y="-10%" width="110%" height="120%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="11" result="noise"/><feDisplacementMap in="SourceGraphic" in2="noise" scale="4" xChannelSelector="R" yChannelSelector="G" result="rough"/><feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="3" seed="5"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -10 0 0 0 7.4"/><feComposite in="rough" operator="in"/></filter>`;

// Hex plate with the dependency-graph nodes, drawn on a 120x120 grid.
const badge = `<polygon points="60,3 111,32 111,89 60,118 9,89 9,32" fill="url(#steel)" stroke="#14120d" stroke-width="5" stroke-linejoin="round"/>
<polygon points="60,3 111,32 111,89 60,118 9,89 9,32" fill="#000" filter="url(#rust)" opacity=".85"/>
<polygon points="60,15 100,38 100,83 60,106 20,83 20,38" fill="#17130d" stroke="#8d8268" stroke-width="2.5"/>
<g stroke="#b08a4a" stroke-width="4" fill="none"><path d="M60 62V34M60 62L85 77M60 62L35 77"/><path d="M60 34L85 77H35Z" opacity=".4" stroke-width="2.5"/></g>
<g stroke="#0f0c08" stroke-width="2.5"><circle cx="60" cy="34" r="9" fill="#e8c14a"/><circle cx="85" cy="77" r="9" fill="#a4521f"/><circle cx="35" cy="77" r="9" fill="#8b8574"/><circle cx="60" cy="62" r="11" fill="#efe3bc"/></g>
${[[60, 9], [105, 35], [105, 86], [60, 112], [15, 86], [15, 35]].map(([x, y]) => rivet(x, y, 3.2)).join('')}`;

function banner() {
  const W = 1200;
  const H = 280;
  const plate = 'M14 30L40 18 420 22 432 14 800 20 1150 16 1186 34 1182 120 1190 132 1184 250 1158 266 760 260 748 268 330 262 44 266 16 244 20 160 12 148Z';

  let dirt = '';
  for (let i = 0; i < 240; i++) {
    const top = i % 2 === 0;
    dirt += `<circle cx="${rand(0, W)}" cy="${top ? rand(0, 20) : rand(262, H)}" r="${rand(1, 6)}" fill="${['#2b2015', '#3a2b1a', '#1a140d'][i % 3]}"/>`;
  }

  let grass = '';
  for (let i = 0; i < 170; i++) {
    const x = rand(20, W - 20);
    // Grass grows in clumps, thinner behind the middle of the sign.
    const tall = Math.sin(x / 63) + Math.sin(x / 27) > 0.2 ? rand(10, 30) : rand(3, 11);
    grass += `<path d="M${x} ${rand(10, 18)}q${rand(-7, 7)} ${-tall / 3} ${rand(-13, 13)} ${tall}" stroke="${['#6e5a2e', '#8a7136', '#4d3f22'][i % 3]}" stroke-width="${rand(1, 2.4)}"/>`;
  }

  let scratches = '';
  for (let i = 0; i < 45; i++) {
    scratches += `<path d="M${rand(30, 1160)} ${rand(30, 245)}l${rand(-34, 34)} ${rand(-9, 9)}" stroke="${i % 3 ? '#0d0b08' : '#a89c7e'}" stroke-width="${rand(0.5, 1.6)}" opacity="${rand(0.25, 0.65)}"/>`;
  }

  let hazard = '';
  for (let x = -20; x < W; x += 34) hazard += `<path d="M${x} 252l18-22h17l-18 22z"/>`;

  const title = word('MODDING TOOLKIT', 232, 112, 74);
  const kicker = word('FALLOUT 2', 234, 52, 36, 16);

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Fallout 2 modding toolkit: for sfall and Community Edition">
<style>.sub{font-family:'Courier New',Courier,monospace;font-weight:700}.lamp{animation:flicker 5s steps(1) infinite}.late{animation-delay:1.7s}@keyframes flicker{7%,11%,63%{opacity:.35}9%,13%,66%{opacity:1}}@media (prefers-reduced-motion:reduce){.lamp{animation:none}}</style>
<defs>${defs}
<radialGradient id="glow"><stop offset="0" stop-color="#ffd978" stop-opacity=".75"/><stop offset="1" stop-color="#ffb020" stop-opacity="0"/></radialGradient>
<clipPath id="plate"><path d="${plate}"/></clipPath></defs>
<rect width="${W}" height="${H}" rx="6" fill="#0e0b07"/>
${dirt}
<path d="${plate}" fill="url(#steel)" stroke="#080705" stroke-width="5"/>
<g clip-path="url(#plate)">
<rect width="${W}" height="${H}" filter="url(#rust)" opacity=".65"/>
<rect width="${W}" height="${H}" filter="url(#grain)" opacity=".55"/>
<g fill="#c99a24" opacity=".72" filter="url(#worn)">${hazard}</g>
<rect y="228" width="${W}" height="2.5" fill="#000" opacity=".7"/>
<path d="M206 20V228M986 20V228" stroke="#0b0a07" stroke-width="4"/><path d="M209 20V228M989 20V228" stroke="#8d8268" stroke-width="1.2" opacity=".5"/>
${scratches}
</g>
<path d="${plate}" fill="none" stroke="#8d8268" stroke-width="1.2" opacity=".55"/>
<g fill="none" stroke-linecap="round">${grass}</g>
${[36, 228].flatMap(y => [36, 190, 222, 970, 1004, 1164].map(x => rivet(x, y - (y > 100 ? 14 : -6)))).join('')}
<g transform="translate(46 62) scale(1.2)">${badge}</g>
<g fill="#000" opacity=".75" transform="translate(4 5)">${kicker}${title}</g>
<g fill="#cfc3a0" filter="url(#worn)">${kicker}</g>
<g fill="url(#amber)" filter="url(#worn)">${title}</g>
<text class="sub" x="234" y="214" font-size="19" fill="#b9ad8c" textLength="720" lengthAdjust="spacingAndGlyphs">sfall // Community Edition // graphs, references, AI skill</text>
<g transform="translate(1008 58)"><rect width="150" height="140" rx="10" fill="#1c1a14" stroke="#080705" stroke-width="4"/><rect x="11" y="11" width="128" height="100" rx="14" fill="#1a1206" stroke="#8d8268" stroke-width="2"/>
<g class="sub" font-size="13" fill="#e8b445"><text x="22" y="35">&gt; SCAN .INT</text><text x="22" y="54">QUESTS .. OK</text><text x="22" y="73">GVARS ... OK</text><text x="22" y="92">DIALOG .. OK</text></g>
<path d="M11 24H139M11 43H139M11 62H139M11 81H139M11 100H139" stroke="#000" stroke-width="3" opacity=".3"/>
<g fill="#14120d" stroke="#8d8268" stroke-width="1.5"><circle cx="34" cy="126" r="7"/><circle cx="58" cy="126" r="7"/></g><path d="M82 122H130M82 127H130M82 132H130" stroke="#080705" stroke-width="2.5"/></g>
<g class="lamp late"><circle cx="958" cy="70" r="26" fill="url(#glow)"/><circle cx="958" cy="70" r="6" fill="#ffe9a8"/></g>
</svg>
`;
}

const logo = `<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120" role="img" aria-label="Fallout 2 modding toolkit logo">
<defs>${defs}</defs>
${badge}
</svg>
`;

// Square steel tile behind each README icon, 96x96.
const tile = (label, art) => `<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96" role="img" aria-label="${label}">
<defs>${defs}</defs>
<rect x="2" y="2" width="92" height="92" rx="9" fill="url(#steel)" stroke="#14120d" stroke-width="4"/>
<rect x="2" y="2" width="92" height="92" rx="9" fill="#000" filter="url(#rust)" opacity=".75"/>
<rect x="7" y="7" width="82" height="82" rx="6" fill="none" stroke="#8d8268" stroke-width="1.2" opacity=".6"/>
<g stroke-linejoin="round">${art}</g>
${[[11, 11], [85, 11], [11, 85], [85, 85]].map(([x, y]) => rivet(x, y, 3)).join('')}
</svg>
`;

const node = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="#14120d" stroke-width="2.5"/>`;

const icons = {
  graph: ['Dependency graph', `<path d="M48 48L27 28M48 48L72 33M48 48L32 71M48 48L68 69M27 28L72 33" stroke="#b08a4a" stroke-width="3.5" fill="none"/>`
    + node(27, 28, 8, '#d9a93a') + node(72, 33, 8, '#a4521f') + node(32, 71, 8, '#8b8574') + node(68, 69, 7, '#c9a46a') + node(48, 48, 11, '#efe3bc')],
  references: ['References', `<g stroke="#14120d" stroke-width="3"><path d="M17 26Q32 19 46 29V75Q32 68 17 73Z" fill="#efe3bc"/><path d="M79 26Q64 19 50 29V75Q64 68 79 73Z" fill="#d8c796"/></g>
<path d="M23 36l16 2M23 46l16 2M23 56l16 2M57 38l16-2M57 48l16-2M57 58l16-2" stroke="#6b4a26" stroke-width="3"/>`],
  skill: ['AI skill', `<g stroke="#14120d" stroke-width="3"><path d="M46 17L54 41 78 49 54 57 46 81 38 57 14 49 38 41Z" fill="#d9a93a"/><path d="M73 14l4 9 9 4-9 4-4 9-4-9-9-4 9-4Z" fill="#efe3bc"/></g>`],
  facts: ['Little-known facts', `<g stroke="#14120d" stroke-width="3"><path d="M48 16C32 16 25 28 25 39C25 49 34 53 37 62H59C62 53 71 49 71 39C71 28 64 16 48 16Z" fill="#e8b445"/><path d="M37 66H59V74H37ZM41 76H55V82H41Z" fill="#8b8574"/></g>
<path d="M40 58L44 40L48 47L52 40L56 58" stroke="#6b4a26" stroke-width="2.5" fill="none"/>`],
};

// A rusty pipe with a bolted coupling in the middle.
const divider = `<svg xmlns="http://www.w3.org/2000/svg" width="900" height="20" viewBox="0 0 900 20" role="img" aria-label="">
<defs>${defs}</defs>
<rect x="0" y="7" width="900" height="6" fill="#6b5a40"/><rect x="0" y="7" width="900" height="6" fill="#000" filter="url(#rust)"/><path d="M0 8H900" stroke="#c9b98f" stroke-width="1" opacity=".5"/>
<rect x="412" y="3" width="76" height="14" rx="3" fill="url(#steel)" stroke="#14120d" stroke-width="2"/>
${[424, 450, 476].map(x => rivet(x, 10, 3.5)).join('')}
</svg>
`;

fs.writeFileSync(path.join(docs, 'divider.svg'), divider);
for (const [name, [label, art]] of Object.entries(icons)) fs.writeFileSync(path.join(docs, `icon-${name}.svg`), tile(label, art));
fs.writeFileSync(path.join(docs, 'banner.svg'), banner());
fs.writeFileSync(path.join(docs, 'logo.svg'), logo);
console.log('wrote banner, logo, divider and icons to docs/');
