#!/usr/bin/env python3
"""Składa instalator NBT Play i symulator.

  python3 buduj.py ORYGINAL.zip WYJSCIE [--windows]
ORYGINAL.zip: NBT-AndroidAuto-Installer-WERSJA-python.zip z wydań valinet/nbt-aacp, jedna z listy WERSJE.
--windows dokłada Pythona i paramiko dla Windows (nuget.org i pypi.org), żeby nic nie trzeba było instalować."""
import base64
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU / 'teksty'))
import polski  # noqa: E402

# suma SHA-256 oryginału: (folder i nazwa paczki, wersja, testowa, usuwanie kasuje też cudzy srm.cfg od SSH na porcie 31)
WERSJE = {
    'f8a397a5ad32abea1086c9c0bcce84035cc0093f1bfc6d5bfe4f18593c0bb464': ('NBT-Play', '2026.12.25.154-0d6c4616', False, True),
    '203e59590b0b54a66ce77678cc7caea8aa68f779cd2cfcd22f9df94665badd16': ('NBT-Play-TEST-198', '2026.12.29.198-cc85eb36', True, False),
    'e7e4e8ead4379af953008da47134bb46de68a7cbf5df01437cee216b81d8ea69': ('NBT-Play-TEST-210', '2026.12.30.210-8335a3a7', True, False),
}
PYTHON = '3.12.10'
# odblokowanie SSH z kluczami dostępu BMW: NBT Play go nie używa, silnik działa bez niego
POMIJANE = {'requirements.txt', 'nbt_ssh_unlock.py', 'NOTICE.md'}


def ekran(klucz, wersja):
    ikony = ['data:image/png;base64,' + base64.b64encode((TU / 'ikony' / ('ikona-%d.png' % i)).read_bytes()).decode()
             for i in (1, 2, 3)]
    h = (TU / 'instalator/ekran.html').read_text(encoding='utf-8')
    for znak, dane in (('/*IKONY*/', ikony), ('/*WERSJA*/', wersja), ('/*TEKSTY*/', [[a, b] for a, b in polski.PL.items()])):
        assert h.count(znak) == 1
        h = h.replace(znak, json.dumps(dane, ensure_ascii=False).replace('</', '<\\/'))
    # Inter (OFL 1.1): ta sama czcionka co w CIC Play, podzbiór liter, w samej stronie, bez internetu
    fonty = ''.join('@font-face{font-family:InterPlay;font-weight:%d;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (
        waga, base64.b64encode((TU / 'instalator/czcionka' / ('Inter-%s.woff2' % n)).read_bytes()).decode())
        for waga, n in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold')))
    assert h.count('/*CZCIONKA*/') == 1
    h = h.replace('/*CZCIONKA*/', fonty)
    return h if klucz else h.replace('/*KLUCZ*/', 'null')


def main():
    oryginal, wyj = Path(sys.argv[1]), Path(sys.argv[2])
    znana = WERSJE.get(hashlib.sha256(oryginal.read_bytes()).hexdigest())
    if not znana:
        sys.exit('To nie jest żadna ze sprawdzonych paczek autorów.')
    nazwa, pelna, testowa, ssh = znana
    wersja = {'wersja': pelna.split('-')[0], 'testowa': testowa, 'ssh': ssh}
    cel = wyj / nazwa
    if cel.exists():
        shutil.rmtree(cel)
    p = cel / 'program'
    (p / 'silnik').mkdir(parents=True)
    with zipfile.ZipFile(oryginal) as z:
        for i in z.infolist():
            rel = i.filename.split('/', 1)[1]
            if rel and not i.is_dir() and rel not in POMIJANE:
                if '..' in Path(rel).parts:
                    sys.exit('Zła ścieżka w paczce')
                (p / 'silnik' / rel).parent.mkdir(parents=True, exist_ok=True)
                (p / 'silnik' / rel).write_bytes(z.read(i))
    # paczka autorów ma domyślnie ikonę ze znakiem BMW; tu zastępuje ją własna, znak towarowy nie idzie dalej
    ladunek = p / 'silnik/payload'
    ikona = (TU / 'ikony/ikona-1.png').read_bytes()
    (ladunek / 'rt/carplay.oem-icon.png').write_bytes(ikona)
    m = json.loads((ladunek / 'manifest.json').read_text(encoding='utf-8'))
    wpis, = [f for f in m['files'] if f.get('source') == 'rt/carplay.oem-icon.png']
    wpis['size'], wpis['sha256'] = len(ikona), hashlib.sha256(ikona).hexdigest()
    (ladunek / 'manifest.json').write_text(json.dumps(m, indent=2) + '\n', encoding='utf-8')
    shutil.copy(TU / 'instalator/instalator.py', p)
    shutil.copy(TU / 'teksty/polski.py', p)
    (p / 'ekran.html').write_text(ekran(True, wersja), encoding='utf-8')
    (p / 'ikony').mkdir()
    for i in (1, 2, 3):
        shutil.copy(TU / 'ikony' / ('ikona-%d.png' % i), p / 'ikony')
    for f in (TU / 'paczka').iterdir():
        shutil.copy(f, cel)
    opis = (cel / 'CZYTAJ.txt').read_text(encoding='utf-8').replace('@WERSJA@', pelna)
    (cel / 'CZYTAJ.txt').write_text(opis.replace('@TEST@', 'WERSJA TESTOWA SILNIKA. ' if testowa else ''), encoding='utf-8')
    (cel / 'URUCHOM-Mac.command').chmod(0o755)
    (wyj / (nazwa + '-symulator.html')).write_text(ekran(False, wersja), encoding='utf-8')
    if '--windows' in sys.argv:
        tmp = wyj / 'tmp'
        tmp.mkdir(exist_ok=True)
        nupkg = tmp / 'python.zip'
        if not nupkg.exists():
            urllib.request.urlretrieve('https://api.nuget.org/v3-flatcontainer/python/%s/python.%s.nupkg' % (PYTHON, PYTHON), nupkg)
        with zipfile.ZipFile(nupkg) as z:
            for i in z.infolist():
                f = i.filename
                if f.startswith('tools/') and not i.is_dir() and not any(x in f for x in (
                        '/site-packages/', '/ensurepip/', '/test/', '/idlelib/', '/tkinter/', '/include/', '/libs/', '/turtledemo/', 'tcl', '/lib2to3/')):
                    d = cel / 'python' / f[6:]
                    d.parent.mkdir(parents=True, exist_ok=True)
                    d.write_bytes(z.read(i))
        subprocess.run([sys.executable, '-m', 'pip', 'download', '-q', '--only-binary=:all:', '--platform', 'win_amd64',
                        '--python-version', '3.12', '-d', str(tmp / 'w'), 'paramiko==3.5.1', 'cryptography==44.0.3'], check=True)
        for w in (tmp / 'w').glob('*.whl'):
            with zipfile.ZipFile(w) as z:
                z.extractall(cel / 'python/Lib/site-packages')
    print('Gotowe:', cel)


main()
