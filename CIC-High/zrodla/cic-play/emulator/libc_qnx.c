/* Udawana biblioteka C z QNX dla qemu-sh4: prawdziwy plik radia (kod maszynowy SH4) dziala na Linuksie.
 * Tylko do testow na komputerze. Zamienia wywolania QNX na glibc: numery flag, uklad struktur, /proc HmiMain.
 * Sciezki /tmp, /mnt, /opt, /proc ida do folderu z RADIO_ROOT. Autor: Skupek02, 2026. GPL v3. */
#define _GNU_SOURCE
#include <sys/syscall.h>
#include <dirent.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <semaphore.h>
#include <spawn.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
extern char **environ;
#define PRAWDZIWA(t, n) ((__typeof__(&n))dlsym(RTLD_NEXT, #n))
#define P(p) (droga(p, (char[600]){0}))
static const char *droga(const char *p, char *b)
{
    static const char *const K[] = {"/tmp", "/mnt", "/opt", "/proc", "/usr/bin/apnnav", "/dev/fs0"}; const char *r = getenv("RADIO_ROOT"); unsigned i;
    if (!r || !strncmp(p, r, strlen(r))) return p;
    for (i = 0; i < 6; i++) if (!strncmp(p, K[i], strlen(K[i]))) { snprintf(b, 600, "%s%s", r, p); return b; }
    return p;
}
char _Stdin[64], _Stdout[64], _Stderr[64];
static FILE *F(void *f) { return f == _Stderr ? stderr : f == _Stdout ? stdout : f == _Stdin ? stdin : f; }
void _init_libc(int c, char **a, char **e, void *x, void *y) { }
int __cxa_atexit(void (*f)(void *), void *a, void *d);
int atexit(void (*f)(void)) { return __cxa_atexit((void (*)(void *))f, 0, 0); }
int *__get_errno_ptr(void) { return &errno; }
int open(const char *p, int f, ...)
{
    int l = f & 3, m; va_list a; va_start(a, f); m = va_arg(a, int); va_end(a);
    if (f & 010) l |= O_APPEND; if (f & 0400) l |= O_CREAT; if (f & 01000) l |= O_TRUNC; if (f & 02000) l |= O_EXCL; if (f & 0200) l |= O_NONBLOCK;
    return PRAWDZIWA(, open)(P(p), l, m);
}
FILE *fopen(const char *p, const char *m) { return PRAWDZIWA(, fopen)(P(p), m); }
int fprintf(FILE *f, const char *s, ...) { int n; va_list a; va_start(a, s); n = vfprintf(F(f), s, a); va_end(a); return n; }
int access(const char *p, int m) { return PRAWDZIWA(, access)(P(p), m); }
int mkdir(const char *p, mode_t m) { return PRAWDZIWA(, mkdir)(P(p), m); }
int rmdir(const char *p) { return PRAWDZIWA(, rmdir)(P(p)); }
int unlink(const char *p) { return PRAWDZIWA(, unlink)(P(p)); }
int rename(const char *a, const char *b) { char c[600]; return PRAWDZIWA(, rename)(P(a), droga(b, c)); }
DIR *opendir(const char *p) { return PRAWDZIWA(, opendir)(P(p)); }
struct qdirent { unsigned ino, ino_hi; long off, off_hi; short reclen, namelen; char name[256]; };
struct dirent *readdir(DIR *d)
{
    static __thread struct qdirent q; struct dirent64 *e = readdir64(d); if (!e) return 0;
    q.ino = e->d_ino; strcpy(q.name, e->d_name); q.namelen = strlen(q.name); return (void *)&q;
}
struct qstat { unsigned ino, ino_hi; long size, size_hi; unsigned dev, rdev; int uid, gid; unsigned mtime, atime, ctime, mode, nlink; long rest[6]; };
int stat(const char *p, struct stat *w)
{
    struct stat64 s; struct qstat *q = (void *)w; if (stat64(P(p), &s)) return -1;
    memset(q, 0, sizeof *q); q->size = s.st_size; q->mode = s.st_mode; q->mtime = s.st_mtime; q->nlink = s.st_nlink; return 0;
}
int clock_gettime(clockid_t k, struct timespec *t) { return PRAWDZIWA(, clock_gettime)(k == 2 ? CLOCK_MONOTONIC : CLOCK_REALTIME, t); }
/* mutex w QNX ma 8 bajtow: prawdziwy lezy w tablicy pod adresem tamtego */
static struct { void *a; pthread_mutex_t m; } M[64]; static pthread_mutex_t MM = PTHREAD_MUTEX_INITIALIZER;
static pthread_mutex_t *mx(void *a)
{
    int i; PRAWDZIWA(, pthread_mutex_lock)(&MM); for (i = 0; i < 64 && M[i].a && M[i].a != a; i++); if (i == 64) abort();
    if (!M[i].a) { M[i].a = a; PRAWDZIWA(, pthread_mutex_init)(&M[i].m, 0); } PRAWDZIWA(, pthread_mutex_unlock)(&MM); return &M[i].m;
}
int pthread_mutex_init(pthread_mutex_t *m, const pthread_mutexattr_t *a) { mx(m); return 0; }
int pthread_mutex_destroy(pthread_mutex_t *m) { return 0; }
int pthread_mutex_lock(pthread_mutex_t *m) { return PRAWDZIWA(, pthread_mutex_lock)(mx(m)); }
int pthread_mutex_unlock(pthread_mutex_t *m) { return PRAWDZIWA(, pthread_mutex_unlock)(mx(m)); }
int pthread_create(pthread_t *t, const pthread_attr_t *a, void *(*f)(void *), void *x) { return PRAWDZIWA(, pthread_create)(t, 0, f, x); }
int pthread_setschedparam(pthread_t t, int p, const struct sched_param *s) { return 0; }
/* /proc/PID/as: pamiec HmiMain to zwykly plik; mapy obok, w hmi.mapy: "adres rozmiar flagi" */
struct qmap { unsigned long long va, sz; unsigned flags, dev; unsigned long long off, ino, r; };
int devctl(int fd, int cmd, void *b, size_t n, int *info)
{
    FILE *f; unsigned a, s, fl; int i = 0; struct qmap *q = b; char p[600]; snprintf(p, 600, "%s/hmi.mapy", getenv("RADIO_ROOT")); f = PRAWDZIWA(, fopen)(p, "r"); if (!f) return ENOTTY;
    switch (cmd & 0xff) {
    case 3: *(unsigned long long *)b = 0x08048000; strcpy((char *)b + 8, "/opt/bin/HmiMain"); break;
    case 2: while (fscanf(f, "%x %x %x", &a, &s, &fl) == 3) { if ((i + 1) * sizeof *q <= n) { memset(&q[i], 0, sizeof *q); q[i].va = a; q[i].sz = s; q[i].flags = fl; } i++; } if (info) *info = i; break;
    default: fclose(f); return ENOTTY; }
    fclose(f); return 0;
}
/* spawn(): codingtool to skrypt w RADIO_ROOT; reszte wywolan oddaje powloka */
pid_t spawn(const char *p, int nfd, const int map[], const void *inh, char *const a[], char *const e[])
{
    pid_t k = fork(); int i; char b[600]; if (k) return k;
    for (i = 0; i < nfd; i++) if (map[i] >= 0 && map[i] != i) dup2(map[i], i);
    if (a[0] && a[1] && a[2] && a[2][0] == '/') { char *q[4] = {a[0], a[1], strdup(droga(a[2], b)), 0}; execve(p, q, environ); _exit(127); } /* sh -c /opt/... */
    p = droga(p, b); execve(p, a, e ? e : environ); _exit(127);
}
int kill(pid_t p, int s) { char b[600]; snprintf(b, 600, "/proc/%d/as", p); return access(b, 0) == 0 || s ? 0 : syscall(SYS_kill, p, 0); }
int shm_open(const char *n, int f, mode_t m) { char b[600]; snprintf(b, 600, "%s/shm%s", getenv("RADIO_ROOT"), strrchr(n, '/') + 1); return PRAWDZIWA(, open)(b, O_RDWR); }
void *mmap(void *a, size_t n, int p, int f, int d, off_t o) { return PRAWDZIWA(, mmap)(0, n, PROT_READ | PROT_WRITE, MAP_SHARED, d, o); }
int sem_wait(sem_t *s) { usleep(20000); return 0; }
