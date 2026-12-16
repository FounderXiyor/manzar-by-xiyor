# Credits

**XIYOR** — created by [XIYOR](https://xiyor.com) · *Systems that think ahead.*

The XIYOR skill was designed and battle-tested on real product and studio films.

## Built on (thank you)
| Project | License | Used for |
|---|---|---|
| [GSAP](https://gsap.com) | GreenSock standard license (free) | the timeline that drives every film (loaded from CDN) |
| [Three.js](https://threejs.org) | MIT | 3D worlds and objects, bloom (loaded from CDN) |
| [Bang Motion](https://github.com/bangtutorial/bang-motion) by Bang Tutorial | MIT | the film-page architecture ideas (stage/rig/text doors/seekable footage) the engine grew from |
| [Puppeteer](https://pptr.dev) | Apache-2.0 | deterministic frame rendering, site capture, QA |
| [FFmpeg](https://ffmpeg.org) | LGPL/GPL (system install) | decoding, mixing, loudness, encoding |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | word timestamps |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) / [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Apache-2.0 / MIT | free local narration |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | Apache-2.0 | local narration, Ryan voice, voice design |
| [ElevenLabs](https://elevenlabs.io) | service terms | premium narration and music (connector or API) |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | downloading reference reels (with permission) |
| [Pexels](https://www.pexels.com/api/) · [Pixabay](https://pixabay.com/api/docs/) | Pexels License · Pixabay Content License | optional licensed stock b-roll (your own free API keys; every pick logged) |
| [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting) by Lin, Yang, Saleemi & Sengupta (ByteDance) | GPL-3.0 (model weights, downloaded at first use, not bundled) | `matte`: the person cut-out behind depth captions |
| [Agent Reach](https://github.com/Panniantong/Agent-Reach) by Panniantong | MIT | the approach behind `fetch_media`: ordered fallback routes per platform, read-only, sessions the user creates in a dedicated browser |
| Simplex noise GLSL (Ashima Arts / Stefan Gustavson) | MIT | the noise shader in the 3D template |

All sound effects in `assets/sfx` are synthesized by `scripts/make_sfx.py` — no third-party audio is shipped.

If you make something with XIYOR, a "made with XIYOR" mention is appreciated (never required, never watermarked).
