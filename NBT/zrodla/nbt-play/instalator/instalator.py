#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Created by Skupek02, based on the nbt-aacp engine (https://github.com/valinet/nbt-aacp)
"""NBT Play: instalator CarPlay do radia NBT. Ekran w przeglądarce, praca w tym programie.

Wszystko, co trafia do radia, przechodzi przez niezmieniony silnik autorów (silnik/nbt_aa_installer.py): jego kontrola
poleceń, odczyt zwrotny każdego pliku i zlecenie dla usługi startowej. Ten plik nie dokłada do radia żadnego własnego
skryptu. Dokłada: ekran, prawdziwy licznik ruchu, wybór tekstów i ikony, kopię pliku na pendrivie.
"""
import hashlib
import hmac
import http.server
import importlib.util
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU))
import polski  # noqa: E402

NAZWA = 'NBT Play'
CISZA_MAX = 60          # s bez żadnego bajtu w trakcie polecenia: przerywamy, zamiast wisieć na 0%
IKONA_CEL = '/var/opt/hmi/data/rw/NbtAndroidAutoRT/carplay.oem-icon.png'
IKONY = ('oryginalna', '1', '2', '3')
PORTY = (31, 22)
# loadery, które przy usuwaniu zostawiają cudzy srm.cfg (ten od HU Tool może otwierać port 31); 154 i starsze kasują każdy
LOADERY_OK = {'f2a08750a0e0b20957b37bee4cd4f7ce964a79b4e429e2159677408c688e6c5d'}     # 2026.12.29.198 i 2026.12.30.210 (ten sam plik)

_spec = importlib.util.spec_from_file_location('silnik_nbt', TU / 'silnik' / 'nbt_aa_installer.py')
silnik = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(silnik)
silnik.GERMAN = False
czytaj_oryginal = silnik.load_manifest          # sprawdza sumy SHA-256 wszystkich plików autorów


class Blad(Exception):
    """Błąd z gotowym polskim opisem dla użytkownika."""


class Przerwane(Exception):
    pass


class Pytanie(Exception):
    """Zadanie czeka na zgodę: ekran pokazuje dane, a zgoda wraca jako 'zgoda' przy następnym starcie."""

    def __init__(self, dane):
        super().__init__('Czekam na zgodę')
        self.dane = dane


# --------------------------------------------------------------------------------------------------------------------
class Praca:
    """Stan jednego zadania. ruch rośnie tylko wtedy, gdy przeszły dane albo skończył się krok: ekran kręci kółkiem
    wyłącznie na podstawie tej liczby, nigdy z zegara."""

    def __init__(self):
        self.lock = threading.Lock()
        self.stan, self.akcja, self.krok, self.blad = 'wolny', '', '', ''
        self.ruch, self.czas_ruchu = 0, time.monotonic()
        self.zrobione, self.calosc, self.log, self.wynik = 0, 0, [], {}
        self.stop = False

    def start(self, akcja):
        with self.lock:
            if self.stan == 'praca':
                raise Blad('Instalator już pracuje.')
            self.stan, self.akcja, self.krok, self.blad = 'praca', akcja, 'Zaczynam', ''
            self.zrobione, self.calosc, self.log, self.wynik, self.stop = 0, 0, [], {}, False
            self.rusz()

    def rusz(self, bajty=0):
        self.ruch += 1
        self.czas_ruchu = time.monotonic()
        self.zrobione += bajty
        if self.stop:
            raise Przerwane()

    def pisz(self, tekst):
        self.log.append('%s  %s' % (time.strftime('%H:%M:%S'), tekst))

    def etap(self, tekst):
        self.krok = tekst
        self.pisz(tekst)
        self.rusz()

    def json(self):
        if self.stan == 'gotowe':
            procent = 100
        else:
            procent = min(99, self.zrobione * 100 // self.calosc) if self.calosc else 0
        return {'stan': self.stan, 'akcja': self.akcja, 'krok': self.krok, 'blad': self.blad, 'procent': procent,
                'ruch': self.ruch, 'cisza': round(time.monotonic() - self.czas_ruchu, 1), 'liczony': bool(self.calosc),
                'log': self.log[-200:], 'wynik': self.wynik}


class Radio(silnik.Nbt):
    """Połączenie autorów, ale każdy wysłany i odebrany kawałek zgłasza ruch, a cisza ma limit."""
    praca = None
    liczy = False

    def execute(self, command, stdin, timeout, check):
        kanal = self.client.get_transport().open_session(timeout=20)
        kanal.settimeout(CISZA_MAX)
        bajty = (lambda n: self.praca.rusz(n if self.liczy else 0))
        out, err = bytearray(), bytearray()
        try:
            kanal.exec_command(command)
            widok = memoryview(stdin or b'')
            for i in range(0, len(widok), 32768):
                kawalek = widok[i:i + 32768]
                kanal.sendall(kawalek)
                bajty(len(kawalek))
            kanal.shutdown_write()
            ostatnio = time.monotonic()
            while True:
                bylo = False
                while kanal.recv_ready():
                    dane = kanal.recv(65536)
                    out.extend(dane)
                    bajty(len(dane))
                    bylo = True
                while kanal.recv_stderr_ready():
                    err.extend(kanal.recv_stderr(65536))
                    bylo = True
                # koniec dopiero przy EOF, nie przy kodzie wyjścia (uwaga autorów o OpenSSH w execute())
                if (kanal.eof_received or kanal.closed) and kanal.exit_status_ready() \
                        and not kanal.recv_ready() and not kanal.recv_stderr_ready():
                    break
                if bylo:
                    ostatnio = time.monotonic()
                elif time.monotonic() - ostatnio > CISZA_MAX or not self.client.get_transport().is_active():
                    raise Blad('Radio przestało odpowiadać. Sprawdź kabel i zapłon, potem zacznij jeszcze raz. '
                               'Niedokończona wersja nie zostanie uruchomiona.')
                if self.praca.stop:
                    raise Przerwane()
                time.sleep(0.02)
            kod = kanal.recv_exit_status()
        finally:
            kanal.close()
        if kod == -1:                            # brak kodu wyjścia: połączenie mogło właśnie zniknąć
            self.client.get_transport().join(1)
            if not self.client.get_transport().is_active():
                raise Blad('Połączenie z radiem zostało przerwane. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.')
        self.praca.rusz()
        if check and kod != 0:
            raise silnik.InstallError('Command failed (%d): %s\n%s' % (kod, command, (err or out).decode('utf-8', 'replace')))
        return kod, bytes(out), bytes(err)

    def put(self, data, target, mode):
        nazwa = target.rsplit('/', 1)[1]
        self.praca.etap('Zlecam wgranie' if nazwa == 'request' else 'Wysyłam i sprawdzam: ' + nazwa)
        self.liczy = True
        try:
            super().put(data, target, mode)
        finally:
            self.liczy = False


# --------------------------------------------------------------------------------------------------------------------
def opcje_z(dane):
    o = {'teksty': dane.get('teksty', 'polskie'), 'ikona': str(dane.get('ikona', '1'))}
    if o['teksty'] not in ('polskie', 'bez-ogonkow', 'oryginalne') or o['ikona'] not in IKONY:
        raise Blad('Nieznane ustawienie.')
    return o


def paczka(opcje):
    """Manifest autorów z podmienionymi tekstami i ikoną. Programy radia zostają bajt w bajt oryginalne.

    Inna zawartość dostaje inną nazwę wersji. Bez tego usługa startowa radia uznałaby ją za już wgraną wersję autorów
    i po cichu pominęła (aa_service.h, aa_svc_skip_redundant_install)."""
    manifest = czytaj_oryginal()
    if manifest.get('layout') != 'slots':
        raise Blad('Paczka ma nieznany układ. Pobierz instalator jeszcze raz.')
    zmienione = []
    for wpis in manifest['files']:
        nowe, nazwa = None, wpis['target'].rsplit('/', 1)[1]
        if opcje['teksty'] != 'oryginalne':
            ogonki = opcje['teksty'] == 'polskie'
            if nazwa == 'NbtAndroidAuto_ALL_Texts.zip':
                nowe = polski.baza_tekstow(wpis['data'], ogonki)
            elif nazwa == 'NbtAndroidAuto.xml':
                nowe = polski.opis_xml(wpis['data'], ogonki)
        if wpis['target'] == IKONA_CEL and opcje['ikona'] != 'oryginalna':
            nowe = (TU / 'ikony' / ('ikona-%s.png' % opcje['ikona'])).read_bytes()
        if nowe is not None:
            wpis['data'], wpis['size'], wpis['sha256'] = nowe, len(nowe), hashlib.sha256(nowe).hexdigest()
            zmienione.append(nowe)
    if zmienione:
        # nazwa silnika też się liczy: dwie paczki z tą samą ikoną, a innymi programami, to dwie różne wersje
        suma = hashlib.sha256(manifest['version'].encode() + b''.join(hashlib.sha256(z).digest() for z in zmienione)).hexdigest()[:6]
        manifest['version'] = '%s-NBT-%s' % (manifest['version'].split('-')[0], suma)
    return manifest


def port_radia(host, port):
    import socket
    for p in ((port,) if port else PORTY):
        try:
            socket.create_connection((host, p), timeout=4).close()
            return p
        except OSError:
            continue
    raise Blad('Radio nie odpowiada. Sprawdź kabel ENET i włącz zapłon. W ustawieniach sieci komputer powinien mieć '
               'adres zaczynający się od 169.254.')


def polacz(praca, dane):
    if silnik.paramiko is None:
        raise Blad('Brakuje składnika paramiko. Uruchom instalator plikiem URUCHOM z tego folderu.')
    host = str(dane.get('host') or silnik.DEFAULT_HOST)
    if not re.fullmatch(r'[0-9A-Za-z.\-]{1,60}', host):
        raise Blad('Zły adres radia.')
    if not dane.get('haslo'):
        raise Blad('Wpisz hasło do radia.')
    praca.etap('Szukam radia pod adresem ' + host)
    port = port_radia(host, int(dane.get('port') or 0))
    praca.etap('Loguję się do radia')
    Radio.praca = praca
    return Radio(host, port, str(dane.get('uzytkownik') or 'root'), password=dane['haslo'], log=praca.pisz)


def sloty(radio, root=''):
    """Która wersja jest w którym slocie i który działa. Tylko odczyt."""
    dziala, wybrany = silnik.slot_state(radio, root)
    wersje = {}
    for s in 'ab':
        _, out, _ = radio.run("cat '%s/slot-%s/version'" % (root + silnik.RT_DIR, s), check=False)
        wersje[s] = out.decode('utf-8', 'replace').strip().split('\n')[0]
    return {'dziala': dziala, 'wybrany': wybrany, 'wersje': wersje}


def do_nadpisania(radio, stan, root=''):
    """(slot, który radio nadpisze, slot, który zostanie, albo None): ta sama reguła co aa_svc_auto_slot w aa_service.h."""
    def dobry(s):
        p = root + silnik.RT_DIR + '/slot-' + s
        return radio.run("test -f '%s/libNbtAndroidAutoMain.so'" % p, check=False)[0] == 0 \
            and radio.run("test -e '%s/unproven'" % p, check=False)[0] != 0
    w = stan['wybrany']
    inny = 'b' if w == 'a' else 'a'
    zostaje = w if dobry(w) else inny if dobry(inny) else None
    return (w if zostaje is None else 'b' if zostaje == 'a' else 'a'), zostaje


def usuwanie_zamknie_port(radio, root=''):
    """Czy usuwanie skasowałoby cudzy srm.cfg. Robi je loader, który jest już w radiu, nie ten z paczki."""
    if radio.run("test -e '%s'" % (root + silnik.SRM_CFG), check=False)[0] != 0:
        return False
    _, cfg, _ = radio.run("cat '%s'" % (root + silnik.SRM_CFG))
    if b'libnbt_aa_guard.so' in cfg or not silnik.reads_requests(radio, root):
        return False
    _, loader, _ = radio.run("cat '%s/libNbtAndroidAuto.so'" % (root + silnik.PLUGIN_DIR), check=False)
    return hashlib.sha256(loader).hexdigest() not in LOADERY_OK


def rozmiar(manifest):
    pliki = silnik.staged_entries(manifest, 'auto')
    return sum(len(d) for _, _, d in pliki) + sum(len(d) for _, _, d in silnik.bootstrap_entries(manifest))


ROOT = os.environ.get('NBT_TEST_ROOT', '')       # tylko testy: instalacja do folderu zamiast do radia


def zad_sprawdz(praca, dane):
    radio = polacz(praca, dane)
    try:
        praca.etap('Czytam wersje w radiu')
        praca.wynik = sloty(radio, ROOT)
    finally:
        radio.close()


def zad_wgraj(praca, dane):
    praca.etap('Sprawdzam pliki instalatora')
    manifest = paczka(opcje_z(dane))
    radio = polacz(praca, dane)
    try:
        praca.etap('Czytam wersje w radiu')
        przed = sloty(radio, ROOT)
        # wybrany slot może mieć tę wersję, choć po ostatnim wgraniu nie było restartu
        if przed['wersje'].get(przed['wybrany']) == manifest['version']:
            raise Blad('Ta sama wersja (%s) jest już w radiu. Nic nie zmieniłem. Zmień teksty albo ikonę, jeśli chcesz '
                       'wgrać inną.' % manifest['version'])
        cel, zostaje = do_nadpisania(radio, przed, ROOT)
        if przed['wersje'][cel]:
            zgoda = '%s:%s:%s' % (cel, przed['wersje'][cel], przed['wersje'].get(zostaje, ''))
            if dane.get('zgoda') != zgoda:
                raise Pytanie({'zgoda': zgoda, 'slot': cel, 'zniknie': przed['wersje'][cel], 'zostaje': zostaje,
                               'zapas': przed['wersje'].get(zostaje, '')})
        praca.calosc = 2 * rozmiar(manifest)
        silnik.load_manifest = lambda: manifest
        try:
            silnik.install(radio, praca.pisz, ROOT, slot='auto')
        finally:
            silnik.load_manifest = czytaj_oryginal
        praca.wynik = dict(przed, wersja=manifest['version'])
        praca.etap('Pliki są w radiu')
    finally:
        radio.close()


def zad_usun(praca, dane):
    radio = polacz(praca, dane)
    try:
        praca.etap('Sprawdzam, czy usuwanie nie zamknie dostępu przez kabel')
        radio.root = ROOT
        if usuwanie_zamknie_port(radio, ROOT):
            raise Blad('Zatrzymane, nic nie usunąłem. Wersja, która jest w radiu, przy usuwaniu kasuje plik srm.cfg i może '
                       'zamknąć dostęp przez kabel (port 31). Najpierw wgraj CarPlay z tej paczki i uruchom radio '
                       'ponownie, potem usuń.' if hashlib.sha256((TU / 'silnik/payload/plugin/libNbtAndroidAuto.so').read_bytes()).hexdigest() in LOADERY_OK else
                       'Zatrzymane, nic nie usunąłem. Usuwanie skasowałoby plik srm.cfg i mogłoby zamknąć dostęp przez '
                       'kabel (port 31). Użyj paczki NBT-Play-TEST-210: wgraj ją, uruchom radio ponownie, potem usuń.')
        praca.etap('Zatrzymuję CarPlay i zlecam usunięcie')
        silnik.uninstall(radio, praca.pisz, ROOT)
    finally:
        radio.close()


def zad_restart(praca, dane):
    radio = polacz(praca, dane)
    try:
        praca.etap('Uruchamiam radio ponownie')
        if not silnik.ssh_reset(radio, praca.pisz):
            raise Blad('W radiu nie ma programu do restartu. Przytrzymaj gałkę głośności około 30 sekund.')
    finally:
        radio.close()


def zad_logi(praca, dane):
    radio = polacz(praca, dane)
    try:
        praca.etap('Zbieram logi')
        folder = Path(os.environ.get('NBT_LOGI') or Path.home() / 'Desktop')
        if not folder.is_dir():
            folder = Path.home()
        cel = folder / ('NBT-logi-%s.zip' % time.strftime('%Y%m%d-%H%M%S'))
        silnik.save_logs(radio, praca.pisz, str(cel), ROOT)
        praca.wynik = {'plik': str(cel)}
    finally:
        radio.close()


# --------------------------------------------------------------------------------------------------------------------
def pendrivy():
    """Tylko wymienne dyski: [{cel, nazwa, fs, wolne}]."""
    test = os.environ.get('NBT_TEST_PENDRIVE')
    if test:
        return [{'cel': test, 'nazwa': 'TEST', 'fs': 'FAT32', 'wolne': 10 ** 9}]
    lista = []
    if os.name == 'nt':
        # od 2026.12.30.210 silnik ma usb_drives (bez wolnego miejsca), wcześniej list_drives
        dyski = silnik.usb_drives() if hasattr(silnik, 'usb_drives') else silnik.list_drives(True)
        for d in dyski:
            try:
                wolne = shutil.disk_usage(d['root']).free
            except OSError:                      # pendrive bez formatu: ma być na liście z podpowiedzią o FAT32
                wolne = 0
            lista.append({'cel': d['root'], 'nazwa': d['label'] or 'bez nazwy', 'fs': d['fs'], 'wolne': wolne})
        return lista
    if sys.platform == 'darwin':
        import plistlib
        for p in sorted(Path('/Volumes').iterdir()):
            try:
                i = plistlib.loads(subprocess.run(['diskutil', 'info', '-plist', str(p)], stdout=subprocess.PIPE,
                                                  stderr=subprocess.DEVNULL, timeout=10).stdout)
                if i.get('Internal') or i.get('BusProtocol') != 'USB' or not i.get('WritableVolume'):
                    continue
                fs = i.get('FilesystemUserVisibleName', '') + i.get('FilesystemName', '')
                lista.append({'cel': str(p), 'nazwa': p.name, 'fs': 'FAT32' if 'FAT32' in fs else fs or '?',
                              'wolne': shutil.disk_usage(p).free})
            except Exception:
                continue
    return lista


def nagraj(praca, cel, dane):
    """Zapis kawałkami z fsync, więc ruch oznacza dane naprawdę zapisane na pendrivie. Potem odczyt i porównanie."""
    folder = Path(cel)
    plik, tmp = folder / silnik.USB_BIN, folder / 'NBTPLAY.TMP'
    praca.calosc = 2 * len(dane)
    praca.etap('Nagrywam ' + silnik.USB_BIN)
    try:
        with open(tmp, 'wb') as f:
            for i in range(0, len(dane), 262144):
                kawalek = dane[i:i + 262144]
                f.write(kawalek)
                f.flush()
                os.fsync(f.fileno())
                praca.rusz(len(kawalek))
        praca.etap('Sprawdzam nagrany plik')
        suma = hashlib.sha256()
        with open(tmp, 'rb') as f:
            while True:
                kawalek = f.read(262144)
                if not kawalek:
                    break
                suma.update(kawalek)
                praca.rusz(len(kawalek))
        if suma.digest() != hashlib.sha256(dane).digest():
            raise Blad('Plik na pendrivie różni się od oryginału. Użyj innego pendrive’a.')
        # radio szuka UPD*.BIN: stary plik (np. do odblokowania SSH) zostaje pod inną nazwą, zamiast zniknąć
        stare = [p for p in folder.iterdir() if re.fullmatch(r'(?i)UPD.*\.BIN', p.name) and p.is_file()]
        for p in stare:
            nr = 1
            while (folder / ('STARY%d.BAK' % nr)).exists():
                nr += 1
            os.replace(p, folder / ('STARY%d.BAK' % nr))
            praca.pisz('Poprzedni %s zachowany jako STARY%d.BAK' % (p.name, nr))
        os.replace(tmp, plik)
    finally:
        if tmp.exists():
            tmp.unlink()


def zad_pendrive(praca, dane):
    cel = str(dane.get('cel') or '')
    wybrany = next((p for p in pendrivy() if p['cel'] == cel), None)
    if not wybrany:
        raise Blad('Nie widzę tego pendrive’a. Włóż go i wybierz z listy.')
    if wybrany['fs'].upper() != 'FAT32':
        raise Blad('Pendrive ma format %s, a radio czyta FAT32. Sformatuj go jako FAT32 (to kasuje jego zawartość).' % wybrany['fs'])
    if dane.get('usuwanie'):
        if dane.get('zgoda') != 'port':          # przez pendrive nie da się sprawdzić, co jest w radiu
            raise Pytanie({'zgoda': 'port'})
        obraz = silnik.build_swip_update(None, action='uninstall')
    else:
        praca.etap('Sprawdzam pliki instalatora')
        manifest = paczka(opcje_z(dane))
        praca.etap('Składam plik aktualizacji')
        obraz = silnik.build_swip_update(manifest, 'auto')
        praca.wynik = {'wersja': manifest['version']}
    if wybrany['wolne'] < len(obraz) + 1048576:
        raise Blad('Na pendrivie brakuje miejsca. Potrzeba około %d MB.' % (len(obraz) // 1048576 + 2))
    nagraj(praca, cel, obraz)
    praca.etap('Pendrive gotowy')


ZADANIA = {'sprawdz': zad_sprawdz, 'wgraj': zad_wgraj, 'usun': zad_usun, 'restart': zad_restart, 'logi': zad_logi,
           'pendrive': zad_pendrive}


def po_polsku(exc):
    t = str(exc)
    for wzor, opis in (
            ('wrong user or password', 'Złe hasło do radia.'),
            ('No connection', 'Radio nie odpowiada. Sprawdź kabel ENET i zapłon.'),
            ('not a QNX', 'To urządzenie nie jest radiem NBT. Nic nie zmieniłem.'),
            ('Unsupported head unit', 'To radio nie jest zgodne. Instalator działa tylko z NBT. Nic nie zmieniłem.'),
            ('read-only', 'Radio nie pozwala na zapis. Uruchom je ponownie i spróbuj jeszcze raz.'),
            ('Read-back mismatch', 'Plik dotarł do radia uszkodzony. Sprawdź kabel i zacznij jeszcze raz.'),
            ('no longer answers', 'Połączenie z radiem zostało przerwane. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.'),
            ('Payload', 'Pliki instalatora są uszkodzone. Rozpakuj paczkę jeszcze raz.'),
            ('No space', 'Brakuje miejsca.')):
        if wzor.lower() in t.lower():
            return opis
    if isinstance(exc, (EOFError, ConnectionError, TimeoutError)) or 'timed out' in t or 'SSH' in t or not t:
        return 'Połączenie z radiem zostało przerwane. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.'
    return 'Coś poszło nie tak. Otwórz szczegóły na dole ekranu.'


def wykonaj(praca, akcja, dane):
    try:
        ZADANIA[akcja](praca, dane)
        praca.stan = 'gotowe'
    except Pytanie as exc:
        praca.wynik = exc.dane
        praca.stan = 'pytanie'
    except Przerwane:
        praca.stan, praca.blad = 'blad', 'Przerwane. Niedokończona wersja nie zostanie uruchomiona.'
    except Exception as exc:
        praca.pisz('%s: %s' % (type(exc).__name__, exc))
        praca.blad = str(exc) if isinstance(exc, Blad) else po_polsku(exc)
        praca.stan = 'blad'
    finally:
        dane.pop('haslo', None)


# --------------------------------------------------------------------------------------------------------------------
class Serwer(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self):
        super().__init__(('127.0.0.1', int(os.environ.get('NBT_PORT', 0))), Obsluga)
        self.klucz = secrets.token_urlsafe(24)
        self.praca = Praca()
        self.ostatni = time.monotonic()


class Obsluga(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def wyslij(self, kod, tresc, typ='application/json; charset=utf-8'):
        dane = tresc if isinstance(tresc, bytes) else json.dumps(tresc, ensure_ascii=False).encode('utf-8')
        self.send_response(kod)
        self.send_header('Content-Type', typ)
        self.send_header('Content-Length', str(len(dane)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(dane)

    def swoj(self):
        """Tylko nasza strona: inny program albo strona z internetu nie zna klucza."""
        if self.headers.get('Host') != '127.0.0.1:%d' % self.server.server_port:
            return False
        return hmac.compare_digest(self.headers.get('X-Klucz', '').encode(), self.server.klucz.encode())

    def do_GET(self):
        s = self.server
        if self.path == '/?k=' + s.klucz and self.headers.get('Host') == '127.0.0.1:%d' % s.server_port:
            strona = (TU / 'ekran.html').read_text(encoding='utf-8').replace('/*KLUCZ*/', json.dumps(s.klucz))
            return self.wyslij(200, strona.encode('utf-8'), 'text/html; charset=utf-8')
        if not self.swoj():
            return self.wyslij(403, {'blad': 'Brak dostępu'})
        s.ostatni = time.monotonic()
        if self.path == '/api/stan':
            return self.wyslij(200, s.praca.json())
        if self.path == '/api/pendrivy':
            return self.wyslij(200, pendrivy())
        self.wyslij(404, {'blad': 'Nie ma'})

    def do_POST(self):
        s = self.server
        if not self.swoj():
            return self.wyslij(403, {'blad': 'Brak dostępu'})
        s.ostatni = time.monotonic()
        try:
            dane = json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 65536)) or b'{}')
            if self.path == '/api/start':
                akcja = dane.pop('akcja', '')
                if akcja not in ZADANIA:
                    raise Blad('Nieznane polecenie.')
                s.praca.start(akcja)
                threading.Thread(target=wykonaj, args=(s.praca, akcja, dane), daemon=True).start()
            elif self.path == '/api/przerwij':
                s.praca.stop = True
            elif self.path == '/api/menu':
                if s.praca.stan == 'praca':
                    raise Blad('Instalator jeszcze pracuje.')
                s.praca.stan = 'wolny'
            elif self.path == '/api/zamknij':
                if s.praca.stan == 'praca':
                    raise Blad('Instalator jeszcze pracuje.')
                threading.Timer(0.5, s.shutdown).start()     # najpierw odpowiedź, potem koniec
            else:
                return self.wyslij(404, {'blad': 'Nie ma'})
            self.wyslij(200, {'ok': True})
        except (Blad, ValueError) as exc:
            self.wyslij(400, {'blad': str(exc)})


def main():
    s = Serwer()
    adres = 'http://127.0.0.1:%d/?k=%s' % (s.server_port, s.klucz)
    print('%s: instalator otwiera się w przeglądarce.\nJeśli się nie otworzył, wklej ten adres:\n  %s\n'
          'Nie zamykaj tego okna w trakcie wgrywania.' % (NAZWA, adres), flush=True)
    if '--bez-przegladarki' not in sys.argv:
        webbrowser.open(adres)

    def pilnuj():                                # zamknięta karta przeglądarki: po 5 min kończymy, ale nigdy w pracy
        while True:
            time.sleep(5)
            if s.praca.stan != 'praca' and time.monotonic() - s.ostatni > 300:
                s.shutdown()
    threading.Thread(target=pilnuj, daemon=True).start()
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
