// Test na komputerze: prawdziwy bt_stack.c i udawany Bluetooth. Wybor telefonu zapisany przed startem nowej sesji (tak robi
// przelaczanie z cpl_hmi.cpp): radio wola wybrany, a poprzedni, ktory stoi obok i sam dzwoni, nie wraca przed nim.
#include <time.h>
static long long t_now = 100000;
static int cz(clockid_t c, struct timespec *t) { (void)c; t->tv_sec = t_now / 1000; t->tv_nsec = t_now % 1000 * 1000000; return 0; }
#define clock_gettime cz
#include <pthread.h>
static int bez_watku(pthread_t *t, const pthread_attr_t *a, void *(*f)(void *), void *x) { (void)t; (void)a; (void)f; (void)x; return 0; }   // test sam wola evt_thread_main
#define pthread_create bez_watku
#include "bt/bt_stack.c"
#include "common/cp_log.h"
static uint8_t q[8][64], sent[256][40]; static size_t ql[8]; static int qn, qi, idle, ns, zle; static struct bt_stack *S;
static const uint8_t A[6] = {0x11, 1, 1, 1, 1, 1}, B[6] = {0x22, 2, 2, 2, 2, 2};
static int f_cmd(struct bt_hci_usb *u, const uint8_t *c, size_t n) {
    (void)u;
    if (g_live && g_live->wait_cmd_op == le16(c)) { g_live->wait_cmd_done = 1; memset(g_live->wait_rp, 0, sizeof g_live->wait_rp); g_live->wait_rp_len = 20; }   // sterownik odpowiada od razu
    if (ns < 256 && n <= 40) { memset(sent[ns], 0, 40); memcpy(sent[ns++], c, n); }
    return 0;
}
static int f_evt(struct bt_hci_usb *u, uint8_t *b, size_t cap, int ms) { (void)u; (void)cap; (void)ms; if (qi < qn) { memcpy(b, q[qi], ql[qi]); return (int)ql[qi++]; } if (idle++) S->stop = 1; return 0; }
static int f_acl(struct bt_hci_usb *u, const uint8_t *a, size_t n) { (void)u; (void)a; (void)n; return 0; }
static struct bt_hci_usb U = {f_cmd, f_evt, f_acl, 0, 0};
static void go(int ms) { t_now += ms; S->stop = 0; idle = 0; evt_thread_main(S); qn = qi = 0; S->stop = 0; }
static void ev(uint8_t k, const uint8_t *p, int n) { q[qn][0] = k; q[qn][1] = (uint8_t)n; memcpy(q[qn] + 2, p, (size_t)n); ql[qn++] = (size_t)n + 2; }
static void polaczenie(const uint8_t *a, int st, int h) { uint8_t p[11] = {0}; p[0] = (uint8_t)st; p[1] = (uint8_t)h; bd_to_le(a, p + 3); p[9] = 1; ev(0x03, p, 11); }
static void dzwoni(const uint8_t *a) { uint8_t p[10] = {0}; bd_to_le(a, p); p[9] = 1; ev(0x04, p, 10); }
static int ile(uint16_t op, const uint8_t *a, int od) { int c = 0; uint8_t le[6]; bd_to_le(a, le); for (int i = od; i < ns; i++) if (le16(sent[i]) == op && !memcmp(sent[i] + 3, le, 6)) c++; return c; }
static void ok(const char *co, int w) { printf("%s  %s\n", w ? "OK " : "ZLE", co); if (!w) ++zle; }
static int z(const uint8_t *a) { return S->connected && !memcmp(S->peer_addr, a, 6); }
static void nowa_sesja(int glowny_a) {
    static uint8_t k[16] = {1}; struct bt_stack_cfg cfg; memset(&cfg, 0, sizeof cfg); cfg.closed = 1; cfg.state_dir = "/tmp/cictest-bt";
    S = bt_stack_start(&U, &cfg); S->peer_io = -1; S->acl_mtu = 672; S->ready = 1; S->wait_cmd_op = -1; ns = 0;
    S->nbonds = 0; bond_put_locked(S, A, k, 4); bond_put_locked(S, B, k, 4); S->bonds[0].used = S->bonds[1].used = 1; S->bonds[0].main = glowny_a;
}
static void wybor(void) { g_live = NULL; ok("wybor B przyjety miedzy sesjami", bt_phones_ask("22:02:02:02:02:02") == 0); }
int main(void) {
    for (int glowny = 0; glowny < 2; glowny++) {
        printf("-- %s\n", glowny ? "A jest telefonem glownym" : "bez glownego");
        wybor(); nowa_sesja(glowny); dzwoni(A); go(50);
        ok("A dzwoni, zanim radio zawolalo B: odrzucony", ile(0x40a, A, 0) == 1 && !ile(0x409, A, 0));
        bt_stack_page_bonded(S, 1); ok("radio wola B", ile(0x405, B, 0) == 1 && !ile(0x405, A, 0));
        int n = ns; dzwoni(A); go(50); ok("A dzwoni w trakcie: odrzucony", ile(0x40a, A, n) == 1);
        polaczenie(B, 0, 6); go(50); ok("polaczony B", z(B)); bt_stack_hold(S, "22:02:02:02:02:02");
        n = ns; dzwoni(A); go(50); ok("B gra, A dzwoni: odrzucony", ile(0x40a, A, n) == 1);
    }
    wybor(); nowa_sesja(1); bt_stack_page_bonded(S, 1); polaczenie(B, 4, 0); go(50); go(400);
    ok("B nie odpowiada: radio wraca do A", ile(0x405, A, 0) == 1); polaczenie(A, 0, 5); go(50); ok("polaczony A", z(A));
    g_live = NULL; nowa_sesja(1); dzwoni(A); go(50); ok("bez wyboru: znany telefon wchodzi jak dotad", ile(0x409, A, 0) == 1);
    printf(zle ? "BLEDY: %d\n" : "Wszystko dobrze (%d bledow)\n", zle); return zle != 0;
}
