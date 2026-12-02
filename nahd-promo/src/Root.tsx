import {Composition} from 'remotion';
import {Promo} from './Promo';
export const RemotionRoot = () => (
  <>
    <Composition id="NahdPromo" component={Promo} durationInFrames={1800} fps={30} width={1080} height={1920} />
  </>
);
