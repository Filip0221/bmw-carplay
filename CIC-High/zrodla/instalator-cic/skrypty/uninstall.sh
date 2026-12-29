#!/bin/ksh
# Usuwa z radia CarPlay (cpl) albo Android Auto (aa), drugiego nie rusza. Autor: Skupek02, 2026. GPL v3.
# Uruchamia go start.sh. Najpierw wtyczka: gdyby nie dala sie usunac, jej pliki na dysku zostaja i dalej dziala.
. /tmp/e90_wspolne.sh || exit 80

# Pliki pojedynczo, zeby bylo wiadomo, ktory zostal; potem pusty folder. Pusta sciezka zatrzymuje skrypt (:?).
usun_folder() {
    CO_USUNAC=${1:?}
    ZOSTALO=0
    for F in "$CO_USUNAC"/* "$CO_USUNAC"/.[!.]*; do
        [ -f "$F" ] || continue
        rm -f "$F"
        if [ -f "$F" ]; then
            echo "zostal $F"
            ZOSTALO=1
        else
            : >"$E90_RESTART"
        fi
    done
    [ "$ZOSTALO" = 0 ] || return 1
    rm -Rf "${CO_USUNAC:?}"
    return 0
}

usun() {
    case "$1" in
    cpl) FOLDER=CPL NA_DYSKU=$DYSK/cpl NAZWA=CarPlay ;;
    aa) FOLDER=AAP NA_DYSKU=$DYSK/aap NAZWA="Android Auto" ;;
    *)
        echo "co usunac: cpl albo aa"
        exit 2
        ;;
    esac
    if [ -z "$E90_PEN" ] || [ ! -d "$E90_PEN" ]; then
        blad "Nie widzę pendrive'a, nic nie usunięte"
        exit 2
    fi
    echo "usuwam $NAZWA"
    krok 5 "Zapisuję logi"
    for F in "$NA_DYSKU"/logs/*; do
        [ -f "$F" ] || continue
        folder "$E90_PEN/UNINSTALL" && folder "$E90_PEN/UNINSTALL/$1" && cp "$F" "$E90_PEN/UNINSTALL/$1/" || echo "log ${F##*/} nie zapisany"
    done
    krok 20 "Usuwam wtyczkę"
    if [ -d "$WTYCZKI/$FOLDER" ]; then
        if ! flash_otworz; then
            blad "Radio nie pozwala zapisać wtyczek"
            exit 85
        fi
        usun_folder "$WTYCZKI/$FOLDER"
        KOD=$?
        flash_zamknij
        if [ "$KOD" != 0 ]; then
            blad "Wtyczki nie da się usunąć"
            exit 86
        fi
    fi
    for D in /mnt/hbuser/*/ro/Plugins/$FOLDER; do
        [ -d "$D" ] || continue
        usun_folder "$D" || { blad "Kopii wtyczki nie da się usunąć"; exit 86; }
    done
    krok 60 "Usuwam pliki"
    if [ -d "$NA_DYSKU" ]; then
        : >"$E90_RESTART"
        rm -Rf "${NA_DYSKU:?}"
        # Dzialajaca wtyczka mogla w tym czasie dopisac log: drugi raz.
        [ -d "$NA_DYSKU" ] && sleep 1 && rm -Rf "${NA_DYSKU:?}"
        if [ -d "$NA_DYSKU" ]; then
            ls -lR "$NA_DYSKU"
            blad "Na dysku zostały pliki"
            exit 86
        fi
    fi
    utrwal
    echo "usuniete: $NAZWA"
    krok 100 "Usunięte: $NAZWA"
    exit 0
}
usun "$1"
