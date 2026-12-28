# Six frames across two CPUs and a browser

On 28 December 2026 the coordinator compiled a [short C program](probe.c) on a single ARM64 Mac. The same source produced a native ARM64 macOS executable, a static x86-64 Linux executable, an x86-64 macOS executable and a browser WebAssembly module. Each drew six 64 by 32 RGBA frames. An independent Chromium 159 session presented the Wasm frames on a canvas and read the pixels back.

The ARM64 Mac and x86-64 Linux hosts ran their respective binaries natively. The Intel Mac build ran under translation on the ARM64 host. All four paths produced the same 49,152 bytes. The Wasm module was 1,726 bytes and imported no functions or memory. Tools included Apple Clang 21 and Zig 0.17.1. The result checks the environment. It gives no timing or correctness result for a future language.

## A fourth target without a device

We also built the unchanged probe for ARM64 Linux on the Mac, with no target connection. File inspection identified a static 64-bit AArch64 Linux ELF executable. The native Mac executable uses the same instruction set and a different format, Mach-O. This extra build demonstrates target selection in the existing C tools. It has no execution result and makes no claim about a particular Raspberry Pi board. ARM64 Linux remains outside the three required pilot targets.

## Repeat locally

Use reviewed source and a separate output directory. The following commands assume an ARM64 Mac with Clang and Zig available, and a copy of the two probe files in the working directory.

```sh
clang -O2 -arch arm64 probe.c -o probe-arm64
clang -O2 -arch x86_64 probe.c -o probe-x86_64
zig cc -target x86_64-linux-musl -O2 -static -s probe.c -o probe-linux
zig cc -target aarch64-linux-musl -O2 -static -s probe.c -o probe-linux-arm64
zig cc -target wasm32-freestanding -nostdlib -O2 -Wl,--no-entry -Wl,--export=frame -Wl,--export=draw -Wl,--export-memory probe.c -o probe.wasm
file probe-arm64 probe-linux probe-linux-arm64 probe.wasm
./probe-arm64 > arm.rgba
./probe-x86_64 > translated.rgba
cmp arm.rgba translated.rgba
node browser.cjs probe.wasm arm.rgba
```

The optional translated run needs a working translation environment. The browser check uses Playwright and sandboxed Chromium, with optional `PLAYWRIGHT_DIR` and `CHROMIUM_PATH` set to local installations. On an authorized x86-64 Linux runner, verify the reviewed binary against its transfer digest and run `./probe-linux > linux.rgba`. Compare the returned frames with `cmp arm.rgba linux.rgba`. Both runs should have SHA-256 `8bce239e20af649efd1f6c85ff3bf60b1f12500e695a3819ba51c9a04343c8d6`. Keep host access separate from language builds.
