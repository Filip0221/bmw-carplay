/* Ekran instalatora CarPlay z kafelkami dla radia BMW CIC. Autor: Skupek02, 2026.
 *
 * Caly wyglad: uklad, czcionka, ikony i kolory. Rysuje wylacznie prostokatami (gf_draw_rect), a gladkie krawedzie robi
 * z masek 4-bitowych (grafika.h): kolor piksela jest policzony z gory miedzy tlem i kolorem napisu.
 * Dolaczany przez instmenu.c (silnik autorow CIC MMI): bierze od niego g_ctx, g_w, g_h i nicki z bg(). */
#ifndef EKRAN_H
#define EKRAN_H
#include "rysuj.h"

enum { SCR_MSG, SCR_MENU, SCR_PROG };
enum { LOGS_NONE, LOGS_COPYING, LOGS_DONE, LOGS_ERR };
/* To, co silnik chce pokazac. */
typedef struct {
    int kind, err, pct, sel, n; /* pct < 0: koniec nieznany */
    const char *items[IM_MAX_ITEMS];
    char title[48], sub[64], line1[96], line2[128], line3[96];
    int logs, logs_n, spin;
    int praca, czas;            /* postep: 0 bez kolka, 1 skrypt dziala, 2 nie dziala; od ilu sekund ten sam krok */
} screen;

/* ---- co znaczy pozycja menu ---- */

static int zaczyna(const char *s, const char *p) { return !strncmp(s, p, strlen(p)); }

static void wyglad(const char *t, int *ik, gf_color_t *c) {
    static const struct { const char *t; int ik; gf_color_t c; } k[] = {
        {T_INSTALL_BOTH, I_POBIERZ, K_ZIELONY}, {T_UPDATE_BOTH, I_POBIERZ, K_ZIELONY},
        {T_INSTALL_CPL, I_POBIERZ, K_ZIELONY}, {T_UPDATE_CPL, I_POBIERZ, K_ZIELONY},
        {T_INSTALL_AA, I_POBIERZ, K_NIEBIESKI}, {T_UPDATE_AA, I_POBIERZ, K_NIEBIESKI},
        {T_UNINSTALL_CPL, I_KOSZ, K_CZERWONY}, {T_UNINSTALL_AA, I_KOSZ, K_CZERWONY}, {T_UNINSTALL, I_KOSZ, K_CZERWONY},
        {T_CONFIG, I_SUWAKI, K_STAL}, {T_CLOSE, I_X, K_CIEMNY}, {T_BACK, I_WSTECZ, K_CIEMNY},
        {T_AUTOOPEN_ON, I_START, K_ZIELONY}, {T_AUTOOPEN_OFF, I_START, K_CIEMNY},
        {T_DRIVE_LHD, I_KIEROWNICA, K_NIEBIESKI}, {T_DRIVE_RHD, I_KIEROWNICA, K_NIEBIESKI},
        {T_APNNAV_ON, I_NAWI, K_ZIELONY}, {T_APNNAV_OFF, I_NAWI, K_CIEMNY},
        {T_CLEAR_PAIRING, I_TELEFON, K_CZERWONY}, {T_CLEAR, I_KOSZ, K_CZERWONY}, {T_EXTRACT_FS0, I_KARTA, K_STAL},
        {T_RESTART_NOW, I_RESTART, K_ZIELONY}, {T_RESTART_LATER, I_ZEGAR, K_CIEMNY}};
    unsigned i;
    *ik = I_INFO;
    *c = K_STAL;
    if (zaczyna(t, T_OFF_DELAY)) { *ik = I_ZEGAR; *c = K_POMARANCZ; return; }
    for (i = 0; i < sizeof k / sizeof k[0]; i++)
        if (!strcmp(t, k[i].t)) { *ik = k[i].ik; *c = k[i].c; return; }
}

/* Linia pod tytulem, gdy silnik nic tam nie daje. */
static const char *podpowiedz(const char *tytul) {
    if (!strcmp(tytul, T_UNINSTALL_CPL) || !strcmp(tytul, T_UNINSTALL_AA)) return T_HINT_UNINSTALL;
    if (!strcmp(tytul, T_CLEAR_PAIRING)) return T_HINT_CLEAR;
    if (!strcmp(tytul, T_RESTART_TITLE)) return T_HINT_RESTART;
    return "";
}

/* Wiersze postepu pisza skrypty instalatora po angielsku. Nieznany wiersz zostaje, jaki jest. */
static const char *postep(const char *t) {
    static const char *const k[][2] = {
        {"STARTING", "Zaczynam"}, {"FINISHING THE LOG COPY", "Kończę kopiowanie logów"}, {"SAVING LOGS", "Zapisuję logi"},
        {"PATCHING DSP", "Przygotowuję obraz i dźwięk"}, {"COPYING FILES", "Kopiuję pliki"}, {"SETTINGS", "Zapisuję ustawienia"},
        {"INSTALLING PLUGIN", "Instaluję wtyczkę"}, {"READING CIC INFO", "Odczytuję dane radia"},
        {"REMOVING PLUGIN", "Usuwam wtyczkę"}, {"REMOVING FILES", "Usuwam pliki"},
        {"CARPLAY INSTALLED", "CarPlay jest zainstalowany"}, {"CARPLAY UP TO DATE", "Ta wersja jest już w radiu"},
        {"CARPLAY UNINSTALLED", "CarPlay jest usunięty"}, {"ANDROID AUTO UNINSTALLED", "Android Auto jest usunięte"},
        {"DONE - RESTARTING CIC", "Radio zaraz się zrestartuje"},
        {"CARPLAY: NO STICK - SEE INSTALL.TXT", "Nie widzę pendrive’a. Szczegóły: INSTALL.TXT"},
        {"CARPLAY: NO CPL FOLDER - SEE INSTALL.TXT", "Brak folderu CPL. Szczegóły: INSTALL.TXT"},
        {"CARPLAY: NO HELPER - SEE CPLINSTALL.TXT", "Brak pliku pomocniczego. Szczegóły: CPLINSTALL.TXT"},
        {"CARPLAY: HELPER BAD - SEE CPLINSTALL.TXT", "Uszkodzony plik pomocniczy. Szczegóły: CPLINSTALL.TXT"},
        {"CARPLAY INSTALL STOPPED - SEE CPLINSTALL.TXT", "Instalacja przerwana. Szczegóły: CPLINSTALL.TXT"}};
    unsigned i;
    for (i = 0; i < sizeof k / sizeof k[0]; i++)
        if (!strcmp(t, k[i][0])) return k[i][1];
    return t;
}

/* ---- ekrany ---- */

/* Podpis i nicki tworcow CIC MMI. */
static void stopka(void) {
    char all[BG_LEN + 1], wiersz[2][BG_LEN + 64], *p;
    int n = 0, i = 0;
    srodek(g_w / 2, g_h - 66, F_MALY, g_w - 40, T_CREDIT, K_TLO, K_JASNY);
    srodek(g_w / 2, g_h - 45, F_NICK, g_w - 40, T_CREDIT_INST, K_TLO, K_SZARY);
    if (bg(all) != 0) return;
    for (p = all; *p; p++) n += *p == '\n';
    wiersz[0][0] = wiersz[1][0] = 0;
    for (p = all; *p; i++) {
        size_t d = strcspn(p, "\n");
        char *w = wiersz[i > n / 2];
        if (*w) strcat(w, " · ");
        strncat(w, p, d);
        p += d;
        if (*p) p++;
    }
    for (i = 0; i < 2; i++) napis((g_w - szer(F_NICK, wiersz[i], -1)) / 2, g_h - 28 + i * 16, F_NICK, wiersz[i], -1, K_TLO, K_NICK);
}

/* Prawy gorny rog: kopiowanie logow na pendrive. */
static void logi(const screen *s) {
    static const signed char dx[8] = {0, 6, 8, 6, 0, -6, -8, -6}, dy[8] = {-8, -6, 0, 6, 8, 6, 0, -6};
    char t[48];
    gf_color_t c = K_SZARY;
    int x, k;
    if (s->logs == LOGS_COPYING) strcpy(t, T_LOGS_COPYING);
    else if (s->logs == LOGS_DONE && s->logs_n) { snprintf(t, sizeof t, T_LOGS_COPIED, s->logs_n); c = K_ZIELONY; }
    else if (s->logs == LOGS_DONE) strcpy(t, T_LOGS_NONE);
    else if (s->logs == LOGS_ERR) { strcpy(t, T_LOGS_FAILED); c = K_CZERWONY; }
    else return;
    x = g_w - 32 - szer(F_MALY, t, -1);
    napis(x, 32, F_MALY, t, -1, K_TLO, c);
    if (s->logs == LOGS_COPYING)
        for (k = 0; k < 8; k++) ramka(x - 22 + dx[k] - 1, 32 + dy[k] - 1, 3, 3, k == s->spin % 8 ? K_BIALY : K_CIEMNY);
}

/* Kafelki. co < 0: caly ekran, inaczej tylko kafelek co (reszta juz jest w tym buforze). */
static void ekran_menu(const screen *s, int co) {
    int n = s->n < 1 ? 1 : s->n, odst = n <= 4 ? 32 : 14, w = n <= 4 ? 246 : (g_w - 64 - (n - 1) * odst) / n;
    int h = n <= 4 ? 250 : 214, maly, x0, y = n <= 4 ? 112 : 130, i, edycja = !strcmp(s->sub, T_OFF_DELAY_HINT);
    if (w > 246) w = 246;
    maly = w < 200;
    x0 = (g_w - n * w - (n - 1) * odst) / 2;
    if (co < 0) {
        srodek(g_w / 2, 42, F_TYTUL, g_w - 480, s->title, K_TLO, K_BIALY);
        srodek(g_w / 2, 82, F_SREDNI, g_w - 80, s->sub[0] ? s->sub : podpowiedz(s->title), K_TLO, edycja ? K_OSTRZEZ : K_SZARY);
        if (!edycja) srodek(g_w / 2, n <= 4 ? 389 : 376, F_MALY, g_w - 80, T_HINT_KNOB, K_TLO, K_SZARY);
    }
    for (i = 0; i < s->n; i++) {
        int x = x0 + i * (w + odst), wyb = i == s->sel, ik;
        gf_color_t obw = edycja ? K_OSTRZEZ : K_BIALY, tlo = wyb ? K_KAFEL_WYB : K_KAFEL, c;
        if (co >= 0 && co != i) continue;
        if (co >= 0) ramka(x - 4, y - 4, w + 8, h + 8, K_TLO);
        wyglad(s->items[i], &ik, &c);
        if (wyb) kafel(x - 4, y - 4, w + 8, h + 8, 28, K_TLO, obw);
        kafel(x, y, w, h, 24, wyb ? obw : K_TLO, tlo);
        znaczek(ik, maly, x + w / 2, y + (maly ? 68 : 88), tlo, c);
        podpis(x + w / 2, y + (maly ? 160 : 199), w - (maly ? 14 : 36), maly ? F_MALY : n <= 4 ? F_DUZY : F_SREDNI, s->items[i],
               tlo, wyb ? K_BIALY : K_JASNY, wyb && edycja ? K_OSTRZEZ : wyb ? K_BIALY : K_JASNY);
    }
}

/* Kolko pod paskiem: kreci sie, dopoki skrypt wgrywania zyje. */
static void kolko(const screen *s) {
    static const signed char dx[8] = {0, 9, 13, 9, 0, -9, -13, -9}, dy[8] = {-13, -9, 0, 9, 13, 9, 0, -9};
    int k, x = 298, y = 288, stoi = s->praca == 2;
    char t[80];
    ramka(280, 270, 904, 36, K_TLO);
    if (!s->praca || s->err || s->pct >= 100) return;
    for (k = 0; k < 8; k++) {
        int za = (s->spin - k) & 7;      /* 0: czolo, dalej ogon */
        kafel(x + dx[k] - 3, y + dy[k] - 3, 6, 6, 3, K_TLO, stoi ? K_CIEMNY : za == 0 ? K_BIALY : za == 1 ? K_JASNY : za == 2 ? K_SZARY : K_CIEMNY);
    }
    snprintf(t, sizeof t, stoi ? T_STOI : T_PRACUJE, s->czas / 60, s->czas % 60);
    napis(x + 28, y, F_MALY, t, -1, K_TLO, stoi ? K_CZERWONY : s->czas >= 300 ? K_OSTRZEZ : K_SZARY);
}

static void ekran_postep(const screen *s) {
    int fs0 = !strcmp(s->title, T_EXTRACT_FS0), koniec = !s->err && s->pct >= 100, usuwa = !strcmp(s->sub, T_UNINSTALLING);
    int x = 284, w = 896, y = 236, ile = s->pct < 0 ? 0 : s->pct > 100 ? w : w * s->pct / 100;
    gf_color_t c = s->err ? K_CZERWONY : usuwa ? K_POMARANCZ : K_ZIELONY;
    const char *co = !strcmp(s->title, "CARPLAY") ? "CarPlay" : !strcmp(s->title, "ANDROID AUTO") ? "Android Auto" : "";
    char t[128], p[16];
    snprintf(t, sizeof t, "%s%s%s", s->sub, *co ? s->err || koniec ? ": " : " " : "", co);
    znaczek(s->err ? I_UWAGA : koniec ? I_OK : usuwa ? I_KOSZ : fs0 ? I_KARTA : I_POBIERZ, 0, 170, 196, K_TLO, c);
    napis(x, 152, szer(F_TYTUL, t, -1) > 700 ? F_DUZY : F_TYTUL, t, -1, K_TLO, K_BIALY);
    napis(x, 198, F_SREDNI, postep(s->line1), -1, K_TLO, K_JASNY);
    if (!s->err && s->pct >= 0) {
        snprintf(p, sizeof p, "%d%%", s->pct);
        napis(x + w - szer(F_PROC, p, -1), 160, F_PROC, p, -1, K_TLO, K_BIALY);
    }
    kafel(x, y, w, 16, 8, K_TLO, K_TOR);
    if (s->err) kafel(x, y, w, 16, 8, K_TLO, c);
    else if (s->pct < 0) kafel(x + s->spin % 8 * (w / 8), y, w / 8, 16, 8, K_TOR, c);
    else if (ile >= 16) kafel(x, y, ile, 16, 8, ile > w - 8 ? K_TLO : K_TOR, c);
    kolko(s);
    if (!s->err && !koniec) srodek(g_w / 2, 346, F_DUZY, g_w - 80, fs0 ? T_WARN_STICK : T_WARN, K_TLO, K_OSTRZEZ);
}

static void ekran_info(const screen *s) {
    int czeka = !strcmp(s->line1, T_LOADING) || !strcmp(s->line1, T_RESTARTING) || !strcmp(s->line1, T_CHECKING);
    srodek(g_w / 2, 42, F_TYTUL, g_w - 480, s->title, K_TLO, K_BIALY);
    znaczek(s->err ? I_UWAGA : czeka ? I_ZEGAR : I_OK, 0, g_w / 2, 156, K_TLO, s->err == 2 ? K_OSTRZEZ : s->err ? K_CZERWONY : czeka ? K_STAL : K_ZIELONY);
    srodek(g_w / 2, 256, F_DUZY, g_w - 80, s->line1, K_TLO, K_BIALY);
    srodek(g_w / 2, 302, F_SREDNI, g_w - 80, s->line2, K_TLO, K_JASNY);
    srodek(g_w / 2, 334, F_SREDNI, g_w - 80, s->line3, K_TLO, K_JASNY);
}

/* Co jest teraz w ktorym buforze: przy obrocie galki rysowane sa tylko dwa kafelki, a nie caly ekran. */
static struct { gf_context_t cx; screen s; char napisy[IM_MAX_ITEMS][48]; } g_bufor[MAXB];
static int g_buforow;

static void zapamietaj(int b, const screen *s) {
    int i;
    g_bufor[b].s = *s;
    for (i = 0; i < s->n && i < IM_MAX_ITEMS; i++) snprintf(g_bufor[b].napisy[i], sizeof g_bufor[b].napisy[i], "%s", s->items[i]);
}

/* 1, gdy starczylo poprawic to, co sie zmienilo. */
static int popraw(int b, const screen *s) {
    const screen *p = &g_bufor[b].s;
    int i;
    if (p->kind != s->kind) return 0;
    if (s->kind == SCR_PROG) { /* podpis i nicki zostaja */
        if (s->praca && p->pct == s->pct && p->err == s->err && !strcmp(p->title, s->title) && !strcmp(p->sub, s->sub) && !strcmp(p->line1, s->line1)) {
            kolko(s);
            return 1;
        }
        ramka(0, 0, g_w, g_h - 78, K_TLO);
        ekran_postep(s);
        return 1;
    }
    if (s->kind != SCR_MENU || p->n != s->n || strcmp(p->title, s->title) || strcmp(p->sub, s->sub)) return 0;
    if (p->logs != s->logs || p->logs_n != s->logs_n || p->spin != s->spin) {
        ramka(g_w - 240, 16, 240, 34, K_TLO);
        logi(s);
    }
    for (i = 0; i < s->n; i++)
        if ((i == s->sel) != (i == p->sel) || strcmp(g_bufor[b].napisy[i], s->items[i])) ekran_menu(s, i);
    return 1;
}

static void paint(const screen *s) {
    int b = 0;
    while (b < g_buforow && g_bufor[b].cx != g_ctx) b++;
    if (b == g_buforow || !popraw(b, s)) {
        ramka(0, 0, g_w, g_h, K_TLO);
        stopka();
        logi(s);
        if (s->kind == SCR_MENU) ekran_menu(s, -1);
        else if (s->kind == SCR_PROG) ekran_postep(s);
        else ekran_info(s);
    }
    if (b == MAXB) return;
    if (b == g_buforow) { g_buforow++; g_bufor[b].cx = g_ctx; }
    zapamietaj(b, s);
}
#endif
