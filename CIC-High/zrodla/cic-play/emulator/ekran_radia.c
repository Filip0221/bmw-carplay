/* Udawany ekran radia dla qemu-sh4: libgf i zarzadca warstw. Obraz po kazdej zmianie: RADIO_ROOT/ekran.raw (1280x480, 32 bity). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 1280
#define H 480
typedef struct { int w, h, sid; unsigned *px; } POW; typedef struct { POW *p; unsigned k; } CTX;
static POW B[2]; static int tyl, rysowan, poza;
static void zapisz(const POW *p)
{
    char a[600], b[620]; FILE *f; const char *r = getenv("RADIO_ROOT"); snprintf(a, 600, "%s/ekran.raw", r); snprintf(b, 620, "%s.n", a);
    f = fopen(b, "wb"); if (!f) return; fwrite(p->px, 4, W * H, f); fclose(f); rename(b, a);
    snprintf(a, 600, "%s/ekran.txt", r); f = fopen(a, "w"); fprintf(f, "%d %d\n", rysowan, poza); fclose(f);
}
int gf_dev_attach(void **d, const char *a, void *i) { *d = B; return 0; }
int gf_display_attach(void **d, void *x, unsigned n, void *i) { *d = B; ((unsigned *)i)[2] = W | H << 16; return 0; }
int gf_surface_attach_by_sid(void **s, void *d, unsigned sid) { if (sid - 40 > 1) return 5; *s = &B[sid - 40]; return 0; }
void gf_surface_free(void *s) {}
void gf_context_free(void *c) { free(c); }
void *gf_surface_get_info(void *s, void *i) { unsigned *u = i; POW *p = s; u[0] = p->sid; u[1] = p->w; u[2] = p->h; u[3] = 0x1420; u[4] = W * 4; return i; }
int gf_context_create(void **c) { *c = calloc(1, sizeof(CTX)); return 0; }
int gf_context_set_surface(void *c, void *s) { ((CTX *)c)->p = s; return 0; }
unsigned gf_context_set_fgcolor(void *c, unsigned k) { unsigned s = ((CTX *)c)->k; ((CTX *)c)->k = k; return s; }
int gf_draw_begin(void *c) { return 0; }
static void zloz(void); void gf_draw_end(void *c) { zloz(); }
int gf_draw_flush(void *c) { return 0; }
int gf_draw_rect(void *c, int x, int y, int X, int Y)
{
    CTX *k = c; int i, j; rysowan++; if (x < 0 || y < 0 || X >= k->p->w || Y >= k->p->h || X < x || Y < y) { poza++; return 1; }
    for (j = y; j <= Y; j++) for (i = x; i <= X; i++) k->p->px[j * k->p->w + i] = k->k; return 0;
}
int lmgrComponentConnect(void) { int i; for (i = 0; i < 2; i++) { B[i].w = W; B[i].h = H; B[i].sid = 40 + i; B[i].px = calloc(W * H, 4); } return 0; }
int lmgrComponentDisconnect(void) { return 0; }
int lmgrRegisterDisplayable(int c, int w, int h, int f) { return 0; }
int lmgrUnregisterDisplayable(int c) { return 0; }
int lmgrGetVfb(int c, int o[3]) { o[0] = 40 + tyl; o[1] = -1; o[2] = 7; return 0; }
int lmgrUpdateVfb(int c) { zapisz(&B[tyl]); tyl ^= 1; return 0; }
int lmgrShowDisplayables(int *c, int n, int d) { return 0; }
/* 8 warstw sprzetowych, na dole szary "obraz BMW" */
static struct { int on, src[4], dst[4], klucz; POW *p; } L8[8]; static unsigned kol[8] = {0, 1, 2, 3, 4, 5, 6, 7};
#define L ((__typeof__(&L8[0]))l)
static void zloz(void)
{
    static unsigned px[W * H]; static POW R = {W, H, 0, px}; int i, x, y;
    if (B[0].px) return; for (i = 0; i < W * H; i++) px[i] = 0x404040;
    for (i = 0; i < 8; i++) { __typeof__(&L8[0]) w = &L8[kol[i]]; if (!w->on || !w->p) continue; for (y = 0; y < w->p->h; y++) for (x = 0; x < w->p->w; x++) { unsigned k = w->p->px[y * w->p->w + x]; int X = x + w->dst[0], Y = y + w->dst[1]; if ((k || !w->klucz) && X >= 0 && Y >= 0 && X < W && Y < H) px[Y * W + X] = k; } }
    zapisz(&R);
}
int gf_layer_attach(void **l, void *d, int n, unsigned f) { if (n > 7) return -1; *l = &L8[n]; return 0; }
void gf_layer_detach(void *l) {}
int gf_layer_query_state(void *l, void *q) { unsigned *u = q; u[0] = L->on; memcpy(u + 4, L->src, 16); memcpy(u + 8, L->dst, 16); return 0; }
void gf_layer_enable(void *l) { L->on = 1; }
void gf_layer_disable(void *l) { L->on = 0; }
void gf_layer_set_surfaces(void *l, void **s, int n) { L->p = *s; }
void gf_layer_set_src_viewport(void *l, int a, int b, int c, int d) { int v[4] = {a, b, c, d}; memcpy(L->src, v, 16); }
void gf_layer_set_dst_viewport(void *l, int a, int b, int c, int d) { int v[4] = {a, b, c, d}; memcpy(L->dst, v, 16); }
void gf_layer_set_blending(void *l, const void *b) {}
void gf_layer_set_chroma(void *l, const void *k) { L->klucz = *(const int *)k; }
int gf_layer_update(void *l, unsigned f) { zloz(); return 0; }
int gf_display_get_layer_order(void *d, unsigned n, unsigned *o) { memcpy(o, kol, sizeof kol); return 0; }
int gf_display_set_layer_order(void *d, unsigned *o, unsigned f) { memcpy(kol, o, sizeof kol); return 0; }
int gf_surface_create_layer(void **s, void **l, int n, int f, int w, int h, unsigned fm, void *x, unsigned y) { POW *p = calloc(1, sizeof *p); p->w = w; p->h = h; p->px = calloc(w * h, 4); *s = p; return 0; }
