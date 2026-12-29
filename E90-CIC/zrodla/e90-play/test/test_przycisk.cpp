// Test na komputerze: "Przypisz przycisk" (cic/przycisk.h, plugin/cpl_przycisk.cpp) na prawdziwym cpl_hmi.cpp.
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <pthread.h>
#include <sys/mman.h>
static long zegar = 100000;   // ms
extern "C" int pthread_detach(pthread_t) noexcept { return 0; }   // cpl_hmi.cpp trzyma watek w int, na PC za malym
extern "C" int udawany_czas(clockid_t, struct timespec* t) { t->tv_sec = zegar / 1000; t->tv_nsec = zegar % 1000 * 1000000L; return 0; }
#define clock_gettime udawany_czas
#define sleep(s) usleep(1000)
#include "cpl_paths.h"
#include "cpl_hmi.cpp"
static int zle, strona_cp, strona_glowna, starty, do_radia, nacisniec, powiadomien, siri;
static char wiersz[200], uwaga[200];
static void trig(void*, unsigned e) { if (e == EVENT_OPEN_CP) ++strona_cp; if (e == EVENT_MAIN) ++strona_glowna; }
static void ekran(void*, unsigned m, const char* t) { if (m == SET_M_PRZYCISK) strcpy(wiersz, t); if (m == SET_M_NOTE) strcpy(uwaga, t); }
static int radio(void*, void* e) { ++do_radia; nacisniec += ((unsigned char*)e)[0x1c] != 0; return 1; }
static int start_sesji() { ++starty; return 1; }
static unsigned long vt[4];
struct Ev { unsigned char b[64]; Ev(int k, int p, int l) { memset(b, 0, sizeof b); *(unsigned long*)b = (unsigned long)vt; *(int*)(b + 0x18) = k; b[0x1c] = p; b[0x24] = l; } };
/* Udawany przycisk z kierownicy: dekodowanie wpisuje stan pod +124, jak w HmiMain. */
static unsigned char glos[600], skok[600], wiad[64];
static int stan_w, fabrycznych, ostatni_fabryczny;
static void valid(void*, int) {}
static int decode3(void*, void* d, int) { *(unsigned char*)d = stan_w; return 1; }
static void notify(void* lista, void* self) { if (lista == (char*)self + 80) { ++fabrycznych; ostatni_fabryczny = *((unsigned char*)self + 124); } }
static int handler(void* self, void*) { *((unsigned char*)self + 124) = stan_w; ++fabrycznych; ostatni_fabryczny = stan_w; return 1; }
static void getter(void* self, int* v) { *v = *((unsigned char*)self + 124); }
static void kier(int ktory, int v) {   // 0 glos, 1 nastepny/poprzedni; kazdy stan przychodzi dwa razy
    wiad[8] = 12;
    for (int i = 0; i < 2; ++i) { stan_w = v; if (ktory) key_hook_mfl(skok, wiad); else ptt_hook(glos, wiad); }
}
static int praca() {
    int j = g_hmi_jobs; g_hmi_jobs = 0;
    if (j & JOB_PRZ) prz_zadanie(g_app);
    if (j & JOB_PRZ_OTWORZ) prz_otworz(g_app);
    return j;
}
static void nacisnij(int klawisz, int dlugo = 0) {
    static Ev p(0, 0, 0), d(0, 0, 0), r(0, 0, 0);
    p = Ev(klawisz, 1, 0); d = Ev(klawisz, 1, 1); r = Ev(klawisz, 0, 0);
    prz_radio_hook(0, &p); zegar += 100; if (dlugo) { zegar += 800; prz_radio_hook(0, &d); } prz_radio_hook(0, &r); zegar += 1000;
}
static void od_nowa(int sesja, int obraz, int na_ekranie) {
    g_host.trigger_event = &trig; g_host.ui = &ekran; g_app = (void*)&zegar; g_iba_marshal_ok = 1; g_cam = 0; g_cam_b = 0; g_lang = CPL_LANG_PL;
    g_prz_pu.ev_vt = (unsigned long)vt; g_prz_pu.orig = &radio;
    g_prz_pu.pu = (void*)vt;                     // "zalozone": samo zakladanie potrzebuje HmiMain
    g_ptt.fns.handler = g_ptt.fns.stock = (unsigned long)&handler; g_ptt.b = &g_ptt.fns;
    g_ptt.fns.f.valid = (unsigned long)&valid; g_ptt.fns.f.decode = (unsigned long)&decode3; g_ptt.fns.f.notify = (unsigned long)&notify; g_ptt.fns.f.data = 124;
    g_ptt.swallowed = g_ptt.cic_down = 0;
    g_kh[0].orig = (unsigned long)&handler; g_kh[0].getter = (unsigned long)&getter;
    g_kq[0].valid = (unsigned long)&valid; g_kq[0].decode = (unsigned long)&decode3; g_kq[0].notify = (unsigned long)&notify; g_kq[0].data = 124; g_kq[0].dec_n = 3; key_quiet_reset(&g_kq[0]);
    auto_runtime_init(); g_auto_worker = 1; g_auto_player.phase = AUTO_IDLE;
    cpl_buttons_defaults(&g_btn_cfg); g_btn_cfg_init = 1;
    g_cp_start = &start_sesji; g_bye = 0; g_ao_running = 0; g_set_shown = 1;
    g_cp_polling = sesja; g_live_disp = obraz; g_live_user = na_ekranie; g_focus_left = !na_ekranie; src_away_clear();
    prz_przerwij(); memset(&g_prz, 0, sizeof g_prz); g_prz_wczytany = 0; prz_wczytaj(); g_hmi_jobs = 0;
    zegar += 10000; strona_cp = strona_glowna = starty = do_radia = nacisniec = fabrycznych = 0; ostatni_fabryczny = -1;
}
static void przypisz(int skad, int kod) { struct przycisk p = {skad, kod}; prz_zapisz(p); }
static void skasuj() { unlink(CPL_PRZYCISK); unlink(CPL_PRZYCISK_OFF); unlink(CPL_PRZYCISK_PROBA); unlink(CPL_POPUPS_ON); }
static void ok(const char* co, int w) { printf("%s  %s\n", w ? "OK " : "ZLE", co); if (!w) ++zle; }
int main() {
    if (mmap((void*)0x08000000, 0x02000000, PROT_READ, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0) == MAP_FAILED) return 2;   // tu w radiu jest HmiMain
    mkdir(CPL_DIR, 0755); skasuj();
    od_nowa(0, 0, 0); for (int k = 1; k < 20; ++k) nacisnij(k); kier(0, 1); kier(0, 0); kier(1, 1); kier(1, 0);
    ok("nic nie przypisane: wszystko fabrycznie", !praca() && nacisniec == 19 && fabrycznych == 8 && !starty);

    od_nowa(0, 0, 0); set_action(g_app, 6);
    ok("wiersz zaczyna nauke", g_prz.nauka && strstr(wiersz, "teraz (10 s)"));
    int przed = nacisniec; int kody[] = {1, 2, 8, 9, 10, 11, 12, 13, 14};
    for (int i = 0; i < 9; ++i) nacisnij(kody[i]);
    ok("MENU, BACK i galka: nie da sie przypisac, ida do radia", nacisniec - przed == 9 && g_prz.nauka);
    nacisnij(5); praca();
    ok("RADIO przypisane, radio go nie dostalo", nacisniec - przed == 9 && g_prz.wybrany.skad == PZ_RADIO && g_prz.wybrany.kod == 5 && !strcmp(wiersz, "Przypisz przycisk: RADIO") && !g_prz.nauka && !starty);
    od_nowa(0, 0, 0);
    ok("po restarcie dalej przypisane", g_prz.wybrany.kod == 5);
    nacisnij(5); praca();
    ok("przypisany, bez polaczenia: laczy i otwiera strone CarPlay", starty == 1 && strona_glowna == 1 && !nacisniec);
    od_nowa(0, 0, 0); nacisnij(4); nacisnij(7); nacisnij(1);
    ok("pozostale przyciski fabryczne", !praca() && nacisniec == 3);
    od_nowa(1, 1, 0); nacisnij(5, 1); praca();
    ok("CarPlay pod spodem: wraca obraz, takze po przytrzymaniu, raz", strona_cp == 1 && !strona_glowna && !nacisniec && !starty && g_live_user == 1);
    od_nowa(1, 1, 1); nacisnij(5);
    ok("CarPlay na ekranie: przycisk dziala jak zwykle", !praca() && nacisniec == 1);
    od_nowa(0, 0, 0); g_cam = 1; nacisnij(5);
    ok("kamera lub PDC: przycisk fabryczny", !praca() && nacisniec == 1);

    od_nowa(0, 0, 0); set_action(g_app, 6); set_action(g_app, 6); praca();
    ok("galka drugi raz: przypisanie usuniete", !g_prz.wybrany.skad && access(CPL_PRZYCISK, 0) != 0 && strstr(wiersz, "brak"));
    od_nowa(0, 0, 0); nacisnij(5);
    ok("po usunieciu przycisk fabryczny", !praca() && nacisniec == 1);

    od_nowa(0, 0, 0); set_action(g_app, 6); kier(0, 1); praca(); kier(0, 0);
    ok("glos z kierownicy przypisany, BMW go nie dostalo", g_prz.wybrany.skad == PZ_GLOS && ostatni_fabryczny != 1);
    od_nowa(0, 0, 0); kier(0, 1); praca(); kier(0, 0);
    ok("glos z kierownicy otwiera CarPlay raz", starty == 1 && strona_glowna == 1);
    od_nowa(0, 0, 0); kier(1, 1); kier(1, 0);
    ok("inny przycisk kierownicy fabryczny", !praca() && fabrycznych == 4);
    skasuj(); przypisz(PZ_SKOK, 1);
    od_nowa(0, 0, 0); kier(1, 2); int a = fabrycznych, b = ostatni_fabryczny; kier(1, 0); kier(1, 1); praca(); kier(1, 0);
    ok("przypisany 'nastepny': 'poprzedni' dalej fabryczny", a == 2 && b == 2 && starty == 1);
    od_nowa(1, 1, 1); kier(1, 1); kier(1, 0);
    ok("na ekranie CarPlay 'nastepny' nie otwiera go drugi raz", !(praca() & JOB_PRZ_OTWORZ));

    skasuj(); przypisz(PZ_RADIO, 4); od_nowa(0, 0, 0); set_action(g_app, 6);
    for (int i = 0; i < 400 && !(g_hmi_jobs & JOB_PRZ && g_prz_koniec); ++i) usleep(1000);
    praca();
    ok("czas minal: nauka konczy sie, stare przypisanie zostaje", !g_prz.nauka && g_prz.wybrany.kod == 4 && strstr(uwaga, "Nie widać"));
    set_action(g_app, 6); set_action(g_app, 4);
    ok("inny wiersz przerywa nauke", !g_prz.nauka && !strcmp(uwaga, " "));
    fclose(fopen(CPL_PRZYCISK_OFF, "w")); od_nowa(0, 0, 0); set_action(g_app, 6); nacisnij(4);
    ok("przycisk.off: funkcja wylaczona, przycisk fabryczny", !g_prz.nauka && nacisniec == 1 && !(praca() & JOB_PRZ_OTWORZ));
    skasuj();
    const char* zly[] = {"", "x", "1", "1 ", "1 1\n", "1 2\n", "1 8", "1 13\n", "9 1\n", "4 3\n", "1 99999", "1 4 5\n", "-1 4", "2 0\n"};
    int zlych = 0; for (unsigned i = 0; i < sizeof zly / sizeof zly[0]; ++i) zlych += przycisk_czytaj(zly[i], strlen(zly[i])).skad != 0;
    ok("zepsuty plik albo zakazany przycisk: nic nie przypisane", !zlych && przycisk_czytaj("1 4\r\n", 5).kod == 4);
    int starty_ok = 0;
    for (int i = 0; i < 3; ++i) { przypisz(PZ_RADIO, 4); g_prz_start = 0; g_hmi_jobs = 0; prz_po_starcie(); starty_ok += g_prz_start == 2; if (i == 2) break; }
    ok("trzy niedokonczone starty: przypisanie znika", starty_ok == 2 && access(CPL_PRZYCISK, 0) != 0);
    przypisz(PZ_RADIO, 4); g_prz_start = 0; prz_po_starcie(); prz_po_chwili(); zegar += 21000; prz_po_chwili();
    ok("udany start: znacznik znika po 20 s", access(CPL_PRZYCISK_PROBA, 0) != 0 && access(CPL_PRZYCISK, 0) == 0);
    skasuj();
    printf(zle ? "BLEDY: %d\n" : "Wszystko dobrze (%d bledow)\n", zle); fflush(stdout); _exit(zle != 0);
}
