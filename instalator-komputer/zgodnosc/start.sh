#!/bin/ksh
# "Sprawdz zgodnosc radia": tylko odczyt, niczego nie instaluje i nie zapisuje w radiu. Autor: Skupek02, 2026. GPL v3.
# Uruchamia go ten sam copie_scr.sh co instalator, folder pendrive'a jest w E90_PEN.
# Wynik: ZGODNOSC.TXT (wiersze klucz=wartosc), odczytuje go program na komputerze. Dziennik: DIAGNOZA.TXT.
. /tmp/e90_wspolne.sh || exit 80
WYNIK=$E90_PEN/ZGODNOSC.TXT

sprawdz_radio() {
    echo "program=zgodnosc-1" >"$WYNIK" || exit 80
    exec >"$E90_PEN/DIAGNOZA.TXT" 2>&1
    DSP=blad
    if pomocnik; then
        set -- $("$DSPLOAD" image)
        echo "DSP: $*"
        case "$2" in
        2356132-20100420 | 2363004 | 2362340 | 2362232 | 2026684) DSP=$2 ;;
        unreadable | "") ;;
        *) DSP=nieznany ;;
        esac
    fi
    wolne "$DYSK"
    DYSK_KB=$WOLNE
    wolne "$WTYCZKI"
    JEST=
    [ -f "$WTYCZKI/CPL/CPPlugin.so" ] && JEST=carplay
    [ -f "$WTYCZKI/AAP/AAPlugin.so" ] && JEST="$JEST android"
    {
        echo "dsp=$DSP"
        echo "dysk_kb=$DYSK_KB"
        echo "flash_kb=$WOLNE"
        echo "w_radiu=$JEST"
    } >>"$WYNIK"
    utrwal

    if ! cp "$E90_PEN/INSTMENU/instmenu" /tmp/instmenu || ! chmod 755 /tmp/instmenu; then
        echo "nie da sie uruchomic ekranu"
        utrwal
        exit 82
    fi
    INST_STICK=$E90_PEN
    export INST_STICK
    LD_LIBRARY_PATH=/usr/lib:/lib:/lib/dll:/proc/boot:$LD_LIBRARY_PATH /tmp/instmenu check "dsp=$DSP" </dev/null
    echo "sprawdzanie zakonczone, kod $?"
    utrwal
    exit 0
}
sprawdz_radio
