#!/usr/bin/env python3
"""Sprawdza instalatory na udawanym radiu (folder zamiast /mnt i /tmp, zastepcze mount, dspload, ekran).
python3 testuj.py [mksh|ksh93 ...]   mksh jest najblizszy powloce z CIC (pdksh).
Przerywa instalacje przy KAZDEJ operacji na plikach i sprawdza, czy radio ma cala stara albo cala nowa wersje."""
from concurrent import futures
import os, pathlib, re, shutil, signal, subprocess, sys, tempfile
S = pathlib.Path(__file__).resolve().parent.parent / 'skrypty'
ZASTEPCZE = {
 'operacja': r'''#!/bin/bash
# operacja NAZWA argumenty: cp, mv, rm, mkdir, chmod pod nadzorem
N=$1; shift; R=$(dirname "$(dirname "$0")")
for A in "$@"; do case "$A" in "$R"/mnt/*) DOTYKA=1;; esac; case "$A" in "$R"/mnt/EFS_RO/*) FL=$A;; esac; done
O="${@: -1}"
case "$O" in "$R"/mnt/umass*) DOTYKA=;; esac
if [ -n "$DOTYKA" ] && [ "$N" != chmod ]; then
  (flock 9; I=$(($(cat "$R/ile")+1)); echo $I >"$R/ile") 9>"$R/zamek"; I=$(cat "$R/ile")
  if [ "$I" = "$(cat "$R/przerwij")" ]; then
    [ "$N" = cp ] && head -c 7 "$1" >"$O"
    echo "$N $*" >"$R/przerwane"; kill -9 -$(cat "$R/grupa"); sleep 9
  fi
  B=$(cat "$R/brak"); case "$O" in "$R"/tmp/*) B=0;; esac; if [ "$B" != 0 ] && [ "$I" -ge "$B" ]; then
    [ "$N" = cp ] && { head -c 7 "$1" >"$O"; echo "cp: No space left on device" >&2; exit 1; }
    [ "$N" = mkdir ] && { echo "mkdir: No space left on device" >&2; exit 1; }
  fi
fi
if [ -n "$FL" ] && [ "$(cat "$R/flash")" != rw ]; then case "$N $O" in cp*EFS_RO*|mv*|rm*|mkdir*|chmod*) [ "$N" = rm ] && [ ! -e "$O" ] && exit 0; echo "$N: Read-only file system" >&2; echo "$N $*" >>"$R/zapis-ro"; exit 1;; esac; fi
case "$O" in "$R"/mnt/EFS_RO/*) NA_FLASH=1;; esac
if [ "$N" = cp ] && [ -n "$NA_FLASH" ] && [ -f "$R/ciasno" ] && [ $(cat "$R"/mnt/EFS_RO/Hmi/data/ro/Plugins/CPL/* 2>/dev/null | wc -c) -gt 35 ]; then head -c 3 "$1" >"$O"; exit 1; fi
if [ "$N" = cp ] && [ -f "$R/ciasno-pada" ]; then case "$1 $O" in *umass*EFS_RO*) head -c 3 "$1" >"$O"; exit 1;; esac; fi
exec /bin/$N "$@"''',
 'mount': '''#!/bin/bash
R=$(dirname "$(dirname "$0")"); [ -f "$R/flash-zepsuty" ] && exit 1
case "$1$2" in -uw*|-u-w*) echo rw >"$R/flash";; -ur*|-u-r*) echo ro >"$R/flash";; esac''',
 'df': '''#!/bin/bash
R=$(dirname "$(dirname "$0")"); W=wolne; case "$2" in *EFS*) W=wolne-flash;; esac; echo "$2 100000 1 $(cat "$R/$W") 5% /x"''',
 'sleep': '#!/bin/bash\nexec /bin/sleep 0.01', 'sloginfo': '#!/bin/bash\necho slog', 'pidin': '#!/bin/bash\necho pidin',
 'ifconfig': '#!/bin/bash\necho "en0"; echo "  address: 00:11:22:33:44:55"', 'uname': '#!/bin/bash\necho QNX', 'sync': '#!/bin/bash\n:'}
DSPLOAD = '''#!/bin/bash
R=@R@
case "$1" in
verify) /usr/bin/cmp -s "$2" "$3";;
image) [ -f $R/dsp-nieznany ] && { echo "IMAGE unknown 5"; exit 1; }; echo "IMAGE $(cat $R/dsp) 5"; [ -z "$2" ] || [ "$2" = "$(cat $R/dsp)" ];;
blob) ! grep -q zly "$2";;
patch) [ -f $R/dsp-nieznany ] && exit 3; grep -qs niepasuje "$3" && exit 6; { echo "OBRAZ"; cat "${3:-$R/mnt/hbdebug/aap/h264blob.bin}"; } >"$2";;
linked) [ "$2" = "$(cat $R/podlaczony 2>/dev/null)" ];;
off) echo x >>$R/dsp-off; rm -f $R/podlaczony;;
words|hdwords) echo "$1" >>"$2";;
release) echo "$2" >>$R/dsp-oddany; [ -f "$2" ];;
sysreboot) echo x >>$R/restart;;
esac'''
EKRAN = '''#!/bin/bash
R=@R@
[ "$1" = restore ] && { echo x >>$R/galka; exit 0; }
echo "$*" >$R/ekran-dostal
[ -f $R/ekran-pada ] && exit 1
while :; do case "$(cat $R/tmp/inst_logs 2>/dev/null)" in DONE*|ERR*) break;; esac; /bin/sleep 0.01; done
W=$(cat $R/wybor); [ "$W" = config ] && { : >$R/tmp/inst_reboot; W=cancel; }
echo $W >$R/tmp/inst_choice; [ $W = cancel ] && exit 0
for i in $(seq 3000); do [ -f $R/restart ] && exit 0; L=$(cat $R/tmp/inst_progress 2>/dev/null); case "$L" in 100*) exit 0;; SEG*) set -- $L; L=$(cat "$4" 2>/dev/null); case "$L" in 100*|ERR*) echo "$L" >$R/na-ekranie; exit 0;; esac;; esac; /bin/sleep 0.01; done; exit 9'''
AA_PLIKI = ['libcicaa.so', 'libaahmi.so', 'texts.bin', 'cicaalive', 'aadsp', 'AAPlugin.so', 'AAPlugin.xml']
PLIKI = ['libcicplay.so', 'CPPlugin.xml', 'auxsrc', 'volbar', 'cicaalive']
class Radio:
    wczytana = True
    def __init__(s, powloka, stare=True, aa=False):
        s.R = pathlib.Path(tempfile.mkdtemp(prefix='cic-')); s.powloka = powloka; R = s.R
        (R / 'b').mkdir(); (R / 'tmp').mkdir(); (R / 'dev/shmem').mkdir(parents=True)
        for n, t in ZASTEPCZE.items(): s.pisz(f'b/{n}', t, 0o755)
        for n in ('cp', 'mv', 'rm', 'mkdir', 'chmod'): s.pisz(f'b/{n}', f'#!/bin/bash\nexec "$(dirname "$0")/operacja" {n} "$@"', 0o755)
        os.symlink(f'/usr/bin/{powloka}', R / 'b/ksh')
        for n, w in dict(ile=0, przerwij=0, brak=0, flash='ro', wolne=50000, **{'wolne-flash': 500}, dsp='2356132-20100420', wybor='cpl').items(): s.pisz(n, str(w))
        s.D = R / 'mnt/hbdebug/cpl'; s.F = R / 'mnt/EFS_RO/Hmi/data/ro/Plugins'; s.P = R / 'mnt/umass0100t12'
        for d in (s.F, R / 'mnt/hbdebug/core', R / 'mnt/persistency', s.P / 'INSTMENU', s.P / 'CPL/fw', s.P / 'CPLSET', s.P / 'ICONS'): d.mkdir(parents=True)
        s.pisz('mnt/hbdebug/core/zrzut', 'core')
        for n in PLIKI: (s.P / 'CPL' / n).write_text(f'nowy {n}\n')
        for n in ('so', 'manifest'): (s.P / f'CPL/CPPlugin.{n}').write_text(f'nowa wtyczka {n}\n')
        (s.P / 'CPL/fw/a.bin').write_text('nowy fw\n'); (s.P / 'CPL/h264blob.bin').write_text('dekoder\n'); (s.P / 'CPL/h264blob_2363004.bin').write_text('dekoder C1A\n')
        (s.P / 'VERSION').write_text('test\n'); (s.P / 'CPLSET/logs.on').write_text('1\n'); (s.P / 'CPLSET/switches.list').write_bytes(b'maxfps.txt\r\nautostart.off\r\n'); (s.P / 'CPLSET/maxfps.txt').write_text('30'); (s.P / 'ICONS/i.png').write_text('png')
        s.pisz(s.P / 'CPL/dspload', DSPLOAD.replace('@R@', str(R)), 0o755); s.pisz(s.P / 'INSTMENU/instmenu', EKRAN.replace('@R@', str(R)), 0o755)
        for f in S.glob('*.sh'):
            t = re.sub(r'(?<![\w}])/(mnt|tmp|dev/shmem)/', lambda m: f'{R}/{m[1]}/', f.read_text().replace('! type rmdir >/dev/null 2>&1', 'true')).replace('PATH=/bin:', f'PATH={R}/b:/bin:').replace('/bin/sync', 'sync')
            if f.name == 'copie_scr.plain.sh': s.pisz('start', t)
            else: (s.P / 'INSTMENU' / f.name).write_text(t)
        if aa: s.dodaj_aa(DSPLOAD)
        s.lista()
        if stare:
            for d in ('mfi', 'icons', 'fw', 'logs'): (s.D / d).mkdir(parents=True)
            for n in PLIKI + ['dspload']: (s.D / n).write_text(f'stary {n}\n')
            (s.D / 'dvd_dm642_cpl.bin').write_text('OBRAZ\ndekoder\n'); (s.D / 'h264blob.bin').write_text('dekoder\n'); (s.D / 'fw/a.bin').write_text('stary fw\n')
            (s.D / 'mfi/identity.pk8').write_text('klucz'); (s.D / 'mfi/certificate.p7b').write_text('cert'); (s.D / 'logs/plugin.log').write_text('log'); (s.D / 'autostart.off').write_text(''); (s.D / 'state.txt').write_text('moje'); (s.D / 'przycisk.txt').write_text('1 4\n'); (s.D / 'icons/stara.png').write_text('x')
            (s.F / 'CPL').mkdir(); [(s.F / f'CPL/CPPlugin.{n}').write_text(f'stara wtyczka {n}\n') for n in ('so', 'manifest')]
    def pisz(s, n, t, prawa=0o644): p = s.R / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t); p.chmod(prawa)
    def dodaj_aa(s, dspload):
        A = s.P / 'AAP'; (A / 'cpldsp').mkdir(parents=True); s.pisz('dsp', '2363004'); (s.P / 'CPL/h264blob_2363004.bin').write_text('dekoder\n'); (s.R / 'dev/shmem').mkdir(parents=True, exist_ok=True)
        for n in AA_PLIKI: (A / n).write_text(f'nowy {n}\n')
        (A / 'AAPlugin.manifest').write_text('<id>0</id> nowy\n'); (A / 'cpldsp/hd.on').write_text('2363004\n'); (A / 'cpldsp/h264blob_2363004.bin').write_text('dekoder AA\n')
        t = dspload.replace('@R@', str(s.R)); s.pisz(A / 'dspload', t, 0o755); s.pisz(A / 'cpldsp/dspload', t.replace('hbdebug/cpl', 'hbdebug/aap'), 0o755)
        (s.P / 'AAHU.CRT').write_text('-----BEGIN CERTIFICATE-----\nproba\n'); (s.P / 'AAHU.KEY').write_text('Bag Attributes\r\n-----BEGIN RSA PRIVATE KEY-----\r\nproba\r\n')
    def lista(s):
        if (s.P / 'AAP').exists(): (s.P / 'AAP/LISTA.TXT').write_text(''.join(f'{f.stat().st_size} {f.relative_to(s.P)}\n' for f in sorted((s.P / 'AAP').rglob('*')) if f.is_file() and f.name != 'LISTA.TXT'))
        w = sorted(f for d in ('CPL', 'INSTMENU') for f in (s.P / d).rglob('*') if f.is_file() and f.name != 'LISTA.TXT')
        (s.P / 'CPL/LISTA.TXT').write_text(''.join(f'{f.stat().st_size} {f.relative_to(s.P)}\n' for f in w))
    def jedz(s, przerwij=0, brak=0, wybor=None):
        for n in ('ile', 'przerwij', 'brak'): s.pisz(n, str(dict(ile=0, przerwij=przerwij, brak=brak)[n]))
        for n in ('restart', 'dsp-off', 'galka', 'na-ekranie', 'przerwane', 'zapis-ro', 'zamek'): (s.R / n).unlink(missing_ok=True)
        shutil.rmtree(s.R / 'tmp'); (s.R / 'tmp').mkdir(); shutil.rmtree(s.R / 'dev', ignore_errors=True); (s.R / 'dev/shmem').mkdir(parents=True, exist_ok=True)
        s.pisz('flash', 'ro')
        if (s.F / 'AAP/AAPlugin.so').exists() and s.wczytana: s.pisz('dev/shmem/aap.loaded', '1.1.3\n')     # radio wlaczone, wtyczka sie wczytala
        if wybor: s.pisz('wybor', wybor)
        p = subprocess.Popen(['/usr/bin/' + s.powloka, '-c', f'echo $$ >{s.R}/grupa; exec /usr/bin/{s.powloka} {s.R}/start {s.P}'], start_new_session=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try: o = p.communicate(timeout=60)[0].decode()
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); raise SystemExit(f'ZAWIESZENIE {s.R}\n' + s.raport())
        s.kod = p.returncode; return o
    def raport(s): return ''.join(f'--- {n}\n' + (s.P / n).read_text(errors='replace') for n in ('INSTALL.TXT', 'CPLINSTALL.TXT', 'AAINSTALL.TXT') if (s.P / n).exists())
    def jest(s, n): return (s.R / n).exists()
    def ekran(s): return (s.R / 'na-ekranie').read_text().strip() if s.jest('na-ekranie') else ''
    def pary(s): return [(s.D / n, s.P / 'CPL' / n) for n in PLIKI + ['dspload', 'fw/a.bin']], [(s.F / f'CPL/CPPlugin.{n}', s.P / f'CPL/CPPlugin.{n}') for n in ('so', 'manifest')]
    def stan(s):
        """'stare', 'nowe', 'mieszane' albo 'ZLE' (urwany plik; nowa wtyczka bez nowych plikow na dysku)."""
        a, b = s.pary(); w = []
        for d, z in a + b:
            t = d.read_text(errors='replace') if d.exists() else None
            w.append('n' if z.exists() and t == z.read_text() else 's' if t and t.startswith('star') and t.endswith('\n') else 'Z')
        if (s.D / 'dvd_dm642_cpl.bin').read_text() != 'OBRAZ\ndekoder\n': w.append('Z')
        if 'Z' in w: return 'ZLE ' + ''.join(w)
        if 'n' in w[len(a):] and 's' in w[:len(a)]: return 'ZLE kolejnosc ' + ''.join(w)
        return 'nowe' if set(w) == {'n'} else 'stare' if set(w) == {'s'} else 'mieszane'
    def resztki(s): return [str(f.relative_to(s.R)) for f in (s.R / 'mnt').rglob('*') if f.suffix in ('.new', '.stary')]
    def koniec(s): shutil.rmtree(s.R)
zle = 0
def rownolegle(f, n):
    with futures.ThreadPoolExecutor(2 * (os.cpu_count() or 2)) as p: return list(p.map(f, range(1, n + 1)))
def ok(co, w, r=None):
    global zle; print('OK  ' if w else 'ZLE ', co)
    if not w:
        zle += 1
        if r: print(r.raport(), r.ekran(), r.stan() if r.D.exists() else '')
ALIASY = 'autoload functions hash history integer local login newgrp nohup r stop type'.split()    # wbudowane w pdksh (ksh w CIC)
def skladnia():
    """pdksh rozwija alias takze w "nazwa() {": 2026-12-29 funkcja stop zatrzymala instalator w aucie na 0%."""
    for f in sorted(S.glob('*.sh')):
        t = f.read_text(); zle_nazwy = [n for n in re.findall(r'^\s*(\w+)\s*\(\)', t, re.M) if n in ALIASY]
        p = subprocess.run(['bash', '-O', 'expand_aliases'], input='alias ' + ' '.join(f"{a}='kill -STOP'" for a in ALIASY) + '\nset -n\n' + t, text=True, capture_output=True)
        ok(f'{f.name}: sklada sie takze z aliasami pdksh', not zle_nazwy and p.returncode == 0 and not p.stderr); 
        if p.stderr: print(p.stderr[:300])
def proby(sh):
    print(f'== {sh}'); r = Radio(sh); (r.D / 'strona').write_text('kafelki'); (r.D / 'strona.off').write_text('1'); (r.P / 'CPL/strona').write_text('kafelki'); r.jedz()
    ok('strona z kafelkami z poprzedniej wersji znika z radia, takze gdy jej plik lezy na pendrivie', not (r.D / 'strona').exists() and not (r.D / 'strona.off').exists(), r)
    ok('instalacja nad stara wersja', r.stan() == 'nowe' and r.kod == 0 and r.jest('restart') and r.ekran() == '100 CarPlay jest zainstalowany' or r.stan() == 'nowe' and r.jest('restart'), r)
    ok('galka oddana, flash zamkniety, bez resztek, bez zapisu do zamknietego flasha', (r.R / 'flash').read_text().strip() == 'ro' and r.jest('galka') and not r.resztki() and not r.jest('zapis-ro'), r)
    ok('klucz MFI, stan i przypisany przycisk zostaja; logi na pendrivie', (r.D / 'mfi/identity.pk8').read_text() == 'klucz' and (r.D / 'state.txt').exists() and (r.D / 'przycisk.txt').exists() and (r.P / 'CPLOGS/1/plugin.log').read_text() == 'log' and not (r.D / 'logs/plugin.log').exists(), r)
    ok('ustawienia: wlaczone z pendrive, brakujace skasowane, nosvs sam, ikony wymienione', (r.D / 'logs.on').exists() and (r.D / 'maxfps.txt').exists() and not (r.D / 'autostart.off').exists() and (r.D / 'nosvs.on').exists() and sorted(p.name for p in (r.D / 'icons').iterdir()) == ['i.png'], r)
    ok('CICINFO.TXT bez adresow sieciowych', '00:11' not in (r.P / 'CICINFO.TXT').read_text() and 'QNX' in (r.P / 'CICINFO.TXT').read_text())
    r.jedz(); ok('drugi raz ta sama wersja: nic nie zmienia i nie restartuje', r.stan() == 'nowe' and not r.jest('restart') and r.ekran() == '100 Ta wersja jest już w radiu', r)
    ok('ekran wie, ze CarPlay jest w radiu', (r.R / 'ekran-dostal').read_text().split() == ['cpl', 'has-cpl'])
    r.jedz(wybor='cancel'); ok('Zamknij: bez zmian i restartu', not r.jest('restart') and r.jest('galka'), r)
    r.jedz(wybor='config'); ok('zmiana w Ustawieniach: restart', r.jest('restart'), r)
    r.pisz('ekran-pada', ''); r.jedz(wybor='cpl'); ok('ekran sie wywraca: nic nie instaluje, galka oddana', not r.jest('restart') and r.jest('galka'), r); (r.R / 'ekran-pada').unlink()
    (r.F / 'AAP').mkdir(); (r.F / 'AAP/AAPlugin.so').write_text('aa'); (r.R / 'mnt/hbdebug/aap').mkdir()
    r.pisz('flash-zepsuty', ''); r.jedz(wybor='uncpl'); ok('usuwanie przy zablokowanym flashu: wszystko zostaje i jest blad', r.stan() == 'nowe' and r.ekran().startswith('ERR') and not r.jest('restart'), r); (r.R / 'flash-zepsuty').unlink()
    r.jedz(wybor='uncpl'); ok('usuwanie CarPlay: znika wtyczka i pliki, DSP oddany wczesniej, Android Auto zostaje, restart', r.jest('dsp-oddany') and r.jest('dev/shmem/cpl.live.stop') and not (r.F / 'CPL').exists() and not r.D.exists() and (r.F / 'AAP/AAPlugin.so').exists() and r.jest('restart') and (r.R / 'mnt/hbdebug/aap').exists(), r)
    r.jedz(wybor='uncpl'); ok('usuwanie, gdy nic nie ma: bez bledu', not r.ekran().startswith('ERR'), r)
    r.jedz(wybor='cpl'); ok('instalacja na czyste radio', r.stan() == 'nowe' and r.jest('restart') and 'nie ma klucza MFI' in r.raport(), r); r.koniec()
    # bledy przed podmiana: stara wersja cala
    def blad(co, zmien, oczek, **k):
        r = Radio(sh); zmien(r); r.jedz(**k)
        ok(f'{co}: stara wersja zostaje, blad na ekranie, bez restartu', r.stan() == 'stare' and r.ekran().startswith('ERR') and oczek in r.ekran() and not r.jest('restart') and not r.resztki() and (r.R / 'flash').read_text().strip() == 'ro', r); r.koniec()
    blad('urwany plik na pendrivie', lambda r: (r.P / 'CPL/libcicplay.so').write_text('now'), 'Paczka')
    blad('brakuje pliku na pendrivie', lambda r: (r.P / 'CPL/volbar').unlink(), 'Paczka')
    blad('za malo miejsca wedlug df', lambda r: r.pisz('wolne', '900'), 'miejsca')
    blad('skrypt instalacji nie daje sie wczytac (jak w aucie 2026-12-29)', lambda r: (r.P / 'INSTMENU/cpl.sh').write_text('kill -STOP() {\n}\n'), 'urwał')
    blad('skrypt instalacji konczy sie bez slowa', lambda r: (r.P / 'INSTMENU/cpl.sh').write_text('exit 80\n'), 'urwał')
    blad('nieznany DSP', lambda r: r.pisz('dsp-nieznany', ''), 'DSP')
    blad('flash nie do otwarcia', lambda r: r.pisz('flash-zepsuty', ''), 'wtyczki')
    r = Radio(sh); r.pisz('ciasno', ''); r.pisz('wolne-flash', '0'); r.jedz(); ok('na flashu nie ma miejsca na dwie wersje: stara zastapiona w ostatnim kroku', r.stan() == 'nowe' and r.jest('restart'), r); r.koniec()
    r = Radio(sh); r.pisz('ciasno', ''); r.pisz('ciasno-pada', ''); r.pisz('wolne-flash', '0'); r.jedz(); ok('to samo, ale nowa wtyczka nie wchodzi: wraca stara, blad na ekranie', r.stan() == 'mieszane' and (r.F / 'CPL/CPPlugin.so').read_text().startswith('stara') and r.ekran().startswith('ERR') and not r.resztki(), r); [(r.R / n).unlink() for n in ('ciasno', 'ciasno-pada')]; r.jedz(); ok('  i ponowna instalacja to naprawia', r.stan() == 'nowe', r); r.koniec()
    r = Radio(sh); r.pisz('dsp', '2363004'); r.jedz(); ok('inny DSP: jego dekoder', (r.D / 'h264blob.bin').read_text() == 'dekoder C1A\n', r); r.koniec()
    for t in ('niepasuje', 'zly'): blad(f'dekoder {t}', lambda r: ((r.P / 'CPL/h264blob.bin').write_text(t + '\n'), r.lista()), 'DSP')
    r = Radio(sh); (r.P / 'CPL/h264blob.bin').write_text('nowy dekoder\n'); r.lista(); r.jedz(); ok('nowy dekoder: on i obraz z nim', (r.D / 'dvd_dm642_cpl.bin').read_text() == 'OBRAZ\nnowy dekoder\n' and (r.D / 'h264blob.bin').read_text() == 'nowy dekoder\n', r); r.koniec()
    r = Radio(sh); (r.P / 'MFI').mkdir(); [((r.P / 'MFI' / n).write_text('nowy klucz\n'), (r.P / 'MFI' / n).chmod(0o644)) for n in ('identity.pk8', 'certificate.p7b')]; r.jedz(); ok('klucz MFI z pendrive tylko do odczytu przez radio', (r.D / 'mfi/identity.pk8').read_text() == 'nowy klucz\n' and (r.D / 'mfi/identity.pk8').stat().st_mode & 0o777 == 0o600, r); r.koniec()
    r = Radio(sh); p = r.P / 'INSTMENU/cpl.sh'; p.write_text(p.read_text().replace('    ikony && ustawienia', f'    mv {r.P}/CPL {r.P}/CPLSET {r.P}/ICONS {r.R}/b/\n    ikony && ustawienia')); r.lista(); r.jedz(); ok('pendrive wyjety przed ustawieniami: nic nie kasuje, blad na ekranie', (r.D / 'autostart.off').exists() and (r.D / 'icons/stara.png').exists() and 'Pendrive' in r.ekran(), r); r.koniec()
    # brak miejsca przy N-tej operacji
    r = Radio(sh); r.jedz(); n = int((r.R / 'ile').read_text()); r.koniec()
    def pelny(i):
        r = Radio(sh); r.jedz(brak=i); st = r.stan(); w = not st.startswith('ZLE') and st in ('stare', 'nowe') and not r.resztki() and (r.R / 'flash').read_text().strip() == 'ro'
        if not w: ok(f'brak miejsca od operacji {i}: {st} {r.resztki()}', False, r)
        r.jedz()
        if r.stan() != 'nowe' or r.resztki(): w = False; ok(f'po braku miejsca od {i} ponowna instalacja', False, r)
        r.koniec(); return st, w
    def odciete(i):
        r = Radio(sh); r.jedz(przerwij=i); st = r.stan().split()[0]; w = r.jest('przerwane') and st != 'ZLE'
        if not w: ok(f'przerwane przy {i}: {st}', False, r)
        r.jedz()
        if r.stan() != 'nowe' or r.resztki() or r.jest('zapis-ro'): w = False; ok(f'po przerwaniu przy {i} ponowna instalacja {r.stan()} {r.resztki()}', False, r)
        r.koniec(); return st, w
    for f, co in ((pelny, 'dysk pelny od kazdej z {} operacji: cala stara albo cala nowa wersja'), (odciete, 'zasilanie odciete przy kazdej z {} operacji: zaden plik nie jest urwany')):
        w = rownolegle(f, n); stany = [x[0] for x in w]
        if all(x[1] for x in w): ok(f'{co.format(n)} { {s: stany.count(s) for s in set(stany)} }, ponowna instalacja naprawia', True)
if __name__ == '__main__':
  import testuj_aa
  skladnia()
  for sh in sys.argv[1:] or ['mksh', 'ksh93']: testuj_aa.proby(sh)
  zle += testuj_aa.t.zle
  for sh in sys.argv[1:] or ['mksh', 'ksh93']: proby(sh)
  print(f'BLEDY: {zle}' if zle else 'Wszystko dobrze (0 bledow)'); sys.exit(zle != 0)
