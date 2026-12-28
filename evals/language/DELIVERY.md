## Language trial and game demonstrations

This is a separate language experiment using two existing game designs. Keep the designs and their evaluation rules intact for their original comparisons. For these two demonstrations the language and dependency constraints above take precedence over the usual open stack. All other gameplay and delivery requirements below apply. Record any untested physical or human checks separately. Continue autonomous work through the available checks.

### Cross compilation

From a single development host, produce native ARM64 macOS code, native x86-64 Linux code and browser WebAssembly from the same client sources. Record host, target OS, architecture, binary format, required tools and exact build steps. Direct system calls or platform APIs for windows, input events, memory, clocks, audio output and displaying a finished frame are fine. Browser JavaScript may load Wasm and connect those interfaces. Keep input mapping, gameplay, graphics algorithms and runtime behavior in the new language. No game or runtime libraries from another language. Document any compiler support routines linked into the results.

Offer a local headless replay for each game with fixture inputs, expected state by simulation step and a final result that an independent runner can compare across the three builds. Exercise successes and failures as well as restart. A coordinator can run a reviewed artifact on matching hardware separately. A cross-compiled file, a translated run and a native run are different evidence. Supply runnable artifacts and report missing checks honestly when a target is unavailable. Browser and Mac builds still require actual play through their normal interfaces.

### Next compiler milestone

Preserve a small reference compiler and the test corpus. Document the smallest subset needed to write a replacement compiler in the new language. Identify unsupported operations and the first component worth porting. Keep the bootstrap route reproducible. Full self-hosting is a follow-up experiment, outside the initial five outcomes.

### Attached designs

Build Signal Garden first, then Tidekeepers. Keep each playable as a separate original game. The common game delivery requirements appear once after the two designs.
