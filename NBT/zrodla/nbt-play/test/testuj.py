#!/usr/bin/env python3
"""Próby instalatora na udawanym radiu: prawdziwy OpenSSH z algorytmami z czasów NBT, folder zamiast /var radia.
  sudo python3 test/testuj.py FOLDER_NBT-Play      (potrzebny openssh-server, paramiko)
"""
import hashlib, io, json, os, shutil, signal, socket, subprocess, sys, tarfile, tempfile, threading, time, urllib.error, urllib.request
from pathlib import Path

PLAY = Path(sys.argv[1]).resolve()
T = Path(tempfile.mkdtemp(prefix='nbttest'))
HASLO = 'proba-123'
KTO = 'radio%d' % os.getpid()      # osobne konto, żeby dwie próby mogły iść naraz
PELNA = json.loads((PLAY / 'program/silnik/payload/manifest.json').read_text())['version']
wyniki = []


def ok(nazwa, warunek, info=''):
    wyniki.append(bool(warunek))
    print(('OK   ' if warunek else 'BŁĄD ') + nazwa, info if not warunek else '', flush=True)


def wolny():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


# --- radio: sshd, uname mówiący QNX, drzewo folderów
RADIO = T / 'radio'
HMI = RADIO / 'var/opt/hmi/data/rw'
for d in (HMI / 'NbtAndroidAutoRT/slot-a', HMI / 'NbtAndroidAutoRT/slot-b', RADIO / 'opt/mm/bin', RADIO / 'opt/mm/lib/cinemo', T / 'bin'):
    d.mkdir(parents=True)
(HMI / 'NbtAndroidAutoRT/slot').write_text('b\n')
for x in 'ab': (HMI / ('NbtAndroidAutoRT/slot-%s/libNbtAndroidAutoMain.so' % x)).write_text('x')
SRM = RADIO / 'var/opt/sys/srm.cfg'; SRM.parent.mkdir(parents=True); SRM.write_text('<SRM-config>HU Tool</SRM-config>')
LOADER = HMI / 'Plugins/NbtAndroidAuto/libNbtAndroidAuto.so'; LOADER.parent.mkdir(parents=True); LOADER.write_bytes(b'stary loader NbtAndroidAutoUpdate')
(HMI / 'NbtAndroidAutoRT/slot-a/version').write_text('2026.12.14\n')
(HMI / 'NbtAndroidAutoRT/slot-b/version').write_text('2026.12.25.154-0d6c4616+CLEAN\n')
(RADIO / 'opt/mm/bin/NmeCmdLine').write_text('x'); (RADIO / 'opt/mm/bin/NmeCmdLine').chmod(0o755)
(RADIO / 'opt/mm/lib/cinemo/cinemo_classes.xml').write_text('x')
(T / 'bin/uname').write_text('#!/bin/sh\necho QNX\n'); (T / 'bin/uname').chmod(0o755)
subprocess.run(['ssh-keygen', '-q', '-t', 'rsa', '-b', '2048', '-N', '', '-f', str(T / 'klucz')], check=True)
subprocess.run(['useradd', '-o', '-u', '0', '-g', '0', '-d', str(T), '-s', '/bin/sh', KTO], stderr=subprocess.DEVNULL)
subprocess.run(['chpasswd'], input=(KTO + ':' + HASLO).encode(), check=True)
os.makedirs('/run/sshd', exist_ok=True)
PSSH = wolny()
(T / 'sshd_config').write_text(f'''Port {PSSH}
ListenAddress 127.0.0.1
HostKey {T}/klucz
HostKeyAlgorithms ssh-rsa
KexAlgorithms diffie-hellman-group14-sha1
Ciphers aes128-ctr
MACs hmac-sha1
PermitRootLogin yes
PasswordAuthentication yes
UsePAM no
StrictModes no
SetEnv PATH={T}/bin:/usr/bin:/bin
''')
sshd = subprocess.Popen(['/usr/sbin/sshd', '-D', '-e', '-f', str(T / 'sshd_config')], stderr=open(T / 'sshd.log', 'w'))


class Kabel(threading.Thread):
    """Przekaźnik przed sshd. zatkaj: po tylu bajtach od komputera wstrzymuje dane, jak odłączony kabel."""
    def __init__(self):
        super().__init__(daemon=True)
        self.g = socket.socket(); self.g.bind(('127.0.0.1', 0)); self.g.listen(); self.port = self.g.getsockname()[1]
        self.zatkaj, self.suma = None, 0
        self.start()

    def run(self):
        while True:
            a, _ = self.g.accept(); b = socket.create_connection(('127.0.0.1', PSSH)); self.suma = 0
            for x, y, licz in ((a, b, True), (b, a, False)):
                threading.Thread(target=self.rura, args=(x, y, licz), daemon=True).start()

    def rura(self, x, y, licz):
        try:
            while True:
                d = x.recv(65536)
                if not d: break
                if licz: self.suma += len(d)
                while self.zatkaj is not None and self.suma > self.zatkaj: time.sleep(.05)
                y.sendall(d)
            y.shutdown(socket.SHUT_WR)
        except OSError:
            pass


kabel = Kabel()
PENDRIVE = T / 'pendrive'; PENDRIVE.mkdir(); (PENDRIVE / 'UPD12345.bin').write_bytes(b'stary plik ssh'); (PENDRIVE / 'zdjecie.jpg').write_bytes(b'x')
PORT = wolny()
env = dict(os.environ, NBT_TEST_ROOT=str(RADIO), NBT_TEST_PENDRIVE=str(PENDRIVE), NBT_LOGI=str(T), NBT_PORT=str(PORT))
kod = (PLAY / 'program/instalator.py')
# krótsza cisza tylko w próbie, żeby nie czekać minuty
start = 'import sys,runpy;sys.argv=["i","--bez-przegladarki"];sys.path.insert(0,%r);import instalator as i;i.CISZA_MAX=6;i.main()' % str(kod.parent)
prog = subprocess.Popen([sys.executable, '-c', start], env=env, stdout=subprocess.PIPE, text=True)
for linia in prog.stdout:
    if '?k=' in linia:
        klucz = linia.strip().split('?k=')[1]; break
threading.Thread(target=prog.stdout.read, daemon=True).start()


def api(sciezka, dane=None, k=None, host=None):
    r = urllib.request.Request('http://127.0.0.1:%d/%s' % (PORT, sciezka), json.dumps(dane).encode() if dane is not None else None, {'X-Klucz': k or klucz})
    if host: r.add_header('Host', host)
    try:
        with urllib.request.urlopen(r, timeout=20) as o: return o.status, o.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def zrob(limit=90, po=None, **d):
    kodo, x = api('api/start', d)
    if kodo != 200: return json.loads(x), []
    probki, t0 = [], time.time()
    while time.time() - t0 < limit:
        s = json.loads(api('api/stan')[1]); probki.append(s)
        if po: po(s)
        if s['stan'] != 'praca': return s, probki
        time.sleep(.1)
    return dict(s, blad='LIMIT CZASU PRÓBY'), probki


try:
    time.sleep(.5)
    D = dict(host='127.0.0.1', port=kabel.port, uzytkownik=KTO, haslo=HASLO, teksty='polskie', ikona='1')
    ok('strona wymaga klucza', api('?k=zly', k='zly')[0] == 403 and api('api/stan', k='zly')[0] == 403)
    ok('strona odrzuca obcy adres', api('api/stan', host='zla.strona')[0] == 403)
    s, _ = zrob(akcja='sprawdz', **D)
    ok('odczyt wersji', s['stan'] == 'gotowe' and s['wynik']['wersje']['a'] == '2026.12.14' and s['wynik']['wybrany'] == 'b', s)
    s, _ = zrob(akcja='sprawdz', **dict(D, haslo='zle'))
    ok('złe hasło', s['blad'] == 'Złe hasło do radia.', s)
    s, _ = zrob(akcja='sprawdz', **dict(D, port=wolny()))
    ok('brak radia', 'Radio nie odpowiada' in s['blad'], s)

    Z = HMI / 'NbtAndroidAutoUpdate/request'
    s, _ = zrob(akcja='usun', **D)
    ok('stary loader i obcy srm.cfg: usuwanie zatrzymane', s['stan'] == 'blad' and 'port 31' in s['blad'] and not Z.exists(), s)
    s, _ = zrob(akcja='wgraj', **D)
    w = s['wynik']
    ok('pytanie: zniknie A, zostaje 154', s['stan'] == 'pytanie' and w['slot'] == 'a' and w['zniknie'] == '2026.12.14' and w['zapas'].startswith('2026.12.25.154'), s)
    ok('bez zgody nic nie wgrane', not (HMI / 'NbtAndroidAutoUpdate').exists())
    s, _ = zrob(akcja='wgraj', **dict(D, zgoda='b:cos:innego'))
    ok('cudza zgoda nie wystarcza', s['stan'] == 'pytanie', s)
    (HMI / 'NbtAndroidAutoRT/slot-b/unproven').touch()
    s, _ = zrob(akcja='wgraj', **D)
    ok('B uszkodzony: zniknie B, zostaje A', s['wynik'].get('slot') == 'b' and s['wynik']['zostaje'] == 'a', s)
    (HMI / 'NbtAndroidAutoRT/slot-b/unproven').unlink()
    D['zgoda'] = w['zgoda']

    # kabel odłączony w połowie wgrywania
    kabel.zatkaj = 9_000_000
    s, pr = zrob(akcja='wgraj', **D)
    cisza = [p for p in pr if p['cisza'] > 3]
    ok('odłączony kabel: błąd zamiast wiecznego czekania', s['stan'] == 'blad' and 'kabel' in s['blad'], s['blad'])
    ok('odłączony kabel: licznik ruchu stoi, więc kółko też', cisza and len({p['ruch'] for p in cisza}) == 1, len(cisza))
    ok('odłączony kabel: brak zlecenia, stara wersja zostaje', not (HMI / 'NbtAndroidAutoUpdate/request').exists())
    kabel.zatkaj = None

    s, pr = zrob(akcja='wgraj', **D)
    ok('wgrywanie po zerwaniu', s['stan'] == 'gotowe', s.get('blad'))
    p = [x['procent'] for x in pr]
    ok('procent rośnie i kończy na 100', p == sorted(p) and p[-1] == 100 and max(p[:-1]) >= 90, p)
    U = HMI / 'NbtAndroidAutoUpdate'
    ok('zlecenie i slot auto', (U / 'request').read_text() == 'install auto\n')
    wersja = (U / 'slot/version').read_text().strip()
    ok('własna nazwa wersji', wersja.startswith(PELNA.split('-')[0] + '-NBT-') and s['wynik']['wersja'] == wersja, wersja)
    oryg = json.loads((PLAY / 'program/silnik/payload/manifest.json').read_text())
    rozne, zle = set(), []
    for e in oryg['files']:
        t = e['target']
        f = (U / 'slot' / t[7:]) if t.startswith('{slot}/') else (U / 'rt' / t.split('NbtAndroidAutoRT/')[1]) if 'NbtAndroidAutoRT/' in t else \
            (HMI / 'Plugins/NbtAndroidAuto' / t.rsplit('/', 1)[1]) if '/Plugins/' in t else None
        if f is None: continue
        if not f.exists(): zle.append(t); continue
        if '%o' % (f.stat().st_mode & 0o777) != e['mode'].lstrip('0'): zle.append((t, 'prawa'))
        if hashlib.sha256(f.read_bytes()).hexdigest() != e['sha256']: rozne.add(f.name)
    ok('wszystkie pliki są, z prawami', not zle, zle)
    ok('zmienione tylko teksty i ikona', {'NbtAndroidAuto_ALL_Texts.zip', 'NbtAndroidAuto.xml'} <= rozne <= {'NbtAndroidAuto_ALL_Texts.zip', 'NbtAndroidAuto.xml', 'carplay.oem-icon.png'}, rozne)
    ok('działające sloty nietknięte', (HMI / 'NbtAndroidAutoRT/slot-b/version').read_text().startswith('2026.12.25.154-0d6c'))

    # po restarcie radia: ta sama wersja w wybranym slocie
    (HMI / 'NbtAndroidAutoRT/slot').write_text('a\n'); (HMI / 'NbtAndroidAutoRT/slot-a/version').write_text(wersja + '\n')
    s, _ = zrob(akcja='wgraj', **D)
    ok('ta sama wersja: jasny komunikat', 'Ta sama wersja' in s['blad'], s)

    def przerwij(s):
        if s['procent'] > 10: api('api/przerwij', {})
    s, _ = zrob(akcja='wgraj', **dict(D, ikona='2'))
    ok('drugie wgranie: pyta przed skasowaniem 154', s['stan'] == 'pytanie' and s['wynik']['zniknie'].startswith('2026.12.25.154'), s)
    D['zgoda'] = s['wynik']['zgoda']
    s, _ = zrob(akcja='wgraj', po=przerwij, **dict(D, ikona='2'))
    ok('przerwij w trakcie', s['stan'] == 'blad' and 'Przerwane' in s['blad'] and not (U / 'request').exists(), s)
    s, _ = zrob(akcja='logi', **D)
    ok('logi', s['stan'] == 'gotowe' and Path(s['wynik']['plik']).stat().st_size > 100, s)
    s, _ = zrob(akcja='usun', **D)
    ok('usuwanie zlecone', s['stan'] == 'gotowe' and (U / 'request').read_text() == 'uninstall\n' and SRM.exists(), s)
    s, _ = zrob(akcja='pendrive', cel=str(PENDRIVE), usuwanie=True)
    ok('pendrive do usuwania pyta o zgodę', s['stan'] == 'pytanie' and s['wynik']['zgoda'] == 'port', s)

    # pendrive
    s, pr = zrob(akcja='pendrive', cel=str(PENDRIVE), teksty='polskie', ikona='3')
    nowy = (PENDRIVE / 'UPD12345.BIN').read_bytes()
    ok('pendrive nagrany, stary plik zachowany', s['stan'] == 'gotowe' and (PENDRIVE / 'STARY1.BAK').read_bytes() == b'stary plik ssh'
       and (PENDRIVE / 'zdjecie.jpg').exists() and not (PENDRIVE / 'NBTPLAY.TMP').exists(), s)
    sys.path.insert(0, str(kod.parent)); import instalator as inst
    czysty = {'teksty': 'oryginalne', 'ikona': 'oryginalna'}
    a = tarfile.open(fileobj=io.BytesIO(nowy)); b = tarfile.open(fileobj=io.BytesIO(inst.silnik.build_swip_update(inst.paczka(czysty), 'auto')))
    opis = lambda t: [(m.name, m.mode, m.type, m.linkname, m.uid) for m in t]
    ok('układ pliku pendrive’a jak w oryginale', opis(a) == opis(b))
    ok('bez zmian wyglądu paczka jest oryginalna', inst.paczka(czysty)['version'] == PELNA)
    # lista pendrive'ów na Windowsie: silnik zmienia nazwy tych funkcji między wersjami
    from unittest import mock
    funkcja = 'usb_drives' if hasattr(inst.silnik, 'usb_drives') else 'list_drives'
    dyski = [{'root': str(T), 'label': '', 'fs': 'FAT32'}, {'root': str(T / 'brak'), 'label': 'X', 'fs': 'RAW'}]
    with mock.patch.object(inst.silnik, funkcja, lambda *a: dyski), mock.patch.object(inst.os, 'name', 'nt'):
        lista = inst.pendrivy()
    ok('lista pendrive’ów na Windowsie', [(p['nazwa'], p['fs'], p['wolne'] > 0) for p in lista] == [('bez nazwy', 'FAT32', True), ('X', 'RAW', False)], lista)
    s, _ = zrob(akcja='pendrive', cel='/etc', teksty='polskie', ikona='3')
    ok('zapis tylko na wykryty pendrive', s['stan'] == 'blad', s)
    ok('hasło nie trafia do stanu', HASLO not in json.dumps(json.loads(api('api/stan')[1])))
    api('api/menu', {}); api('api/zamknij', {})
    ok('zamykanie programu', prog.wait(10) == 0)
finally:
    prog.kill(); sshd.terminate()
    subprocess.run(['userdel', KTO], stderr=subprocess.DEVNULL); shutil.rmtree(T, ignore_errors=True)
print('%d z %d prób dobrze' % (sum(wyniki), len(wyniki)))
sys.exit(not all(wyniki))
