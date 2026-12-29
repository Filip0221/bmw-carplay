/* Symulator ekranu instalatora: rysuje ekran/ekran.h (ten sam kod co w radiu), a przebieg menu powtarza silnik/instmenu.c.
 * Nic nie kopiuje, nie instaluje i nie usuwa. Budowanie: buduj.py. */
#include <stdio.h>
#include <string.h>
#define IM_VERSION "2026.12.19"
#define IM_MAX_ITEMS 8
#define MAXB 4
#define EKSPORT(n) __attribute__((export_name(#n)))
typedef int gf_context_t;
typedef unsigned im_u32, gf_color_t;
static unsigned px[480][1280], cur;
static int g_ctx, g_w = 1280, g_h = 480;
static void gf_context_set_fgcolor(int c, gf_color_t k) { (void)c; cur = 0xff000000u | (k & 255) << 16 | (k & 0xff00) | (k >> 16 & 255); }
static void gf_draw_rect(int c, int x, int y, int X, int Y) {
    int i, j;
    (void)c;
    for (j = y; j <= Y; j++) for (i = x; i <= X; i++) px[j][i] = cur;
}
#include "../ekran/teksty.h"
#include "bg.h"
#include "../ekran/ekran.h"

enum { G_MENU, G_UST, G_ODINST, G_TEL, G_RESTART, G_KONIEC, G_POSTEP, G_KOPIA, G_ZAMKNIETE, G_START };
static int gdzie = G_START, jest = 1, jest_aa, cert = 1, co, autostart = 1, prawa, czas = 5, telefony = 1, zmiana, edycja, blad;
static int proc, krok, usuwa, ms, ms_logi, ms_kolka;
static char t_czas[48];
static screen s;

static void nowy(int k, const char *t) {
    int l = s.logs, n = s.logs_n, sp = s.spin;
    memset(&s, 0, sizeof s);
    s.kind = k; s.logs = l; s.logs_n = n; s.spin = sp;
    strcpy(s.title, t);
    ms = 0;
}
static void poz(const char *t) { s.items[s.n++] = t; }
static void menu(int g, int sel) {
    gdzie = g;
    edycja = 0;
    if (g == G_MENU) {
        nowy(SCR_MENU, T_TITLE);
        strcpy(s.sub, T_VERSION "  ·  " T_SUPPORT_YES);
        poz(jest && jest_aa ? T_UPDATE_BOTH : T_INSTALL_BOTH);
        poz(jest ? T_UPDATE_CPL : T_INSTALL_CPL);
        poz(jest_aa ? T_UPDATE_AA : T_INSTALL_AA);
        if (jest) poz(T_UNINSTALL_CPL);
        if (jest_aa) poz(T_UNINSTALL_AA);
        poz(T_CONFIG); poz(T_CLOSE);
    } else if (g == G_UST) {
        nowy(SCR_MENU, T_CONFIG);
        snprintf(t_czas, sizeof t_czas, T_OFF_DELAY_ROW, czas);
        poz(autostart ? T_AUTOOPEN_ON : T_AUTOOPEN_OFF); poz(prawa ? T_DRIVE_RHD : T_DRIVE_LHD); poz(t_czas);
        if (jest) poz(T_CLEAR_PAIRING);
        poz(T_EXTRACT_FS0); poz(T_BACK);
    } else if (g == G_ODINST) { nowy(SCR_MENU, co ? T_UNINSTALL_AA : T_UNINSTALL_CPL); poz(T_BACK); poz(T_UNINSTALL); }
    else if (g == G_TEL) { nowy(SCR_MENU, T_CLEAR_PAIRING); poz(T_BACK); poz(T_CLEAR); }
    else { nowy(SCR_MENU, T_RESTART_TITLE); poz(T_RESTART_NOW); poz(T_RESTART_LATER); }
    s.sel = sel;
}
static void info(int g, const char *t, const char *l) { gdzie = g; nowy(SCR_MSG, t); strcpy(s.line1, l); }
/* co: 0 CarPlay, 1 Android Auto, 2 oba */
static void postep_start(int u, int c) { co = c; gdzie = G_POSTEP; usuwa = u; proc = 0; krok = 0; nowy(SCR_PROG, c ? "ANDROID AUTO" : "CARPLAY"); strcpy(s.sub, u ? T_UNINSTALLING : (c == 1 || jest) && (!c || jest_aa) ? T_UPDATING : T_INSTALLING); strcpy(s.line1, "Zaczynam"); }

EKSPORT(piksele) unsigned *piksele(void) { return &px[0][0]; }
EKSPORT(rysuj) void rysuj(void) { if (gdzie == G_ZAMKNIETE) memset(px, 0, sizeof px); else paint(&s); }
EKSPORT(stan) int stan(void) { return gdzie; }
EKSPORT(od_nowa) void od_nowa(int jest_carplay, int z_bledem, int jest_android, int certyfikat) {
    jest = jest_carplay; jest_aa = jest_android; cert = certyfikat; co = 0; blad = z_bledem; autostart = 1; prawa = 0; czas = 5; telefony = 1; zmiana = 0; g_buforow = 0; ms_logi = 0;
    memset(&s, 0, sizeof s);
    info(G_START, T_TITLE, T_LOADING);
}
EKSPORT(obrot) void obrot(int d) {
    if (s.kind != SCR_MENU) return;
    if (edycja) {
        if (czas + d * 5 >= 0 && czas + d * 5 <= 30) czas += d * 5;
        snprintf(t_czas, sizeof t_czas, T_OFF_DELAY_ROW, czas);
    } else if (s.sel + d >= 0 && s.sel + d < s.n) s.sel += d;
}
EKSPORT(wcisk) void wcisk(void) {
    const char *t;
    int p = s.sel;
    if (s.kind != SCR_MENU) return;
    t = s.items[p];
    if (edycja) { zmiana |= jest; menu(G_UST, p); return; }
    if (!strcmp(t, T_UPDATE_CPL) || !strcmp(t, T_INSTALL_CPL)) postep_start(0, 0);
    else if (!strcmp(t, T_UPDATE_AA) || !strcmp(t, T_INSTALL_AA)) postep_start(0, 1);
    else if (!strcmp(t, T_UPDATE_BOTH) || !strcmp(t, T_INSTALL_BOTH)) postep_start(0, 2);
    else if (!strcmp(t, T_UNINSTALL_CPL)) { co = 0; menu(G_ODINST, 0); }
    else if (!strcmp(t, T_UNINSTALL_AA)) { co = 1; menu(G_ODINST, 0); }
    else if (!strcmp(t, T_UNINSTALL)) postep_start(1, co);
    else if (!strcmp(t, T_CONFIG)) menu(G_UST, 0);
    else if (!strcmp(t, T_CLOSE)) { if (zmiana) menu(G_RESTART, 0); else info(G_KONIEC, T_TITLE, T_NOTHING_CHANGED); }
    else if (!strcmp(t, T_BACK)) { if (gdzie == G_TEL) menu(G_UST, 3); else menu(G_MENU, 0); }
    else if (!strcmp(t, T_CLEAR)) {
        if (telefony) { telefony = 0; info(G_KONIEC, T_TITLE, T_RESTARTING); } else info(G_TEL, T_CLEAR_PAIRING, T_PAIRING_NONE);
    } else if (!strcmp(t, T_RESTART_NOW)) info(G_KONIEC, T_TITLE, T_RESTARTING);
    else if (!strcmp(t, T_RESTART_LATER)) info(G_KONIEC, T_TITLE, T_APPLIES_LATER);
    else if (!strcmp(t, T_CLEAR_PAIRING)) menu(G_TEL, 0);
    else if (!strcmp(t, T_EXTRACT_FS0)) { gdzie = G_KOPIA; proc = 0; nowy(SCR_PROG, T_EXTRACT_FS0); strcpy(s.sub, T_COPYING); }
    else if (p == 0) { autostart = !autostart; zmiana |= jest; menu(G_UST, p); }
    else if (p == 1) { prawa = !prawa; zmiana |= jest; menu(G_UST, p); }
    else { edycja = 1; strcpy(s.sub, T_OFF_DELAY_HINT); }
}
/* Czas w radiu jest inny: tutaj wszystko trwa kilka sekund. */
EKSPORT(czas_mija) int czas_mija(int d) {
    static const struct { int p; const char *t; } cpl[] = {{8, "Sprawdzam miejsce w radiu"}, {15, "Przygotowuję obraz i dźwięk"}, {45, "Kopiuję pliki"},
        {65, "Przygotowuję wtyczkę"}, {75, "Włączam nową wersję"}, {85, "Zapisuję ustawienia"}, {100, "CarPlay jest zainstalowany"}},
        aa[] = {{2, "Sprawdzam pendrive"}, {20, "Kopiuję pliki"}, {30, "Kopiuję pliki obrazu i dźwięku"}, {45, "Przygotowuję obraz"},
        {70, "Instaluję wtyczkę"}, {95, "Sprawdzam ustawienia radia"}, {100, "Android Auto jest zainstalowane"}},
        usun[] = {{20, "Usuwam wtyczkę"}, {60, "Usuwam pliki"}, {100, "DONE - RESTARTING CIC"}};
    int zm = 0;
    ms += d;
    if (s.kind == SCR_MENU && gdzie != G_ZAMKNIETE && ms_logi < 4000) {
        int sp;
        ms_logi += d;
        sp = ms_logi / 150;
        if (ms_logi >= 4000) { s.logs = jest ? LOGS_DONE : LOGS_DONE; s.logs_n = jest ? 3 : 0; } else s.logs = LOGS_COPYING;
        zm = sp != s.spin;
        s.spin = sp;
    }
    if (gdzie == G_START && ms > 1200) { menu(G_MENU, 0); return 1; }
    if (gdzie == G_TEL && s.kind == SCR_MSG && ms > 3000) { menu(G_UST, 3); return 1; }
    if (gdzie == G_KONIEC && ms > 3000) { gdzie = G_ZAMKNIETE; return 1; }
    if (gdzie == G_POSTEP) {
        int n = usuwa ? 3 : co == 2 ? 14 : 7, sp, a = co == 1 || (co == 2 && krok >= 7), k = krok % 7;
        s.praca = 1; ms_kolka += d; sp = ms_kolka / 200; s.czas = ms / 1000;
        if (sp != s.spin) { s.spin = sp; zm = 1; }
        if (krok < n && !s.err && ms > 900) {
            int brak = !usuwa && co && !cert && !jest_aa;       /* w radiu tez nie ma: nic sie nie zaczyna */
            ms = 0;
            if (brak || (blad && krok == 3)) {
                s.err = 1; s.pct = 0; strcpy(s.sub, usuwa ? T_UNINSTALL_FAILED : (co == 1 || jest) && (!co || jest_aa) ? T_UPDATE_FAILED : T_INSTALL_FAILED);
                strcpy(s.line1, brak ? "Brak AAHU.CRT i AAHU.KEY na pendrivie" : co ? "Błąd 82. Szczegóły: AAINSTALL.TXT" : "Kopiowanie na dysk się nie udało"); return 1;
            }
            if (!usuwa) strcpy(s.title, a ? "ANDROID AUTO" : "CARPLAY");
            s.pct = usuwa ? usun[krok].p : a ? aa[k].p : cpl[k].p;
            if (co == 2) s.pct = a ? 50 + s.pct / 2 : 5 + s.pct * 45 / 100;
            strcpy(s.line1, usuwa ? usun[krok].t : a ? aa[k].t : cpl[k].t);
            if (++krok == n) { strcpy(s.sub, T_DONE); strcpy(s.title, T_TITLE); }
            return 1;
        }
        if ((krok == n || s.err) && ms > 4000) { gdzie = G_ZAMKNIETE; return 1; }
    }
    if (gdzie == G_KOPIA) {
        if (proc < 100 && ms > 60) {
            ms = 0; proc++; s.pct = proc;
            snprintf(s.line1, sizeof s.line1, T_FS0_MB_OF, (unsigned long long)proc * 512 / 100, 512ull);
            if (proc == 100) { nowy(SCR_MSG, T_EXTRACT_FS0); strcpy(s.line1, "512 MB w CICVER/fs0.img"); strcpy(s.line2, T_FS0_REMOVE); strcpy(s.line3, T_FS0_DONE_NEXT); }
            return 1;
        }
        if (proc == 100 && ms > 3000) { menu(G_MENU, 0); return 1; }
    }
    return zm;
}
