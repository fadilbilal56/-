import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

export const C = {
  nile: '#0B2A5B',
  nileDeep: '#05173A',
  mustard: '#E3A82B',
  black: '#050505',
  white: '#FFFFFF',
};

export const font = 'Cairo, sans-serif';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Film grain that changes every frame. */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.12}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width="100%" height="100%">
        <filter id={`g${f % 8}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 8} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${f % 8})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.7}) => (
  <AbsoluteFill
    style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`, pointerEvents: 'none'}}
  />
);

/** Small handheld-camera wobble. */
export const useShake = (amp = 6, speed = 1) => {
  const f = useCurrentFrame() * speed;
  return {
    x: Math.sin(f * 0.21) * amp + Math.sin(f * 0.53) * amp * 0.4,
    y: Math.cos(f * 0.17) * amp * 0.8 + Math.sin(f * 0.71) * amp * 0.3,
    r: Math.sin(f * 0.11) * amp * 0.05,
  };
};

/** Photo with Ken-Burns move. focus = transform-origin in %. */
export const Photo: React.FC<{
  src: string;
  dur: number;
  from?: number;
  to?: number;
  fx?: number;
  fy?: number;
  panX?: number;
  panY?: number;
  filter?: string;
  fit?: 'cover' | 'contain';
}> = ({src, dur, from = 1.05, to = 1.18, fx = 50, fy = 50, panX = 0, panY = 0, filter, fit = 'cover'}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, dur], [0, 1], clamp);
  const s = from + (to - from) * p;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.black}}>
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: fit,
          objectPosition: `${fx}% ${fy}%`,
          transformOrigin: `${fx}% ${fy}%`,
          transform: `translate(${panX * p}px, ${panY * p}px) scale(${s})`,
          filter,
        }}
      />
    </AbsoluteFill>
  );
};

/** Headline band that slides in from the right (RTL). */
export const Headline: React.FC<{text: string; delay?: number; size?: number; y?: number; accent?: string}> = ({
  text,
  delay = 4,
  size = 76,
  y = 1380,
  accent = C.mustard,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: f - delay, fps, config: {damping: 18, stiffness: 180}});
  return (
    <div style={{position: 'absolute', top: y, right: 0, left: 0, display: 'flex', justifyContent: 'flex-start', direction: 'rtl'}}>
      <div
        style={{
          transform: `translateX(${(1 - sp) * 1100}px)`,
          background: C.nile,
          borderRight: `22px solid ${accent}`,
          padding: '18px 44px 26px 50px',
          maxWidth: 960,
          boxShadow: '0 20px 60px rgba(0,0,0,.45)',
        }}
      >
        <div style={{fontFamily: font, fontWeight: 900, fontSize: size, lineHeight: 1.25, color: C.white}}>{text}</div>
      </div>
    </div>
  );
};

/** Big number / label stamp. */
export const Stamp: React.FC<{big: string; small: string; delay?: number}> = ({big, small, delay = 3}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: f - delay, fps, config: {damping: 12, stiffness: 220}});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 260, direction: 'rtl'}}>
      <div style={{transform: `scale(${0.4 + sp * 0.6})`, opacity: sp, textAlign: 'center'}}>
        <div style={{fontFamily: font, fontWeight: 1000, fontSize: 300, lineHeight: 1, color: C.mustard, textShadow: '0 12px 50px rgba(0,0,0,.6)'}}>
          {big}
        </div>
        <div style={{fontFamily: font, fontWeight: 800, fontSize: 70, color: C.white, background: C.black, padding: '4px 34px 12px'}}>{small}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Text revealed right-to-left with a wipe. cutAt < 1 leaves it unfinished. */
export const WipeText: React.FC<{
  text: string;
  start?: number;
  len?: number;
  cutAt?: number;
  size?: number;
  color?: string;
  weight?: number;
  style?: React.CSSProperties;
}> = ({text, start = 0, len = 30, cutAt = 1, size = 80, color = C.white, weight = 800, style}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [start, start + len], [0, cutAt], {...clamp, easing: Easing.out(Easing.cubic)});
  return (
    <div
      style={{
        fontFamily: font,
        fontWeight: weight,
        fontSize: size,
        color,
        direction: 'rtl',
        lineHeight: 1.35,
        clipPath: `inset(0 0 0 ${(1 - p) * 100}%)`,
        ...style,
      }}
    >
      {text}
    </div>
  );
};

export const Triangles: React.FC<{seed?: number; progress: number}> = ({seed = 0, progress}) => {
  const shapes = [
    {pts: '1080,0 1080,700 420,0', c: C.nile, o: 0.9},
    {pts: '1080,220 1080,980 700,600', c: C.mustard, o: 0.85},
    {pts: '0,1920 0,1300 560,1920', c: C.nile, o: 0.9},
    {pts: '0,1620 0,1920 300,1920', c: C.white, o: 0.9},
  ];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
      {shapes.map((s, i) => {
        const k = interpolate(progress, [i * 0.08, i * 0.08 + 0.5], [0, 1], clamp);
        const dx = (i % 2 === 0 ? 1 : -1) * (1 - k) * 700 * (seed % 2 ? -1 : 1);
        return <polygon key={i} points={s.pts} fill={s.c} opacity={s.o} transform={`translate(${dx},0)`} />;
      })}
    </svg>
  );
};
