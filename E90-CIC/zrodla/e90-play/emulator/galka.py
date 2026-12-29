#!/usr/bin/env python3
"""Uruchamia prawdziwy instmenu (SH4) w qemu-sh4 na udawanym radiu i kreci galka.
python3 galka.py SYSROOT PAMIEC instmenu KATALOG_NA_ZRZUTY"""
import os, pathlib, re, shutil, struct, subprocess, sys, tempfile, time
from PIL import Image
class Radio:
    def __init__(s, sysroot, pamiec, cpl_w_radiu=True):
        s.R = pathlib.Path(tempfile.mkdtemp(prefix='emu-')); s.sys = sysroot
        for d in ('tmp', 'mnt/umass0100t12/INSTMENU', 'mnt/umass0100t12/CPLSET', 'opt/bin', 'proc/1234'): (s.R / d).mkdir(parents=True)
        if cpl_w_radiu: (s.R / 'mnt/hbdebug/cpl/state').mkdir(parents=True)
        o = subprocess.run([pamiec, s.R / 'proc/1234/as', s.R / 'hmi.mapy'], capture_output=True, text=True, check=True).stdout
        s.poz, s.wci, s.bramka = (int(x, 16) for x in re.findall(r'(?:pozycja|wcisniecie|bramka) (\w+)', o)); s.n = 100
        k = s.R / 'opt/bin/codingtool'; k.write_text('#!/bin/sh\necho "codingtool set  gHMI fREMOTE_HMI vAKTIV # 0x1"\n'); k.chmod(0o755)
        s.pen = '/mnt/umass0100t12'
    def pamiec(s, a, f, v=None):
        with open(s.R / 'proc/1234/as', 'r+b') as p:
            p.seek(a)
            if v is None: return struct.unpack(f, p.read(struct.calcsize(f)))[0]
            p.write(struct.pack(f, v))
    def start(s, plik, *a):
        plik = shutil.copy(plik, s.R); os.chmod(plik, 0o755)
        s.p = subprocess.Popen(['qemu-sh4', '-L', s.sys, '-E', 'LD_LIBRARY_PATH=/lib', plik, *a], env=dict(os.environ, RADIO_ROOT=str(s.R), INST_STICK=s.pen), stdout=subprocess.PIPE, stderr=subprocess.STDOUT); return s
    def obrot(s, ile):
        for _ in range(abs(ile)): s.n += 1 if ile > 0 else -1; s.pamiec(s.poz, '<H', s.n); time.sleep(.12)
        time.sleep(.6)
    def wcisnij(s): s.pamiec(s.wci, '<i', 1); time.sleep(.15); s.pamiec(s.wci, '<i', 0); time.sleep(.8)
    def czekaj(s, warunek, sek=20):
        t = time.time()
        while time.time() - t < sek:
            if warunek(): return True
            time.sleep(.1)
        return False
    def zrzut(s, plik):
        b = (s.R / 'ekran.raw').read_bytes(); Image.frombytes('RGB', (1280, 480), b, 'raw', 'BGRX').save(plik)
    def log(s): f = s.R / 'mnt/umass0100t12/INSTMENU.TXT'; return f.read_text(errors='replace') if f.exists() else ''
    def tekst(s, n): f = s.R / n; return f.read_text().strip() if f.exists() else ''
zle = 0
def ok(co, w, r=None):
    global zle; print('OK  ' if w else 'ZLE ', co)
    if not w:
        zle += 1
        if r: print(r.log()[-3000:], r.p.poll())
def main():
    sysroot, pamiec, plik, kat = sys.argv[1:5]; kat = pathlib.Path(kat); kat.mkdir(parents=True, exist_ok=True)
    r = Radio(sysroot, pamiec); r.start(plik, 'cpl', 'has-cpl')
    ok('menu sie rysuje', r.czekaj(lambda: (r.R / 'ekran.raw').exists() and 'ShowDisplayables' in r.log()), r); time.sleep(1.5); r.zrzut(kat / 'emu-1-menu.png')
    ok('galka zabrana HmiMain na czas menu', r.pamiec(r.bramka, '<I') == 0x494d0001, r)
    (r.R / 'tmp/inst_logs').write_text('DONE 3\n'); time.sleep(1)
    r.obrot(2); r.zrzut(kat / 'emu-2-obrot.png'); r.wcisnij(); r.zrzut(kat / 'emu-3-ustawienia.png')
    r.wcisnij(); r.zrzut(kat / 'emu-4-przelacznik.png')
    ok('Ustawienia: automatyczny start przelaczony w radiu i na pendrivie', (r.R / 'mnt/hbdebug/cpl/autostart.off').exists() and (r.R / 'mnt/umass0100t12/CPLSET/autostart.off').exists(), r)
    r.wcisnij(); ok('i z powrotem', not (r.R / 'mnt/hbdebug/cpl/autostart.off').exists(), r)
    r.p.terminate(); r.p.wait(20); ok('zatrzymany sygnalem oddaje galke', r.pamiec(r.bramka, '<I') == 4, r)
    r = Radio(sysroot, pamiec); (r.R / 'tmp/inst_logs').write_text('DONE 0\n'); r.start(plik, 'cpl', 'has-cpl'); r.czekaj(lambda: 'ShowDisplayables' in r.log()); time.sleep(1)
    r.wcisnij(); ok('wybor instalacji trafia do instalatora', r.tekst('tmp/inst_choice') == 'cpl', r)
    P = r.R / 'tmp/pp'; L = lambda x: (P.with_suffix('.n').write_text(x + '\n'), os.replace(P.with_suffix('.n'), P)); L('45 Kopiuję pliki'); (r.R / 'tmp/inst_progress').write_text('SEG 0 100 /tmp/pp CARPLAY\n'); time.sleep(2); r.zrzut(kat / 'emu-5-postep.png')
    ok('polski postep dochodzi na ekran', 'Kopiuję pliki' in r.log(), r); L('100 CarPlay jest zainstalowany'); time.sleep(1.5); r.zrzut(kat / 'emu-6-gotowe.png')
    ok('konczy sie sam po gotowym', r.czekaj(lambda: r.p.poll() is not None) and r.p.returncode == 0, r); ok('galka oddana', r.pamiec(r.bramka, '<I') == 4, r)
    q = r.tekst('ekran.txt').split(); ok(f'nic nie rysuje poza ekranem (prostokatow {q[0]})', q[1] == '0')
    r.pamiec(r.bramka, '<I', 0x494d0001); (r.R / 'tmp/instmenu.state').write_text(f'1234\n{r.bramka} 4\n'); r.start(plik, 'restore'); r.p.wait(20); ok('instmenu restore oddaje galke po awarii', r.pamiec(r.bramka, '<I') == 4, r)
    r = Radio(sysroot, pamiec); r.start(plik, 'cpl', 'has-cpl'); r.czekaj(lambda: 'ShowDisplayables' in r.log()); os.rename(r.R / 'mnt/umass0100t12/INSTMENU', r.R / 'mnt/umass0100t12/x')
    ok('wyjety pendrive: konczy i oddaje galke', r.czekaj(lambda: r.p.poll() is not None) and r.pamiec(r.bramka, '<I') == 4, r)
    print(f'BLEDY: {zle}' if zle else 'Wszystko dobrze (0 bledow)'); return zle != 0
if __name__ == '__main__': sys.exit(main())
