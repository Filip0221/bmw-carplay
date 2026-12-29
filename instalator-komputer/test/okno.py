#!/usr/bin/env python3
"""Próba własnego okna na prawdziwym Macu: python3 okno.py "BMW CarPlay.app" zdjecie.png"""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path

program = Path(sys.argv[1]).resolve() / 'Contents/MacOS/BMW-CarPlay'
zdjecie = sys.argv[2]
T = Path(tempfile.mkdtemp()); pen = T / 'pen'; pen.mkdir()
plik = T / 'wlasny-plik.pem'           # świeży certyfikat tylko do tej próby, razem z kluczem w jednym pliku
subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=proba', '-keyout', str(T / 'k'), '-out', str(T / 'c')], check=True, capture_output=True)
plik.write_bytes((T / 'c').read_bytes() + (T / 'k').read_bytes())

# To, co zrobiłby człowiek: wybiera w oknie plik, a okno wysyła go do programu, który nagrywa pendrive.
skrypt = """
w.radio = 'cic'; plikiAa();
$('cert').onchange = async () => {
  const p = await wBase64($('cert').files[0]);
  await api('start', { akcja: 'cic-pendrive', cel: %s, wtyczki: 'android', aaCertyfikat: p, aaKlucz: p });
  poczatek();
};
$('cert').click(); 0
""" % json.dumps(str(pen))

ocr = T / 'ocr.swift'
ocr.write_text('''import Vision
import AppKit
let r = VNRecognizeTextRequest(); r.recognitionLanguages = ["pl-PL", "en-US"]
try! VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([r])
for o in r.results! { print(o.topCandidates(1)[0].string) }
''')


def otworz(**dodatkowe):
    return subprocess.Popen([str(program)], env=dict(os.environ, BMW_TEST_OKNO='1', BMW_TEST_ADRES=str(T / 'adres'), BMW_TEST_PENDRIVE=str(pen), **dodatkowe))


p = otworz(BMW_TEST_SKRYPT=skrypt, BMW_TEST_PLIK=str(plik))
for _ in range(150):
    wgrane = [q for q in pen.rglob('*') if q.is_file() and q.read_bytes() == plik.read_bytes()]
    if len(wgrane) == 2 or p.poll() is not None: break
    time.sleep(.2)
print('z okna na pendrive:', [str(q.relative_to(pen)) for q in wgrane])
time.sleep(1)
print('stan:', *[q.name for q in pen.iterdir()])
subprocess.run(['screencapture', '-x', zdjecie], check=True)
widac = subprocess.run(['swift', str(ocr), zdjecie], capture_output=True, text=True)
print('NA EKRANIE:\n' + widac.stdout + widac.stderr[-500:])
assert len(wgrane) == 2 and p.poll() is None
assert 'CIC High' in widac.stdout and 'NBT' in widac.stdout

# zamknięcie okna kończy program
z = subprocess.run(['osascript', '-e', 'tell application "System Events" to tell (first process whose unix id is %d) to click (first button of window 1 whose subrole is "AXCloseButton")' % p.pid], capture_output=True, text=True)
print('zamykam okno:', z.stdout, z.stderr)
assert p.wait(10) == 0
print('dobrze')
