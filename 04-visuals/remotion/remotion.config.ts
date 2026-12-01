import {Config} from '@remotion/cli/config';
// Remotion's own headless-shell download kept aborting; use system Chrome.
Config.setBrowserExecutable('/usr/bin/google-chrome');
