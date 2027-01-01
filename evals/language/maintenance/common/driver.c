#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
extern int32_t f_game(int32_t,int32_t,int32_t,int32_t,int32_t);
static int row[65536][5];
int main(int argc, char **argv) {
    int n=0, repeat=argc>1?atoi(argv[1]):1;
    while (n<65536 && scanf("%d%d%d%d%d",row[n],row[n]+1,row[n]+2,row[n]+3,row[n]+4)==5) n++;
    if (!n || n==65536 || repeat<1) return 2;
    uint64_t sum=0, start=clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW);
    for(int k=0;k<repeat;k++) for (int j=0;j<n;j++) {
        const int *r=row[j];
        int x=f_game(r[0],r[1],r[2],r[3],r[4]);
        if (argc==1) printf("%d\n",x);
        sum=sum*31+(uint32_t)x;
    }
    uint64_t elapsed=clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW)-start;
    if (argc>1) printf("%llu %llu %d\n",(unsigned long long)sum,(unsigned long long)elapsed,n*repeat);
    return 0;
}
