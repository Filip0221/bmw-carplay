"""Android Auto w instalatorze: sam, razem z CarPlay, bez certyfikatu, na nieznanym radiu, z przerwanym zasilaniem.
Uruchamia to testuj.py. Samo Android Auto: python3 testuj_aa.py [mksh|ksh93 ...]"""
import shutil, sys
import testuj as t
ok, DYSK = t.ok, ['libcicaa.so', 'libaahmi.so', 'texts.bin', 'cicaalive', 'aadsp', 'dspload']
def D(r): return r.R / 'mnt/hbdebug/aap'
def W(r): return r.F / 'AAP'
def stan(r):
    """'brak', 'stare', 'nowe', 'mieszane', 'ZLE' (urwany plik)"""
    w = []
    for d, z in [(D(r) / n, r.P / 'AAP' / n) for n in DYSK] + [(W(r) / f'AAPlugin.{n}', r.P / f'AAP/AAPlugin.{n}') for n in ('so', 'xml', 'manifest')]:
        x = d.read_text() if d.exists() else None
        w.append('b' if x is None else 'n' if x == z.read_text() else 's' if 'star' in x and x.endswith('\n') else 'Z')
    o = D(r) / 'dvd_dm642_aa.bin'; o = o.read_text() if o.exists() else None
    w.append('b' if o is None else 'n' if o == 'OBRAZ\ndekoder AA\nwords\nhdwords\n' else 's' if o == 'stary obraz\n' else 'Z')
    return 'ZLE ' + ''.join(w) if 'Z' in w else {'b': 'brak', 's': 'stare', 'n': 'nowe'}[w[0]] if len(set(w)) == 1 else 'mieszane'
def stare(r):
    D(r).mkdir(exist_ok=True); W(r).mkdir(exist_ok=True)
    for n in DYSK: (D(r) / n).write_text(f'stary {n}\n')
    (D(r) / 'dvd_dm642_aa.bin').write_text('stary obraz\n'); (D(r) / 'hu.crt').write_text('moj cert\n'); (D(r) / 'hu.key').write_text('moj klucz\n'); (D(r) / 'autoconnect.on').write_text('')
    for n in ('so', 'xml', 'manifest'): (W(r) / f'AAPlugin.{n}').write_text(f'stara wtyczka {n} <id>0</id>\n')
def nowe_radio(sh, z_aa=False, **k):
    r = t.Radio(sh, aa=True, **k); r.pisz('wybor', 'aa')
    if z_aa: stare(r)
    return r
def czysto(r): return (r.R / 'flash').read_text().strip() == 'ro' and r.jest('galka') and not r.jest('zapis-ro') and not r.resztki()
CZESCI = ('zwykle', '0brak', '0przerwij', '1brak', '1przerwij')    # testuj_aa.py mksh 0brak: jedna czesc, zeby puscic kilka naraz
def proby(sh, czesci=CZESCI):
    if 'zwykle' in czesci: zwykle(sh)
    for z_aa in (False, True):
        for co in ('brak', 'przerwij'):
            if f'{int(z_aa)}{co}' in czesci: operacje(sh, z_aa, co)
def zwykle(sh):
    print(f'== Android Auto, {sh}'); r = nowe_radio(sh); r.jedz()
    ok('samo Android Auto: wgrane, CarPlay nietkniety, restart', stan(r) == 'nowe' and r.stan() == 'stare' and r.jest('restart') and czysto(r) and (D(r) / 'hu.key').exists(), r)
    ok('ekran dostal obie wtyczki', (r.R / 'ekran-dostal').read_text().split() == ['cpl', 'aa', 'has-cpl'], r)
    r.jedz(); ok('drugi raz ta sama wersja: bez zmian i restartu', stan(r) == 'nowe' and not r.jest('restart') and r.ekran() == '100 Ta wersja jest już w radiu', r)
    if sh == 'mksh':    # ksh93 ma wlasny sleep, czekalby naprawde minute
        r.wczytana = False; r.jedz(); ok('wtyczka sie nie wczytala: czeka i nic nie psuje', stan(r) == 'nowe' and not r.ekran().startswith('ERR') and 'PLUGIN_NOT_LOADED' in r.raport(), r); r.wczytana = True
    r.pisz('podlaczony', str(D(r) / 'dvd_dm642_aa.bin')); r.jedz(); ok('DSP pracuje na obrazie Android Auto: odlaczony, wiec restart', r.jest('dsp-off') and r.jest('restart'), r)
    (D(r) / 'logs').mkdir(); (D(r) / 'logs/cicaa.log').write_text('log'); r.jedz(wybor='cancel'); ok('logi Android Auto na pendrive', (r.P / 'AALOGS/1/cicaa.log').read_text() == 'log' and not (D(r) / 'logs/cicaa.log').exists(), r)
    for n in ('AAHU.CRT', 'AAHU.KEY'): (r.P / n).unlink()
    r.jedz(wybor='aa'); ok('aktualizacja bez plikow na pendrivie: zostaje certyfikat z radia', stan(r) == 'nowe' and (D(r) / 'hu.crt').exists() and not r.ekran().startswith('ERR'), r)
    r.jedz(wybor='unaa'); ok('usuwanie Android Auto: CarPlay nietkniety', not D(r).exists() and not W(r).exists() and r.stan() == 'stare' and r.jest('restart') and czysto(r), r); r.koniec()
    r = nowe_radio(sh); r.jedz(wybor='both'); ok('oba: oba nowe, jeden restart', stan(r) == 'nowe' and r.stan() == 'nowe' and (r.R / 'restart').read_text() == 'x\n' and czysto(r), r)
    r.pisz('podlaczony', str(D(r) / 'dvd_dm642_aa.bin')); r.jedz(wybor='cpl'); ok('CarPlay przy pracujacym Android Auto: odlacza jego obraz DSP i restartuje', r.jest('dsp-off') and r.jest('restart') and not r.ekran().startswith('ERR'), r)
    r.jedz(wybor='uncpl'); ok('usuwanie CarPlay: Android Auto nietkniete', stan(r) == 'nowe' and not (r.F / 'CPL').exists() and r.jest('restart'), r); r.koniec()
    # tylko jedna wtyczka na pendrivie
    r = nowe_radio(sh); shutil.rmtree(r.P / 'CPL'); r.lista = lambda: None; r.jedz(); ok('pendrive bez CPL: samo Android Auto, z restartem', stan(r) == 'nowe' and r.jest('restart') and (r.R / 'ekran-dostal').read_text().split() == ['aa', 'has-cpl'], r)
    r.jedz(wybor='uncpl'); ok('  i usuwa CarPlay z restartem', not (r.F / 'CPL').exists() and r.jest('restart') and stan(r) == 'nowe', r); r.koniec()
    r = nowe_radio(sh, z_aa=True); shutil.rmtree(r.P / 'AAP'); r.jedz(wybor='unaa'); ok('pendrive bez AAP: usuwa Android Auto, nie proponuje instalacji', not D(r).exists() and not W(r).exists() and r.jest('restart') and (r.R / 'ekran-dostal').read_text().split() == ['cpl', 'has-cpl', 'has-aa'], r); r.koniec()
    # powody, zeby nic nie zmieniac
    def odmowa(co, zmien, oczek):
        for wybor in ('aa', 'both'):
            r = nowe_radio(sh); zmien(r); r.jedz(wybor=wybor)
            ok(f'{co} ({wybor}): nic nie zmienione, blad na ekranie, bez restartu', stan(r) == 'brak' and not D(r).exists() and r.stan() == 'stare' and r.ekran().startswith('ERR') and oczek in r.ekran() and not r.jest('restart') and czysto(r), r)
            if len(r.ekran()[4:].encode()) > 63: ok(f'  tekst miesci sie na ekranie: {r.ekran()}', False)
            r.koniec()
    odmowa('brak certyfikatu', lambda r: [(r.P / n).unlink() for n in ('AAHU.CRT', 'AAHU.KEY')], 'Brak AAHU.CRT')
    odmowa('sam certyfikat bez klucza', lambda r: (r.P / 'AAHU.KEY').unlink(), 'oba')
    odmowa('zly certyfikat', lambda r: (r.P / 'AAHU.CRT').write_text('\0\1'), 'nie certyfikat')
    odmowa('pliki zamienione miejscami', lambda r: shutil.copy(r.P / 'AAHU.CRT', r.P / 'AAHU.KEY'), 'nie klucz')
    odmowa('nieznane radio', lambda r: r.pisz('dsp', '999'), 'niezgodne')
    odmowa('malo miejsca', lambda r: r.pisz('wolne', '9000'), 'miejsca')
    odmowa('malo miejsca we flashu', lambda r: r.pisz('wolne-flash', '63'), 'flash')
    odmowa('urwany plik', lambda r: (r.P / 'AAP/libcicaa.so').write_text('n'), 'Paczka')
    r = nowe_radio(sh, z_aa=True); r.pisz('flash-zepsuty', ''); r.jedz(); ok('flash nie do otwarcia: wraca cala stara wersja', stan(r) == 'stare' and r.ekran().startswith('ERR') and (D(r) / 'hu.key').read_text() == 'moj klucz\n', r); r.koniec()
def operacje(sh, z_aa, co):    # przy kazdej operacji na plikach: pelny dysk albo odciete zasilanie
    r = nowe_radio(sh, z_aa); r.jedz(); n = int((r.R / 'ile').read_text()); ok(f'instalacja {"nad stara" if z_aa else "od zera"}: {n} operacji', stan(r) == 'nowe', r); r.koniec()
    def jedna(i):
        r = nowe_radio(sh, z_aa); r.jedz(**{co: i}); s = stan(r).split()[0]
        # Dysk i flash zepsute naraz i na stale: nie da sie tez wgrac starej wtyczki. Wtedy pliki sa cale, widac blad, nie ma restartu i zostaje zapas.
        zapas = s == 'mieszane' and r.ekran().startswith('ERR') and not r.jest('restart') and (D(r) / '.install-prev/pending').exists() and (r.R / 'flash').read_text().strip() == 'ro'
        a = s != 'ZLE' and r.stan() == 'stare' and (co == 'przerwij' or s in ('brak', 'stare', 'nowe') or zapas)
        r.jedz(); b = stan(r) == 'nowe' and r.stan() == 'stare' and czysto(r) and not (D(r) / '.install-prev').exists()
        if not (a and b): ok(f'{co} przy operacji {i}: {s}, potem {stan(r)}', False, r)
        r.koniec(); return s, a and b
    w = t.rownolegle(jedna, n); licz = {s: [x[0] for x in w].count(s) for s, _ in w}
    if all(x[1] for x in w): ok(f'{"pelny dysk" if co == "brak" else "odciete zasilanie"} przy kazdej z {n} operacji {licz}: CarPlay caly, zaden plik nie urwany, ponowna instalacja naprawia', True)
if __name__ == '__main__':
    a = sys.argv[1:]; cz = [x for x in a if x in CZESCI] or CZESCI
    for sh in [x for x in a if x not in CZESCI] or ['mksh', 'ksh93']: proby(sh, cz)
    print(f'BLEDY: {t.zle}' if t.zle else 'Wszystko dobrze (0 bledow)'); sys.exit(t.zle != 0)
