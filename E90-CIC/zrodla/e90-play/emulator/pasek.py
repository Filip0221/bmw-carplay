#!/usr/bin/env python3
"""Prawdziwy pasek glosnosci (volbar autorow, SH4) w qemu-sh4: python3 pasek.py SYSROOT PAMIEC VOLBAR KATALOG"""
import pathlib, struct, sys, time
import galka
from galka import Radio, ok
APP = 0x0a205000
def nowe():
    r = Radio(sys.argv[1], sys.argv[2]); r.pamiec(APP, '<I', 0x1234); r.pamiec(APP + 60, '<I', 5); return r
class Shm:
    def __init__(s, r, n, rozmiar): s.f = r.R / f'shm{n}'; s.f.write_bytes(bytes(rozmiar))
    def pisz(s, a, b):
        with open(s.f, 'r+b') as f: f.seek(a); f.write(b)
def main():
    pasek, kat = sys.argv[3], pathlib.Path(sys.argv[4]); kat.mkdir(parents=True, exist_ok=True)
    obraz = lambda: (r.R / 'ekran.raw').read_bytes(); tlo = lambda: obraz() == b'\x40\x40\x40\0' * (1280 * 480)
    r = nowe(); m = Shm(r, 'cpl_volbar', 64); m.pisz(0, struct.pack('<I', 0x31424c56)); m.pisz(32, struct.pack('<3I', 1234, APP, 0x1234)); r.start(pasek); time.sleep(1)
    def glos(i, ile): m.pisz(16, struct.pack('<2i', ile, 40)); m.pisz(12, struct.pack('<I', i)); time.sleep(.9)
    glos(1, 22); ok('pasek glosnosci sie pokazuje', (r.R / 'ekran.raw').exists() and not tlo(), r); r.zrzut(kat / 'emu-7-pasek.png'); a = obraz(); glos(2, 0); ok('wyciszenie zmienia pasek', obraz() != a and not tlo())
    time.sleep(4); ok('pasek sam znika', tlo()); r.pamiec(APP + 60, '<I', 11); glos(3, 10); ok('przy kamerze paska nie ma', tlo())
    m.pisz(28, struct.pack('<i', 1)); ok('konczy sie na zadanie', r.czekaj(lambda: r.p.poll() is not None), r)
    print(f'BLEDY: {galka.zle}' if galka.zle else 'Wszystko dobrze (0 bledow)'); return galka.zle != 0
sys.exit(main())
