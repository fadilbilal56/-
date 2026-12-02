// 10–25 s : the reflection turns into living scenes & headlines from the paper
import React from 'react';
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame, Easing} from 'remotion';
import {C, font, clamp, Grain, Vignette, Photo, Headline, Stamp, useShake, useLayout} from './kit';

type Shot = {src: string; ots: boolean; head?: string; stamp?: [string, string]; fx?: number; fy?: number; from?: number; to?: number; panX?: number};

const SHOTS: Shot[] = [
  {src: 'main.jpg', ots: true, head: 'عندما يتحوّل الانتماء إلى مسؤولية', fx: 55, fy: 40},
  {src: 'conference.jpg', ots: false, head: 'مبادرة إنسانية تستنهض عطاء أبناء الولاية', fx: 50},
  {src: 'university.jpg', ots: true, stamp: ['01', 'العدد الأول'], fx: 50},
  {src: 'office.jpg', ots: false, head: 'والي الجزيرة يرحّب بمبادرة نَهْض الجزيرة', fx: 50, panX: -60},
  {src: 'women.jpg', ots: true, head: 'حوار', fx: 70, fy: 35},
  {src: 'city.jpg', ots: false, head: 'لاستعادة نبض الحياة', from: 1.25, to: 1.05},
  {src: 'interview.jpg', ots: true, stamp: ['8', 'صفحات'], fx: 40},
  {src: 'portrait.jpg', ots: false, head: 'قامة صحفية تنضمّ إلى الأسرة', fx: 50, fy: 25},
  {src: 'main.jpg', ots: true, head: 'العطاء… رسالة إنسانية', fx: 50, fy: 35, from: 1.3, to: 1.45},
  {src: 'university.jpg', ots: false, stamp: ['2026', 'السنة الأولى'], from: 1.2, to: 1.35},
  {src: 'conference.jpg', ots: true, head: 'أخبارنا · تقارير · حوارات', fx: 80},
  {src: 'women.jpg', ots: false, head: 'من قلب الجزيرة… وإليها', fx: 65, fy: 30},
];
const DURS = [48, 46, 44, 42, 40, 38, 36, 34, 32, 30, 30, 30]; // tightening with the heartbeat

const ShotContent: React.FC<{s: Shot; dur: number; delay?: number; part?: 'all' | 'photo' | 'text'}> = ({s, dur, delay = 4, part = 'all'}) => {
  const {wide, u} = useLayout();
  return (
  <>
    {part !== 'text' ? <Photo src={s.src} dur={dur} fx={s.fx} fy={s.fy} from={s.from} to={s.to} panX={s.panX} filter="saturate(1.15) contrast(1.08)" /> : null}
    {part === 'photo' ? null : <>
    {s.head ? <Headline delay={delay} text={s.head} size={(s.head.length > 22 ? 64 : 84) * u} y={wide ? (s.ots ? 860 : 820) : s.ots ? 1590 : 1400} /> : null}
    {s.stamp ? <Stamp big={s.stamp[0]} small={s.stamp[1]} /> : null}
    </>}
  </>
  );
};

/** Over-the-shoulder: dark blurred shoulder in front, the mirror/screen becomes a window. */
const OTS: React.FC<{s: Shot; dur: number; idx: number}> = ({s, dur, idx}) => {
  const f = useCurrentFrame();
  const sh = useShake(4);
  const open = idx === 0 ? interpolate(f, [0, 14], [0, 1], {...clamp, easing: Easing.out(Easing.exp)}) : 1;
  const {wide} = useLayout();
  const frame = wide ? {left: 560, top: 90, width: 1240, height: 800} : {left: 130, top: 230, width: 880, height: 1320};
  return (
    <AbsoluteFill style={{background: '#07090d'}}>
      <AbsoluteFill style={{transform: `translate(${sh.x}px, ${sh.y}px)`}}>
        <div style={{position: 'absolute', ...frame, borderRadius: 34, border: '18px solid #1f2633', overflow: 'hidden', boxShadow: `0 0 120px rgba(227,168,43,${0.25 * open})`}}>
          <div style={{position: 'absolute', inset: 0, transform: 'scale(1)'}}>
            <ShotContent s={s} dur={dur} part="photo" />
          </div>
          {/* reflection still dissolving on the first shot */}
          <div style={{position: 'absolute', inset: 0, background: '#9ea3a9', opacity: 1 - open}} />
        </div>
      </AbsoluteFill>
      {/* foreground shoulder + back of head */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, filter: 'blur(7px)', transformOrigin: '0 0', transform: wide ? 'translate(-40px,-560px) scale(0.85)' : undefined}}>
        <path d="M-200 1920 C-150 1560 60 1420 330 1400 C520 1420 620 1560 660 1920 Z" fill="#020203" />
        <ellipse cx="250" cy="1250" rx="230" ry="270" fill="#030304" />
        <path d="M60 1180 C120 980 400 960 470 1180" stroke="rgba(227,168,43,.35)" strokeWidth="10" fill="none" />
      </svg>
      <ShotContent s={s} dur={dur} part="text" delay={idx === 0 ? 22 : 4} />
    </AbsoluteFill>
  );
};

const Full: React.FC<{s: Shot; dur: number}> = ({s, dur}) => {
  const sh = useShake(3);
  return (
    <AbsoluteFill style={{transform: `translate(${sh.x}px,${sh.y}px) scale(1.03)`}}>
      <ShotContent s={s} dur={dur} />
      <AbsoluteFill style={{background: 'linear-gradient(transparent 55%, rgba(5,23,58,.75))'}} />
    </AbsoluteFill>
  );
};

/** Two-frame white/mustard pop on each cut. */
const CutFlash: React.FC<{i: number}> = ({i}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3], [0.55, 0], clamp);
  return <AbsoluteFill style={{background: i % 2 ? C.mustard : C.white, opacity: o, mixBlendMode: 'screen'}} />;
};

export const Scene2: React.FC = () => {
  const f = useCurrentFrame();
  const {u} = useLayout();
  let at = 0;
  return (
    <AbsoluteFill style={{background: C.black}}>
      {SHOTS.map((s, i) => {
        const d = DURS[i];
        const from = at;
        at += d;
        return (
          <Sequence key={i} from={from} durationInFrames={d}>
            {s.ots ? <OTS s={s} dur={d} idx={i} /> : <Full s={s} dur={d} />}
            <CutFlash i={i} />
          </Sequence>
        );
      })}
      {/* tail of the flash line lingers as the mirror opens */}
      <Sequence durationInFrames={26}>
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: interpolate(f, [10, 26], [1, 0], clamp)}}>
          <div style={{fontFamily: font, fontWeight: 1000, fontSize: 110 * u, color: C.white, textAlign: 'center', direction: 'rtl', textShadow: '0 8px 40px rgba(0,0,0,.8)'}}>
            والخبر الذي <br /> يُشكّلك <span style={{color: C.mustard}}>هنا</span>
          </div>
        </AbsoluteFill>
      </Sequence>
      <Vignette strength={0.45} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};
