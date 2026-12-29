#!/usr/bin/env python3
"""Krótka próba gotowej paczki na prawdziwym Windowsie albo Macu: python3 uruchom.py BMW-CarPlay-Windows.zip"""
import base64, json, os, subprocess, sys, time, urllib.request, zipfile
from pathlib import Path

paczka = Path(sys.argv[1]).resolve()
T = Path.cwd() / 'proba'; T.mkdir()
if os.name == 'nt':
    zipfile.ZipFile(paczka).extractall(T)
    polecenie = [str(T / paczka.stem / 'BMW-CarPlay.exe')]
else:
    subprocess.run(['ditto', '-xk', str(paczka), str(T)], check=True)
    app = T / paczka.stem / 'BMW CarPlay.app'
    polecenie = [str(app / 'Contents/MacOS/BMW-CarPlay')]
    if (app / 'Contents/_CodeSignature').exists():      # podpisana wersja: Apple musi ją przepuścić mimo kwarantanny
        subprocess.run(['xattr', '-wr', 'com.apple.quarantine', '0081;00000000;Safari;', str(app)], check=True)
        for spr in (['spctl', '--assess', '--type', 'execute', '-vv'], ['xcrun', 'stapler', 'validate'], ['codesign', '--verify', '--deep', '--strict', '-v']):
            w = subprocess.run(spr + [str(app)], capture_output=True, text=True)
            print(w.stdout + w.stderr); assert w.returncode == 0, spr
            assert spr[0] != 'spctl' or 'Notarized Developer ID' in w.stderr + w.stdout


def uruchom(**ustawienia):
    adres = T / ('adres%d' % time.time_ns())
    p = subprocess.Popen(polecenie, env=dict(os.environ, BMW_TEST_ADRES=str(adres), **ustawienia))
    for _ in range(150):
        if adres.exists() and '?k=' in adres.read_text(): break
        time.sleep(.2)
    baza, klucz = adres.read_text().split('/?k=')

    def api(sciezka, dane=None):
        r = urllib.request.Request(baza + '/api/' + sciezka, json.dumps(dane).encode() if dane is not None else None, {'X-Klucz': klucz})
        return json.loads(urllib.request.urlopen(r, timeout=30).read())

    def zrob(**d):
        api('start', d)
        while (s := api('stan'))['stan'] == 'praca': time.sleep(.2)
        return s
    strona = urllib.request.urlopen(baza + '/?k=' + klucz).read().decode()
    assert 'Które radio masz w aucie?' in strona and klucz in strona
    return p, api, zrob


t = time.time()
p, api, zrob = uruchom()
print('start %.1f s, prawdziwe dyski wymienne: %s' % (time.time() - t, api('pendrivy')))
s = zrob(akcja='nbt-sprawdz', host='127.0.0.1', port='9', haslo='x')
assert 'Radio nie odpowiada' in s['blad'], s
api('zamknij', {}); assert p.wait(15) == 0

pen = T / 'pen'; pen.mkdir()
p, api, zrob = uruchom(BMW_TEST_PENDRIVE=str(pen))
subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=proba', '-keyout', str(T / 'k'), '-out', str(T / 'c')], check=True, capture_output=True)
b = lambda n: base64.b64encode((T / n).read_bytes()).decode()
for akcja in ('cic-pendrive', 'nbt-pendrive'):
    s = zrob(akcja=akcja, cel=str(pen), teksty='polskie', ikona='1', wtyczki='oba', aaCertyfikat=b('c'), aaKlucz=b('k'))
    print(akcja, s['stan'], s['blad'], s['wynik']); assert s['stan'] == 'gotowe', s
assert (pen / 'AAHU.KEY').read_bytes() == (T / 'k').read_bytes() and (pen / 'STARE-1/copie_scr.sh.BAK').exists()
assert any(pen.glob('**/AAP/LISTA.TXT')) and any(pen.glob('**/CPL/LISTA.TXT'))
assert (pen / 'UPD12345.BIN').stat().st_size > 10_000_000
api('zamknij', {}); p.wait(15)
print('dobrze')
