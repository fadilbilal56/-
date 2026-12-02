// 0–10 s : ordinary, dull daily life → 1 s of silence → colour flash
import React from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, Easing} from 'remotion';
import {C, font, clamp, Grain, Vignette, useShake, WipeText, Fit, useLayout} from './kit';

const dull = 'grayscale(0.85) contrast(0.9) brightness(0.9)';

/** Medium shot, eye level: a person staring at a phone in a noisy night street. */
const CityPhone: React.FC = () => {
  const f = useCurrentFrame();
  const sh = useShake(5);
  const {W, wide} = useLayout();
  const lights = Array.from({length: wide ? 40 : 26}, (_, i) => {
    const speed = 3 + (i % 5) * 2.2;
    const dir = i % 2 ? 1 : -1;
    const x = ((i * 173 + f * speed * dir) % (W + 420) + W + 420) % (W + 420) - 210;
    const y = (wide ? 640 : 1180) + (i % 7) * (wide ? 45 : 70) + Math.sin(i) * 30;
    const r = 30 + (i % 4) * 22;
    const col = i % 3 === 0 ? '255,170,90' : i % 3 === 1 ? '255,255,235' : '230,60,50';
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: r, height: r, borderRadius: '50%', background: `rgba(${col},0.55)`, filter: 'blur(14px)'}} />;
  });
  const buildings = Array.from({length: Math.ceil(W / 165) + 1}, (_, i) => (
    <div
      key={i}
      style={{
        position: 'absolute',
        left: i * 165 - 40,
        bottom: wide ? 330 : 560,
        width: 150,
        height: (600 + ((i * 137) % 500)) * (wide ? 0.6 : 1),
        background: '#1b1f27',
        backgroundImage: 'radial-gradient(rgba(255,220,150,.35) 2px, transparent 3px)',
        backgroundSize: '26px 34px',
        filter: 'blur(5px)',
      }}
    />
  ));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#11141b, #2a2d33 60%, #1a1b1f)', filter: dull}}>
      <AbsoluteFill style={{transform: `translate(${sh.x * 0.5}px, ${sh.y * 0.5}px) scale(1.08)`}}>
        {buildings}
        {lights}
      </AbsoluteFill>
      {/* silhouette */}
      <AbsoluteFill style={{transform: `translate(${sh.x}px, ${sh.y}px) rotate(${sh.r}deg)`}}>
        <Fit scale={0.8} fy={1245}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <defs>
            <radialGradient id="glow" cx="50%" cy="40%" r="50%">
              <stop offset="0%" stopColor="rgba(190,210,255,0.55)" />
              <stop offset="100%" stopColor="rgba(190,210,255,0)" />
            </radialGradient>
          </defs>
          <path d="M150 1920 C170 1500 260 1330 540 1290 C820 1330 910 1500 930 1920 Z" fill="#08090b" />
          <rect x="478" y="1150" width="124" height="170" fill="#08090b" />
          <ellipse cx="540" cy="1030" rx="150" ry="185" fill="#0b0c0f" transform="rotate(8 540 1030)" />
          <ellipse cx="560" cy="1120" rx="210" ry="160" fill="url(#glow)" />
          <path d="M330 1920 C360 1700 420 1600 470 1560 L610 1560 C660 1600 720 1700 750 1920 Z" fill="#050506" />
          <rect x="455" y="1430" width="170" height="250" rx="22" fill="#cfd8e8" transform="rotate(-8 540 1555)" />
          <rect x="468" y="1446" width="144" height="218" rx="12" fill="#9aa6bb" transform="rotate(-8 540 1555)" />
        </svg>
        </Fit>
      </AbsoluteFill>
      <Vignette strength={0.85} />
      <Grain opacity={0.22} />
    </AbsoluteFill>
  );
};

/** Extreme close-up: a finger lazily scrolling a grey feed. */
const PhoneECU: React.FC = () => {
  const f = useCurrentFrame();
  const swipe = (a: number) => interpolate(f, [a, a + 18], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const scroll = (swipe(8) + swipe(34)) * 520;
  const fingerY = (a: number) => interpolate(f, [a - 6, a, a + 18, a + 24], [1500, 1350, 900, 1500], clamp);
  const fy = f < 30 ? fingerY(8) : fingerY(34);
  const cards = Array.from({length: 9}, (_, i) => (
    <div key={i} style={{margin: '0 60px 40px', height: 360, background: '#d9dbde', borderRadius: 26, padding: 34, direction: 'rtl'}}>
      <div style={{height: 150, background: '#b9bcc1', borderRadius: 16, marginBottom: 26}} />
      <div style={{height: 34, width: '85%', background: '#a4a7ad', borderRadius: 10, marginBottom: 18}} />
      <div style={{height: 34, width: '60%', background: '#b4b7bc', borderRadius: 10}} />
    </div>
  ));
  return (
    <AbsoluteFill style={{background: '#2b2d31', filter: dull}}>
      <Fit scale="cover">
      <AbsoluteFill style={{transform: 'scale(1.25) rotate(-3deg)', background: '#eceef0', paddingTop: 80}}>
        <div style={{transform: `translateY(${-scroll}px)`}}>{cards}</div>
      </AbsoluteFill>
      {/* finger */}
      <div
        style={{
          position: 'absolute',
          left: 430,
          top: fy,
          width: 300,
          height: 900,
          borderRadius: '150px 150px 60px 60px',
          background: 'linear-gradient(90deg,#5d4434,#8a6a55 45%,#5a4232)',
          boxShadow: '0 30px 80px rgba(0,0,0,.5)',
          transform: 'rotate(-10deg)',
        }}
      >
        <div style={{position: 'absolute', left: 70, top: 40, width: 160, height: 190, borderRadius: '80px 80px 40px 40px', background: 'rgba(230,200,190,.45)'}} />
      </div>
      </Fit>
      <Vignette strength={0.6} />
      <Grain opacity={0.18} />
    </AbsoluteFill>
  );
};

/** Medium shot at eye level: tired reflection in a morning mirror. */
const Mirror: React.FC = () => {
  const f = useCurrentFrame();
  const sh = useShake(3);
  const push = interpolate(f, [0, 75], [1, 1.07], clamp);
  return (
    <AbsoluteFill style={{background: '#9a9c9f', backgroundImage: 'linear-gradient(#8f9194 2px, transparent 2px), linear-gradient(90deg, #8f9194 2px, transparent 2px)', backgroundSize: '120px 120px', filter: dull}}>
      <Fit scale={0.76}>
      <AbsoluteFill style={{transform: `translate(${sh.x}px,${sh.y}px) scale(${push})`, alignItems: 'center', justifyContent: 'center'}}>
        <div style={{width: 820, height: 1240, borderRadius: 40, border: '26px solid #c9cbce', background: 'linear-gradient(160deg,#c3c7cc,#9ea3a9)', overflow: 'hidden', position: 'relative', boxShadow: '0 40px 90px rgba(0,0,0,.35)'}}>
          <svg width={820} height={1240} viewBox="0 0 820 1240" style={{position: 'absolute', inset: 0}}>
            <path d="M60 1240 C90 960 200 880 410 860 C620 880 730 960 760 1240 Z" fill="#4c5560" />
            <rect x="350" y="700" width="120" height="190" fill="#7b6455" />
            <ellipse cx="410" cy="560" rx="200" ry="245" fill="#86695a" />
            <path d="M210 520 C210 300 610 300 610 520 C600 400 520 350 410 350 C300 350 220 400 210 520 Z" fill="#2c2420" />
            {/* half-closed, flat eyes */}
            <ellipse cx="335" cy="575" rx="34" ry="14" fill="#f1ece8" />
            <ellipse cx="485" cy="575" rx="34" ry="14" fill="#f1ece8" />
            <circle cx="335" cy="578" r="11" fill="#2a1d17" />
            <circle cx="485" cy="578" r="11" fill="#2a1d17" />
            <rect x="290" y="548" width="90" height="22" fill="#86695a" />
            <rect x="440" y="548" width="90" height="22" fill="#86695a" />
            <path d="M300 535 L372 542 M448 542 L520 535" stroke="#2c2420" strokeWidth="10" strokeLinecap="round" />
            <path d="M370 700 L450 700" stroke="#4a3329" strokeWidth="9" strokeLinecap="round" />
          </svg>
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(120deg, rgba(255,255,255,.25), rgba(255,255,255,0) 40%)'}} />
        </div>
      </AbsoluteFill>
      </Fit>
      <Vignette strength={0.5} />
      <Grain opacity={0.16} />
    </AbsoluteFill>
  );
};

/** Extreme close-up of a tired eye with screen reflections. */
const Eye: React.FC<{colour?: boolean; lid?: number}> = ({colour = false}) => {
  const f = useCurrentFrame();
  const blink = interpolate(f, [18, 22, 26], [0, 1, 0], clamp);
  const lidTop = 330 + blink * 300;
  return (
    <AbsoluteFill style={{background: '#7a5c4c', filter: colour ? 'none' : dull, alignItems: 'center', justifyContent: 'center'}}>
      <Fit scale={1.3}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <clipPath id="almond">
            <path d="M40 960 C300 620 780 620 1040 960 C780 1300 300 1300 40 960 Z" />
          </clipPath>
          <radialGradient id="iris" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#1a0f0a" />
            <stop offset="55%" stopColor="#4a2e1c" />
            <stop offset="100%" stopColor="#1e120b" />
          </radialGradient>
        </defs>
        <rect width="1080" height="1920" fill="#7a5c4c" />
        <g clipPath="url(#almond)">
          <rect width="1080" height="1920" fill="#e9e3de" />
          <circle cx="540" cy="960" r="250" fill="url(#iris)" />
          <circle cx="540" cy="960" r="105" fill="#050302" />
          <rect x="590" y="860" width="70" height="110" rx="10" fill="rgba(220,230,255,.55)" />
          <rect x="430" y="1010" width="40" height="22" rx="6" fill="rgba(255,255,255,.25)" />
          {/* heavy upper lid */}
          <rect x="0" y="0" width="1080" height={620 + lidTop} fill="#7a5c4c" />
          <path d={`M0 ${620 + lidTop} Q540 ${560 + lidTop} 1080 ${620 + lidTop}`} stroke="#2b1a12" strokeWidth="16" fill="none" />
        </g>
        <path d="M40 960 C300 1300 780 1300 1040 960" stroke="#5a3e30" strokeWidth="8" fill="none" />
      </svg>
      </Fit>
      <Vignette strength={0.8} />
      <Grain opacity={0.2} />
    </AbsoluteFill>
  );
};

const FLASH = [C.nile, C.mustard, C.black, C.white, C.nile, C.mustard, C.white, C.black];

const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const bg = FLASH[Math.floor(f / 2) % FLASH.length];
  const txt = bg === C.white || bg === C.mustard ? C.nileDeep : C.white;
  return (
    <AbsoluteFill style={{background: bg, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: font, fontWeight: 1000, fontSize: 120, color: txt, textAlign: 'center', direction: 'rtl', lineHeight: 1.2, transform: `scale(${1.15 - f * 0.01})`}}>
        والخبر الذي
        <br />
        يُشكّلك <span style={{color: bg === C.nile || bg === C.black ? C.mustard : txt}}>هنا</span>
      </div>
    </AbsoluteFill>
  );
};

export const Scene1: React.FC = () => {
  const f = useCurrentFrame();
  const {wide} = useLayout();
  return (
    <AbsoluteFill style={{background: C.black}}>
      <Sequence durationInFrames={75}><CityPhone /></Sequence>
      <Sequence from={75} durationInFrames={60}><PhoneECU /></Sequence>
      <Sequence from={135} durationInFrames={75}><Mirror /></Sequence>
      <Sequence from={210} durationInFrames={45}><Eye /></Sequence>
      {/* on-screen line, part 1 (holds through the silence) */}
      <Sequence from={150} durationInFrames={135}>
        <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: wide ? 110 : 230}}>
          <WipeText text="الخبر العادي يمرّ..." len={28} size={92} weight={600} style={{textShadow: '0 4px 30px rgba(0,0,0,.8)', opacity: interpolate(f, [255, 284], [1, 0.35], clamp)}} />
        </AbsoluteFill>
      </Sequence>
      {/* 255–285 : one full second of silence on black */}
      <Sequence from={285} durationInFrames={15}><Flash /></Sequence>
    </AbsoluteFill>
  );
};

export {Eye};
