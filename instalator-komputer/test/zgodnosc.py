#!/usr/bin/env python3
"""Pendrive diagnostyczny na udawanym radiu CIC: prawdziwy skrypt i prawdziwy instmenu (SH4) w qemu.

  python3 test/zgodnosc.py BMW-CARPLAY/CIC-High/zrodla KATALOG_NA_ZRZUTY      (qemu-user, gcc-sh4-linux-gnu, mksh, python3-pil)
Sprawdza wynik na pendrivie i to, że w radiu nic się nie zmieniło."""
import hashlib, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
Z, KAT = (pathlib.Path(p).resolve() for p in sys.argv[1:3]); KAT.mkdir(parents=True, exist_ok=True)
TU = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(Z / 'instalator-cic/test'), str(Z / 'cic-play/emulator')]; sys.argv = sys.argv[:1] + ['--nic']
import testuj as t
from galka import Radio as Emu
E = pathlib.Path(tempfile.mkdtemp(prefix='emu-')); subprocess.run(['bash', Z / 'cic-play/emulator/buduj.sh', Z / 'silnik', E], check=True)
zle = 0


def ok(co, w, info=''):
    global zle; zle += not w; print(('OK   ' if w else 'BŁĄD ') + co, '' if w else info, flush=True)


def radio_bez_zmian(R):
    """Suma wszystkiego, co jest w radiu (bez pendrive'a i /tmp) razem z pamięcią programu BMW."""
    return {str(p.relative_to(R)): hashlib.sha256(p.read_bytes()).hexdigest() for d in ('mnt', 'proc') for p in sorted((R / d).rglob('*')) if p.is_file() and 'umass' not in str(p)}


def jedz(nazwa, dsp='2363004', podmien=(), kod='vAKTIV', hmi=True, wyjmij=True, zostaw_dsp=True):
    r = t.Radio('mksh'); R = r.R; e = Emu.__new__(Emu); e.R = R; e.n = 100
    for d in ('proc/1234', 'opt/bin'): (R / d).mkdir(parents=True)
    subprocess.run([E / 'pamiec', R / 'proc/1234/as', R / 'hmi.mapy'], capture_output=True, check=True)
    if podmien:
        with open(R / 'proc/1234/as', 'r+b') as f:
            for od, poc, ile in ((0x0a000000, 0, 0x10000), (0x0a102000, 0, 0x1000)):
                f.seek(od); b = f.read(ile)
                for stare, nowe in podmien:
                    b = b.replace(stare, nowe.ljust(len(stare), b'\0'))
                f.seek(od); f.write(b)
    if not hmi: shutil.rmtree(R / 'proc/1234')
    k = R / 'opt/bin/codingtool'; k.write_text(f'#!/bin/sh\necho "codingtool set  gHMI fREMOTE_HMI {kod} # 0x1"\n'); k.chmod(0o755)
    # na pendrivie tylko to, co nagrywa program: skrypt, ekran i dspload; żadnej wtyczki
    shutil.copy(TU / 'zgodnosc/instmenu', R / 'instmenu.sh4'); (R / 'instmenu.sh4').chmod(0o755)
    for p in list(r.P.iterdir()):
        if p.name not in ('INSTMENU', 'CPL'): shutil.rmtree(p) if p.is_dir() else p.unlink()
    for p in list((r.P / 'CPL').iterdir()):
        if p.name != 'dspload': shutil.rmtree(p) if p.is_dir() else p.unlink()
    for p in (r.P / 'INSTMENU').iterdir():
        if p.name not in ('wspolne.sh',): p.unlink()
    if not zostaw_dsp: (r.P / 'CPL/dspload').unlink()
    r.pisz('mnt/umass0100t12/INSTMENU/instmenu', f'#!/bin/bash\nexport RADIO_ROOT={R}; exec qemu-sh4 -L {E}/sys -E LD_LIBRARY_PATH=/lib {R}/instmenu.sh4 "$@"\n', 0o755)
    (r.P / 'INSTMENU/start.sh').write_text(re.sub(r'(?<![\w}])/(mnt|tmp)/', lambda m: f'{R}/{m[1]}/', (TU / 'zgodnosc/start.sh').read_text()))
    r.pisz('dsp', dsp)
    if dsp == 'nieznany': r.pisz('dsp-nieznany', '1')
    przed = radio_bez_zmian(R); w = threading.Thread(target=r.jedz); w.start(); wynik = r.P / 'ZGODNOSC.TXT'
    e.czekaj(lambda: wynik.exists() and 'koniec=tak' in wynik.read_text()); time.sleep(1.2)
    try: e.zrzut(KAT / f'zgodnosc-{nazwa}.png')
    except (OSError, ValueError) as x: print('bez zrzutu', x)
    po = radio_bez_zmian(R)
    if wyjmij: os.rename(r.P / 'INSTMENU', r.P / 'x')          # wyjęty pendrive: ekran znika sam
    w.join(20)
    dane = dict(x.split('=', 1) for x in wynik.read_text().splitlines()) if wynik.exists() else {}
    ok(f'{nazwa}: w radiu nic się nie zmieniło, ekran zniknął po wyjęciu', przed == po and not w.is_alive() and not r.jest('restart') and not r.jest('galka'), f'{set(przed.items()) ^ set(po.items())} {w.is_alive()}')
    ok(f'{nazwa}: nie ma kopii pamięci radia', not list(r.P.rglob('fs0*')) and not (r.P / 'CICVER').exists())
    return dane


def ma(nazwa, d, **pola): ok(f'{nazwa}: {pola}', all(d.get(k) == v for k, v in pola.items()) and d.get('koniec') == 'tak', d)


NAZWA = b'B1107-501-1123L Build 32'
d = jedz('zgodne'); ma('zgodne', d, carplay='zgodne', android='zgodne', remote_hmi='tak', dsp='2363004', powod=''); ok('odczytana wersja HmiMain', 'B1107-501-1123L Build 32' in d.get('build', ''), d)
ma('starsze', jedz('starsze', '2356132-20100420', [(NAZWA, b'B1009-500-1019C Build 91')]), carplay='zalecana', android='zalecana')
ma('kodowanie', jedz('kodowanie', kod='vNICHT_AKTIV'), carplay='zgodne', remote_hmi='nie')
ma('nieznany DSP', jedz('dsp', 'nieznany'), carplay='niezgodne', android='niezgodne', powod='dsp')
ma('brak dspload', jedz('bez-dspload', zostaw_dsp=False), carplay='nieustalone', powod='dsp_odczyt')
ma('brak programu BMW', jedz('bez-hmi', hmi=False), carplay='nieustalone', powod='brak_hmi')
P = b'libAppFramework.A.so'
# inny kod programu BMW: zamiana jednej instrukcji odcisku psuje dopasowanie do każdego profilu
_run = subprocess.run
def run_psuj(a, *x, **k):
    w = _run(a, *x, **k)
    if str(a[0]).endswith('/pamiec'):
        h = (Z / 'silnik/cpl/src/plugin/iba_firmware.h').read_text(); adres = int(re.search(r'kIbaAnchors\[\]=\{\s*\{(0x[0-9a-f]+)', h)[1], 16)
        with open(a[1], 'r+b') as f: f.seek(adres); f.write(b'\xff' * 32)
    return w
subprocess.run = run_psuj
ma('nieznana wersja', jedz('niezgodne'), carplay='niezgodne', android='niezgodne', powod='wersja', profil='')
ma('bez obsługi wtyczek', jedz('stare', podmien=[(P, b'libInnyFramework.so')]), carplay='niezgodne', powod='aktualizacja')
print('BŁĘDY: %d' % zle if zle else 'Wszystko dobrze'); sys.exit(zle != 0)
