#!/usr/bin/env python3
"""Buduje symulator do przegladarki. ZIG=/sciezka/zig python3 buduj.py WYJSCIE.html (zig: pip install ziglang)"""
import base64, os, pathlib, subprocess, sys, tempfile
D = pathlib.Path(__file__).resolve().parent; s = (D.parent / 'silnik/instmenu.c').read_text()
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); (t / 'bg.h').write_text(s[s.index('/* See NOTICE */'):s.index('#include "../ekran/ekran.h"')])
    subprocess.run([os.environ.get('ZIG', 'zig'), 'cc', '-target', 'wasm32-wasi', '-mexec-model=reactor', '-O2', '-s', '-I', t, D / 'symulator.c', '-o', t / 's.wasm'], check=True)
    w = (t / 's.wasm').read_bytes()
pathlib.Path(sys.argv[1]).write_text((D / 'strona.html').read_text().replace('@WASM@', base64.b64encode(w).decode())); print(len(w), 'bajtow wasm')
