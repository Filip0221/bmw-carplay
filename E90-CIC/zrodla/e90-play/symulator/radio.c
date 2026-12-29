/* Symulator strony CarPlay, Ustawien, paska glosnosci i przypisywania przycisku. Strony sa w ukladzie z CPPlugin.xml, tylko
 * narysowane na podobienstwo listy BMW (okno.html): prawdziwa rysuje samo radio. Pasek rysuje look.h, o przyciskach
 * decyduje przycisk.h: ten sam kod co w radiu. */
#include <stdio.h>
#include <string.h>
#define EKSPORT(n) __attribute__((export_name(#n)))
#define CPL_DIR ""
#include "look.h"
#include "przycisk.h"

enum { E_BMW, E_GLOWNA, E_USTAWIENIA, E_CARPLAY, E_PODSTRONA };
enum { U_LOGI, U_AUTO, U_KOMUNIKATY, U_PASEK, U_CIEMNY, U_PRZYCISK, USTAWIEN };
static struct przycisk_stan pz; static int ekran, wroc_do, wyb, telefon, glosnosc, cisza, pasek_ms, nauka_ms, tik[4]; static long zegar;
static const char *co, *status, *uwaga;
static void na(int e, int w) { ekran = e; wyb = w; uwaga = " "; }
static void wyjdz(void) { pz.nauka = 0; uwaga = " "; }
static void otworz(void) { if (!telefon) { status = "Nie znaleziono iPhone'a w trybie CarPlay"; na(E_GLOWNA, 0); return; } wyjdz(); status = "Połączony"; ekran = E_CARPLAY; }

EKSPORT(pasek) unsigned *pasek(void) { return &pic[0][0]; }
EKSPORT(pasek_h) int pasek_h(void)      /* 0: paska nie widac */
{
    int k = ekran == E_CARPLAY ? LOOK_DARK : LOOK_IDRIVE;
    if (pasek_ms <= 0 || !tik[U_PASEK]) return 0;
    look_paint(k, cisza ? 0 : glosnosc, 40); return look_h(k);
}
EKSPORT(ktory) int ktory(void) { return wyb; }
EKSPORT(gdzie) int gdzie(void) { return ekran; }
EKSPORT(komunikat) const char *komunikat(void) { return co ? co : ""; }
/* Tytul i wiersze. Pierwszy znak wiersza: '-' przycisk, '0' i '1' pole wyboru, '.' sam napis. */
EKSPORT(lista) const char *lista(void)
{
    static char b[600];
    if (ekran == E_GLOWNA) snprintf(b, sizeof b, "Apple CarPlay\n-Połącz\n-Rozłącz\n-Phones\n-Ustawienia\n. \n.%s", status);
    else if (ekran == E_USTAWIENIA) snprintf(b, sizeof b, "Ustawienia\n%dLogi\n%dAutostart\n%dKomunikaty CIC\n%dPasek głośności\n-Dark mode: Never\n-Przypisz przycisk: %s\n.%s",
        tik[0], tik[1], tik[2], tik[3], pz.nauka ? "wciśnij go teraz (10 s)" : przycisk_nazwa(pz.wybrany, 1), uwaga);
    else if (ekran == E_BMW) strcpy(b, "CD/Multimedia\n-CD\n-AUX\n-Apple CarPlay");
    else strcpy(b, "Podstrona\n.Tej strony symulator nie pokazuje.\n.BACK wraca.");
    return b;
}
EKSPORT(od_nowa) void od_nowa(int z_telefonem) {
    memset(&pz, 0, sizeof pz); telefon = z_telefonem; glosnosc = 18; cisza = pasek_ms = 0; co = ""; status = "Oczekiwanie";
    tik[U_LOGI] = tik[U_KOMUNIKATY] = 0; tik[U_AUTO] = tik[U_PASEK] = 1; na(E_GLOWNA, 0);
}
EKSPORT(obrot) void obrot(int k) { int n = ekran == E_GLOWNA ? 4 : ekran == E_USTAWIENIA ? USTAWIEN : 0; co = ""; if (wyb + k >= 0 && wyb + k < n) wyb += k; }
EKSPORT(wcisk) void wcisk(void) {
    co = "";
    if (ekran == E_BMW) { na(E_GLOWNA, 0); return; }
    if (ekran == E_GLOWNA) switch (wyb) {
        case 0: otworz(); return;
        case 1: status = "Oczekiwanie"; return;
        case 2: wroc_do = ekran; ekran = E_PODSTRONA; return;
        default: na(E_USTAWIENIA, 0); return;
    }
    if (ekran != E_USTAWIENIA) return;
    if (wyb <= U_PASEK) { tik[wyb] = !tik[wyb]; uwaga = " "; return; }
    if (wyb == U_CIEMNY) { wroc_do = ekran; ekran = E_PODSTRONA; return; }
    if (pz.nauka) { pz.nauka = 0; pz.wybrany.skad = PZ_BRAK; uwaga = "Przyciski działają fabrycznie"; }
    else { pz.nauka = 1; nauka_ms = PRZ_NAUKA_S * 1000; uwaga = "Kierownica lub radio. Gałka: usuń"; }
}
EKSPORT(wroc) void wroc(void) {
    co = "";
    if (ekran == E_CARPLAY) na(E_GLOWNA, 0);
    else if (ekran == E_PODSTRONA) ekran = wroc_do;
    else if (ekran == E_USTAWIENIA) { wyjdz(); na(E_GLOWNA, 3); }
    else na(E_BMW, 2);
}
EKSPORT(menu) void menu(void) { co = pz.nauka ? "MENU i BACK nie da się przypisać, żeby zawsze można było wrócić." : ""; wyjdz(); na(E_BMW, 2); }
EKSPORT(przycisk) void przycisk_wcis(int skad, int kod) {
    int r = przycisk_zdarzenie(&pz, skad, kod, 1, ekran == E_CARPLAY, zegar);
    przycisk_zdarzenie(&pz, skad, kod, 0, ekran == E_CARPLAY, zegar + 50);
    co = "Ten przycisk robi teraz to, co fabrycznie.";
    if (r == PRZ_NAUCZONY) { pz.wybrany = pz.nowy; uwaga = "Zapisane. Otwiera teraz CarPlay"; co = ""; }
    else if (r == PRZ_OTWORZ) { co = "Przypisany przycisk otworzył CarPlay."; otworz(); }
}
EKSPORT(glos) void glos(int k) { if (!k) cisza = !cisza; else { cisza = 0; glosnosc += k; if (glosnosc < 0) glosnosc = 0; if (glosnosc > 40) glosnosc = 40; } pasek_ms = 3000; co = tik[U_PASEK] ? "" : "Pasek głośności jest wyłączony w Ustawieniach."; }
EKSPORT(czas_mija) int czas_mija(int ms) {
    int zm = 0;
    zegar += ms;
    if (pasek_ms > 0 && (pasek_ms -= ms) <= 0) zm = 1;
    if (pz.nauka && (nauka_ms -= ms) <= 0) { pz.nauka = 0; uwaga = "Nie widać przycisku. Bez zmian"; zm = 1; }
    return zm;
}
