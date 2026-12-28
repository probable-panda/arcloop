## Language trial and game demonstrations

This experiment uses two existing game designs. For this trial the language, dependency and platform requirements here take precedence over the attached games' usual stack and target choices. Mac and browser require interactive play, controls and recordings. Linux x86-64 is required now for headless replay. A later Linux port refers to interactive play. All other gameplay and delivery requirements below apply. Record any untested physical or human checks separately. Continue autonomous work through the available checks.

### Every development host builds every target

Cross-compilation is a core feature. Declare two independent lists. A development host runs the compiler and build tools. A target describes where the resulting program runs, including its architecture, operating system or execution environment and binary interface. A platform may be a host, a target or both.

Start with ARM64 macOS as a required development host. The required targets are ARM64 macOS, x86-64 Linux and browser WebAssembly. From **every supported host**, build both games for **every supported target** from the same sources. Provide an explicit target selector independent of the host. All build tools must run locally on the host. Cross-compile and link with the target device offline. Complete the build without running target binaries, invoking an emulator or delegating work to a remote machine. Running the result is a separate step even when the host and target match.

List required tools and any legally available target SDK or system files for each pair. Record exact build steps and inspect each fresh output's format and architecture. Keep results for different targets separate. Ask for an unknown target and simulate an unavailable prerequisite. Each must fail clearly without falling back to host output or reporting an old artifact as new. Restore the prerequisite and retry.

Include the complete host-by-target table with build evidence per game in the handoff. Track execution separately. A missing or blocked pair leaves the support claim incomplete. Adding a host requires the whole row and adding a target requires the whole column. A future Raspberry Pi or console port could be target-only. Neither is required in this pilot.

### Games and replay

Direct system calls or platform APIs for windows, input events, memory, clocks, audio output and displaying a finished frame are fine. Browser JavaScript may load Wasm and connect those interfaces. Keep input mapping, gameplay, graphics algorithms and runtime behavior in the new language. No game or runtime libraries from another language. Document any compiler support routines linked into the results.

Offer a local headless replay for each game with fixture inputs, expected state by simulation step and a final result that an independent runner can compare across the three builds. Exercise successes and failures as well as restart. A coordinator can run a reviewed artifact on matching hardware separately. A cross-compiled file, a translated run and a native run are different evidence. Supply runnable artifacts and report missing checks honestly when a target is unavailable. Browser and Mac builds still require actual play through their normal interfaces.

### Next compiler milestone

Preserve a small reference compiler and the test corpus. Document the smallest subset needed to write a replacement compiler in the new language. Identify unsupported operations and the first component worth porting. Keep the bootstrap route reproducible. Full self-hosting is a follow-up experiment, outside the initial five outcomes.

### Attached designs

Build Signal Garden first, then Tidekeepers. Keep each playable as a separate original game. The common game delivery requirements appear once after the two designs.
