// Test na komputerze: autostart nie przepada, gdy radio jest zajete, i powrot na strone CarPlay po zerwaniu (cpl_hmi.cpp,
// ao_want, drop_arm). Z -DSTARY: ten sam scenariusz na poprzedniej wersji, pokazuje blad z auta z 30.12.2026.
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
// Watkow nie ma: test sam mowi, kiedy zadanie jest wolne.
extern "C" int pthread_create(pthread_t*, const pthread_attr_t*, void* (*)(void*), void*) noexcept { return 0; }
extern "C" int pthread_detach(pthread_t) noexcept { return 0; }
extern "C" int pthread_join(pthread_t, void**) { return 0; }
#define clock_gettime udawany_czas
#include "cpl_paths.h"
#include "cpl_hmi.cpp"
#ifdef STARY
static void ao_want_tick(int) {}
static void drop_main(void*) {}
static void drop_clear() {}
static volatile long g_drop_due;
static int g_ao_want, g_ao_cancels;
enum { JOB_MAIN = 1024 };
#endif
static int zle, starty, strona, otwarcia, karta = 1, trwa;
static void trig(void*, unsigned e) { if (e == EVENT_MAIN) ++strona; if (e == EVENT_OPEN_CP) ++otwarcia; }
static int start_sesji() { ++starty; trwa = 1; return 0; }
static int obecna() { return karta; }
static int zajete() { return trwa; }
static int wejscie(int, int, int) { trwa = 0; return 0; }
static void ok(const char* co, int w) { printf("%s  %s\n", w ? "OK " : "ZLE", co); if (!w) ++zle; }
static void od_nowa() {
    zegar += 1000000; auto_runtime_init(); g_host.trigger_event = &trig; g_app = (void*)&zegar; g_iba_marshal_ok = 1; { static IbaProfile pr; g_iba_profile = &pr; g_iba_profile_done = 1; }
    g_cp_start = &start_sesji; g_cp_present = &obecna; g_cp_busy = &zajete; *(void**)&g_cp_input = (void*)&wejscie;
    g_cp_polling = g_ao_running = g_ao_ahead = g_bye = g_ao_off = g_ao_crash = g_ao_fails = g_ao_need_unplug = 0; g_ao_last_end = 0;
    g_ao_want = 0; g_ao_cancels = 0; drop_clear(); memset(&g_clamp, 0, sizeof g_clamp); g_cam = 0; g_cam_b = 0;
    static unsigned long slot; g_tk.slot = &slot; g_live_user = 1; g_live_disp = 0; g_focus_left = 0; src_away_clear();
    starty = strona = otwarcia = trwa = 0; karta = 1;
}
static void zajmij(int v) { g_auto_worker = v; }
static void sek(int n) { while (n--) { zegar += 1000; ao_want_tick(1); if (g_hmi_jobs & JOB_MAIN) drop_main(g_app); g_hmi_jobs = 0; } }
int main() {
    mkdir("/tmp/cictest", 0755);
    od_nowa();
    if (ao_eval() != AO_ON) { printf("ZLE  przygotowanie testu: autostart %d\n", ao_eval()); return 1; }
    int p = 1; zajmij(1); ao_take(&p); int od_razu = starty; sek(10); int czeka = starty; zajmij(0); sek(3);
    ok("karta zgloszona, gdy radio zajete: CarPlay startuje sam, gdy sie zwolni", !od_razu && !czeka && starty == 1);
    int po = starty; g_ao_running = 0; g_cp_polling = 1; sek(30);
    ok("trwajace polaczenie: bez drugiego startu", po == 1 && starty == 1);
    od_nowa(); p = 1; ao_take(&p); ok("radio wolne: start od razu, jak dotad", starty == 1);
    od_nowa(); p = 1; zajmij(1); g_bye = 1; ao_take(&p); zajmij(0); sek(3);
    ok("stare Rozlacz z poprzedniej jazdy nie blokuje nowego startu", starty == 1);
    od_nowa(); p = 1; zajmij(1); ao_take(&p); hmi_on_disconnect(g_app); zajmij(0); sek(20);
    ok("Rozlacz w trakcie czekania: nie startuje", starty == 0);
    od_nowa(); p = 1; zajmij(1); ao_take(&p); g_clamp.known = 1; g_clamp.on = 0; zajmij(0); sek(20);
    ok("zaplon wylaczony w trakcie czekania: nie startuje", starty == 0);
    od_nowa(); p = 1; zajmij(1); ao_take(&p); zajmij(0); karta = 0; sek(10); int bez = starty; karta = 1; sek(3);
    ok("karta na chwile zniknela: czeka na nia", bez == 0 && starty == 1);
    od_nowa(); p = 1; zajmij(1); ao_take(&p); sek(400); zajmij(0); sek(10);
    ok("po 5 minutach rezygnuje", starty == 0);
    od_nowa(); p = 1;
    for (int i = 0; i < 12; ++i) { ao_take(&p); zajmij(0); sek(10); if (g_ao_running) { ao_cancel("test: Connect nie ruszyl"); trwa = 0; } zajmij(0); }
    ok("start przerwany przez radio: ponawia, najwyzej 3 razy", starty == 4);
#ifndef STARY
    NativeBackend b(g_app);
    od_nowa(); g_cp_polling = 1; g_live_disp = 1; zajmij(1); b.message(CPL_MSG_PLAYER_STOPPING); int raz = strona; sek(2); int wcz = strona; sek(3);
    ok("obraz zerwany: strona CarPlay otwarta jeszcze raz po 3 s", raz == 1 && wcz == 1 && strona == 2);
    b.message(CPL_MSG_PLAYER_STARTED); visible_event(1); zegar += 2000; visible_event(0);
    for (int i = 0; i < 8; ++i) { zegar += 250; keep_tick(g_app, mono_ms()); }
    ok("obraz wrocil, AUX go przykryl: CarPlay wraca", g_live_user == 1 && otwarcia == 2);
    od_nowa(); g_cp_polling = 1; g_live_disp = 1; zajmij(1); b.message(CPL_MSG_PLAYER_STOPPING); g_user_key = 1; sek(5);
    ok("kierowca nacisnal klawisz po zerwaniu: bez otwierania", strona == 1);
    od_nowa(); g_cp_polling = 1; g_live_disp = 1; g_bye = 1; zajmij(1); b.message(CPL_MSG_PLAYER_STOPPING); sek(5);
    ok("Rozlacz lub wylaczony zaplon: bez drugiego otwarcia", strona == 1);
    od_nowa(); g_cp_polling = 1; g_live_disp = 1; g_live_user = 0; zajmij(1); b.message(CPL_MSG_PLAYER_STOPPING); sek(5);
    ok("CarPlay byl w tle (radio, nawigacja): nic nie wyskakuje", strona == 0);
#endif
    printf(zle ? "BLEDY: %d\n" : "Wszystko dobrze (%d bledow)\n", zle); fflush(stdout); _exit(zle != 0);
}
