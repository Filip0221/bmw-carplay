/* "Przypisz przycisk" w HmiMain; wlaczane do cpl_hmi.cpp. Decyzje sa w cic/przycisk.h. Autor: Skupek02, 2026. GPL v3.
 *
 * Przyciski z kierownicy i panelu przychodza przez te same wpisy w tablicach HmiMain, ktore CarPlay autorow podmienia na
 * czas polaczenia (key_hook, mfl_btn_hook, roller_hook). Tu tylko pytaja najpierw nas, a wpis przypisanego przycisku
 * zostaje podmieniony takze bez polaczenia. Przyciski przy iDrive widac w postEvent watku menu; sposob z kopia jego
 * tablicy jest z PR 375 do bmw-cic-mmi. Nic nie jest podmienione, dopoki nic nie jest przypisane. */
static unsigned long g_prz_mtx[16];
static int g_prz_mtx_ok = 0, g_prz_wczytany = 0, g_prz_start = 0;
static volatile int g_prz_nr = 0;               /* ktora to nauka: watek czasu starszej nic nie robi */
static volatile int g_prz_koniec = 0;           /* czas nauki minal */
static const char* g_prz_uwaga = "";            /* wiersz pod ustawieniami */

static int prz_pl() { return g_lang == CPL_LANG_PL; }
static int prz_na_ekranie() { return g_cam || (g_cp_polling && g_live_disp && g_live_user) || tel_call_state() != CPL_CALL_IDLE; }
static int prz_potrzebny(int skad) { return g_prz.nauka || g_prz.wybrany.skad == skad; }
static int prz_ciekawy(int skad) { return g_prz_mtx_ok && przycisk_ciekawy(&g_prz, skad, prz_na_ekranie()); }
/* 1: wcisniecie jest nasze, radio go nie dostaje. */
static int prz_zdarzenie(int skad, int kod, int wcisniety) {
    pthread_mutex_lock(g_prz_mtx);
    int r = przycisk_zdarzenie(&g_prz, skad, kod, wcisniety, prz_na_ekranie(), mono_ms());
    pthread_mutex_unlock(g_prz_mtx);
    if (r == PRZ_OTWORZ && !hmi_post(JOB_PRZ_OTWORZ)) clog("przycisk: watek menu nie przyjal zadania");
    if (r == PRZ_NAUCZONY) hmi_post(JOB_PRZ);
    return r != PRZ_BMW;
}

/* ---- przyciski przy iDrive: CHmiControllerEvent (+0x18 kod, +0x1c wcisniety, +0x24 dlugo) w postEvent (wpis 9) ---- */
typedef int (*PostEventFn)(void*, void*);
static const unsigned long kPostEventSig[4] = {0x2f962f86UL, 0x2fe62fc6UL, 0x4f22ffcbUL, 0xdc17c717UL};
enum { PRZ_VT_PRZED = 2, PRZ_VT_WPISOW = 62, PRZ_VT_POST = 9 };
static unsigned long g_prz_vt[PRZ_VT_PRZED + PRZ_VT_WPISOW];
static struct { void* pu; unsigned long* vt; PostEventFn orig; unsigned long ev_vt; } g_prz_pu;
static int prz_radio_hook(void* pu, void* e) {
    unsigned char* ev = (unsigned char*)e;
    if (ev && *(unsigned long*)ev == g_prz_pu.ev_vt && prz_ciekawy(PZ_RADIO) &&
        prz_zdarzenie(PZ_RADIO, *(int*)(ev + 0x18), ev[0x1c] != 0)) {
        ev[0x1c] = 0; ev[0x24] = 0;             /* idzie dalej jako puszczenie, na ktore radio nic nie robi */
    }
    return g_prz_pu.orig(pu, e);
}
static void prz_radio_zaloz(void* self) {
    if (g_prz_pu.pu) return;
    unsigned long* ev_vt = self ? (unsigned long*)dlsym(self, "_ZTV19CHmiControllerEvent") : 0;
    unsigned long* vt = g_iba_marshal_ok && g_iba_pu ? *(unsigned long**)g_iba_pu : 0;
    unsigned long cur = vt ? vt[PRZ_VT_POST] : 0;
    const unsigned long* c = tui_code_ptr(cur) ? (const unsigned long*)cur : 0;
    for (int i = 0; c && i < 4; ++i) if (c[i] != kPostEventSig[i]) c = 0;
    if (!ev_vt || !c) { clog_val("przycisk: postEvent nie jest znany, przyciski radia zostaja fabryczne", (int)cur); return; }
    for (int i = 0; i < PRZ_VT_PRZED + PRZ_VT_WPISOW; ++i) g_prz_vt[i] = vt[i - PRZ_VT_PRZED];
    g_prz_vt[PRZ_VT_PRZED + PRZ_VT_POST] = (unsigned long)&prz_radio_hook;
    g_prz_pu.orig = (PostEventFn)cur;
    g_prz_pu.ev_vt = (unsigned long)(ev_vt + 2);
    g_prz_pu.vt = vt; g_prz_pu.pu = g_iba_pu;
    *(unsigned long* volatile*)g_prz_pu.pu = g_prz_vt + PRZ_VT_PRZED;
}
static void prz_radio_zdejmij() {
    if (!g_prz_pu.pu) return;
    if (*(unsigned long**)g_prz_pu.pu == g_prz_vt + PRZ_VT_PRZED) *(unsigned long* volatile*)g_prz_pu.pu = g_prz_pu.vt;
    g_prz_pu.pu = 0;
}

/* Watek menu: podmienione jest tylko to, co potrzebne. Podczas polaczenia wpisy naleza tez do CarPlay i zdejmuje je jego
 * koniec (keys_restore). Zwraca, ile rodzajow przyciskow widac. */
static int prz_haki() {
    if (g_app && !g_btn_cfg_init) buttons_load();
    void* self = dlopen(0, 2);
    if (!g_cp_polling) {
        if (!prz_potrzebny(PZ_GLOS)) ptt_restore();
        if (!prz_potrzebny(PZ_TELEFON)) tel_restore();
        if (!prz_potrzebny(PZ_SKOK)) key_restore(0);
        if (!prz_potrzebny(PZ_PANEL)) key_restore(1);
        if (!prz_potrzebny(PZ_ROLKA)) roller_restore();
    }
    if (!prz_potrzebny(PZ_RADIO)) prz_radio_zdejmij();
    if (prz_potrzebny(PZ_GLOS)) ptt_install(self);
    if (prz_potrzebny(PZ_TELEFON)) tel_install(self);
    if (prz_potrzebny(PZ_SKOK)) key_install(self, 0);
    if (prz_potrzebny(PZ_PANEL)) key_install(self, 1);
    if (prz_potrzebny(PZ_ROLKA)) roller_install(self, 1);
    if (prz_potrzebny(PZ_RADIO)) prz_radio_zaloz(self);
    return (g_prz_pu.pu != 0) + (g_ptt.slot != 0) + (g_tel.slot != 0) + (g_kh[0].slot && g_kq[0].notify)
         + (g_kh[1].slot && g_kq[1].notify) + (g_rol_slot[1] && g_rol_q[1].notify);
}

/* ---- plik ---- */
static int prz_zapisz(struct przycisk p) {
    if (!p.skad) { unlink(CPL_PRZYCISK); return !file_exists(CPL_PRZYCISK); }
    char b[24]; unsigned n = put_int(b, 0, p.skad);
    b[n++] = ' '; n = put_int(b, n, p.kod); b[n++] = '\n';
    int fd = open(CPL_PRZYCISK ".new", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return 0;
    int ok = write(fd, b, n) == (int)n && fsync(fd) == 0;
    close(fd);
    return ok && rename(CPL_PRZYCISK ".new", CPL_PRZYCISK) == 0;
}
static void prz_wczytaj() {
    if (!g_prz_mtx_ok) g_prz_mtx_ok = pthread_mutex_init(g_prz_mtx, 0) == 0;
    if (g_prz_wczytany) return;
    g_prz_wczytany = 1;
    char b[32]; int fd = open(CPL_PRZYCISK, 0, 0), n = 0;
    if (fd >= 0) { n = read(fd, b, sizeof b); close(fd); }
    if (n > 0 && !file_exists(CPL_PRZYCISK_OFF)) g_prz.wybrany = przycisk_czytaj(b, n);
}

/* ---- wiersz w ustawieniach ---- */
static void prz_wiersz(void* app) {
    char b[120]; int pl = prz_pl();
    unsigned n = put_str(b, 0, pl ? "Przypisz przycisk: " : "Assign a button: ");
    if (file_exists(CPL_PRZYCISK_OFF)) n = put_str(b, n, pl ? "wyłączone" : "switched off");
    else if (g_prz.nauka) n = put_str(b, n, pl ? "wciśnij go teraz (10 s)" : "press it now (10 s)");
    else n = put_str(b, n, przycisk_nazwa(g_prz.wybrany, pl));
    b[n] = 0;
    ui(app, SET_M_PRZYCISK, b);
}
static void* prz_czas(void* a) {
    int nr = (int)(long)a;
    for (int i = 0; i < PRZ_NAUKA_S && nr == g_prz_nr; ++i) sleep(1);
    if (nr == g_prz_nr && g_prz.nauka) { g_prz_koniec = 1; hmi_post(JOB_PRZ); }
    return 0;
}
static void prz_przerwij() { ++g_prz_nr; g_prz.nauka = 0; g_prz_koniec = 0; g_prz_uwaga = ""; }
/* Wcisniety wiersz: zaczyna nauke; drugi raz w jej trakcie: usuwa przypisanie. */
static void prz_wcisniety(void* app) {
    int pl = prz_pl();
    if (file_exists(CPL_PRZYCISK_OFF)) return;
    prz_wczytaj();
    if (!g_prz_mtx_ok) return;
    if (g_prz.nauka) {
        struct przycisk nic = {PZ_BRAK, 0};
        prz_przerwij();
        g_set_failed = !prz_zapisz(nic);
        if (!g_set_failed) { g_prz.wybrany = nic; g_prz_uwaga = pl ? "Przyciski działają fabrycznie" : "Buttons work as from the factory"; }
        clog("przycisk: bez przypisania");
    } else {
        int t;
        prz_przerwij();
        g_prz.nauka = 1;
        g_prz_uwaga = pl ? "Kierownica lub radio. Gałka: usuń"
                         : "Steering wheel or radio. Knob: remove";
        if (pthread_create(&t, 0, &prz_czas, (void*)(long)g_prz_nr) == 0) pthread_detach(t);
        else prz_przerwij();
    }
    hmi_post(JOB_PRZ);                          /* podmiana wpisow dopiero w zadaniu, poza obsluga strony */
    set_show(app);
}
/* Zadanie w watku menu: po wcisnieciu, po nauce, po starcie i po koncu polaczenia. */
static void prz_zadanie(void* app) {
    int pl = prz_pl(), pokaz = 0;
    prz_wczytaj();
    if (g_prz.nowy.skad) {
        struct przycisk p = g_prz.nowy;
        g_prz.nowy.skad = PZ_BRAK;
        prz_przerwij();
        g_set_failed = !prz_zapisz(p);
        if (!g_set_failed) { g_prz.wybrany = p; g_prz_uwaga = pl ? "Zapisane. Otwiera teraz CarPlay" : "Saved. It now opens CarPlay"; }
        clog_val("przycisk: przypisany, skad * 1000 + kod", p.skad * 1000 + p.kod);
        pokaz = 1;
    } else if (g_prz_koniec) {
        prz_przerwij();
        g_prz_uwaga = pl ? "Nie widać przycisku. Bez zmian" : "Button not seen. No change";
        pokaz = 1;
    }
    int widac = prz_haki();
    if (g_prz.nauka && !widac) {
        prz_przerwij();
        g_prz_uwaga = pl ? "To radio na to nie pozwala" : "Not possible in this radio";
        pokaz = 1;
    }
    if (pokaz && app && g_set_shown) set_show(app);
}
/* Watek menu: jak Connect, a gdy polaczenie jest, wraca jego obraz. */
static void prz_otworz(void* app) {
    if (g_cam || cam_view() || prz_na_ekranie()) return;
    clog("przypisany przycisk -> CarPlay");
    int obraz = g_cp_polling && g_live_disp;
    g_key_connect = 1; do_connect(app, 0); g_key_connect = 0;
    if (!obraz) cam_event(app, EVENT_MAIN);
}
/* Watek auto-open, raz po starcie. Znacznik zostaje, gdy HmiMain nie przezyje pierwszych sekund: za trzecim razem z rzedu
 * przypisanie znika i radio dziala fabrycznie. */
static void prz_po_starcie() {
    if (g_prz_start || !file_exists(CPL_PRZYCISK) || file_exists(CPL_PRZYCISK_OFF)) return;
    g_prz_start = 1;
    char c = '0'; int fd = open(CPL_PRZYCISK_PROBA, 0, 0);
    if (fd >= 0) { if (read(fd, &c, 1) != 1 || c < '0') c = '0'; close(fd); }
    if (c >= '2') {
        unlink(CPL_PRZYCISK); unlink(CPL_PRZYCISK_PROBA);
        clog("przycisk: trzy starty z rzedu niedokonczone, przypisanie usuniete");
        return;
    }
    ++c;
    fd = open(CPL_PRZYCISK_PROBA, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return;
    int ok = write(fd, &c, 1) == 1;
    fsync(fd); close(fd);
    if (!ok || !hmi_post(JOB_PRZ)) { unlink(CPL_PRZYCISK_PROBA); clog("przycisk: nie zalozony po starcie"); return; }
    g_prz_start = 2;
}
static void prz_po_chwili() {                   /* ta sama petla, 20 s pozniej */
    static long od = 0;
    if (g_prz_start != 2) return;
    if (!od) od = mono_ms() | 1L;
    if ((unsigned long)(mono_ms() - od) > 20000UL) { g_prz_start = 3; unlink(CPL_PRZYCISK_PROBA); }
}
