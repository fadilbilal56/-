// 25–42 s : slower, closer, tilted — unfinished stories that leave a question
import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import {C, font, clamp, Grain, Vignette, Photo, WipeText, Fit, useLayout} from './kit';

const Tilt: React.FC<{deg: number; children: React.ReactNode}> = ({deg, children}) => (
  <AbsoluteFill style={{transform: `rotate(${deg}deg) scale(1.12)`}}>{children}</AbsoluteFill>
);

/** A headline that stops being written halfway — an open question. */
const Torn: React.FC<{text: string; top: number; start?: number; cut?: number}> = ({text, top, start = 12, cut = 0.62}) => {
  const f = useCurrentFrame();
  const {wide} = useLayout();
  const caret = Math.floor(f / 8) % 2 === 0 && f > start + 30;
  return (
    <div style={{position: 'absolute', top: wide ? top * 0.38 : top, right: 60, left: 40, display: 'flex', justifyContent: 'flex-start', direction: 'rtl'}}>
      <div style={{background: 'rgba(255,255,255,.94)', padding: '10px 30px 18px', borderRight: `14px solid ${C.mustard}`, display: 'flex', alignItems: 'center', gap: 10}}>
        <WipeText text={text} start={start} len={34} cutAt={cut} size={50} color={C.nileDeep} weight={900} style={{whiteSpace: 'nowrap'}} />
        <div style={{width: 6, height: 66, background: C.nileDeep, opacity: caret ? 1 : 0}} />
      </div>
    </div>
  );
};

/** The eye again — now in full colour, a front page reflected in the iris. */
const FocusedEye: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 85], [1, 1.25], clamp);
  return (
    <AbsoluteFill style={{background: '#6b4a3a', transform: `scale(${z})`}}>
      <Fit scale="cover">
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <clipPath id="alm2"><path d="M40 960 C300 560 780 560 1040 960 C780 1360 300 1360 40 960 Z" /></clipPath>
          <clipPath id="iris2"><circle cx="540" cy="960" r="260" /></clipPath>
          <radialGradient id="ir2" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(0,0,0,.9)" />
            <stop offset="45%" stopColor="rgba(60,35,20,.55)" />
            <stop offset="100%" stopColor="rgba(20,10,5,.95)" />
          </radialGradient>
        </defs>
        <rect width="1080" height="1920" fill="#6b4a3a" />
        <g clipPath="url(#alm2)">
          <rect width="1080" height="1920" fill="#f3eee9" />
          <g clipPath="url(#iris2)">
            <image href={staticFile('main.jpg')} x="250" y="760" width="580" height="400" preserveAspectRatio="xMidYMid slice" opacity="0.8" />
            <circle cx="540" cy="960" r="260" fill="url(#ir2)" />
          </g>
          <circle cx="540" cy="960" r={interpolate(f, [0, 40], [105, 70], clamp)} fill="#040201" />
          <circle cx="620" cy="880" r="26" fill="rgba(255,255,255,.85)" />
        </g>
        <path d="M40 960 C300 560 780 560 1040 960" stroke="#2a170e" strokeWidth="18" fill="none" />
      </svg>
      </Fit>
      <Vignette strength={0.85} />
    </AbsoluteFill>
  );
};

/** Hand turning a page of the paper. */
const PageTurn: React.FC = () => {
  const f = useCurrentFrame();
  const rot = interpolate(f, [20, 70], [0, -165], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const scanY = interpolate(f, [0, 90], [-200, 2100], clamp);
  return (
    <AbsoluteFill style={{background: '#0d0f12', perspective: 2400}}>
      <Tilt deg={3}>
        <Fit scale={0.74} fy={832}>
        <Img src={staticFile('page.jpg')} style={{position: 'absolute', left: 40, top: 160, width: 1000, opacity: 0.9, filter: 'brightness(.75)'}} />
        <div style={{position: 'absolute', left: 40, top: 160, width: 1000, height: 1345, transformOrigin: 'left center', transform: `rotateY(${rot}deg)`, transformStyle: 'preserve-3d', boxShadow: '0 30px 100px rgba(0,0,0,.6)'}}>
          <Img src={staticFile('page.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', backfaceVisibility: 'hidden'}} />
          <div style={{position: 'absolute', inset: 0, background: `linear-gradient(90deg, rgba(0,0,0,${Math.abs(rot) / 300}), transparent)`}} />
        </div>
        <div style={{position: 'absolute', left: 0, right: 0, top: scanY, height: 160, background: 'linear-gradient(transparent, rgba(227,168,43,.35), transparent)', mixBlendMode: 'screen'}} />
        </Fit>
      </Tilt>
    </AbsoluteFill>
  );
};

const SHOTS: {d: number; el: React.ReactNode}[] = [
  {d: 85, el: <FocusedEye />},
  {
    d: 85,
    el: (
      <>
        <Tilt deg={-4}><Photo src="main.jpg" dur={85} from={1.9} to={2.15} fx={30} fy={58} filter="contrast(1.1) saturate(1.1)" /></Tilt>
        <Torn text="رندا الطيب عبد المحمود.. إعلامية تحمل الفكرة" top={330} />
      </>
    ),
  },
  {d: 90, el: <PageTurn />},
  {
    d: 85,
    el: (
      <>
        <Tilt deg={4}><Photo src="portrait.jpg" dur={85} from={1.45} to={1.65} fx={52} fy={36} /></Tilt>
        <Torn text="ماذا يقول الأستاذ فتح الرحمن يوسف عن" top={300} cut={0.78} />
      </>
    ),
  },
  {
    d: 80,
    el: (
      <>
        <Tilt deg={-3}><Photo src="office.jpg" dur={80} from={1.6} to={1.8} fx={52} fy={42} panX={-30} /></Tilt>
        <Torn text="الوالي يستقبل نَهْض الجزيرة ويكشف" top={330} cut={0.7} />
      </>
    ),
  },
  {
    d: 85,
    el: (
      <>
        <Tilt deg={3}><Photo src="women.jpg" dur={85} from={1.6} to={1.85} fx={72} fy={30} /></Tilt>
        <Torn text="صوت المرأة في الجزيرة… حكاية" top={300} cut={0.66} />
      </>
    ),
  },
];

export const Scene3: React.FC = () => {
  const f = useCurrentFrame();
  const {wide, u} = useLayout();
  let at = 0;
  return (
    <AbsoluteFill style={{background: C.black}}>
      {SHOTS.map((s, i) => {
        const from = at;
        at += s.d;
        const fade = (fr: number) => interpolate(fr, [0, 10], [0, 1], clamp);
        return (
          <Sequence key={i} from={from} durationInFrames={s.d + 10}>
            <FadeIn fade={fade}>{s.el}</FadeIn>
          </Sequence>
        );
      })}
      <Vignette strength={0.75} />
      {/* lower-third message */}
      <AbsoluteFill style={{background: 'linear-gradient(transparent 58%, rgba(0,0,0,.88) 85%)'}} />
      <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: wide ? 70 : 200, textAlign: 'center'}}>
        <WipeText text="في كل عدد من نَهْض الجزيرة..." start={110} len={40} size={78 * u} weight={800} />
        <div style={{height: wide ? 6 : 20}} />
        <WipeText text="قصةٌ لم تُروَ بعد،" start={250} len={30} size={92 * u} weight={1000} color={C.mustard} />
        <WipeText text="وزاويةٌ لم يلتفت إليها أحد" start={340} len={40} size={84 * u} weight={900} />
      </AbsoluteFill>
      <Grain opacity={0.14} />
      {/* soft dip at the end of the scene */}
      <AbsoluteFill style={{background: C.black, opacity: interpolate(f, [500, 510], [0, 0.6], clamp)}} />
    </AbsoluteFill>
  );
};

const FadeIn: React.FC<{fade: (f: number) => number; children: React.ReactNode}> = ({fade, children}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: fade(f)}}>{children}</AbsoluteFill>;
};
