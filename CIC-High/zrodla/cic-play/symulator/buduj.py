#!/usr/bin/env python3
"""Symulator strony CarPlay i instalatora w jednym pliku HTML. ZIG=/sciezka/zig python3 buduj.py KATALOG_VOLBAR KATALOG_CIC WYJSCIE.html"""
import base64, os, pathlib, re, subprocess, sys, tempfile
D = pathlib.Path(__file__).resolve().parent; K = D.parent.parent / 'ekran-instalatora-kafelki'; Z = os.environ.get('ZIG', 'zig')
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); env = dict(os.environ, ZIG=Z)
    subprocess.run([sys.executable, K / 'symulator/buduj.py', t / 'i.html'], check=True, env=env); inst = re.search(r'const B="([^"]+)"', (t / 'i.html').read_text())[1]
    (t / 'semaphore.h').write_text('')
    subprocess.run([Z, 'cc', '-target', 'wasm32-wasi', '-mexec-model=reactor', '-O2', '-s', '-w', '-I', t, '-I', sys.argv[1], '-I', sys.argv[2], D / 'radio.c', '-o', t / 'r.wasm'], check=True)
    radio = base64.b64encode((t / 'r.wasm').read_bytes()).decode()
h = (D / 'okno.html').read_text().replace('@RADIO@', radio).replace('@INST@', inst); pathlib.Path(sys.argv[3]).write_text(h); print(len(h), 'bajtow')
