#!/usr/bin/env python3
"""Próba własnego okna na prawdziwym Windowsie: python okno_windows.py BMW-CarPlay.exe zdjecie.png   (pip install playwright pillow)

Playwright tylko podgląda WebView2 działający w naszym oknie. Okno wyboru pliku i zamykanie są prawdziwe.
Port podglądu 9333 włącza wpis w rejestrze, patrz .github/workflows/instalator-komputer.yml.
"""
import ctypes, json, os, socket, subprocess, sys, tempfile, time
from ctypes import wintypes
from pathlib import Path
from PIL import ImageGrab
from playwright.sync_api import sync_playwright

program, zdjecie = Path(sys.argv[1]).resolve(), sys.argv[2]
T = Path(tempfile.mkdtemp()); pen = T / 'pen'; pen.mkdir()
subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=proba', '-keyout', str(T / 'k'), '-out', str(T / 'c')], check=True, capture_output=True)
plik = T / 'wlasny-plik.pem'; plik.write_bytes((T / 'c').read_bytes() + (T / 'k').read_bytes())

u = ctypes.windll.user32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
u.FindWindowW.restype = u.GetDlgItem.restype = u.GetClassLongPtrW.restype = u.SendMessageW.restype = ctypes.c_void_p
u.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
u.GetDlgItem.argtypes = [wintypes.HWND, ctypes.c_int]
u.GetClassLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.c_void_p]


def czekaj(co, ile=20):
    for _ in range(ile * 5):
        if (w := co()): return w
        time.sleep(.2)
    ImageGrab.grab().save(zdjecie)
    print(okna())
    raise SystemExit('nie doczekałem się')


def okna():
    w = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        k, t = ctypes.create_unicode_buffer(99), ctypes.create_unicode_buffer(99)
        u.GetClassNameW(wintypes.HWND(h), k, 99); u.GetWindowTextW(wintypes.HWND(h), t, 99)
        if u.IsWindowVisible(wintypes.HWND(h)): w.append((h, k.value, t.value))
        return True
    u.EnumWindows(f, 0)
    return w


def wybor_pliku():
    return next((h for h, k, t in okna() if k == '#32770' and u.GetDlgItem(h, 1148)), None)


def procesy():
    w = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-CimInstance Win32_Process | Select ProcessId,ParentProcessId,Name | ConvertTo-Json'], capture_output=True, text=True)
    return json.loads(w.stdout)


srodowisko = dict(os.environ, BMW_TEST_OKNO='1', BMW_TEST_ADRES=str(T / 'adres'), BMW_TEST_PENDRIVE=str(pen))
edge = {q['ProcessId'] for q in procesy() if q['Name'] == 'msedge.exe'}
t = time.time()
p = subprocess.Popen([str(program)], env=srodowisko)
okno = czekaj(lambda: u.FindWindowW('BmwCarPlayOkno', 'BMW CarPlay'))
print('okno po %.1f s, ikona: %s' % (time.time() - t, bool(u.GetClassLongPtrW(okno, -14))))
assert u.GetClassLongPtrW(okno, -14)
time.sleep(.4); ImageGrab.grab().save('start.png')

with sync_playwright() as pw:
    for proba in range(30):
        try:
            b = pw.chromium.connect_over_cdp('http://127.0.0.1:9333')
            if b.contexts and b.contexts[0].pages: break
            b.close(); blad = 'brak strony'; time.sleep(.5)
        except Exception as e: blad = e; time.sleep(.5)
    else:
        ImageGrab.grab().save(zdjecie)
        print(blad, p.poll(), bool(u.IsWindow(ctypes.c_void_p(okno))), [q for q in procesy() if 'edge' in q['Name'] or q['ParentProcessId'] == p.pid])
        raise SystemExit("ekran się nie pokazał")
    s = b.contexts[0].pages[0]
    s.wait_for_selector('.kafel')
    print('ekran: strona zaczęła się ładować po %.1f s' % (s.evaluate('performance.timeOrigin') / 1000 - t))
    nowe = {q['Name'] for q in procesy() if q['ParentProcessId'] == p.pid}
    print('uruchomione przez program:', nowe)
    assert not {q['ProcessId'] for q in procesy() if q['Name'] == 'msedge.exe'} - edge
    s.evaluate("jezyk = 'pl'; poczatek()")
    time.sleep(1)
    ImageGrab.grab().save(zdjecie)
    wymiar = wintypes.RECT(); u.GetWindowRect(okno, ctypes.byref(wymiar))
    print('okno:', wymiar.left, wymiar.top, wymiar.right, wymiar.bottom, 'treść:', s.evaluate('[innerWidth, innerHeight, devicePixelRatio]'))

    s.evaluate("w.radio = 'cic'; plikiAa()")
    for pole in ('cert', 'klucz'):
        s.click('#' + pole)
        d = czekaj(wybor_pliku)
        time.sleep(1)
        nazwa = ctypes.create_unicode_buffer(str(plik))
        u.SendMessageW(u.GetDlgItem(d, 1148), 0x000C, None, ctypes.cast(nazwa, ctypes.c_void_p))
        u.PostMessageW(u.GetDlgItem(d, 1), 0x00F5, None, None)
        czekaj(lambda: s.evaluate("$('%s').files.length" % pole))
    print('wybrane:', s.evaluate("[$('cert').files[0].name, $('klucz').files[0].name]"))
    s.evaluate("""async cel => { const p = await wBase64($('cert').files[0]);
      await api('start', { akcja: 'cic-pendrive', cel, wtyczki: 'android', aaCertyfikat: p, aaKlucz: p }); poczatek(); }""", str(pen))
    czekaj(lambda: (pen / 'copie_scr.sh').exists() and s.evaluate("api('stan')")['stan'] == 'gotowe')
    assert (pen / 'AAHU.KEY').read_bytes() == plik.read_bytes()
    print('nagrane')

    # zamykanie w trakcie pracy: pytanie zamiast końca programu
    cisza = socket.create_server(('127.0.0.1', 0))
    s.evaluate("port => api('start', { akcja: 'nbt-sprawdz', host: '127.0.0.1', port: String(port), haslo: 'x' })", cisza.getsockname()[1])
    u.PostMessageW(okno, 0x0010, None, None)
    d = czekaj(lambda: u.FindWindowW('#32770', 'BMW CarPlay'))
    assert p.poll() is None
    u.PostMessageW(d, 0x0010, None, None)
    cisza.close()
    czekaj(lambda: s.evaluate("api('stan')")['stan'] != 'praca', 70)
    print('w trakcie pracy nie dało się zamknąć')
    b.close()

assert p.poll() is None
u.PostMessageW(okno, 0x0010, None, None)
assert p.wait(10) == 0
print('dobrze')
