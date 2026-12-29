// Test na komputerze: powrot na ekran CarPlay po automatycznym starcie (cpl_hmi.cpp, keep_*, page_open_*).
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static long zegar = 100000;   // ms
extern "C" int udawany_czas(clockid_t, struct timespec* t) { t->tv_sec = zegar / 1000; t->tv_nsec = zegar % 1000 * 1000000L; return 0; }
#define clock_gettime udawany_czas
#include "cpl_paths.h"
#include "cpl_hmi.cpp"
#ifdef STARY
static void keep_arm() {}
static void keep_tick(void*, long) {}
static int g_user_key;
#endif
static int otwarcia, zle;
static void trig(void*, unsigned e) { if (e == EVENT_OPEN_CP) ++otwarcia; }
static void start(int automat) {
    zegar += 100000; g_host.trigger_event = &trig; g_app = (void*)&zegar;
    g_cp_polling = 1; g_bye = 0; g_cam = 0; g_cam_b = 0; g_disp_hidden = 0; src_away_clear();
    static unsigned long slot; g_tk.slot = &slot; g_ao_running = automat;
    g_live_user = 1; g_focus_left = 0; g_live_disp = 1; g_live_disp_ms = mono_ms();
    otwarcia = 0; page_open_arm(); keep_arm(); cam_event(g_app, EVENT_OPEN_CP);
}
static void czas(int ms) { for (int i = 0; i < ms; i += 250) { zegar += 250; page_open_tick(g_app, mono_ms()); keep_tick(g_app, mono_ms()); } }
static void ok(const char* co, int w) { printf("%s  %s\n", w ? "OK " : "ZLE", co); if (!w) ++zle; }
int main() {
    start(1); visible_event(1); czas(3000); visible_event(0); czas(2000);
    ok("radio przykrylo CarPlay po starcie: wraca", g_live_user == 1 && otwarcia == 2);
    visible_event(1); czas(1000); visible_event(0); czas(2000); int po2 = g_live_user;
    visible_event(1); g_live_user = 1; czas(1000); visible_event(0); czas(5000);
    ok("najwyzej dwa razy, potem ustepuje", po2 == 1 && g_live_user == 0);
    start(1); visible_event(1); czas(3000); g_user_key = 1; visible_event(0); czas(5000);
    ok("kierowca nacisnal klawisz: nie wraca", g_live_user == 0);
    start(1); visible_event(1); czas(3000); src_away_mark("radio"); visible_event(0); czas(5000);
    ok("wybrane inne zrodlo: nie wraca", g_live_user == 0);
    start(1); visible_event(1); czas(31000); visible_event(0); czas(5000);
    ok("po 30 s od startu: nie wraca", g_live_user == 0);
    start(0); visible_event(1); czas(3000); visible_event(0); czas(5000);
    ok("polaczenie reczne: bez zmian, nie wraca", g_live_user == 0);
    start(1); g_bye = 1; g_live_user = 0; g_focus_left = 1; czas(5000);
    ok("Disconnect: nie wraca", g_live_user == 0);
    start(1); visible_event(1); czas(3000); g_cam = 1; g_live_user = 0; g_focus_left = 1; czas(3000);
    ok("kamera lub PDC na ekranie: czeka", g_live_user == 0);
    g_cam = 0; g_live_user = 1; g_focus_left = 0;
    start(1); czas(3500);
    ok("radio zgubilo otwarcie strony: ponawia", otwarcia >= 3);
    visible_event(1); int n = otwarcia; czas(5000);
    ok("po pokazaniu strony juz nie ponawia", otwarcia == n);
    // z logow auta 2026-12-29: start na wstecznym; otwarcie strony po zniknieciu kamery przepadlo i galka zostala w menu pod spodem
    start(1); g_cam = 1; czas(40000); int przed = otwarcia; g_cam = 0; g_cam_open = 0; czas(3500);
    ok("start pod kamera, radio zgubilo pozniejsze otwarcie: ponawia", przed <= 1 && otwarcia >= przed + 3);
    printf(zle ? "BLEDY: %d\n" : "Wszystko dobrze (%d bledow)\n", zle); return zle != 0;
}
