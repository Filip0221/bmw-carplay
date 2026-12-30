#!/bin/ksh
# Instaluje CarPlay w CIC High. Autor: Skupek02, 2026. GPL v3. Uruchamia go start.sh. Raport: CPLINSTALL.TXT.
#
# Zasada: dopoki cos moze sie nie udac, radio ma stara, dzialajaca wersje.
#   1. sprawdzenie paczki i wolnego miejsca (nic sie nie zmienia)
#   2. wszystkie nowe pliki obok starych, jako NAZWA.new, kazdy porownany z pendrive'em
#   3. dopiero gdy sa wszystkie: podmiana nazw, wtyczka na koncu
# Przerwanie w 1 i 2 niczego nie psuje. Przerwanie w 3 naprawia ponowna instalacja, a zaden plik nie jest urwany.
. /tmp/e90_wspolne.sh || exit 80

PACZKA=$E90_PEN/CPL
DOM=$DYSK/cpl
CEL=$WTYCZKI/CPL
OBRAZ=/tmp/e90_dsp.bin
CZEKA=/tmp/e90_czeka        # co jest przygotowane: "PRAWA SCIEZKA" w wierszu
ZMIANA=0
FLASH_OTWARTY=0
CIASNO=

zmienione() {
    ZMIANA=1
    : >"$E90_RESTART"
}
# obok SKAD DOKAD PRAWA: sprawdzona kopia jako DOKAD.new; 1: nie wyszlo i nic po sobie nie zostawia
obok() {
    # chmod przed porownaniem, ktore chwile trwa: cp w CIC daje kopii prawa oryginalu
    cp "$1" "$2.new" && chmod "$3" "$2.new" && taki_sam "$2.new" "$1" && return 0
    rm -f "${2:?}.new"
    echo "nie skopiowalo sie: $2"
    return 1
}
przygotuj() { # do podmiany w kroku 3
    taki_sam "$2" "$1" && return 0
    obok "$1" "$2" "$3" && echo "$3 $2" >>"$CZEKA"
}
wgraj() { # jeden plik od razu
    taki_sam "$2" "$1" && return 0
    obok "$1" "$2" "$3" && mv -f "$2.new" "$2" || return 1
    echo "nowy $2"
    zmienione
}
podmien() {
    [ -s "$CZEKA" ] || return 0
    utrwal
    while read PRAWA GDZIE; do
        zmienione
        if ! mv -f "$GDZIE.new" "$GDZIE"; then
            echo "nie podmienilo sie: $GDZIE"
            return 1
        fi
        echo "nowy $GDZIE"
    done <"$CZEKA"
    rm -f /tmp/e90_czeka
    utrwal
    return 0
}
# Sprzata wszystko, co nie weszlo w zycie.
porzuc() {
    for F in "$DOM"/*.new "$DOM"/mfi/*.new "$DOM"/fw/*.new "$DOM"/icons/*.new "$DOM"/CPPlugin.*.stary; do
        [ -f "$F" ] && rm -f "$F"
    done
    if [ "$FLASH_OTWARTY" = 1 ]; then
        for F in "$CEL"/*.new; do
            [ -f "$F" ] && rm -f "$F"
        done
        flash_zamknij
        FLASH_OTWARTY=0
    fi
    rm -f /tmp/e90_czeka /tmp/e90_dsp.bin
}
# Nie "stop": pdksh w CIC ma alias stop i na takiej funkcji caly skrypt konczy sie bledem skladni.
przerwij() {
    porzuc
    [ "$ZMIANA" = 0 ] && echo "stara wersja zostaje bez zmian"
    blad "$1"
    utrwal
    exit 86
}

# ---- 1 ----
# Oprogramowanie DSP w radiu, zanim cokolwiek sie zmieni. DEKODER: plik z pendrive'a do niego.
sprawdz_dsp() {
    DEKODER=
    set -- $("$DSPLOAD" image)
    echo "DSP w radiu: $*"
    case "$2" in
    2356132-20100420) DEKODER=$PACZKA/h264blob.bin ;;
    2363004 | 2362340 | 2362232 | 2026684) DEKODER=$PACZKA/h264blob_$2.bin ;;
    *) return 1 ;;
    esac
    echo "dekoder: ${DEKODER##*/}"
    [ -f "$DEKODER" ] && "$DSPLOAD" blob "$DEKODER"
}
sprawdz_miejsce() {
    POTRZEBA=4700               # obraz DSP z dekoderem, sam dekoder i zapas, KB
    for F in libcicplay.so CPPlugin.xml auxsrc volbar cicaalive dspload; do
        taki_sam "$DOM/$F" "$PACZKA/$F" >/dev/null && continue
        rozmiar "$PACZKA/$F" && POTRZEBA=$((POTRZEBA + ROZMIAR / 1024 + 1))
    done
    wolne "$DYSK"
    echo "na dysku wolne ${WOLNE:-nie wiadomo} KB, potrzeba najwyzej $POTRZEBA KB"
    [ -z "$WOLNE" ] && return 0
    [ "$WOLNE" -ge "$POTRZEBA" ]
}

# ---- 2 ----
# Obraz DSP powstaje z tego, ktory jest w radiu, i dekodera z pendrive'a. Oba wchodza razem w kroku 3: dspload nie
# wlacza obrazu, do ktorego dekoder obok nie pasuje.
przygotuj_dsp() {
    # Dziala Android Auto: DSP widzi jego obraz zamiast fabrycznego. Odlaczenie jest do restartu radia.
    if "$DSPLOAD" linked "$DYSK/aap/dvd_dm642_aa.bin"; then
        echo "odlaczam obraz DSP Android Auto"
        : >"$E90_RESTART"
        "$DSPLOAD" off || return 1
    fi
    "$DSPLOAD" patch "$OBRAZ" "$DEKODER"
    KOD=$?
    [ "$KOD" = 0 ] || { echo "dspload patch: kod $KOD (6: dekoder nie pasuje do tego radia)"; return 1; }
    przygotuj "$DEKODER" "$DOM/h264blob.bin" 644 && przygotuj "$OBRAZ" "$DOM/dvd_dm642_cpl.bin" 644
}
przygotuj_dysk() {
    przygotuj "$PACZKA/cicaalive" "$DOM/cicaalive" 755 &&
        przygotuj "$PACZKA/dspload" "$DOM/dspload" 755 &&
        przygotuj "$PACZKA/libcicplay.so" "$DOM/libcicplay.so" 644 &&
        przygotuj "$PACZKA/CPPlugin.xml" "$DOM/CPPlugin.xml" 644 &&
        przygotuj "$PACZKA/auxsrc" "$DOM/auxsrc" 755 &&
        przygotuj "$PACZKA/volbar" "$DOM/volbar" 755 || return 1
    for F in "$PACZKA"/fw/*.bin; do
        [ -f "$F" ] || continue
        przygotuj "$F" "$DOM/fw/${F##*/}" 644 || return 1
    done
    # Klucz MFi: tylko para z pendrive'a. Bez niej zostaje ten, ktory jest w radiu.
    if [ -f "$E90_PEN/MFI/certificate.p7b" ] && [ -f "$E90_PEN/MFI/identity.pk8" ]; then
        umask 077                   # klucza nikt inny nie czyta, takze w trakcie kopiowania
        przygotuj "$E90_PEN/MFI/certificate.p7b" "$DOM/mfi/certificate.p7b" 600 &&
            przygotuj "$E90_PEN/MFI/identity.pk8" "$DOM/mfi/identity.pk8" 600
        KOD=$?
        umask 022
        [ "$KOD" = 0 ] || return 1
    elif [ ! -f "$DOM/mfi/identity.pk8" ]; then
        echo "UWAGA: ani pendrive, ani radio nie ma klucza MFI, CarPlay sie nie polaczy"
    fi
    return 0
}
wtyczka_ta_sama() {
    taki_sam "$CEL/CPPlugin.so" "$PACZKA/CPPlugin.so" && taki_sam "$CEL/CPPlugin.manifest" "$PACZKA/CPPlugin.manifest"
}
# Wtyczka lezy w malej pamieci flash, na co dzien tylko do odczytu. CIASNO: czego nie da sie polozyc obok starego.
przygotuj_wtyczke() {
    if wtyczka_ta_sama && [ ! -f "$CEL/CPPlugin.xml" ]; then
        echo "wtyczka ta sama"
        return 0
    fi
    flash_otworz || { echo "nie da sie otworzyc pamieci wtyczek"; return 1; }
    FLASH_OTWARTY=1
    folder "$WTYCZKI" && folder "$CEL" || return 1
    for F in "$CEL"/*.new "$CEL"/.CPPlugin.*.new; do    # po przerwanej instalacji, takze starym instalatorem
        [ -f "$F" ] && rm -f "$F"
    done
    for K in so manifest; do
        przygotuj "$PACZKA/CPPlugin.$K" "$CEL/CPPlugin.$K" 555 && continue
        [ -f "$CEL/CPPlugin.$K" ] || return 1
        utrwal
        wolne "$CEL"
        rozmiar "$CEL/CPPlugin.$K"
        STARY=${ROZMIAR:-0}
        rozmiar "$PACZKA/CPPlugin.$K"
        [ -n "$WOLNE" ] || { echo "nie wiadomo, ile jest miejsca na wtyczke"; return 1; }
        # Miejsce jest, a zapis sie nie udal: to awaria, starego pliku nie ruszac.
        [ $((WOLNE * 1024)) -ge "$ROZMIAR" ] && { echo "pamiec wtyczek nie przyjmuje zapisu"; return 1; }
        if [ $((WOLNE * 1024 + STARY)) -lt "$ROZMIAR" ]; then
            echo "za malo miejsca na CPPlugin.$K, takze po usunieciu starego"
            return 1
        fi
        # Stary plik na dysk, zeby bylo co oddac, gdy nowy nie wejdzie.
        cp "$CEL/CPPlugin.$K" "$DOM/CPPlugin.$K.stary" && taki_sam "$DOM/CPPlugin.$K.stary" "$CEL/CPPlugin.$K" || return 1
        echo "CPPlugin.$K: obok starego sie nie miesci, zastapi go w ostatnim kroku"
        CIASNO="$CIASNO $K"
    done
    return 0
}

# ---- 3 ----
dokoncz_wtyczke() {
    [ "$FLASH_OTWARTY" = 1 ] || return 0
    for K in $CIASNO; do
        zmienione
        rm -f "${CEL:?}/CPPlugin.$K"
        utrwal
        if ! cp "$PACZKA/CPPlugin.$K" "$CEL/CPPlugin.$K" || ! taki_sam "$CEL/CPPlugin.$K" "$PACZKA/CPPlugin.$K"; then
            echo "nowy CPPlugin.$K nie wszedl, wraca stary"
            rm -f "${CEL:?}/CPPlugin.$K"
            cp "$DOM/CPPlugin.$K.stary" "$CEL/CPPlugin.$K"
        fi
        chmod 555 "$CEL/CPPlugin.$K"
    done
    rm -f "${CEL:?}/CPPlugin.xml"   # bardzo stare wersje mialy go tutaj
    wtyczka_ta_sama
    WYNIK=$?
    ls -l "$CEL"
    flash_zamknij
    FLASH_OTWARTY=0
    return $WYNIK
}

# ---- ustawienia z CPLSET ----
# Nie ma ich na pendrivie: w radiu zostaje, jak jest.
USTAW="logs.on name.txt drive.txt buttons.txt offdelay.txt popups.on volbar.off apnnav.on"
# Nie ma ich na pendrivie: w radiu znikaja.
JAK_NA_PENDRIVIE="nosvs.on start.off przycisk.off"
ustawienia() {
    for N in $USTAW; do
        [ -f "$E90_PEN/CPLSET/$N" ] && wgraj "$E90_PEN/CPLSET/$N" "$DOM/$N" 644
    done
    for N in strona strona.off; do      # wersja 2026.12.28-E90 miala strone z kafelkami
        [ -f "$DOM/$N" ] && rm -f "${DOM:?}/$N" && echo "skasowany $N" && zmienione
    done
    # Radio bez wykupionego sterowania glosem (nie ma 00170001.swt): mikrofon dziala dopiero z nosvs.on.
    GLOS=nie_wiadomo
    for D in /mnt/persistency /mnt/HBpersistence; do
        [ -d "$D" ] || continue
        GLOS=brak
        [ -f "$D/00170001.swt" ] && GLOS=jest
        break
    done
    echo "sterowanie glosem w radiu: $GLOS"
    WIECEJ=
    [ -f "$E90_PEN/CPLSET/switches.list" ] && WIECEJ=$(cat "$E90_PEN/CPLSET/switches.list")
    for N in $JAK_NA_PENDRIVIE $WIECEJ; do
        N=${N%[!A-Za-z0-9._-]}      # koniec wiersza z Windowsa
        case "$N" in '' | */* | .* | -*) continue ;; esac
        if [ -f "$E90_PEN/CPLSET/$N" ]; then
            wgraj "$E90_PEN/CPLSET/$N" "$DOM/$N" 644
        elif ! pendrive_jest; then
            return 1
        elif [ "$N" = nosvs.on ] && [ "$GLOS" = brak ]; then
            [ -f "$DOM/$N" ] || { : >"$DOM/$N" && chmod 644 "$DOM/$N" && zmienione; }
        elif [ -f "$DOM/$N" ]; then
            rm -f "${DOM:?}/$N" && echo "skasowany $N" && zmienione
        fi
    done
    return 0
}
# Ikona wyjscia w CarPlay: jest folder ICONS, to w radiu zostaje dokladnie to, co w nim.
ikony() {
    [ -d "$E90_PEN/ICONS" ] || return 0
    for F in "$DOM"/icons/*; do
        [ -f "$F" ] && [ ! -f "$E90_PEN/ICONS/${F##*/}" ] || continue
        pendrive_jest || return 1
        rm -f "$F"
    done
    for F in "$E90_PEN"/ICONS/*.png "$E90_PEN"/ICONS/*.PNG "$E90_PEN"/ICONS/label.txt; do
        [ -f "$F" ] && wgraj "$F" "$DOM/icons/${F##*/}" 644
    done
    return 0
}
# Druga lista wtyczek, w niektorych radiach.
druga_lista() {
    for D in /mnt/hbuser/*/ro/Plugins; do
        [ -d "$D" ] || continue
        folder "$D/CPL" || continue
        rm -f "${D:?}/CPL/CPPlugin.xml"
        wgraj "$PACZKA/CPPlugin.manifest" "$D/CPL/CPPlugin.manifest" 644
    done
}
# Tylko odczyt: co to za radio i ile ma miejsca. Adresy sieciowe sa wyciete.
dane_radia() {
    {
        uname -a
        df -k
        pidin info
        pidin -p HmiMain mem
        pidin -f nab
        ifconfig -a | while IFS= read -r W || [ -n "$W" ]; do
            case "$W" in
            *"address: "*) echo "${W%%address: *}address: -" ;;
            *) echo "$W" ;;
            esac
        done
        ls -l /proc/boot /lib/dll /usr/lib/dll
        ls -lR "$WTYCZKI"
        ls -l "$DYSK" "$DOM"
    } >"$E90_PEN/CICINFO.TXT" 2>&1
}

instaluj() {
    echo "instalacja CarPlay" >"$E90_PEN/CPLINSTALL.TXT" || exit 80
    exec >>"$E90_PEN/CPLINSTALL.TXT" 2>&1
    krok 2 "Sprawdzam pendrive"
    sprawdz_liste "$PACZKA/LISTA.TXT" || przerwij "Paczka niepełna. Skopiuj ją jeszcze raz"
    pomocnik || przerwij "Uszkodzony plik CPL/dspload"
    sprawdz_dsp || przerwij "Ten CarPlay nie zna DSP tego radia"
    krok 8 "Sprawdzam miejsce w radiu"
    for D in "$DOM" "$DOM/mfi" "$DOM/icons" "$DOM/fw"; do
        folder "$D" || przerwij "Dysk radia nie przyjmuje plików"
    done
    porzuc                      # po przerwanej instalacji
    sprawdz_miejsce || przerwij "Za mało miejsca na dysku radia"

    krok 15 "Przygotowuję obraz i dźwięk"
    przygotuj_dsp || przerwij "Obrazu DSP nie da się przygotować"
    krok 45 "Kopiuję pliki"
    przygotuj_dysk || przerwij "Kopiowanie na dysk się nie udało"
    krok 65 "Przygotowuję wtyczkę"
    przygotuj_wtyczke || przerwij "Kopiowanie wtyczki się nie udało"

    krok 75 "Włączam nową wersję"
    podmien || przerwij "Podmiana przerwana. Zainstaluj jeszcze raz"
    dokoncz_wtyczke || przerwij "Wtyczka przerwana. Zainstaluj jeszcze raz"
    porzuc

    krok 85 "Zapisuję ustawienia"
    ikony && ustawienia && pendrive_jest || przerwij "Pendrive wyjęty za wcześnie. Zainstaluj jeszcze raz"
    druga_lista
    krok 95 "Odczytuję dane radia"
    dane_radia
    utrwal
    if [ "$ZMIANA" = 1 ]; then
        echo "zainstalowane"
        krok 100 "CarPlay jest zainstalowany"
    else
        echo "ta wersja juz byla"
        krok 100 "Ta wersja jest już w radiu"
    fi
    exit 0
}
instaluj
