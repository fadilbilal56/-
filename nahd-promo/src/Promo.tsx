import React, {useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile} from 'remotion';
import {Scene1} from './Scene1';
import {Scene2} from './Scene2';
import {Scene3} from './Scene3';
import {Scene4, Scene5} from './Scene45';

export const Promo: React.FC = () => {
  const [handle] = useState(() => delayRender('font'));
  useState(() => {
    const ff = new FontFace('Cairo', `url(${staticFile('Cairo.ttf')})`, {weight: '200 1000'});
    ff.load().then((loaded) => {
      document.fonts.add(loaded);
      continueRender(handle);
    });
    return null;
  });
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile('soundtrack.wav')} />
      <Sequence from={0} durationInFrames={300}><Scene1 /></Sequence>
      <Sequence from={300} durationInFrames={450}><Scene2 /></Sequence>
      <Sequence from={750} durationInFrames={510}><Scene3 /></Sequence>
      <Sequence from={1260} durationInFrames={300}><Scene4 /></Sequence>
      <Sequence from={1560} durationInFrames={240}><Scene5 /></Sequence>
    </AbsoluteFill>
  );
};
