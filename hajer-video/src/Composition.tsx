import React from "react";
import {
  AbsoluteFill,
  Composition,
  Easing,
  Img,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { loadFont } from "@remotion/fonts";
import { FONTS } from "./fonts";

FONTS.forEach((f) =>
  loadFont({
    family: f.family,
    url: staticFile(`fonts/${f.file}`),
    weight: f.weight,
    unicodeRange: f.range,
  }),
);
const amiri = "Amiri";
const kufi = "Reem Kufi";
const cinzel = "Cinzel";

const GOLD = "#E8B53A";
const GOLD_LIGHT = "#FFE29A";
const GOLD_GRAD = `linear-gradient(180deg, ${GOLD_LIGHT} 0%, ${GOLD} 55%, #A9761A 100%)`;
const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

const goldText: React.CSSProperties = {
  backgroundImage: GOLD_GRAD,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  color: "transparent",
  filter: "drop-shadow(0 4px 18px rgba(0,0,0,0.6))",
};

/* ---------- Sparkles ---------- */
const Sparkles: React.FC<{ count?: number; seed?: string }> = ({
  count = 40,
  seed = "s",
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {new Array(count).fill(0).map((_, i) => {
        const x = random(`${seed}x${i}`) * W;
        const speed = 0.6 + random(`${seed}v${i}`) * 1.6;
        const y = (random(`${seed}y${i}`) * H - frame * speed + H * 4) % H;
        const size = 3 + random(`${seed}r${i}`) * 7;
        const tw =
          0.35 + 0.65 * Math.abs(Math.sin(frame / 12 + random(`${seed}p${i}`) * 6));
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: "50%",
              background: GOLD_LIGHT,
              opacity: tw * 0.8,
              boxShadow: `0 0 ${size * 3}px ${size}px rgba(255,200,90,0.45)`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/* ---------- Ornament line ---------- */
const Ornament: React.FC<{ progress: number; width?: number }> = ({
  progress,
  width = 520,
}) => (
  <div
    style={{
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      gap: 18,
      width,
      opacity: progress,
    }}
  >
    <div
      style={{
        height: 3,
        width: (width / 2 - 30) * progress,
        background: `linear-gradient(90deg, transparent, ${GOLD})`,
      }}
    />
    <div
      style={{
        width: 18,
        height: 18,
        rotate: "45deg",
        border: `3px solid ${GOLD}`,
        boxShadow: `0 0 16px ${GOLD}`,
      }}
    />
    <div
      style={{
        height: 3,
        width: (width / 2 - 30) * progress,
        background: `linear-gradient(270deg, transparent, ${GOLD})`,
      }}
    />
  </div>
);

/* ---------- Ken Burns photo ---------- */
type Focus = { fx: number; fy: number; z: number };
const PhotoMove: React.FC<{ from: Focus; to: Focus; dur: number }> = ({
  from,
  to,
  dur,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, dur], [0, 1], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const z = from.z + (to.z - from.z) * p;
  const fx = from.fx + (to.fx - from.fx) * p;
  const fy = from.fy + (to.fy - from.fy) * p;
  const S = H * z;
  const left = Math.min(0, Math.max(W - S, W / 2 - fx * S));
  const top = Math.min(0, Math.max(H - S, H / 2 - fy * S));
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <Img
        src={staticFile("store.jpg")}
        style={{
          position: "absolute",
          width: S,
          height: S,
          left,
          top,
          filter: "saturate(1.12) contrast(1.06) brightness(1.02)",
        }}
      />
    </AbsoluteFill>
  );
};

/* ---------- Caption over a photo scene ---------- */
const Caption: React.FC<{ title: string; sub: string }> = ({ title, sub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inP = interpolate(frame, [0.2 * fps, 1.1 * fps], [0, 1], {
    ...clamp,
    easing: ease,
  });
  const subP = interpolate(frame, [0.6 * fps, 1.5 * fps], [0, 1], {
    ...clamp,
    easing: ease,
  });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.88) 82%, rgba(0,0,0,0.95) 100%)",
        }}
      />
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 26,
          marginBottom: 250,
          direction: "rtl",
        }}
      >
        <Ornament progress={inP} />
        <div
          style={{
            fontFamily: amiri,
            fontWeight: 700,
            fontSize: 132,
            lineHeight: 1.25,
            textAlign: "center",
            opacity: inP,
            translate: `0px ${(1 - inP) * 60}px`,
            ...goldText,
          }}
        >
          {title}
        </div>
        <div
          style={{
            fontFamily: kufi,
            fontWeight: 500,
            fontSize: 54,
            color: "#F5EBDD",
            textAlign: "center",
            opacity: subP,
            translate: `0px ${(1 - subP) * 40}px`,
            textShadow: "0 3px 14px rgba(0,0,0,0.9)",
            maxWidth: 900,
          }}
        >
          {sub}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Brand mark (recreated monogram) ---------- */
const BrandMark: React.FC<{ p: number; size?: number }> = ({ p, size = 520 }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: "50%",
        position: "relative",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "radial-gradient(circle at 50% 40%, #1b1b1b 0%, #050505 70%)",
        boxShadow: `0 0 ${60 + 30 * Math.sin(frame / 15)}px rgba(232,181,58,0.45), inset 0 0 40px rgba(0,0,0,0.9)`,
        scale: interpolate(p, [0, 1], [0.6, 1]),
        opacity: p,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 18,
          borderRadius: "50%",
          border: `6px solid ${GOLD}`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 40,
          borderRadius: "50%",
          border: `2px solid rgba(232,181,58,0.6)`,
        }}
      />
      {/* rotating shine */}
      <div
        style={{
          position: "absolute",
          inset: 18,
          borderRadius: "50%",
          background: `conic-gradient(from ${frame * 3}deg, transparent 0deg, rgba(255,240,200,0.55) 20deg, transparent 50deg)`,
          WebkitMask:
            "radial-gradient(circle, transparent calc(50% - 6px), #000 calc(50% - 6px))",
          mask: "radial-gradient(circle, transparent calc(50% - 6px), #000 calc(50% - 6px))",
        }}
      />
      <div style={{ textAlign: "center", marginTop: -10 }}>
        <div
          style={{
            fontFamily: cinzel,
            fontWeight: 700,
            fontSize: size * 0.4,
            lineHeight: 1,
            letterSpacing: -size * 0.02,
            ...goldText,
          }}
        >
          HA
        </div>
        <div
          style={{
            fontFamily: cinzel,
            fontWeight: 700,
            fontSize: size * 0.085,
            marginTop: size * 0.03,
            ...goldText,
          }}
        >
          Hajer Alhaj
        </div>
        <div
          style={{
            fontFamily: cinzel,
            fontSize: size * 0.036,
            letterSpacing: size * 0.012,
            color: "#bfa874",
            marginTop: size * 0.015,
          }}
        >
          PERFUME STORE
        </div>
      </div>
    </div>
  );
};

/* ---------- Scenes ---------- */
const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0.2 * fps, 1.6 * fps], [0, 1], { ...clamp, easing: ease });
  const t = interpolate(frame, [1.3 * fps, 2.4 * fps], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 42%, #2a1d07 0%, #0b0803 55%, #000 100%)",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Sparkles count={55} seed="intro" />
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 70,
          marginTop: -80,
        }}
      >
        <BrandMark p={p} size={600} />
        <div
          style={{
            fontFamily: amiri,
            fontWeight: 700,
            fontSize: 110,
            direction: "rtl",
            opacity: t,
            translate: `0px ${(1 - t) * 50}px`,
            ...goldText,
          }}
        >
          هاجر الحاج للعطور
        </div>
        <Ornament progress={t} width={600} />
      </div>
    </AbsoluteFill>
  );
};

const Reveal: React.FC<{ dur: number }> = ({ dur }) => (
  <AbsoluteFill>
    <PhotoMove dur={dur} from={{ fx: 0.5, fy: 0.62, z: 1.55 }} to={{ fx: 0.5, fy: 0.55, z: 1.0 }} />
    <Caption title="عالمٌ من الفخامة" sub="كل ما يليق بذوقك… في مكانٍ واحد" />
    <Sparkles count={20} seed="rev" />
  </AbsoluteFill>
);

const ProductScene: React.FC<{
  dur: number;
  from: Focus;
  to: Focus;
  title: string;
  sub: string;
  seed: string;
}> = ({ dur, from, to, title, sub, seed }) => (
  <AbsoluteFill>
    <PhotoMove dur={dur} from={from} to={to} />
    <Caption title={title} sub={sub} />
    <Sparkles count={18} seed={seed} />
  </AbsoluteFill>
);

const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0.1 * fps, 1.3 * fps], [0, 1], { ...clamp, easing: ease });
  const t1 = interpolate(frame, [0.9 * fps, 1.9 * fps], [0, 1], { ...clamp, easing: ease });
  const t2 = interpolate(frame, [1.5 * fps, 2.5 * fps], [0, 1], { ...clamp, easing: ease });
  const pulse = 1 + 0.03 * Math.sin(frame / 6);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <AbsoluteFill style={{ filter: "blur(12px) brightness(0.55)", scale: 1.15 }}>
        <Img src={staticFile("store.jpg")} style={{ width: H, height: H, marginLeft: (W - H) / 2 }} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at 50% 45%, rgba(30,20,5,0.3) 0%, rgba(0,0,0,0.85) 75%)",
        }}
      />
      <Sparkles count={45} seed="out" />
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 56,
          direction: "rtl",
        }}
      >
        <BrandMark p={p} size={500} />
        <div
          style={{
            fontFamily: amiri,
            fontWeight: 700,
            fontSize: 96,
            textAlign: "center",
            lineHeight: 1.3,
            opacity: t1,
            translate: `0px ${(1 - t1) * 40}px`,
            ...goldText,
          }}
        >
          عطرك يحكي عنك
        </div>
        <div
          style={{
            opacity: t2,
            scale: pulse,
            padding: "26px 80px",
            borderRadius: 999,
            background: GOLD_GRAD,
            fontFamily: kufi,
            fontWeight: 700,
            fontSize: 60,
            color: "#1a1206",
            boxShadow: "0 10px 40px rgba(232,181,58,0.5)",
          }}
        >
          اطلب الآن
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Main ---------- */
const FPS = 30;
const T = 18; // transition frames
const D = {
  intro: 3.4 * FPS,
  reveal: 3.6 * FPS,
  p1: 3.4 * FPS,
  p2: 3.4 * FPS,
  p3: 3.4 * FPS,
  p4: 3.4 * FPS,
  outro: 4.2 * FPS,
};
export const TOTAL = Object.values(D).reduce((a, b) => a + b, 0) - 6 * T;

export const HajerPromo: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Audio
        src={staticFile("music.wav")}
        volume={() =>
          interpolate(frame, [TOTAL - 45, TOTAL], [1, 0], clamp)
        }
      />
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={D.intro}>
          <Intro />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.reveal}>
          <Reveal dur={D.reveal} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.p1}>
          <ProductScene
            dur={D.p1}
            seed="p1"
            from={{ fx: 0.44, fy: 0.8, z: 1.75 }}
            to={{ fx: 0.46, fy: 0.84, z: 2.05 }}
            title="عطور فاخرة"
            sub="زجاجات أنيقة… وروائح لا تُنسى"
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.p2}>
          <ProductScene
            dur={D.p2}
            seed="p2"
            from={{ fx: 0.7, fy: 0.62, z: 1.7 }}
            to={{ fx: 0.78, fy: 0.66, z: 1.95 }}
            title="دهن العود والزيوت"
            sub="نفحات شرقية أصيلة"
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.p3}>
          <ProductScene
            dur={D.p3}
            seed="p3"
            from={{ fx: 0.66, fy: 0.42, z: 2.0 }}
            to={{ fx: 0.62, fy: 0.46, z: 1.75 }}
            title="بخور وعود"
            sub="لبيتٍ يفوح بالفخامة"
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.p4}>
          <ProductScene
            dur={D.p4}
            seed="p4"
            from={{ fx: 0.22, fy: 0.5, z: 1.8 }}
            to={{ fx: 0.26, fy: 0.55, z: 2.0 }}
            title="مخمريات وعناية"
            sub="دلال ونعومة بلمسة عطرية"
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />
        <TransitionSeries.Sequence durationInFrames={D.outro}>
          <Outro />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};

export const MyComposition: React.FC = () => (
  <Composition
    id="HajerPromo"
    component={HajerPromo}
    durationInFrames={TOTAL}
    fps={FPS}
    width={W}
    height={H}
  />
);
