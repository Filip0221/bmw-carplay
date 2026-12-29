#!/usr/bin/env python3
"""Cala droga: nowe skrypty instalatora + prawdziwy instmenu (SH4) + galka. python3 calosc.py SYSROOT PAMIEC instmenu KATALOG [paczka]"""
import os, pathlib, re, shutil, struct, subprocess, sys, threading, time
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D.parent.parent / 'instalator-cic/test')); arg, sys.argv = sys.argv, sys.argv[:1] + ['--nic']
import testuj as t
from galka import Radio as Emu
def jedz(obroty, skrypt=None, patrz=None):
    r = t.Radio('mksh'); R = r.R; (R / 'proc/1234').mkdir(parents=True); (R / 'opt/bin').mkdir(parents=True)
    e = Emu.__new__(Emu); e.R = R; e.n = 100
    o = subprocess.run([arg[2], R / 'proc/1234/as', R / 'hmi.mapy'], capture_output=True, text=True, check=True).stdout; e.poz, e.wci, e.bramka = (int(x, 16) for x in re.findall(r'(?:pozycja|wcisniecie|bramka) (\w+)', o))
    shutil.copy(arg[3], R / 'instmenu.sh4'); (R / 'instmenu.sh4').chmod(0o755)
    r.pisz(r.P / 'INSTMENU/instmenu', f'#!/bin/bash\n[ "$1" = restore ] && echo x >>{R}/galka\nexport RADIO_ROOT={R}; exec qemu-sh4 -L {arg[1]} -E LD_LIBRARY_PATH=/lib {R}/instmenu.sh4 "$@"\n', 0o755); r.lista()
    if skrypt: (r.P / 'INSTMENU/cpl.sh').write_text(skrypt.replace('@R@', str(R)))
    w = threading.Thread(target=r.jedz); w.start(); log = r.P / 'INSTMENU.TXT'; tx = lambda: log.read_text(errors='replace') if log.exists() else ''
    e.czekaj(lambda: 'logs: state' in tx()); time.sleep(1); e.obrot(obroty)
    if obroty: e.wcisnij(); e.obrot(1)
    e.wcisnij()
    if patrz: patrz(r, e)
    w.join(60); return r, e, tx()
r, e, l = jedz(0); e.zrzut(pathlib.Path(arg[4]) / 'emu-0-cala-droga.png')
t.ok('galka i "Aktualizuj CarPlay": nowa wersja w radiu, restart', r.stan() == 'nowe' and r.jest('restart'), r); t.ok('polskie kroki instalatora doszly na ekran', 'Kopiuję pliki' in l or 'Włączam nową wersję' in l or 'Zapisuję ustawienia' in l); print([x for x in l.splitlines() if x.startswith('progress')])
r, e, l = jedz(1); t.ok('"Odinstaluj CarPlay" i potwierdzenie: CarPlay usuniety, restart', not r.D.exists() and not (r.F / 'CPL').exists() and r.jest('restart'), r)
def kolko(r, e):
    wycinek = lambda: b''.join((r.R / 'ekran.raw').read_bytes()[(y * 1280 + 280) * 4:(y * 1280 + 316) * 4] for y in range(270, 306))
    e.czekaj(lambda: (r.R / 'dziala').exists()); time.sleep(1.5); a = set()
    for i in range(12): a.add(wycinek()); time.sleep(.15)
    t.ok(f'skrypt pracuje: kolko sie kreci ({len(a)} roznych obrazow)', len(a) >= 4, r); e.zrzut(pathlib.Path(arg[4]) / 'emu-8-kolko.png')
    (r.R / 'umrzyj').write_text(''); time.sleep(5); a = set()
    for i in range(8): a.add(wycinek()); time.sleep(.15)
    t.ok('skrypt i start.sh padly: kolko stoi i widac napis', len(a) == 1, r); e.zrzut(pathlib.Path(arg[4]) / 'emu-9-stoi.png'); (r.R / 'tmp/inst_progress').write_text('EXIT\n')
r, e, l = jedz(0, 'echo "15 Przygotowuję obraz i dźwięk" >"$E90_POSTEP"\n: >@R@/dziala\nwhile [ ! -f @R@/umrzyj ]; do /bin/sleep 0.1; done\nkill -9 $PPID\n', kolko); t.ok('zapisane w INSTMENU.TXT', 'is not running' in l)
print(f'BLEDY: {t.zle}' if t.zle else 'Wszystko dobrze (0 bledow)'); sys.exit(t.zle != 0)
