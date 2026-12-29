# Wspolne czesci instalatora "CIC Play". Autor: Skupek02, 2026. GPL v3. Tylko funkcje: samo wczytanie nic nie robi.
#
# Czego nie ma w CIC: expr, rmdir, cmp. "mkdir -p" idzie od /mnt i tam sie wywraca, wiec foldery po jednym.
# Porownuje pliki i restartuje radio program dspload z paczki (autorzy CIC MMI).

DYSK=/mnt/hbdebug
FLASH=/mnt/EFS_RO
WTYCZKI=$FLASH/Hmi/data/ro/Plugins

utrwal() {
    /bin/sync 2>/dev/null
    sync 2>/dev/null
}

# krok PROCENT TEKST: pasek na ekranie. blad TEKST: czerwony ekran.
krok() {
    [ -n "$E90_POSTEP" ] && echo "$*" >"$E90_POSTEP"
    return 0
}
blad() {
    echo "BLAD: $*"
    [ -n "$E90_POSTEP" ] && echo "ERR $*" >"$E90_POSTEP"
    return 0
}

folder() { # folder SCIEZKA: jest albo powstaje
    [ -d "$1" ] && return 0
    mkdir "$1" && return 0
    echo "nie moge utworzyc folderu $1"
    return 1
}

# ROZMIAR: bajty pliku $1, puste gdy nie wiadomo.
rozmiar() {
    ROZMIAR=
    set -- $(ls -l "$1" 2>/dev/null)
    case "$5" in
    '' | *[!0-9]*) return 1 ;;
    esac
    ROZMIAR=$5
}

# WOLNE: wolne KB tam, gdzie lezy $1 (liczba tuz przed kolumna z procentem w df -k), puste gdy nie wiadomo.
wolne() {
    WOLNE=
    POPRZEDNIE=
    for SLOWO in $(df -k "$1" 2>/dev/null); do
        case "$SLOWO" in
        *%)
            case "$POPRZEDNIE" in
            '' | *[!0-9]*) ;;
            *) WOLNE=$POPRZEDNIE ;;
            esac
            ;;
        esac
        POPRZEDNIE=$SLOWO
    done
}

# Program pomocniczy do /tmp, sprawdzony. DSPLOAD: jego sciezka.
pomocnik() {
    DSPLOAD=
    for SKAD in "$E90_PEN/CPL/dspload" "$DYSK/cpl/dspload"; do
        [ -s "$SKAD" ] || continue
        if cp "$SKAD" /tmp/e90_dspload && chmod 755 /tmp/e90_dspload && /tmp/e90_dspload verify /tmp/e90_dspload "$SKAD"; then
            DSPLOAD=/tmp/e90_dspload
            return 0
        fi
    done
    echo "brak sprawnego dspload"
    return 1
}
taki_sam() { "$DSPLOAD" verify "$1" "$2"; }

# Logi z radia na pendrive: CPLOGS/<pierwszy wolny numer 1-30>. Z radia znikaja dopiero po skopiowaniu.
# LOGOW: ile plikow, ZLYCH: ilu sie nie udalo.
zbierz_logi() {
    LOGOW=0
    ZLYCH=0
    [ -d "$DYSK/cpl" ] || return 0
    CEL=
    NR=1
    folder "$E90_PEN/CPLOGS" || { ZLYCH=1; return 1; }
    while [ "$NR" -le 30 ]; do
        if [ ! -d "$E90_PEN/CPLOGS/$NR" ]; then
            CEL="$E90_PEN/CPLOGS/$NR"
            break
        fi
        NR=$((NR + 1))
    done
    if [ -z "$CEL" ] || ! mkdir "$CEL"; then
        echo "logi zostaja w radiu: folder CPLOGS jest pelny (30) albo nie da sie w nim pisac"
        ZLYCH=1
        return 1
    fi
    echo "logi -> CPLOGS/$NR"
    sloginfo >"$CEL/slog.txt" 2>&1 || echo "brak logu systemowego"
    if [ -d "$DYSK/core" ] && mkdir "$CEL/core"; then
        ls -l "$DYSK/core" >"$CEL/core/ls.txt" 2>&1
        for F in "$DYSK"/core/*; do
            [ -f "$F" ] || continue
            cp "$F" "$CEL/core/" || ZLYCH=$((ZLYCH + 1))
        done
    fi
    for F in "$DYSK"/cpl/logs/*; do
        [ -f "$F" ] || continue
        if cp "$F" "$CEL/" && rm -f "$F"; then LOGOW=$((LOGOW + 1)); else ZLYCH=$((ZLYCH + 1)); fi
    done
    utrwal
    echo "logi: $LOGOW plikow, bledow $ZLYCH"
    return 0
}

flash_otworz() {
    utrwal
    mount -uw "$FLASH" || mount -u -w /dev/fs0p3 "$FLASH"
}
flash_zamknij() {
    utrwal
    mount -ur "$FLASH" || mount -u -r /dev/fs0p3 "$FLASH" || echo "pamiec wtyczek zostaje do zapisu, do restartu"
    utrwal
}
