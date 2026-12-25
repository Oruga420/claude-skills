// Render settings, copied from ruche remotion/remotion.config.ts.
// Renders happen on the RunPod pod only, never on the laptop (owner rule, about 1.5 GB free RAM).
import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
// Software GL: the headless page crashed mid render when the GPU was saturated (ruche, 2026-09-09).
Config.setChromiumOpenGlRenderer('swangle');
// The pod render passes --concurrency equal to its vCPU count, which overrides this default.
Config.setConcurrency(1);
Config.setTimeoutInMilliseconds(120000);
