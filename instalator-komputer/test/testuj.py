#!/usr/bin/env python3
"""Próby instalatora BMW CarPlay na udawanym radiu i udawanym pendrivie. Nic nie trafia do auta.

  sudo python3 test/testuj.py PROGRAM CIC-Play-pendrive.zip NBT-Play-TEST-210.zip      (Linux, openssh-server)

Radio NBT udaje prawdziwy OpenSSH ustawiony na algorytmy z OpenSSH 5.2. Wzorcem jest stary instalator w Pythonie
z paczki NBT Play: nowy musi dać te same pliki, te same nazwy wersji i tak samo zatrzeć dane w logach.
"""
import base64, hashlib, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tarfile, tempfile, threading, time, traceback, urllib.error, urllib.request, zipfile
from pathlib import Path

PROGRAM, CIC, NBT = (Path(p).resolve() for p in sys.argv[1:4])
T = Path(tempfile.mkdtemp(prefix='bmwtest'))
HASLO, KTO = 'proba-123', 'radio%d' % os.getpid()
wyniki = []


def ok(nazwa, warunek, info=''):
    wyniki.append(bool(warunek))
    print(('OK   ' if warunek else 'BŁĄD ') + nazwa, '' if warunek else str(info)[:1500], flush=True)


def wolny():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


# --- wzorzec: stary instalator
with zipfile.ZipFile(NBT) as z:
    z.extractall(T / 'stary', [n for n in z.namelist() if '/program/' in n])
STARY = next((T / 'stary').iterdir()) / 'program'
opis = importlib.util.spec_from_file_location('stary', STARY / 'instalator.py')
stary = importlib.util.module_from_spec(opis); opis.loader.exec_module(stary)
wzor = lambda teksty, ikona: stary.paczka({'teksty': teksty, 'ikona': ikona})

# --- radio
RADIO = T / 'radio'
HMI = RADIO / 'var/opt/hmi/data/rw'
RT, U = HMI / 'NbtAndroidAutoRT', HMI / 'NbtAndroidAutoUpdate'
for d in (RT / 'slot-a', RT / 'slot-b', RT / 'logs', RADIO / 'opt/mm/bin', RADIO / 'opt/mm/lib/cinemo', T / 'bin'): d.mkdir(parents=True)
(RT / 'slot').write_text('b\n')
for x, wer in (('a', '2026.12.14'), ('b', '2026.12.25.154-0d6c4616+CLEAN')):
    (RT / ('slot-%s/libNbtAndroidAutoMain.so' % x)).write_text('x'); (RT / ('slot-%s/version' % x)).write_text(wer + '\n')
SRM = RADIO / 'var/opt/sys/srm.cfg'; SRM.parent.mkdir(parents=True); SRM.write_text('<SRM-config>HU Tool</SRM-config>')
LOADER = HMI / 'Plugins/NbtAndroidAuto/libNbtAndroidAuto.so'; LOADER.parent.mkdir(parents=True); LOADER.write_bytes(b'stary loader NbtAndroidAutoUpdate')
(RADIO / 'opt/mm/bin/NmeCmdLine').write_text('x'); (RADIO / 'opt/mm/bin/NmeCmdLine').chmod(0o755)
(RADIO / 'opt/mm/lib/cinemo/cinemo_classes.xml').write_text('x')
(T / 'bin/uname').write_text('#!/bin/sh\necho QNX\n'); (T / 'bin/uname').chmod(0o755)
LOG = ('mac 00:11:22:33:44:55 fe80::1c2d:3e4f%en0\n[NAV] next road=\'Świętokrzyska é\'\nwifi: "BMW 12345" up\nBMW AB12345 x\n'
       'password=tajne psk: "abc"\nphone { name: "Jan \\"X\\" K", model: 3 }\niPhone "Jan" (17,2)\ntel:+48 600 700 800\n+48600700800\n'
       'HostID AA-BB\nserial number: F2LX\nlatitude=52.229700 lon: 21.01220\n$GPRMC,123,A\nVIN WBA3A5C50CF256551 koniec\nairplay: new identity abc, key 00ff..\n'
       "[cluster] big arrow: left, next: type 5 'Żabia'\n").encode() + bytes(range(256)) * 4
(RT / 'logs/carplay.log').write_bytes(LOG); (RT / "logs/z'cudzysłowem.log").write_text('x')

subprocess.run(['ssh-keygen', '-q', '-t', 'rsa', '-b', '2048', '-N', '', '-f', str(T / 'klucz')], check=True)
subprocess.run(['useradd', '-o', '-u', '0', '-g', '0', '-d', str(T), '-s', '/bin/sh', KTO], stderr=subprocess.DEVNULL)
subprocess.run(['chpasswd'], input=(KTO + ':' + HASLO).encode(), check=True)
os.makedirs('/run/sshd', exist_ok=True)
PSSH = wolny()
(T / 'sshd_config').write_text(f'''Port {PSSH}
ListenAddress 127.0.0.1
HostKey {T}/klucz
HostKeyAlgorithms ssh-rsa
KexAlgorithms diffie-hellman-group-exchange-sha1,diffie-hellman-group14-sha1,diffie-hellman-group1-sha1
Ciphers aes128-ctr,aes192-ctr,aes256-ctr,aes128-cbc,3des-cbc
MACs hmac-md5,hmac-sha1
PermitRootLogin yes
PasswordAuthentication yes
UsePAM no
StrictModes no
SetEnv PATH={T}/bin:/usr/bin:/bin
''')
sshd = subprocess.Popen(['/usr/sbin/sshd', '-D', '-e', '-f', str(T / 'sshd_config')], stderr=open(T / 'sshd.log', 'w'))


class Kabel(threading.Thread):
    """Przekaźnik przed sshd. zatkaj: po tylu bajtach od komputera wstrzymuje dane. utnij: po tylu zrywa połączenie."""
    def __init__(self):
        super().__init__(daemon=True)
        self.g = socket.socket(); self.g.bind(('127.0.0.1', 0)); self.g.listen(); self.port = self.g.getsockname()[1]
        self.zatkaj = self.utnij = None; self.suma = 0
        self.start()

    def run(self):
        while True:
            a, _ = self.g.accept(); b = socket.create_connection(('127.0.0.1', PSSH)); self.suma = 0
            for x, y, licz in ((a, b, True), (b, a, False)): threading.Thread(target=self.rura, args=(x, y, licz), daemon=True).start()

    def rura(self, x, y, licz):
        try:
            while d := x.recv(65536):
                if licz: self.suma += len(d)
                while self.zatkaj is not None and self.suma > self.zatkaj: time.sleep(.05)
                if self.utnij is not None and self.suma > self.utnij: break
                y.sendall(d)
        except OSError: pass
        for s in (x, y):
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass


class Program:
    """Uruchomiony instalator. ustawienia: zmienne BMW_TEST_*."""
    def __init__(self, **ustawienia):
        plik = T / ('adres%d' % time.monotonic_ns())
        srod = dict(os.environ, BMW_TEST_ADRES=str(plik), BMW_TEST_KORZEN=str(RADIO), BMW_TEST_CISZA='4', BMW_TEST_LOGI=str(T), **{'BMW_TEST_' + k: str(v) for k, v in ustawienia.items()})
        self.p = subprocess.Popen([str(PROGRAM)], env=srod, stdout=subprocess.DEVNULL)
        for _ in range(100):
            if plik.exists() and '?k=' in plik.read_text(): break
            time.sleep(.1)
        self.adres, self.klucz = plik.read_text().split('/?k=')

    def api(self, sciezka, dane=None, klucz=None, host=None):
        r = urllib.request.Request('%s/%s' % (self.adres, sciezka), json.dumps(dane).encode() if dane is not None else None, {'X-Klucz': klucz or self.klucz})
        if host: r.add_header('Host', host)
        try:
            with urllib.request.urlopen(r, timeout=20) as o: return o.status, o.read()
        except urllib.error.HTTPError as e: return e.code, e.read()

    def zrob(self, akcja, limit=60, po=None, **d):
        kod, x = self.api('api/start', dict(d, akcja=akcja))
        if kod != 200: return dict(json.loads(x), stan='odrzucone'), []
        probki, t0 = [], time.time()
        while time.time() - t0 < limit:
            s = json.loads(self.api('api/stan')[1]); probki.append(s)
            if po: po(s)
            if s['stan'] != 'praca': return s, probki
            time.sleep(.05)
        return dict(s, blad='LIMIT CZASU PRÓBY'), probki


def proby_kabel(p, kabel):
    D = dict(host='127.0.0.1', port=kabel.port, uzytkownik=KTO, haslo=HASLO, teksty='polskie', ikona='1')
    ok('strona wymaga klucza', p.api('?k=zly', klucz='zly')[0] == 403 and p.api('api/stan', klucz='zly')[0] == 403)
    ok('strona odrzuca obcy adres', p.api('api/stan', host='zla.strona')[0] == 403)
    s, _ = p.zrob('nbt-sprawdz', **D)
    ok('odczyt wersji', s['stan'] == 'gotowe' and s['wynik']['wersje'] == {'a': '2026.12.14', 'b': '2026.12.25.154-0d6c4616+CLEAN'} and s['wynik']['wybrany'] == 'b', s)
    ok('złe hasło', p.zrob('nbt-sprawdz', **dict(D, haslo='zle'))[0]['blad'].startswith('Złe hasło do radia.'))
    ok('po angielsku', p.zrob('nbt-sprawdz', **dict(D, haslo='zle', jezyk='en'))[0]['blad'].startswith('Wrong head unit password.'))
    ok('brak radia', 'Radio nie odpowiada' in p.zrob('nbt-sprawdz', **dict(D, port=wolny()))[0]['blad'])

    (T / 'bin/uname').write_text('#!/bin/sh\necho Linux\n')
    ok('inne urządzenie niż NBT odrzucone', 'nie jest radiem NBT' in p.zrob('nbt-wgraj', **D)[0]['blad'] and not U.exists())
    (T / 'bin/uname').write_text('#!/bin/sh\necho QNX\n')

    s, _ = p.zrob('nbt-usun', **D)
    ok('stary loader i obcy srm.cfg: usuwanie zatrzymane', s['stan'] == 'blad' and 'port 31' in s['blad'] and not U.exists(), s)
    s, _ = p.zrob('nbt-wgraj', **D)
    w = s['wynik']
    ok('pytanie: zniknie A, zostaje 154', s['stan'] == 'pytanie' and w['slot'] == 'a' and w['zniknie'] == '2026.12.14' and w['zapas'].startswith('2026.12.25.154'), s)
    ok('bez zgody nic nie wgrane', not U.exists())
    ok('cudza zgoda nie wystarcza', p.zrob('nbt-wgraj', **dict(D, zgoda='b:cos:innego'))[0]['stan'] == 'pytanie')
    (RT / 'slot-b/unproven').touch()
    s, _ = p.zrob('nbt-wgraj', **D)
    ok('B niesprawdzony: zniknie B, zostaje A', s['wynik'].get('slot') == 'b' and s['wynik']['zostaje'] == 'a', s)
    (RT / 'slot-b/unproven').unlink()
    D['zgoda'] = w['zgoda']

    kabel.zatkaj = 6_000_000
    s, pr = p.zrob('nbt-wgraj', **D)
    cisza = [x for x in pr if x['cisza'] > 2]
    ok('kabel zamilkł: błąd zamiast wiecznego czekania', s['stan'] == 'blad' and 'kabel' in s['blad'], s)
    ok('kabel zamilkł: licznik ruchu stoi, więc kółko też', cisza and len({x['ruch'] for x in cisza}) == 1, len(cisza))
    kabel.zatkaj = None
    kabel.utnij = 6_000_000
    s, _ = p.zrob('nbt-wgraj', **D)
    ok('kabel wyjęty: jasny błąd', s['stan'] == 'blad' and 'kabel' in s['blad'], s)
    kabel.utnij = None
    ok('po zerwaniu brak zlecenia, stare wersje całe', not (U / 'request').exists() and (RT / 'slot-a/version').read_text() == '2026.12.14\n')

    s, pr = p.zrob('nbt-wgraj', **D)
    proc = [x['procent'] for x in pr]
    ok('wgrywanie po zerwaniu', s['stan'] == 'gotowe', s)
    ok('procent rośnie i kończy na 100', proc == sorted(proc) and proc[-1] == 100 and max(proc[:-1]) >= 90, proc)
    ok('zlecenie i slot auto', (U / 'request').read_text() == 'install auto\n')
    wz = wzor('polskie', '1')
    mam = {str(f.relative_to(U)): ('%o' % (f.stat().st_mode & 0o777), hashlib.sha256(f.read_bytes()).hexdigest()) for f in U.rglob('*') if f.is_file() and f.name != 'request'}
    ma_byc = {r: (m.lstrip('0'), hashlib.sha256(d).hexdigest()) for r, m, d in stary.silnik.staged_entries(wz, 'auto')}
    ok('w radiu dokładnie te pliki i prawa co ze starego instalatora', mam == ma_byc, set(mam.items()) ^ set(ma_byc.items()))
    ok('ta sama nazwa wersji co w starym instalatorze', s['wynik']['wersja'] == wz['version'], (s['wynik'], wz['version']))
    ok('program startowy podmieniony', {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in LOADER.parent.iterdir()} ==
       {t.rsplit('/', 1)[1]: hashlib.sha256(d).hexdigest() for t, _, d in stary.silnik.bootstrap_entries(wz)})
    ok('sloty nietknięte, brak śmieci', (RT / 'slot-b/version').read_text().startswith('2026.12.25.154') and not (RT / 'plugin.new').exists() and not (RT / 'plugin.old').exists() and not list(HMI.rglob('*.tmp')))

    (RT / 'slot').write_text('a\n'); (RT / 'slot-a/version').write_text(wz['version'] + '\n')       # jak po restarcie radia
    ok('ta sama wersja: jasny komunikat', 'Ta sama wersja' in p.zrob('nbt-wgraj', **D)[0]['blad'])
    s, _ = p.zrob('nbt-wgraj', **dict(D, ikona='2'))
    ok('drugie wgranie: pyta przed skasowaniem 154', s['stan'] == 'pytanie' and s['wynik']['zniknie'].startswith('2026.12.25.154'), s)
    s, _ = p.zrob('nbt-wgraj', po=lambda s: s['procent'] > 10 and p.api('api/przerwij', {}), **dict(D, ikona='2', zgoda=s['wynik']['zgoda']))
    ok('przerwij w trakcie', s['stan'] == 'blad' and 'Przerwane' in s['blad'] and not (U / 'request').exists(), s)

    s, _ = p.zrob('nbt-logi', **D)
    ok('logi zapisane', s['stan'] == 'gotowe', s)
    if s['stan'] == 'gotowe':
        with zipfile.ZipFile(s['wynik']['plik']) as z:
            n = str(RT / 'logs/carplay.log').lstrip('/')
            ok('dane osobowe zatarte tak samo jak w starym', z.read(n) == stary.silnik.scrub(LOG)[0] != LOG, (z.read(n)[:900], stary.silnik.scrub(LOG)[0][:900]))
            ok('dziwna nazwa pliku w logach', any('cudzys' in x for x in z.namelist()), z.namelist())
    ok('usuwanie zlecone, srm.cfg zostaje', p.zrob('nbt-usun', **D)[0]['stan'] == 'gotowe' and (U / 'request').read_text() == 'uninstall\n' and SRM.exists())
    ok('restart bez programu w radiu: jasny komunikat', 'gałkę' in p.zrob('nbt-restart', **D)[0]['blad'])
    ok('hasło nie trafia do stanu', HASLO.encode() not in p.api('api/stan')[1])
    p.api('api/zamknij', {})
    ok('zamykanie programu', p.p.wait(10) == 0)


def zawartosc(folder):
    return {str(f.relative_to(folder)): f.read_bytes() for f in Path(folder).rglob('*') if f.is_file()}


def proby_wyboru(P, cic, skladniki, klucz, cert):
    """Tylko dla paczki CIC z Android Auto: na pendrivie są pliki wybranej wtyczki i żadnej innej."""
    P.mkdir(); p = Program(PENDRIVE=P)
    b = lambda d: base64.b64encode(d).decode()
    pem = subprocess.run('openssl req -x509 -newkey rsa:2048 -nodes -subj /CN=proba -keyout %s/k -out %s/c 2>/dev/null; openssl genrsa 2048 2>/dev/null' % (T, T), shell=True, capture_output=True).stdout
    crt, key = (T / 'c').read_bytes(), (T / 'k').read_bytes()
    for wybor, bez in (('oba', ()), ('android', skladniki['carplay']), ('carplay', skladniki['android'])):
        s, _ = p.zrob('cic-pendrive', cel=str(P), wtyczki=wybor, mfiKlucz=b(klucz), mfiCertyfikat=b(cert), aaKlucz=b(key), aaCertyfikat=b(crt))
        po = {n: d for n, d in zawartosc(P).items() if not re.match(r'STARE-\d', n)}
        ma_byc = {n: d for n, d in cic.items() if n != 'SKLADNIKI.json' and not n.startswith(tuple(bez) or ('?',))}
        if wybor != 'android': ma_byc |= {'MFI/identity.pk8': klucz, 'MFI/certificate.p7b': cert}
        if wybor != 'carplay': ma_byc |= {'AAHU.CRT': crt, 'AAHU.KEY': key}
        ok('CIC, wybór ' + wybor, s['stan'] == 'gotowe' and po == ma_byc, (s['blad'], sorted(set(po) ^ set(ma_byc))))
        for n in ('MFI', 'AAHU.CRT', 'AAHU.KEY'): shutil.rmtree(P / n) if (P / n).is_dir() else (P / n).unlink(missing_ok=True)
    ok('CIC: klucz z innego certyfikatu odrzucony', 'Android Auto' in p.zrob('cic-pendrive', cel=str(P), wtyczki='android', aaKlucz=b(pem), aaCertyfikat=b(crt))[0]['blad'])
    p.p.kill()


def proby_pendrive():
    P = T / 'pendrive'; P.mkdir()
    (P / 'zdjecie.jpg').write_bytes(b'x'); (P / 'UPD12345.bin').write_bytes(b'stary plik ssh'); (P / 'copie_scr.sh').write_bytes(b'stary cic')
    (P / 'MFI').mkdir(); (P / 'MFI/identity.pk8').write_bytes(b'k'); (P / 'MFI/certificate.p7b').write_bytes(b'c'); (P / 'CPL').mkdir(); (P / 'CPL/stary.so').write_bytes(b's')
    p = Program(PENDRIVE=P)
    D = dict(cel=str(P), teksty='polskie', ikona='3')
    lista = json.loads(p.api('api/pendrivy')[1])
    ok('lista pendrive’ów: klucz MFi zauważony', lista[0]['mfi'] and lista[0]['fat32'] and lista[0]['ile'] == 5, lista)
    ok('zapis tylko na wykryty pendrive', p.zrob('cic-pendrive', cel='/etc')[0]['stan'] == 'blad' and not Path('/etc/copie_scr.sh').exists())

    s, pr = p.zrob('cic-pendrive', **D)
    with zipfile.ZipFile(CIC) as z: cic = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    android = tuple(json.loads(cic['SKLADNIKI.json'])['android']) if 'SKLADNIKI.json' in cic else ('?',)
    po = zawartosc(P)
    ok('CIC nagrany, każdy plik zgodny z paczką', s['stan'] == 'gotowe' and all(po.get(n) == d for n, d in cic.items() if n != 'SKLADNIKI.json' and not n.startswith(android)), s)
    ok('CIC: stare pliki odłożone, moje zostają', po.get('STARE-1/CPL/stary.so') == b's' and po.get('STARE-1/copie_scr.sh.BAK') == b'stary cic' and po.get('STARE-1/UPD12345.bin.BAK') == b'stary plik ssh'
       and po['zdjecie.jpg'] == b'x' and po['MFI/identity.pk8'] == b'k' and 'CPL/stary.so' not in po, sorted(po))
    ok('CIC: na pendrivie nie ma nic do NBT', not list(P.glob('UPD*')) and not list(P.glob('*.TMP')))
    proc = [x['procent'] for x in pr]
    ok('CIC: procent rośnie', proc == sorted(proc) and proc[-1] == 100, proc)

    PZ = T / 'diagnostyczny'; PZ.mkdir(); (PZ / 'ZGODNOSC.TXT').write_text('carplay=zgodne\nkoniec=tak\n'); (PZ / 'moje.txt').write_text('x')
    pz = Program(PENDRIVE=PZ)
    s, _ = pz.zrob('cic-zgodnosc-pendrive', cel=str(PZ)); z = zawartosc(PZ)
    nowe = {n for n in z if not n.startswith('STARE-1/') and n != 'moje.txt'}
    ok('pendrive diagnostyczny: tylko odczyt, bez wtyczek', s['stan'] == 'gotowe' and nowe == {'copie_scr.sh', 'INSTMENU/start.sh', 'INSTMENU/wspolne.sh', 'INSTMENU/instmenu', 'CPL/dspload', 'INSTMENU-LICENSE.md', 'INSTMENU-NOTICE.md', 'INSTMENU-CZCIONKA-OFL.txt'}
       and z['copie_scr.sh'] == cic['copie_scr.sh'] and z['CPL/dspload'] == cic['CPL/dspload'] and z['INSTMENU/start.sh'] == (Path(__file__).parent.parent / 'zgodnosc/start.sh').read_bytes(), (s, nowe))
    ok('pendrive diagnostyczny: poprzedni wynik odłożony', 'STARE-1/ZGODNOSC.TXT' in z and z['moje.txt'] == b'x' and json.loads(pz.api('api/pendrivy')[1])[0]['zgodnosc'] is None)
    (PZ / 'ZGODNOSC.TXT').write_text('program=zgodnosc-1\r\nbuild=CIC_L6 = x\r\nzle=<b>\ncarplay=zalecana\nkoniec=tak\n')
    ok('wynik z radia odczytany, obce pola pominięte', json.loads(pz.api('api/pendrivy')[1])[0]['zgodnosc'] == {'program': 'zgodnosc-1', 'build': 'CIC_L6 = x', 'carplay': 'zalecana', 'koniec': 'tak'})
    (PZ / 'ZGODNOSC.TXT').write_bytes(b'x' * 5000); ok('za duży plik wyniku pominięty', json.loads(pz.api('api/pendrivy')[1])[0]['zgodnosc'] is None)
    s, _ = pz.zrob('cic-pendrive', cel=str(PZ)); z = zawartosc(PZ)
    ok('zwykły instalator zastępuje pendrive diagnostyczny', s['stan'] == 'gotowe' and z['INSTMENU/start.sh'] == cic['INSTMENU/start.sh'] and z['INSTMENU/instmenu'] == cic['INSTMENU/instmenu'], s)
    pz.p.kill()

    klucz = subprocess.run('openssl ecparam -name prime256v1 -genkey -noout | openssl pkcs8 -topk8 -nocrypt -outform DER', shell=True, capture_output=True, check=True).stdout
    b = lambda d: base64.b64encode(d).decode(); cert = b'\x30\x82' + bytes(300)
    s, _ = p.zrob('cic-pendrive', **D, mfiKlucz=b(klucz), mfiCertyfikat=b(cert))
    ok('CIC: klucz MFi nagrany', s['stan'] == 'gotowe' and (P / 'MFI/identity.pk8').read_bytes() == klucz and (P / 'MFI/certificate.p7b').read_bytes() == cert, s)
    ok('CIC: klucz nie trafia do stanu', b(klucz).encode() not in p.api('api/stan')[1])
    ok('CIC: zły plik zamiast klucza odrzucony', 'identity.pk8' in p.zrob('cic-pendrive', **D, mfiKlucz=b(cert), mfiCertyfikat=b(cert))[0]['blad'])
    strona = urllib.request.urlopen(p.adres + '/?k=' + p.klucz).read().decode()
    if '"cicKluczMfi": true' in strona:
        s, _ = p.zrob('cic-pendrive', **D, mfiDomyslne=True)
        ok('CIC: domyślny klucz MFi nagrany', s['stan'] == 'gotowe' and (P / 'MFI/identity.pk8').stat().st_size > 32 and (P / 'MFI/certificate.p7b').stat().st_size >= 100, s)
    else:
        ok('CIC bez domyślnego MFi: odrzucony', p.zrob('cic-pendrive', **D, mfiDomyslne=True)[0]['stan'] == 'blad')

    if 'SKLADNIKI.json' in cic: proby_wyboru(P.parent / 'wybor', cic, json.loads(cic['SKLADNIKI.json']), klucz, cert)
    else: ok('CIC bez Android Auto: wybór odrzucony', p.zrob('cic-pendrive', **D, wtyczki='oba')[0]['stan'] == 'blad')

    s, _ = p.zrob('nbt-pendrive', **D)
    ok('NBT nagrany', s['stan'] == 'gotowe', s)
    nowy = (P / 'UPD12345.BIN').read_bytes()
    ma_byc = stary.silnik.build_swip_update(wzor('polskie', '3'), 'auto')
    opis = lambda x: [(m.name, m.mode, m.type, m.linkname, m.uid, m.gid, m.uname, m.gname, m.mtime, m.size, t.extractfile(m).read() if m.isreg() else b'') for t in [tarfile.open(fileobj=io.BytesIO(x))] for m in t]
    ok('NBT: plik ma tę samą zawartość i układ co ze starego instalatora', opis(nowy) == opis(ma_byc))
    ok('NBT: plik identyczny co do bajtu', nowy == ma_byc, next((i for i, (x, y) in enumerate(zip(nowy, ma_byc)) if x != y), (len(nowy), len(ma_byc))))
    ok('NBT: plik startowy CIC odłożony', not (P / 'copie_scr.sh').exists() and (P / 'STARE-3/copie_scr.sh.BAK').exists(), os.listdir(P))
    s, _ = p.zrob('nbt-pendrive', cel=str(P), usuwanie=True)
    ok('NBT: pendrive do usuwania pyta o zgodę', s['stan'] == 'pytanie' and s['wynik']['zgoda'] == 'port' and (P / 'UPD12345.BIN').read_bytes() == nowy, s)
    p.zrob('nbt-pendrive', cel=str(P), usuwanie=True, zgoda='port')
    ok('NBT: plik do usuwania identyczny ze starym', (P / 'UPD12345.BIN').read_bytes() == stary.silnik.build_swip_update(None, action='uninstall'))
    ok('nieznane polecenie odrzucone', p.zrob('format-c')[0]['stan'] == 'odrzucone')
    p.p.kill()

    P2 = T / 'exfat'; P2.mkdir(); (P2 / 'wazne.txt').write_text('x')
    p = Program(PENDRIVE=P2, FORMAT='exFAT')
    ok('zły format: nic nie nagrane', 'FAT32' in p.zrob('cic-pendrive', cel=str(P2))[0]['blad'] and os.listdir(P2) == ['wazne.txt'])
    s, _ = p.zrob('cic-pendrive', cel=str(P2), formatuj=True, zgodaFormat='inny dysk')
    ok('formatowanie bez zgody na ten dysk zatrzymane', 'ten sam pendrive' in s['blad'] and (P2 / 'wazne.txt').exists(), s)
    p.p.kill()

    # wersje przy wszystkich ustawieniach, z pominięciem dwóch już sprawdzonych
    P3 = T / 'wersje'; P3.mkdir(); p = Program(PENDRIVE=P3)
    zle = [(t, i) for t in ('polskie', 'bez-ogonkow', 'oryginalne') for i in '123'
           if p.zrob('nbt-pendrive', cel=str(P3), teksty=t, ikona=i)[0]['wynik'].get('wersja') != wzor(t, i)['version']]
    ok('nazwy wersji zgodne przy każdym wyglądzie', not zle, zle)
    p.p.kill()


try:
    time.sleep(.5)
    kabel = Kabel()
    # kabel i pendrive są od siebie niezależne, więc idą naraz
    bledy = []
    def pilnuj(proby, *a):
        try: proby(*a)
        except Exception: bledy.append(traceback.format_exc())
    watki = [threading.Thread(target=pilnuj, args=(proby_kabel, Program(), kabel)), threading.Thread(target=pilnuj, args=(proby_pendrive,))]
    for x in watki: x.start()
    for x in watki: x.join()
    if bledy: ok('próby dobiegły do końca', False, '\n'.join(bledy))
finally:
    sshd.terminate()
    subprocess.run(['pkill', '-P', str(os.getpid())], stderr=subprocess.DEVNULL)
    subprocess.run(['userdel', '-f', KTO], stderr=subprocess.DEVNULL)
    shutil.rmtree(T, ignore_errors=True)
print('%d z %d prób dobrze' % (sum(wyniki), len(wyniki)))
sys.exit(not all(wyniki))
