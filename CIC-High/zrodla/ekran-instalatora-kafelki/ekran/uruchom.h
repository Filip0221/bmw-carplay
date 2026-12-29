/* Uruchamia polecenie i czyta, co wypisalo: popen/pclose, ktorych nie ma w libc.so.2 radia. Autor: Skupek02, 2026. */
#ifndef URUCHOM_H
#define URUCHOM_H
#include <errno.h>
#include <spawn.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static pid_t g_uruchomiony = -1; /* jedno polecenie naraz */

static FILE *uruchom(const char *polecenie, const char *tryb) {
    char *argv[4];
    int p[2], mapa[3];
    struct inheritance in;
    FILE *f;
    if (strcmp(tryb, "r") || g_uruchomiony != -1) { errno = EINVAL; return 0; }
    if (pipe(p) != 0) return 0;
    argv[0] = (char *)"sh"; argv[1] = (char *)"-c"; argv[2] = (char *)polecenie; argv[3] = 0;
    mapa[0] = 0; mapa[1] = p[1]; mapa[2] = 2;
    memset(&in, 0, sizeof in);
    g_uruchomiony = spawn("/bin/sh", 3, mapa, &in, argv, 0);
    close(p[1]);
    if (g_uruchomiony == -1) { int e = errno; close(p[0]); errno = e; return 0; }
    if (!(f = fdopen(p[0], "r"))) {
        int st;
        close(p[0]);
        waitpid(g_uruchomiony, &st, 0);
        g_uruchomiony = -1;
    }
    return f;
}

static int uruchom_koniec(FILE *f) {
    int st = -1;
    pid_t p = g_uruchomiony, r;
    fclose(f);
    g_uruchomiony = -1;
    while ((r = waitpid(p, &st, 0)) == -1 && errno == EINTR) {}
    return r == -1 ? -1 : st;
}
#endif
