#!/usr/bin/env python3
"""Rysuje wszystkie ekrany prawdziwym kodem z ekran/ (na komputerze) i sprawdza teksty. python3 zrzuty.py KATALOG"""
import re, subprocess, sys, pathlib
from PIL import Image
D = pathlib.Path(__file__).resolve().parent.parent; W = pathlib.Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
s = (D / 'silnik/instmenu.c').read_text()
bg = s[s.index('/* See NOTICE */'):s.index('#include "../ekran/ekran.h"')]
sceny = []
def scena(n, **k): sceny.append((n, k))
def menu(n, tytul, poz, sub='', sel=0, **k): scena(n, kind='SCR_MENU', title=tytul, sub=sub, items=poz, sel=sel, **k)
SUB = 'T_VERSION "  ·  " T_SUPPORT_YES'; CF = ['T_AUTOOPEN_ON', 'T_DRIVE_LHD', '"Rozłączanie: po 5 s"', 'T_CLEAR_PAIRING', 'T_EXTRACT_FS0', 'T_BACK']
menu('01-menu', 'T_TITLE', ['T_UPDATE_CPL', 'T_UNINSTALL_CPL', 'T_CONFIG', 'T_CLOSE'], SUB, logs='LOGS_DONE', logs_n=3)
menu('02-pierwszy-raz', 'T_TITLE', ['T_INSTALL_CPL', 'T_CONFIG', 'T_CLOSE'], SUB, logs='LOGS_COPYING', spin=2)
menu('03-ustawienia', 'T_CONFIG', CF, sel=1, logs='LOGS_DONE')
menu('04-rozlaczanie', 'T_CONFIG', CF, 'T_OFF_DELAY_HINT', 2)
menu('05-ustawienia-7', 'T_CONFIG', CF[:3] + ['T_APNNAV_OFF'] + CF[3:], sel=6)
menu('06-odinstaluj', 'T_UNINSTALL_CPL', ['T_BACK', 'T_UNINSTALL'])
menu('07-telefony', 'T_CLEAR_PAIRING', ['T_BACK', 'T_CLEAR'])
menu('08-restart', 'T_RESTART_TITLE', ['T_RESTART_NOW', 'T_RESTART_LATER'])
menu('09-oba', 'T_TITLE', ['T_UPDATE_BOTH', 'T_UPDATE_CPL', 'T_UPDATE_AA', 'T_UNINSTALL_CPL', 'T_UNINSTALL_AA', 'T_CONFIG', 'T_CLOSE'], 'T_VERSION "  ·  " T_SUPPORT_NO', 4, logs='LOGS_ERR')
menu('10-niezgodne', 'T_TITLE', ['T_EXTRACT_FS0', 'T_CLOSE'], 'T_VERSION "  ·  " T_SUPPORT_BUILD')
P = lambda n, sub, pct, l, t='"CARPLAY"', **k: scena(n, kind='SCR_PROG', title=t, sub=sub, pct=pct, line1=l, **k)
P('20-postep', 'T_UPDATING', 50, '"COPYING FILES"'); P('21-postep-1', 'T_INSTALLING', 1, '"STARTING"'); P('22-gotowe', 'T_DONE', 100, '"DONE - RESTARTING CIC"', 'T_TITLE')
P('23-blad', 'T_UPDATE_FAILED', 0, '"CARPLAY INSTALL STOPPED - SEE CPLINSTALL.TXT"', err=1); P('24-usuwanie', 'T_UNINSTALLING', 60, '"REMOVING FILES"')
P('25-kopia', 'T_COPYING', 37, '"190 z 512 MB"', 'T_EXTRACT_FS0'); P('26-kopia-bez-rozmiaru', 'T_COPYING', -1, '"190 MB"', 'T_EXTRACT_FS0', spin=3); P('27-logi', 'T_UPDATING', 0, '"FINISHING THE LOG COPY"', 'T_TITLE'); P('29-kolko', 'T_UPDATING', 45, '"Kopiuję pliki"', praca=1, spin=3, czas=42); P('29-kolko-dlugo', 'T_UPDATING', 15, '"Przygotowuję obraz i dźwięk"', praca=1, spin=6, czas=372); P('29-kolko-stoi', 'T_UPDATING', 1, '"Zaczynam"', praca=2, spin=3, czas=95); P('28-kopia-blad', 'T_EXTRACT_FAILED', 0, 'T_FS0_FULL " (instmenu.fs0.write_failed)"', 'T_EXTRACT_FS0', err=1)
M = lambda n, l1, l2='""', l3='""', t='T_TITLE', **k: scena(n, kind='SCR_MSG', title=t, line1=l1, line2=l2, line3=l3, **k)
M('30-szukam', 'T_LOADING'); M('31-nic', 'T_NOTHING_CHANGED'); M('32-restart', 'T_RESTARTING')
M('33-brak-galki', 'T_CTRL_NOT_FOUND', '"Za 10 s skopiuję pamięć radia na pendrive"', err=1)
M('34-kopia-gotowa', '"512 MB w CICVER/fs0.img"', 'T_FS0_REMOVE', 'T_FS0_DONE_NEXT', 'T_EXTRACT_FS0')
M('35-blad', 'T_TOGGLE_FAILED', '"Nie mogę utworzyć autostart.off na pendrivie (instmenu.autoopen.stick_failed)"', t='T_AUTOOPEN', err=1)
M('36-nic-blad', 'T_NOTHING_INSTALLED', 'T_CTRL_CANNOT_READ " (instmenu.ctrl.thread_failed)"', err=1)
teksty = re.findall(r'^#define (T_\w+)', (D / 'ekran/teksty.h').read_text(), re.M)
c = '''#include <stdio.h>
#include <string.h>
#define IM_VERSION "2026.12.19"
#define IM_MAX_ITEMS 8
#define MAXB 4
typedef int gf_context_t; typedef unsigned im_u32; typedef unsigned gf_color_t;
static unsigned char px[480][1280][3]; static gf_color_t cur; static int g_ctx, g_w = 1280, g_h = 480, ile, poza;
static void gf_context_set_fgcolor(int c, gf_color_t k) { cur = k; }
static void gf_draw_rect(int c, int x, int y, int X, int Y) { int i, j; ile++; if (x < 0 || y < 0 || X >= g_w || Y >= g_h || X < x || Y < y) { poza++; return; }
  for (j = y; j <= Y; j++) for (i = x; i <= X; i++) { px[j][i][0] = cur >> 16; px[j][i][1] = cur >> 8; px[j][i][2] = cur; } }
#include "../ekran/teksty.h"
''' + bg + '''
#include "../ekran/ekran.h"
static int zle;
static void znaki(const char *n, const char *s) { const char *p = s; while (*p) { unsigned k = utf(&p); const znak *z = k == ' ' ? 0 : szukaj(&kFont[F_SREDNI], k); if (k != ' ' && (!z || z->kod != k)) { printf("ZLE brak znaku U+%04x w %s\\n", k, n); zle++; } } }
static void out(const char *n) { char f[600]; FILE *o; sprintf(f, "%s/%s.ppm", KAT, n); o = fopen(f, "wb"); fprintf(o, "P6 1280 480 255\\n"); fwrite(px, 1, sizeof px, o); fclose(o); printf("%-24s prostokatow %d, poza ekranem %d\\n", n, ile, poza); zle += poza; ile = poza = 0; }
int main(void) { screen s;
'''
for t in teksty: c += f'znaki("{t}", {t});\n'
for n, k in sceny:
    c += 'memset(&s, 0, sizeof s);'
    for a, v in k.items():
        if a == 'items':
            c += f's.n={len(v)};' + ''.join(f's.items[{i}]={x};' for i, x in enumerate(v))
        elif a in ('title', 'sub', 'line1', 'line2', 'line3'):
            v = v or '""'; c += f'if (sizeof({v}) > sizeof s.{a}) {{ printf("ZLE za dlugi {a} w {n}\\n"); zle++; }} else strcpy(s.{a}, {v});'
        else: c += f's.{a}={v};'
    c += f'g_buforow = 0; paint(&s); out("{n}");\n'
kroki = ['s.sel=1;', 's.sel=2;', 's.logs=LOGS_COPYING;s.spin=3;', 's.spin=4;', 's.logs=LOGS_DONE;s.logs_n=2;s.sel=3;', 'strcpy(s.title,T_CONFIG);s.sub[0]=0;s.n=6;s.sel=0;' + ''.join(f's.items[{i}]={x};' for i, x in enumerate(CF)),
         's.items[0]=T_AUTOOPEN_OFF;', 's.sel=2;', 'strcpy(s.sub,T_OFF_DELAY_HINT);', 'strcpy(ruch,"Rozłączanie: po 10 s");s.items[2]=ruch;', 'strcpy(ruch,"Rozłączanie: po 30 s");', 's.sub[0]=0;',
         'memset(&s,0,sizeof s);s.kind=SCR_PROG;strcpy(s.title,"CARPLAY");strcpy(s.sub,T_UPDATING);s.pct=5;strcpy(s.line1,"SAVING LOGS");', 's.praca=1;s.czas=1;', 's.spin=1;', 's.spin=2;s.czas=61;', 's.praca=2;s.czas=400;', 's.pct=95;s.praca=1;s.czas=0;strcpy(s.line1,"READING CIC INFO");', 's.err=1;strcpy(s.sub,T_UPDATE_FAILED);', 'memset(&s,0,sizeof s);strcpy(s.title,T_TITLE);strcpy(s.line1,T_RESTARTING);']
c += '{ static unsigned char kopia[480][1280][3], ekr[480][1280][3]; static char ruch[48]; memset(&s,0,sizeof s); s.kind=SCR_MENU; s.n=4; strcpy(s.title,T_TITLE); s.items[0]=T_UPDATE_CPL; s.items[1]=T_UNINSTALL_CPL; s.items[2]=T_CONFIG; s.items[3]=T_CLOSE; g_buforow=0; paint(&s); memcpy(ekr,px,sizeof px);\n'
for i, x in enumerate(kroki):
    c += x + f'memcpy(px,ekr,sizeof px); ile=0; paint(&s); memcpy(ekr,px,sizeof px); {{ int il=ile, stare=g_buforow; static __typeof__(g_bufor) z; memcpy(&z,&g_bufor,sizeof z); g_buforow=0; memset(px,255,sizeof px); paint(&s); memcpy(&g_bufor,&z,sizeof z); g_buforow=stare; int r=!!memcmp(px,ekr,sizeof px); printf("krok %2d: prostokatow %5d, %s\\n",{i+1},il,r?"ZLE inny obraz":"obraz zgodny"); zle+=r+poza; ile=0; }}\n'
c += '}\n'
c += 'printf(zle ? "BLEDY: %d\\n" : "Wszystko dobrze (%d bledow)\\n", zle); return zle != 0; }\n'
f = D / 'test/_z.c'; f.write_text(c)
subprocess.run(['gcc', '-g', '-fsanitize=address,undefined', '-Wall', '-Wno-unused', '-Wno-format-extra-args', f'-DKAT="{W}"', '-o', W / 'z', f], check=True)
r = subprocess.run([W / 'z']); f.unlink(); (W / 'z').unlink()
for p in W.glob('*.ppm'): Image.open(p).save(p.with_suffix('.png')); p.unlink()
sys.exit(r.returncode)
