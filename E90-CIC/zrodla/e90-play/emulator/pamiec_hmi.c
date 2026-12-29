/* Tworzy udawana pamiec HmiMain (plik z dziurami): naglowek ELF, symbole, odciski B1107-501-1123L i obiekt galki iDrive.
 * Wartosci pochodza z naglowkow sprawdzajacych (instmenu_core.h, iba_profiles.h), nie z radia. pamiec_hmi PLIK PLIK_MAP */
#include "instmenu_core.h"
#include "instmenu_build.h"
#include <fcntl.h>
#include <unistd.h>
#define META 0x0a100000u
#define DANE 0x0a200000u
#define KOD  0x0a000000u
static int fd; static void w(im_u32 a, const void *b, unsigned n) { if (pwrite(fd, b, n, a) != (int)n) abort(); }
static void w4(im_u32 a, im_u32 v) { w(a, &v, 4); } static void w2(im_u32 a, unsigned v) { unsigned short s = v; w(a, &s, 2); }
int main(int c, char **v)
{
    static const struct { const char *n; im_u32 a; } S[] = {{IM_SYM_CCS_CTRL, DANE - 0x1000}, {IM_SYM_CCS_TURN, DANE - 0xf00}, {IM_SYM_CCS_PUSH, DANE - 0xe00}, {IM_SYM_CCS_ON_TURN, KOD}, {IM_SYM_CCS_ON_PUSH, KOD + 0x1000},
        {IM_SYM_CTRL, DANE - 0xd00}, {IM_SYM_PUSH, DANE - 0xc00}, {IM_SYM_CURSOR, DANE - 0xb00}, {IM_SYM_ON_PUSH, KOD + 0x2000}, {IM_SYM_ON_SLOPE, KOD + 0x2100}};
    unsigned i, n = sizeof S / sizeof *S, s = 1, p; im_u32 sym = META + 0x1000, str = META + 0x2000, h = META + 0x3000, dyn = META + 0x4000, base = 0x08048000, O = DANE + 0x1000, X = DANE + 0x2000; unsigned char e[52] = {0x7f, 'E', 'L', 'F', 1, 1, 1};
    const IbaProfile *pr = 0; FILE *m; fd = open(v[1], O_RDWR | O_CREAT | O_TRUNC, 0644); if (ftruncate(fd, 0x0a300000)) return 1;
    *(im_u32 *)(e + 28) = 52; e[42] = 32; e[44] = 3; w(base, e, 52);
    { im_u32 ph[3][8] = {{1, 0, base, base, KOD + 0x100000 - base, KOD + 0x100000 - base, 5, 4096}, {1, 0, META, META, 0x200000, 0x200000, 6, 4096}, {2, 0, dyn, dyn, 64, 64, 6, 4}}; w(base + 52, ph, sizeof ph); }
    w4(h, 1); w4(h + 4, n + 1); w4(h + 8, 1);
    for (i = 0; i < n; i++) { w4(sym + 16 * (i + 1), s); w4(sym + 16 * (i + 1) + 4, S[i].a); w4(sym + 16 * (i + 1) + 12, 0x00010012); w(str + s, S[i].n, strlen(S[i].n) + 1); s += strlen(S[i].n) + 1; w4(h + 12 + 4 * (i + 1), i + 1 < n ? i + 2 : 0); }
    w(str + s, IM_PLUGIN_FRAMEWORK, sizeof IM_PLUGIN_FRAMEWORK);
    { im_u32 d[] = {1, s, 4, h, 5, str, 6, sym, 10, 0x1000, 0, 0}; w(dyn, d, sizeof d); }
    for (i = 0; i < 2; i++) { im_u32 f = KOD + i * 0x1000; w2(f, 0x5400 | 0x2c / 4); w2(f + 2, 0x9100 | 14); w2(f + 6, 0x717c); w2(f + 8, 0x5110 | 3); w2(f + 10, 0x71fd); w2(f + 2 + 4 + 28, i ? 0x7e8 : 0x754); w2(KOD + 0x2000 + i * 0x100, 0x5144); }
    for (p = 0; p < IBA_N(kIbaProfiles); p++) if (strstr(kIbaProfiles[p].name, "9283417A")) pr = &kIbaProfiles[p];
    if (!pr) { puts("brak profilu 9283417A"); return 1; }
#define ODCISK(T) for (i = 0; i < IBA_N(T); i++) { im_u32 at; const unsigned char *b; im_build_sig(pr, T[i].address, T[i].bytes, &at, &b); if (at) w(at, b, IM_BUILD_SIG); }
    ODCISK(kIbaAnchors) ODCISK(kIbaMarshalSigs)
    w(KOD + 0x4000, "CIC_L6_Release B1107-501-1123L Build 32", 40);
    /* obiekt galki: bramka 4, stoi na pozycji 100 */
    w4(O, S[0].a + 8); w4(O + 0x2c, X); w4(O + 0x88, 4); w4(O + 0x80, 11); w4(O + 0x84, 12); w4(O + 0x40, X + 0x1000); w2(X + 0x1000, 100);
    w4(X + 0x754, S[1].a + 8); w4(X + 0x7e8, S[2].a + 8);
    w4(X + 0x7d0, 11); w4(X + 0x7d4, 12); w2(X + 0x7da, 100); w4(X + 0x7e0, 0x1e);
    w4(X + 0x864, 11); w4(X + 0x868, 12); w4(X + 0x878, 0x1e); w4(X + 0x87c, 1);
    m = fopen(v[2], "w"); fprintf(m, "%x %x 500\n%x %x 300\n", base, KOD + 0x100000 - base, META, 0x200000); fclose(m);
    printf("pozycja %x wcisniecie %x bramka %x\n", X + 0x7da, X + 0x870, O + 0x88); return 0;
}
