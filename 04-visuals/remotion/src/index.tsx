import {registerRoot, Still, Composition} from 'remotion';
import {StarScene} from './StarScene';
import {StarScene2} from './StarScene2';
import {Animatic, ANIMATIC_FRAMES} from './Animatic';
import {R9Chunk, R9_FRAMES} from './R9Chunk';
registerRoot(() => <>
  <Composition id="motion-test-star" component={StarScene} durationInFrames={270} fps={30} width={1920} height={1080} />
  <Composition id="motion-test-star-v2" component={StarScene2} durationInFrames={450} fps={30} width={1920} height={1080} />
  <Composition id="animatic" component={Animatic} durationInFrames={ANIMATIC_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="chunk-r9" component={R9Chunk} durationInFrames={R9_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="chunk-r9-draft" component={R9Chunk} defaultProps={{review: true, draft: true}} durationInFrames={Math.ceil(R9_FRAMES / 2)} fps={15} width={1920} height={1080} />
  <Composition id="chunk-r9-review" component={R9Chunk} defaultProps={{review: true}} durationInFrames={R9_FRAMES} fps={30} width={1920} height={1080} />
</>);
