// 42–52 s : climax montage   |   52–60 s : logo & closing line
import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, font, clamp, Grain, Photo, Triangles, useLayout} from './kit';

const IMGS = ['main.jpg', 'conference.jpg', 'university.jpg', 'office.jpg', 'women.jpg', 'city.jpg', 'interview.jpg', 'portrait.jpg'];
const WORDS = ['نَهْض', 'الإنسان', 'الوعي', 'الثقافة', 'التنمية', 'الجزيرة', 'العطاء', 'الانتماء'];
const BEAT = 14; // ≈128 bpm at 30 fps

const Cut: React.FC<{i: number; dur: number}> = ({i, dur}) => {
  const f = useCurrentFrame();
  const punch = interpolate(f, [0, 4], [1.18, 1.06], clamp);
  const mode = i % 4;
  const word = WORDS[i % WORDS.length];
  const {wide} = useLayout();
  const half1 = wide ? '0 50% 0 0' : '0 0 50% 0';
  const half2 = wide ? '0 0 0 50%' : '50% 0 0 0';
  return (
    <AbsoluteFill style={{background: C.black}}>
      {mode === 3 ? (
        // split screen
        <>
          <div style={{position: 'absolute', inset: half1, overflow: 'hidden'}}><Photo src={IMGS[i % 8]} dur={dur} from={1.2} to={1.3} /></div>
          <div style={{position: 'absolute', inset: half2, overflow: 'hidden'}}><Photo src={IMGS[(i + 3) % 8]} dur={dur} from={1.2} to={1.3} /></div>
          <div style={wide ? {position: 'absolute', top: 0, bottom: 0, left: 940, width: 40, background: C.mustard} : {position: 'absolute', left: 0, right: 0, top: 940, height: 40, background: C.mustard}} />
        </>
      ) : (
        <AbsoluteFill style={{transform: `scale(${punch}) rotate(${mode === 1 ? -2 : mode === 2 ? 2 : 0}deg)`}}>
          <Photo src={IMGS[i % 8]} dur={dur} from={1.1} to={1.2} filter={mode === 2 ? 'grayscale(1) contrast(1.4)' : 'saturate(1.25) contrast(1.1)'} />
          {mode === 2 ? <AbsoluteFill style={{background: C.nile, mixBlendMode: 'multiply', opacity: 0.85}} /> : null}
        </AbsoluteFill>
      )}
      <Triangles seed={i} progress={interpolate(f, [0, dur], [0.3, 1], clamp)} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div
          style={{
            fontFamily: font,
            fontWeight: 1000,
            fontSize: mode === 0 ? 230 : 190,
            color: mode === 1 ? C.mustard : C.white,
            direction: 'rtl',
            textShadow: '0 10px 50px rgba(0,0,0,.7)',
            transform: `scale(${interpolate(f, [0, 3], [1.5, 1], clamp)})`,
            WebkitTextStroke: mode === 3 ? `4px ${C.nileDeep}` : undefined,
          }}
        >
          {word}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Scene4: React.FC = () => {
  // 288 frames of cuts (first slower, then double-time) + 12 frames of black silence
  const cuts: number[] = [];
  let t = 0;
  while (t < 140) { cuts.push(BEAT); t += BEAT; }
  while (t < 288 - 7) { cuts.push(7); t += 7; }
  cuts.push(288 - t);
  let at = 0;
  return (
    <AbsoluteFill style={{background: C.black}}>
      {cuts.map((d, i) => {
        const from = at;
        at += d;
        return (
          <Sequence key={i} from={from} durationInFrames={d}>
            <Cut i={i} dur={d} />
          </Sequence>
        );
      })}
      <Grain opacity={0.1} />
      {/* frames 288–300: hard stop, black */}
    </AbsoluteFill>
  );
};

export const Scene5: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame: f, fps, config: {damping: 11, stiffness: 160}});
  const title = spring({frame: f - 8, fps, config: {damping: 16}});
  const l1 = interpolate(f, [55, 75], [0, 1], clamp);
  const l2 = interpolate(f, [95, 115], [0, 1], clamp);
  const flash = interpolate(f, [0, 6], [1, 0], clamp);
  const {wide} = useLayout();
  if (wide) return <Scene5Wide pop={pop} title={title} l1={l1} l2={l2} flash={flash} f={f} />;
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 38%, #12408a 0%, ${C.nile} 45%, ${C.nileDeep} 100%)`}}>
      {/* accent triangles */}
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <polygon points="1080,0 1080,420 640,0" fill={C.mustard} transform={`translate(${(1 - pop) * 500},0)`} />
        <polygon points="1080,0 1080,640 860,0" fill={C.black} opacity="0.55" transform={`translate(${(1 - pop) * 500},0)`} />
        <polygon points="0,1920 0,1460 470,1920" fill={C.white} transform={`translate(${-(1 - pop) * 500},0)`} />
        <polygon points="0,1920 0,1660 260,1920" fill={C.mustard} transform={`translate(${-(1 - pop) * 500},0)`} />
      </svg>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 300, direction: 'rtl'}}>
        <div style={{width: 400, height: 400, borderRadius: '50%', background: C.white, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop})`, boxShadow: `0 0 0 14px ${C.mustard}, 0 30px 90px rgba(0,0,0,.5)`}}>
          <Img src={staticFile('logo.jpg')} style={{width: 330, height: 330, objectFit: 'contain'}} />
        </div>
        <div style={{marginTop: 50, fontFamily: font, fontWeight: 1000, fontSize: 190, lineHeight: 1.1, color: C.white, opacity: title, transform: `translateY(${(1 - title) * 60}px)`}}>
          نَهْض الجزيرة
        </div>
        <div style={{fontFamily: font, fontWeight: 700, fontSize: 40, color: C.mustard, letterSpacing: 2, opacity: title}}>
          AjN-SD · NAHD ALJAZEERA
        </div>
        <div style={{width: interpolate(f, [30, 60], [0, 640], clamp), height: 6, background: C.white, margin: '46px 0 50px'}} />
        <div style={{fontFamily: font, fontWeight: 800, fontSize: 74, color: C.white, opacity: l1, transform: `translateY(${(1 - l1) * 30}px)`}}>
          اقرأ قبل أن يُقال لك...
        </div>
        <div style={{fontFamily: font, fontWeight: 1000, fontSize: 82, color: C.mustard, opacity: l2, transform: `translateY(${(1 - l2) * 30}px)`}}>
          وتابع ما يُصنع الآن
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{background: C.white, opacity: flash}} />
      <AbsoluteFill style={{background: C.black, opacity: interpolate(f, [222, 240], [0, 1], clamp)}} />
    </AbsoluteFill>
  );
};

const Scene5Wide: React.FC<{pop: number; title: number; l1: number; l2: number; flash: number; f: number}> = ({pop, title, l1, l2, flash, f}) => (
  <AbsoluteFill style={{background: `radial-gradient(circle at 30% 50%, #12408a 0%, ${C.nile} 45%, ${C.nileDeep} 100%)`}}>
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
      <polygon points="1920,0 1920,380 1440,0" fill={C.mustard} transform={`translate(${(1 - pop) * 600},0)`} />
      <polygon points="1920,0 1920,560 1700,0" fill={C.black} opacity="0.55" transform={`translate(${(1 - pop) * 600},0)`} />
      <polygon points="0,1080 0,640 520,1080" fill={C.white} transform={`translate(${-(1 - pop) * 600},0)`} />
      <polygon points="0,1080 0,840 280,1080" fill={C.mustard} transform={`translate(${-(1 - pop) * 600},0)`} />
    </svg>
    <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 80, direction: 'rtl', padding: '0 140px'}}>
      <div style={{direction: 'rtl', textAlign: 'right'}}>
        <div style={{fontFamily: font, fontWeight: 1000, fontSize: 165, lineHeight: 1.15, color: C.white, whiteSpace: 'nowrap', opacity: title, transform: `translateY(${(1 - title) * 60}px)`}}>نَهْض الجزيرة</div>
        <div style={{fontFamily: font, fontWeight: 700, fontSize: 38, color: C.mustard, letterSpacing: 2, opacity: title}}>AjN-SD · NAHD ALJAZEERA</div>
        <div style={{width: interpolate(f, [30, 60], [0, 760], clamp), height: 6, background: C.white, margin: '34px 0 34px auto'}} />
        <div style={{fontFamily: font, fontWeight: 800, fontSize: 72, color: C.white, opacity: l1, transform: `translateY(${(1 - l1) * 30}px)`}}>اقرأ قبل أن يُقال لك...</div>
        <div style={{fontFamily: font, fontWeight: 1000, fontSize: 80, color: C.mustard, opacity: l2, transform: `translateY(${(1 - l2) * 30}px)`}}>وتابع ما يُصنع الآن</div>
      </div>
      <div style={{width: 400, height: 400, borderRadius: '50%', background: C.white, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop})`, boxShadow: `0 0 0 14px ${C.mustard}, 0 30px 90px rgba(0,0,0,.5)`, flexShrink: 0}}>
        <Img src={staticFile('logo.jpg')} style={{width: 330, height: 330, objectFit: 'contain'}} />
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{background: C.white, opacity: flash}} />
    <AbsoluteFill style={{background: C.black, opacity: interpolate(f, [222, 240], [0, 1], clamp)}} />
  </AbsoluteFill>
);
