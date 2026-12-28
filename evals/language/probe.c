typedef unsigned int u32;
static u32 pixels[64 * 32];
u32 *frame(void) { return pixels; }
u32 draw(u32 step) {
  u32 total = 0;
  for (u32 y=0; y<32; ++y) {
    for (u32 x=0; x<64; ++x) {
      u32 color = 0xff000000U | (x*4) | (y*8 << 8) | (((step+x+y) % 256) << 16);
      if (x == step%64) color = 0xffffa000U;
      pixels[y*64+x] = color;
      total += color;
    }
  }
  return total;
}
#ifndef __wasm__
#include <stdio.h>
#if defined(__APPLE__)
#include <sys/sysctl.h>
#include <errno.h>
#endif
int main(void) {
#if defined(__APPLE__)
  int translated = 0;
  size_t len = sizeof(translated);
  if(sysctlbyname("sysctl.proc_translated", &translated, &len, NULL, 0) && errno != ENOENT) return 2;
  fprintf(stderr, "translated=%d\n", translated);
#endif
  const u32 steps[] = {0, 1, 9, 63, 64, 255};
  for (unsigned i=0; i<6; ++i) {
    draw(steps[i]);
    if (fwrite(frame(),sizeof(pixels),1,stdout)!=1) return 3;
  }
  return 0;
}
#endif
