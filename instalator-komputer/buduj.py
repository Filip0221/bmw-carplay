#!/usr/bin/env python3
"""Buduje instalator BMW CarPlay (jeden program do CIC High i NBT).

  python3 buduj.py CIC-Play-pendrive.zip NBT-Play-TEST-210.zip WYJSCIE [--tylko-dane] [--system win-x64 ...] [--klucze FOLDER | --bez-kluczy]

Oba ZIP-y są z publicznego repo bmw-carplay. Potrzebny jest .NET SDK 10. Kolejność:
  1. dane/cic.zip, dane/nbt.zip: pliki do radia ze spisem sum SHA-256 (opcjonalnie domyślne klucze CIC z folderu klucze/)
  2. dane/ekran.html: strona z ekran/ w jednym pliku, a obok podglad.html, który działa bez programu
  3. gotowe programy dla każdego systemu w WYJSCIE
"""
import argparse
import base64
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

TU = Path(__file__).resolve().parent
DANE = TU / 'dane'
KLUCZE = TU / 'klucze'
ZGODNOSC = TU / 'zgodnosc'                 # sam odczyt wersji radia CIC: start.sh i instmenu (źródło: ekran-instalatora-kafelki)
SYSTEMY = {'win-x64': 'Windows', 'osx-arm64': 'Mac-M1-i-nowsze', 'osx-x64': 'Mac-Intel'}


def zapisz_zip(cel, pliki, spis):
    """ZIP z jednakową datą: te same pliki dają zawsze ten sam program."""
    spis['sumy'] = {n: hashlib.sha256(d).hexdigest() for n, d in sorted(pliki.items())}
    pliki = dict(pliki, **{'spis.json': json.dumps(spis, ensure_ascii=False, indent=1).encode()})
    with zipfile.ZipFile(cel, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for nazwa, dane in sorted(pliki.items()):
            z.writestr(zipfile.ZipInfo(nazwa, (2026, 1, 1, 0, 0, 0)), dane, zipfile.ZIP_DEFLATED)


def znajdz_plik(folder, *nazwy):
    """Szuka pliku bez rozróżniania wielkości liter w folderze (i podfolderze MFI dla kluczy MFi)."""
    kandydaci = [folder] + ([folder / 'MFI'] if (folder / 'MFI').is_dir() else [])
    cele = {n.lower() for n in nazwy}
    for d in kandydaci:
        for p in sorted(d.iterdir()):
            if p.is_file() and p.name.lower() in cele:
                return p
    return None


def domyslne_klucze(folder):
    """Opcjonalne domyślne klucze CIC z lokalnego folderu (poza gitem): MFi (certificate.p7b + identity.pk8) i AA (AAHU.CRT + AAHU.KEY)."""
    if not folder or not folder.is_dir():
        return {}, False, False
    wynik = {}
    mfi_cert = znajdz_plik(folder, 'certificate.p7b')
    mfi_klucz = znajdz_plik(folder, 'identity.pk8')
    if bool(mfi_cert) != bool(mfi_klucz):
        sys.exit('W folderze kluczy brakuje drugiego pliku MFi (potrzebne oba: certificate.p7b i identity.pk8): ' + str(folder))
    ma_mfi = bool(mfi_cert and mfi_klucz)
    if ma_mfi:
        c, k = mfi_cert.read_bytes(), mfi_klucz.read_bytes()
        if len(c) < 100 or c[0] != 0x30 or len(k) < 32 or k[0] != 0x30:
            sys.exit('Pliki MFi w folderze kluczy mają zły format (DER): ' + str(folder))
        wynik['domyslne/MFI/certificate.p7b'] = c
        wynik['domyslne/MFI/identity.pk8'] = k

    aa_cert = znajdz_plik(folder, 'AAHU.CRT')
    aa_klucz = znajdz_plik(folder, 'AAHU.KEY')
    if bool(aa_cert) != bool(aa_klucz):
        sys.exit('W folderze kluczy brakuje drugiego pliku Android Auto (potrzebne oba: AAHU.CRT i AAHU.KEY): ' + str(folder))
    ma_aa = bool(aa_cert and aa_klucz)
    if ma_aa:
        c, k = aa_cert.read_bytes(), aa_klucz.read_bytes()
        if b'BEGIN CERTIFICATE-----' not in c or b'PRIVATE KEY-----' not in k:
            sys.exit('Pliki Android Auto w folderze kluczy mają zły format (PEM): ' + str(folder))
        wynik['domyslne/AAHU.CRT'] = c
        wynik['domyslne/AAHU.KEY'] = k
    return wynik, ma_mfi, ma_aa


def dane_cic(paczka, folder_kluczy=None):
    with zipfile.ZipFile(paczka) as z:
        pliki = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    if 'copie_scr.sh' not in pliki or 'INSTMENU/instmenu' not in pliki:
        sys.exit('To nie jest paczka CIC Play: ' + str(paczka))
    if any(n.upper().startswith('MFI/') or n.lower().endswith(('.pk8', '.p7b')) for n in pliki):
        sys.exit('W paczce CIC jest klucz MFi. Nie wolno go dołączać do paczki źródłowej — użyj folderu klucze/.')
    if any(b'PRIVATE KEY-----' in d and n.upper().endswith(('.KEY', '.PEM', '.CRT')) for n, d in pliki.items()) or 'AAHU.KEY' in map(str.upper, pliki):
        sys.exit('W paczce CIC jest klucz Android Auto. Nie wolno go dołączać do paczki źródłowej — użyj folderu klucze/.')
    spis = {'radio': 'CIC'}
    if 'SKLADNIKI.json' in pliki:           # paczka z Android Auto: {"carplay": ["CPL/"], "android": ["AAP/"]}, początki ścieżek
        spis['skladniki'] = json.loads(pliki.pop('SKLADNIKI.json'))
        for wtyczka in ('carplay', 'android'):
            if not all(any(n.startswith(p) for n in pliki) for p in spis['skladniki'][wtyczka] or ['?']):
                sys.exit('SKLADNIKI.json nie pasuje do plików w paczce: ' + wtyczka)
    klucze, ma_mfi, ma_aa = domyslne_klucze(folder_kluczy)
    spis['domyslne'] = {'mfi': ma_mfi, 'aa': ma_aa}
    do_zip = {'pliki/' + n: d for n, d in pliki.items()}
    do_zip.update(klucze)
    # pendrive do sprawdzenia zgodności: uruchamianie i odczyt DSP z paczki, bez żadnego pliku CarPlay ani Android Auto
    for n in ('copie_scr.sh', 'INSTMENU/wspolne.sh', 'CPL/dspload', 'INSTMENU-LICENSE.md', 'INSTMENU-NOTICE.md', 'INSTMENU-CZCIONKA-OFL.txt'):
        do_zip['zgodnosc/' + n] = pliki[n]
    for n in ('start.sh', 'instmenu'):
        do_zip['zgodnosc/INSTMENU/' + n] = (ZGODNOSC / n).read_bytes()
    zapisz_zip(DANE / 'cic.zip', do_zip, spis)
    return pliki['VERSION'].decode().strip(), 'skladniki' in spis, ma_mfi, ma_aa


def dane_nbt(paczka):
    """Programy autorów bez zmian. Polskie teksty przygotowuje polski.py z paczki NBT Play, raz, przy budowaniu."""
    with zipfile.ZipFile(paczka) as z:
        glowny = z.namelist()[0].split('/')[0] + '/program/'
        if glowny + 'silnik/payload/manifest.json' not in z.namelist():
            sys.exit('To nie jest paczka NBT Play: ' + str(paczka))
        ladunek = lambda n: z.read(glowny + 'silnik/payload/' + n)
        manifest = json.loads(ladunek('manifest.json'))
        pliki = {'pliki/' + w['source']: ladunek(w['source']) for w in manifest['files']}
        for w in manifest['files']:
            if hashlib.sha256(pliki['pliki/' + w['source']]).hexdigest() != w['sha256']:
                sys.exit('Uszkodzony plik w paczce NBT: ' + w['source'])
        for i in '123':
            pliki['ikony/ikona-%s.png' % i] = z.read(glowny + 'ikony/ikona-%s.png' % i)
        (DANE / 'polski.py').write_bytes(z.read(glowny + 'polski.py'))
    opis = importlib.util.spec_from_file_location('polski', DANE / 'polski.py')
    polski = importlib.util.module_from_spec(opis)
    opis.loader.exec_module(polski)
    (DANE / 'polski.py').unlink()
    zrodlo = {w['target'].rsplit('/', 1)[1]: pliki['pliki/' + w['source']] for w in manifest['files']}
    for wariant, ogonki in (('polskie', True), ('bez-ogonkow', False)):
        pliki['teksty/%s/NbtAndroidAuto_ALL_Texts.zip' % wariant] = polski.baza_tekstow(zrodlo['NbtAndroidAuto_ALL_Texts.zip'], ogonki)
        pliki['teksty/%s/NbtAndroidAuto.xml' % wariant] = polski.opis_xml(zrodlo['NbtAndroidAuto.xml'], ogonki)
    zapisz_zip(DANE / 'nbt.zip', pliki, {'radio': 'NBT', 'wersja': manifest['version'], 'pliki': [
        {k: w[k] for k in ('source', 'target', 'mode')} for w in manifest['files']]})
    return manifest['version'].split('-')[0], {i: pliki['ikony/ikona-%s.png' % i] for i in '123'}


def licencje(cic, nbt):
    """LICENCJE.txt: licencje wszystkiego, co jest w programie, w jednym pliku."""
    czesci = [('Ten program / this program', (TU / 'licencje/PROGRAM.txt').read_text(encoding='utf-8'))]
    with zipfile.ZipFile(cic) as z:
        czesci += [('CIC: ' + n, z.read(n).decode('utf-8-sig')) for n in sorted(z.namelist())
                   if '/' not in n and ('LICEN' in n or 'NOTICE' in n or 'OFL' in n)]
    with zipfile.ZipFile(nbt) as z:
        czesci += [('NBT: ' + n.split('/')[1], z.read(n).decode('utf-8-sig')) for n in sorted(z.namelist())
                   if n.count('/') == 1 and ('LICEN' in n or 'NOTICE' in n)]
    czesci += [('.NET: ' + p.stem, p.read_text(encoding='utf-8')) for p in sorted((TU / 'licencje').glob('*-MIT.txt'))]
    czesci.append(('Windows: WebView2Loader.dll', (TU / 'licencje/WebView2-Microsoft-BSD.txt').read_text(encoding='utf-8')))
    return '\n'.join('%s\n%s\n%s\n\n%s\n' % ('=' * 100, t, '=' * 100, d.strip()) for t, d in czesci)


def ekran(wersje, ikony, z_symulatorem):
    """Jeden plik HTML: czcionka, ikony, styl i skrypt w środku, więc nic nie jest pobierane z internetu."""
    czytaj = lambda n: (TU / 'ekran' / n).read_text(encoding='utf-8')
    b64 = lambda d: base64.b64encode(d).decode()
    czcionki = ''.join('@font-face{font-family:InterPlay;font-weight:%d;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (
        waga, b64((TU / 'ekran/czcionka' / ('Inter-%s.woff2' % nazwa)).read_bytes()))
        for waga, nazwa in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold')))
    js = czytaj('ekran.js').replace('/*WERSJE*/null', json.dumps(wersje)).replace(
        '/*IKONY*/null', json.dumps({i: 'data:image/png;base64,' + b64(d) for i, d in ikony.items()}))
    return (czytaj('ekran.html').replace('/*CZCIONKI*/', czcionki).replace('/*STYL*/', czytaj('ekran.css'))
            .replace('/*SKRYPT*/', js + (czytaj('symulator.js') if z_symulatorem else '') + '\nstart();'))


def program(system, wyjscie):
    cel = wyjscie / 'tmp' / system
    subprocess.run(['dotnet', 'publish', str(TU / 'program'), '-c', 'Release', '-r', system, '-o', str(cel), '-v', 'q', '--nologo'], check=True)
    plik, = [p for p in cel.iterdir() if p.stem == 'BMW-CarPlay' and p.suffix in ('', '.exe')]
    return plik


def spakuj(system, plik, wyjscie):
    nazwa = 'BMW-CarPlay-' + SYSTEMY.get(system, system)
    folder = wyjscie / nazwa
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    shutil.copy2(DANE / 'LICENCJE.txt', folder)
    if system.startswith('osx'):            # zwykły program na Maca; podpis Apple dochodzi osobno, na Macu
        srodek = folder / 'BMW CarPlay.app/Contents'
        (srodek / 'MacOS').mkdir(parents=True)
        shutil.copy2(plik, srodek / 'MacOS' / plik.name)
        shutil.copy2(TU / 'paczka/Info.plist', srodek)
        (srodek / 'Resources').mkdir()
        shutil.copy2(TU / 'paczka/ikona.icns', srodek / 'Resources')
        shutil.copy2(TU / 'paczka/CZYTAJ-Mac.txt', folder / 'CZYTAJ.txt')
    else:
        shutil.copy2(plik, folder / plik.name)
        shutil.copy2(TU / 'paczka/CZYTAJ.txt', folder)
    with zipfile.ZipFile(wyjscie / (nazwa + '.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(p for p in folder.rglob('*') if p.is_file()):
            wpis = zipfile.ZipInfo.from_file(p, nazwa + '/' + p.relative_to(folder).as_posix())
            wpis.create_system = 3                      # prawa Uniksa, inaczej Mac nie uruchomi programu
            wpis.external_attr = (0o100755 if p.suffix in ('', '.exe') else 0o100644) << 16
            wpis.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(wpis, p.read_bytes())
    print(nazwa + '.zip', (wyjscie / (nazwa + '.zip')).stat().st_size // 1000000, 'MB')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cic'); a.add_argument('nbt'); a.add_argument('wyjscie', type=Path)
    a.add_argument('--tylko-dane', action='store_true')
    a.add_argument('--system', nargs='+', default=list(SYSTEMY))
    a.add_argument('--klucze', type=Path, default=None, help='Folder z domyślnymi kluczami CIC (domyślnie: instalator-komputer/klucze/)')
    a.add_argument('--bez-kluczy', action='store_true', help='Nie dołączaj domyślnych kluczy CIC, nawet jeśli istnieje folder klucze/')
    o = a.parse_args()
    folder_kluczy = None if o.bez_kluczy else (o.klucze if o.klucze is not None else (KLUCZE if KLUCZE.is_dir() else None))
    if o.klucze is not None and not o.klucze.is_dir():
        sys.exit('Nie ma folderu z kluczami: ' + str(o.klucze))
    shutil.rmtree(DANE, ignore_errors=True)
    DANE.mkdir()
    o.wyjscie.mkdir(parents=True, exist_ok=True)
    cic, android, ma_mfi, ma_aa = dane_cic(o.cic, folder_kluczy)
    nbt, ikony = dane_nbt(o.nbt)
    wersje = {'cic': cic, 'nbt': nbt, 'cicAndroid': android, 'cicKluczMfi': ma_mfi, 'cicKluczAa': ma_aa}
    (DANE / 'ekran.html').write_text(ekran(wersje, ikony, False), encoding='utf-8')
    (o.wyjscie / 'BMW-CarPlay-podglad.html').write_text(ekran(wersje, ikony, True), encoding='utf-8')
    (DANE / 'LICENCJE.txt').write_text(licencje(o.cic, o.nbt), encoding='utf-8')
    print('dane gotowe:', wersje)
    if not o.tylko_dane:
        for system in o.system:
            spakuj(system, program(system, o.wyjscie.resolve()), o.wyjscie)


if __name__ == '__main__':
    main()
