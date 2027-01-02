#!/usr/bin/env python3
"""CIC Play (tylko radio CIC High): jedno polecenie buduje wszystko, sprawdza i sklada paczke na pendrive.

  python3 buduj.py WYJSCIE [--bez-testow | --szybko] [--bez-silnika] [--trzecie KATALOG]

Potrzebne: Python 3.9+ z PIL, gcc, g++, mksh, ksh93, qemu-user, gcc-sh4-linux-gnu, node z playwright, zig (ZIG=...)
i kompilator QNX6_SH4 (domyslnie /opt/qnx6-sh4, https://github.com/ubis/qnx6-sh4-toolchain, 13.5).
--bez-silnika: CarPlay (folder CPL) bez zmian z gotowej paczki, buduje sie tylko ekran instalatora. Bez prob paska glosnosci.
Android Auto (folder AAP) to programy autora, wydanie 1.1.3, z android-auto/AAPlugin-1.1.3.zip. Certyfikatu nie ma i nie moze byc.
--trzecie: gotowe mbedtls, faad2, lwip, monocypher; bez tego sa pobierane z GitHuba w ustalonych wersjach.
Silnik: wydanie autorow 2026.12.19 (commit bc395d9) i zmiany z zmiany/. dspload, cicaalive, auxsrc, dekodery h264blob*.bin i ICONS sa z gotowej paczki (te
pierwsze z tego samego wydania, musza do siebie pasowac): ich kompilatory nie sa dostepne."""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, zipfile
D = pathlib.Path(__file__).resolve().parent; PL = D.parent; EKRAN = PL / 'ekran-instalatora-kafelki'; INST = PL / 'instalator-cic'
GOTOWA = PL.parent / 'CIC-Play-pendrive.zip'      # stad: dekodery, ikony, ustawienia, licencje i stare instalatory autorow
WERSJA = '2027.01.01-1-CIC'; ANDROID = PL / 'android-auto/AAPlugin-1.1.3.zip'
KLUCZ = re.compile(rb'-----BEGIN [A-Z ]*(PRIVATE KEY|CERTIFICATE)-----\s+[A-Za-z0-9+/]{40}')
TRZECIE = {'aa/third_party/mbedtls': ('Mbed-TLS/mbedtls', '068ff080b369adfac81509f9b57b2afabaf82dc5'), 'cpl/third_party/faad2': ('knik0/faad2', 'e8e76f0a44db45aed773a3f62fe35a63c867a738'),
           'cpl/third_party/lwip': ('lwip-tcpip/lwip', '77dcd25a72509eb83f72b033d219b1d40cd8eb95'), 'cpl/third_party/monocypher': ('LoupVaillant/Monocypher', '0d85f98c9d9b0227e42cf795cb527dff372b40a4')}
def run(*a, **k): print('+', ' '.join(str(x) for x in a)[:150], flush=True); return subprocess.run([str(x) for x in a], check=True, **k)

def zrodla(S, trzecie, silnik):
    """silnik/ to kod autorow juz z naszymi zmianami (te zmiany osobno: zmiany/*.patch) i z plikami z kod/."""
    if S.exists(): shutil.rmtree(S)
    shutil.copytree(PL / 'silnik', S)
    for cel, (repo, wer) in TRZECIE.items() if silnik else ():
        c = S / cel
        if c.exists(): shutil.rmtree(c)
        if trzecie: shutil.copytree(pathlib.Path(trzecie) / c.name, c, ignore=shutil.ignore_patterns('.git')); continue
        run('git', 'init', '-q', c); run('git', '-C', c, 'fetch', '-q', '--depth', '1', f'https://github.com/{repo}', wer); run('git', '-C', c, 'checkout', '-q', 'FETCH_HEAD')
        if cel.endswith('mbedtls'): run('git', '-C', c, 'submodule', 'update', '-q', '--init', '--depth', '1')

def radio(S, O, silnik):
    env = dict(os.environ, QNX6_SH4=os.environ.get('QNX6_SH4', '/opt/qnx6-sh4'), ICONS_DIR=str(O / 'baza/ICONS'), PYTHONDONTWRITEBYTECODE='1')
    if silnik:
      with open(O / 'budowanie.log', 'w') as f: run(sys.executable, 'cpl/tools/build.py', '--no-blob', '--out', O / 'cpl', cwd=S, env=env, stdout=f, stderr=subprocess.STDOUT)
    run(sys.executable, EKRAN / 'buduj.py', S, O / 'inst', WERSJA)

def testy(S, O, szybko, silnik):
    T = O / 'test'; shutil.rmtree(T, ignore_errors=True); (T / 'inc').mkdir(parents=True); K = O / 'zrzuty'; K.mkdir(exist_ok=True)
    (T / 'inc/cpl_paths.h').write_text((S / 'cpl/src/cic/cpl_paths.h').read_text().replace('/mnt/hbdebug/cpl', '/tmp/cictest'))
    fl = (D / 'test/flagi').read_text().split(); inc = ['-I', T / 'inc', '-I', D / 'test'] + sum((['-I', S / 'cpl/src' / x] for x in ('plugin', 'cic', '.')), [])
    for n in ('test_powrot', 'test_przycisk', 'test_autostart', 'test_przelacz'): run('g++', '-g', '-fsanitize=address', *fl, *inc, D / f'test/{n}.cpp', '-o', T / n, '-lpthread', '-ldl'); run(T / n, env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'))
    B = S / 'cpl/src/bt'; pathlib.Path('/tmp/cictest-bt').mkdir(exist_ok=True)      # prawdziwy bt_stack.c, udawany Bluetooth
    run('gcc', '-g', '-w', '-std=gnu99', '-fsanitize=address', '-I', S / 'cpl/src', '-I', S / 'cpl/src/common', '-I', B, D / 'test/test_bt_wybor.c', *(B / f'{x}.c' for x in ('bt_l2cap', 'bt_rfcomm', 'bt_sdp', 'bt_rtl_fw')), S / 'cpl/src/common/cp_log.c', '-o', T / 'bt', '-lpthread')
    run(T / 'bt', env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'), stderr=subprocess.DEVNULL)
    run(sys.executable, EKRAN / 'test/zrzuty.py', K, stdout=subprocess.DEVNULL)
    E = T / 'emu'; run('bash', D / 'emulator/buduj.sh', S, E); u = O / 'cpl/usb/CPL'
    run(sys.executable, D / 'emulator/galka.py', E / 'sys', E / 'pamiec', O / 'inst/instmenu', K)
    if silnik: run(sys.executable, D / 'emulator/pasek.py', E / 'sys', E / 'pamiec', u / 'volbar', K)
    run(sys.executable, D / 'emulator/calosc.py', E / 'sys', E / 'pamiec', O / 'inst/instmenu', K)
    run('node', D / 'symulator/test.js', O / 'CIC-symulator.html', K)
    if not szybko: run(sys.executable, INST / 'test/testuj.py')      # ok. 20 minut: przerwanie i brak miejsca przy kazdej operacji

def symulator(S, O): run(sys.executable, D / 'symulator/buduj.py', S / 'cpl/src/volbar', S / 'cpl/src/cic', O / 'CIC-symulator.html')

def paczka(S, O):
    P = O / 'pendrive'; shutil.rmtree(P, ignore_errors=True); shutil.copytree(O / 'baza', P); u = O / 'cpl/usb'
    for z in (O / 'cpl/usb').rglob('*'):                         # nowe pliki; ustawienia i ikony zostaja z dotychczasowej paczki
        r = z.relative_to(u)
        if z.is_file() and r.parts[0] in ('CPL', 'copie_scr.sh') and z.name not in ('dspload', 'cicaalive', 'auxsrc'):   # te trzy bez zmian: pliki autorow z wydania 2026.12.19
            (P / r).parent.mkdir(exist_ok=True); shutil.copy(z, P / r)
    zipfile.ZipFile(ANDROID).extractall(P); (P / 'AAP/aapsplash').unlink()    # obraz startowy starego instalatora, niepotrzebny
    (P / 'SKLADNIKI.json').write_text(json.dumps({'carplay': ['CPL/'], 'android': ['AAP/']}) + '\n')      # dla programu na komputer
    for n in ('start.sh', 'wspolne.sh', 'cpl.sh', 'aa.sh', 'uninstall.sh'): shutil.copy(INST / 'skrypty' / n, P / 'INSTMENU' / n)
    shutil.copy(O / 'inst/instmenu', P / 'INSTMENU/instmenu'); (P / 'VERSION').write_text(WERSJA + '\n')
    shutil.copy(EKRAN / 'LICENSE.md', P / 'INSTMENU-LICENSE.md'); shutil.copy(EKRAN / 'NOTICE.md', P / 'INSTMENU-NOTICE.md'); shutil.copy(EKRAN / 'ekran/CZCIONKA-OFL.txt', P / 'INSTMENU-CZCIONKA-OFL.txt')
    w = P / 'WYLACZNIKI'; w.mkdir(exist_ok=True)
    for n in ('start.off', 'przycisk.off', 'volbar.off'): (w / n).write_bytes(b'1\n')
    for n in ('INSTRUKCJA.txt', 'ZMIANY-SKUPEK02.txt'): (P / n).write_bytes((D / 'paczka' / n).read_text().replace('\n', '\r\n').encode('utf-8-sig'))
    f = sorted(x for x in P.rglob('*') if x.is_file() and x.relative_to(P).parts[0] in ('CPL', 'INSTMENU') and x.name != 'LISTA.TXT')
    (P / 'CPL/LISTA.TXT').write_text(''.join(f'{x.stat().st_size} {x.relative_to(P)}\n' for x in f))
    (P / 'AAP/LISTA.TXT').write_text(''.join(f'{x.stat().st_size} {x.relative_to(P)}\n' for x in sorted((P / 'AAP').rglob('*')) if x.is_file() and x.name != 'LISTA.TXT'))
    for x in P.rglob('*'):
        if x.is_file() and KLUCZ.search(x.read_bytes()): raise SystemExit(f'{x}: certyfikat albo klucz nie moze byc w paczce')
        if x.name.upper() in ('AAHU.CRT', 'AAHU.KEY', 'HU.CRT', 'HU.KEY', 'MFI', 'FS0.IMG', 'UPD12345.BIN') or x.suffix in ('.pk8', '.p7b'): raise SystemExit(f'{x} nie moze byc w paczce')
        if x.suffix == '.sh' and x.name != 'copie_scr.sh' and b'\r' in x.read_bytes(): raise SystemExit(f'{x}: konce wierszy z Windowsa')
    z = O / 'CIC-Play-pendrive.zip'; z.unlink(missing_ok=True)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as q:
        for x in sorted(P.rglob('*')):
            if x.is_file(): i = zipfile.ZipInfo(str(x.relative_to(P)), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; q.writestr(i, x.read_bytes())
    n = len(zipfile.ZipFile(z).namelist()); print(f'{z}\n{n} plikow, SHA-256 {hashlib.sha256(z.read_bytes()).hexdigest()}')

def main():
    a = argparse.ArgumentParser(); a.add_argument('wyjscie', type=pathlib.Path); a.add_argument('--bez-testow', action='store_true'); a.add_argument('--szybko', action='store_true'); a.add_argument('--bez-silnika', action='store_true'); a.add_argument('--trzecie'); a = a.parse_args()
    O = a.wyjscie.resolve(); O.mkdir(parents=True, exist_ok=True); S = O / 'kod'
    shutil.rmtree(O / 'baza', ignore_errors=True); zipfile.ZipFile(GOTOWA).extractall(O / 'baza')
    silnik = not a.bez_silnika; zrodla(S, a.trzecie, silnik); radio(S, O, silnik); symulator(S, O)
    if not a.bez_testow: testy(S, O, a.szybko, silnik)
    paczka(S, O)
main()
