#!/bin/ksh
# Instalator "CIC Play" do CIC High. Autor: Skupek02, 2026. GPL v3.
#
# Tylko ten plik radio uruchamia samo: musi nazywac sie copie_scr.sh, lezec w glownym katalogu pendrive'a i byc zakodowany
# po fabrycznemu (robi to skrypt budowania). Radio wykonuje jego rozkodowana kopie i podaje folder pendrive'a w $1.
# Reszta jest zwyklym tekstem w INSTMENU/ i dziala z /tmp, wiec wyjecie pendrive'a nie urywa skryptu w polowie wiersza.
PATH=/bin:/usr/bin:/sbin:/usr/sbin:/opt/bin:/mnt/EFS_RO/opt/bin:/mnt/EFS_RO/bin:/proc/boot
export PATH
umask 022

uruchom() {
    PEN=$1
    if [ -z "$PEN" ] || [ ! -d "$PEN" ]; then
        echo "CIC: radio nie podalo folderu pendrive'a (\"$PEN\")" >>/tmp/e90_blad.txt
        exit 79
    fi
    for S in start wspolne; do
        if [ ! -s "$PEN/INSTMENU/$S.sh" ] || ! cp "$PEN/INSTMENU/$S.sh" "/tmp/e90_$S.sh"; then
            echo "CIC: nie da sie odczytac INSTMENU/$S.sh. Skopiuj cala paczke jeszcze raz." >"$PEN/INSTALL.TXT"
            exit 79
        fi
    done
    E90_PEN=$PEN
    export E90_PEN
    ksh /tmp/e90_start.sh
    exit $?
}
uruchom "$1"
