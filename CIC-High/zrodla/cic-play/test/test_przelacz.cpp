// Test na komputerze: "Polacz" przy innym telefonie rozlacza poprzedni i laczy wybrany (cpl_hmi.cpp, switch_begin,
// switch_tick, switch_job). Z -DSTARY: poprzednia wersja, pokazuje "najpierw Rozlacz".
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <pthread.h>
static long zegar = 100000;   // ms
extern "C" int udawany_czas(clockid_t, struct timespec* t) { t->tv_sec = zegar / 1000; t->tv_nsec = zegar % 1000 * 1000000L; return 0; }
extern "C" int pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*) noexcept { return 0; }   // test sam mowi, kiedy co sie dzieje
extern "C" int pthread_detach(pthread_t) noexcept { return 0; }
extern "C" int pthread_join(pthread_t, void**) { return 0; }
#define clock_gettime udawany_czas
#include "cpl_paths.h"
#include "cpl_hmi.cpp"
#ifdef STARY
static int g_switch; static void switch_tick() {} enum { JOB_SWITCH = 8192 }; static void switch_job(void*) {}
#endif
#define MA "11:01:01:01:01:01"
#define MB "22:02:02:02:02:02"
#define MC "33:03:03:03:03:03"
static int zle, starty, strona, bye, trwa; static char gra[18], prosba[18];   // gra: polaczony telefon; prosba: kogo radio ma wolac
extern "C" int bt_phones_list(const char*, struct bt_phone* o, int) {
    const char* m[3] = {MA, MB, MC};
    for (int i = 0; i < 3; ++i) { memset(&o[i], 0, sizeof o[i]); strcpy(o[i].mac, m[i]); strcpy(o[i].name, "iPhone"); o[i].here = !strcmp(m[i], gra); }
    return 3;
}
extern "C" int bt_phones_ask(const char* m) { if (gra[0]) return -1; strcpy(prosba, m ? m : ""); return 0; }
static void trig(void*, unsigned e) { if (e == EVENT_MAIN) ++strona; }
static int start_sesji() { if (trwa) return 1; ++starty; trwa = 1; strcpy(gra, prosba[0] ? prosba : MA); prosba[0] = 0; return 0; }
static int obecna() { return 1; }
static int zajete() { return trwa; }
static int wejscie(int k, int, int) { if (k == CICPLAY_IN_BYEBYE) ++bye; return 0; }
static void koniec() { trwa = 0; gra[0] = 0; g_cp_polling = 0; g_ao_last_end = zegar; g_ao_need_unplug = 1; }   // sesja sie skonczyla (cp_poll_thread)
static void ok(const char* co, int w) { printf("%s  %s\n", w ? "OK " : "ZLE", co); if (!w) ++zle; }
static void zajmij(int v) { g_auto_worker = v; }
static void od_nowa() {
    zegar += 1000000; auto_runtime_init(); g_host.trigger_event = &trig; g_app = (void*)&zegar; g_iba_marshal_ok = 1; { static IbaProfile pr; pr.name = ""; g_iba_profile = &pr; g_iba_profile_done = 1; }
    g_cp_start = &start_sesji; g_cp_present = &obecna; g_cp_busy = &zajete; *(void**)&g_cp_input = (void*)&wejscie;
    g_cp_polling = 1; g_ao_running = g_ao_ahead = g_bye = g_ao_off = g_ao_crash = g_ao_fails = g_ao_need_unplug = 0; g_ao_last_end = 0;
    g_ao_want = 0; g_switch = 0; drop_clear(); memset(&g_clamp, 0, sizeof g_clamp); g_live_user = 1;
    starty = strona = bye = 0; trwa = 1; strcpy(gra, MA); prosba[0] = 0;
}
// Jedna sekunda radia: watek auto-open, potem zadanie watku menu (ktory wtedy ma wlasne zajecie, jak w auto_tick).
static void sek(int n) { while (n--) { zegar += 1000; ao_want_tick(1); switch_tick(); int j = g_hmi_jobs; g_hmi_jobs = 0; int b = g_auto_worker; if (j & JOB_SWITCH) { g_auto_worker = 1; switch_job(g_app); } g_auto_worker = b && !j; } }
static void wybierz(const char* m) { strcpy(g_ph_mac, m); hmi_on_phones(g_app, CPL_PHONE_CONNECT); }
int main() {
    mkdir("/tmp/cictest", 0755);
    od_nowa(); wybierz(MB);
    ok("gra A, Polacz przy B: A rozlaczony, strona CarPlay otwarta", bye == 1 && strona == 1 && starty == 0);
    sek(3); ok("dopoki A sie rozlacza, nic nowego nie startuje", starty == 0);
    koniec(); sek(1); ok("chwila przerwy po koncu A", starty == 0);
    sek(4); ok("laczy sie B, jeden raz, bez kolejnego klikania", starty == 1 && !strcmp(gra, MB) && g_cp_polling && !g_switch);
    sek(60); ok("potem spokoj", starty == 1 && bye == 1);
    od_nowa(); wybierz(MA); sek(5); ok("Polacz przy telefonie, ktory gra: nic sie nie dzieje", !bye && !starty && !strcmp(gra, MA));
    od_nowa(); gra[0] = 0; wybierz(MB); sek(5); ok("radio czeka, nikt nie polaczony: jak dotad, wola B bez rozlaczania", !bye && !strcmp(prosba, MB));
    od_nowa(); koniec(); zegar += 60000; wybierz(MB); ok("bez polaczenia: jak dotad, B od razu", starty == 1 && !bye && !strcmp(gra, MB));
    od_nowa(); wybierz(MB); sek(1); wybierz(MC); sek(1); koniec(); sek(5); ok("zmiana zdania w trakcie: laczy sie ostatnio wybrany", starty == 1 && !strcmp(gra, MC));
    od_nowa(); wybierz(MB); sek(1); hmi_on_disconnect(g_app); koniec(); sek(70); ok("Rozlacz w trakcie: nikt sie nie laczy", starty == 0);
    od_nowa(); hmi_on_disconnect(g_app); wybierz(MB); koniec(); sek(5); ok("Rozlacz, a zaraz potem Polacz przy B: laczy sie B", starty == 1 && !strcmp(gra, MB));
    od_nowa(); wybierz(MB); g_clamp.known = 1; g_clamp.on = 0; koniec(); sek(70); ok("zaplon wylaczony w trakcie: nikt sie nie laczy", starty == 0);
    od_nowa(); g_clamp.known = 1; g_clamp.on = 0; wybierz(MB); koniec(); sek(5); ok("zaplon byl juz wylaczony, radio gra: przelacza", starty == 1 && !strcmp(gra, MB));
    od_nowa(); wybierz(MB); koniec(); zajmij(1); for (int i = 0; i < 10; ++i) { sek(1); g_auto_worker = 1; } int czeka = starty; zajmij(0); sek(3);
    ok("radio zamyka obraz: czeka, potem laczy B", czeka == 0 && starty == 1 && !strcmp(gra, MB));
    od_nowa(); wybierz(MB); koniec(); int p = 1; ao_take(&p); g_ao_need_unplug = 0; ao_trigger(); ok("autostart w trakcie nie wola glownego telefonu", starty == 0);
    sek(5); ok("i laczy sie B", starty == 1 && !strcmp(gra, MB));
    od_nowa(); wybierz(MB); sek(70); koniec(); sek(10); ok("A nie konczy sie przez minute: rezygnuje, zostaje przycisk Polacz", starty == 0 && !g_switch);
    od_nowa(); g_ao_off = 1; wybierz(MB); koniec(); sek(5); ok("autostart wylaczony w Ustawieniach: przelaczanie dziala", starty == 1 && !strcmp(gra, MB));
    printf(zle ? "BLEDY: %d\n" : "Wszystko dobrze (%d bledow)\n", zle); fflush(stdout); _exit(zle != 0);
}
