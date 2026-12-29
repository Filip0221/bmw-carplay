/* Rysowanie w stylu "E90 Play": kolory, kafelki, napisy, ikony. Autor: Skupek02, 2026. Wspolne dla ekranu instalatora i
 * strony CarPlay. Rysuje wylacznie prostokatami; dolaczajacy daje g_ctx, gf_color_t, gf_context_set_fgcolor i gf_draw_rect.
 * Gladkie krawedzie robi z masek 4-bitowych (grafika.h): kolor piksela jest policzony miedzy tlem i kolorem napisu. */
#ifndef RYSUJ_H
#define RYSUJ_H
#include "grafika.h"

#define K_TLO 0x12131a
#define K_KAFEL 0x1c1e28
#define K_KAFEL_WYB 0x303444
#define K_BIALY 0xffffff
#define K_JASNY 0xb2b6c4
#define K_SZARY 0x969aa8
#define K_NICK 0x646876
#define K_TOR 0x343848
#define K_ZIELONY 0x34c759
#define K_CZERWONY 0xeb4e3d
#define K_NIEBIESKI 0x3a82f0
#define K_POMARANCZ 0xf09a37
#define K_STAL 0x787c8a
#define K_CIEMNY 0x54586a
#define K_OSTRZEZ 0xffcc5c

/* ---- rysowanie ---- */

static void ramka(int x, int y, int w, int h, gf_color_t c) {
    if (w <= 0 || h <= 0) return;
    gf_context_set_fgcolor(g_ctx, c);
    gf_draw_rect(g_ctx, x, y, x + w - 1, y + h - 1);
}

static gf_color_t mieszaj(gf_color_t tlo, gf_color_t c, int a) {
    int i;
    gf_color_t r = 0;
    for (i = 0; i <= 16; i += 8) {
        int t = tlo >> i & 255, k = c >> i & 255;
        r |= (gf_color_t)(t + (k - t) * a / 15) << i;
    }
    return r;
}

/* Maska w x h w kolorze c na jednolitym tle; odb: bit 0 odbija w poziomie, bit 1 w pionie. */
static void maska(int x, int y, int w, int h, unsigned adres, gf_color_t tlo, gf_color_t c, int odb) {
    int i, j, b = (w + 1) / 2;
    gf_color_t kol[16];
    for (i = 0; i < 16; i++) kol[i] = mieszaj(tlo, c, i);
    for (j = 0; j < h; j++) {
        const unsigned char *p = kMaska + adres + (odb & 2 ? h - 1 - j : j) * b;
        int od = 0, a = -1;
        for (i = 0; i <= w; i++) {
            int k = odb & 1 ? w - 1 - i : i;
            int v = i == w ? -1 : k & 1 ? p[k >> 1] & 15 : p[k >> 1] >> 4;
            if (v == a) continue;
            if (a > 0) ramka(x + od, y + j, i - od, 1, kol[a]);
            od = i;
            a = v;
        }
    }
}

/* Zaokraglony prostokat; promien z kRog (inny: proste rogi). */
static void kafel(int x, int y, int w, int h, int r, gf_color_t tlo, gf_color_t c) {
    unsigned i, a = 0;
    int jest = 0;
    for (i = 0; i < sizeof kRog / sizeof kRog[0]; i++)
        if ((int)kRog[i][0] == r) { a = kRog[i][1]; jest = 1; }
    if (!jest || w < 2 * r || h < 2 * r) { ramka(x, y, w, h, c); return; }
    ramka(x, y + r, w, h - 2 * r, c);
    ramka(x + r, y, w - 2 * r, r, c);
    ramka(x + r, y + h - r, w - 2 * r, r, c);
    maska(x, y, r, r, a, tlo, c, 0);
    maska(x + w - r, y, r, r, a, tlo, c, 1);
    maska(x, y + h - r, r, r, a, tlo, c, 2);
    maska(x + w - r, y + h - r, r, r, a, tlo, c, 3);
}

/* Nastepny znak UTF-8; urwany albo zly bajt: '?'. Konca napisu nie przeskakuje. */
static unsigned utf(const char **s) {
    const unsigned char *p = (const unsigned char *)*s;
    unsigned c = p[0];
    int n = c < 0x80 ? 0 : (c & 0xe0) == 0xc0 ? 1 : (c & 0xf0) == 0xe0 ? 2 : -1, i;
    *s += 1;
    if (n == 0) return c;
    if (n < 0) return '?';
    c &= n == 1 ? 0x1f : 0x0f;
    for (i = 1; i <= n; i++) {
        if ((p[i] & 0xc0) != 0x80) return '?';
        c = c << 6 | (p[i] & 0x3f);
        *s += 1;
    }
    return c;
}

static const znak *szukaj(const font *f, unsigned kod) {
    int a = 0, b = f->n - 1;
    while (a <= b) {
        int m = (a + b) / 2;
        if (f->z[m].kod == kod) return &f->z[m];
        if (f->z[m].kod < kod) a = m + 1; else b = m - 1;
    }
    return kod == '?' ? 0 : szukaj(f, '?');
}

/* Szerokosc pierwszych n bajtow (n < 0: calego napisu). */
static int szer(int f, const char *s, int n) {
    const char *k = n < 0 ? 0 : s + n;
    int w = 0;
    while (*s && (!k || s < k)) {
        unsigned c = utf(&s);
        const znak *z = c == ' ' ? 0 : szukaj(&kFont[f], c);
        w += z ? z->krok : c == ' ' ? kFont[f].odstep : 0;
    }
    return (w + 15) / 16;
}

/* Napis; y: srodek wysokosci wielkich liter. */
static void napis(int x, int y, int f, const char *s, int n, gf_color_t tlo, gf_color_t c) {
    const char *k = n < 0 ? 0 : s + n;
    int px = x * 16, baza = y + kFont[f].wys / 2;
    while (*s && (!k || s < k)) {
        unsigned u = utf(&s);
        const znak *z = u == ' ' ? 0 : szukaj(&kFont[f], u);
        if (z) maska((px + 8) / 16 + z->dx, baza + z->dy, z->w, z->h, z->adres, tlo, c, 0);
        px += z ? z->krok : u == ' ' ? kFont[f].odstep : 0;
    }
}

/* Na srodku x, najwieksza czcionka od f w dol, ktora sie miesci w maks; za dlugi napis konczy sie na ostatnim slowie. */
static void srodek(int x, int y, int f, int maks, const char *s, gf_color_t tlo, gf_color_t c) {
    int n = -1, w;
    while (f < F_MALY && szer(f, s, -1) > maks) f++;
    w = szer(f, s, -1);
    if (w > maks)
        for (n = (int)strlen(s); n > 0 && (s[n] != ' ' || (w = szer(f, s, n)) > maks); n--) {}
    if (n) napis(x - w / 2, y, f, s, n, tlo, c);
}

static void ikona(int nr, int maly, int x, int y, gf_color_t tlo, gf_color_t c) {
    int b = maly ? 60 : 88;
    maska(x - b / 2, y - b / 2, b, b, kIkona[nr][maly], tlo, c, 0);
}

static void znaczek(int nr, int maly, int x, int y, gf_color_t tlo, gf_color_t c) {
    int b = maly ? 84 : 120;
    kafel(x - b / 2, y - b / 2, b, b, maly ? 20 : 28, tlo, c);
    ikona(nr, maly, x, y, c, K_BIALY);
}

/* Podpis kafelka: "nazwa: wartosc" w dwoch wierszach, dlugi podzielony na slowie najblizej srodka. */
static void podpis(int x, int y, int maks, int f, const char *t, gf_color_t tlo, gf_color_t c, gf_color_t cw) {
    const char *d = strstr(t, ": "), *p;
    int cale = szer(f, t, -1), krok = f == F_DUZY ? 32 : 26, i, naj = -1, roz = 1 << 20;
    if (d) {
        int w = szer(f, t, (int)(d - t));
        int fn = w > maks && f < F_MALY ? f + 1 : f;
        napis(x - szer(fn, t, (int)(d - t)) / 2, y - krok / 2, fn, t, (int)(d - t), tlo, c);
        srodek(x, y + krok / 2, f, maks, d + 2, tlo, cw);
        return;
    }
    if (cale <= maks) { napis(x - cale / 2, y, f, t, -1, tlo, c); return; }
    for (p = t, i = 0; p[i]; i++)
        if (p[i] == ' ') {
            int r = 2 * szer(f, t, i) - cale;
            if (r < 0) r = -r;
            if (r < roz) { roz = r; naj = i; }
        }
    if (naj < 0) { srodek(x, y, f, maks, t, tlo, c); return; }
    napis(x - szer(f, t, naj) / 2, y - krok / 2, f, t, naj, tlo, c);
    srodek(x, y + krok / 2, f, maks, t + naj + 1, tlo, c);
}
#endif
