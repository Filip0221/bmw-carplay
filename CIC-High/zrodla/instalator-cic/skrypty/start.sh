#!/bin/ksh
# Przebieg "CIC Play": ekran, logi, instalacja albo usuniecie, restart. Autor: Skupek02, 2026. GPL v3.
# Uruchamia go copie_scr.sh z /tmp, folder pendrive'a jest w E90_PEN. Raport: INSTALL.TXT.
#
# Umowa z ekranem (program instmenu, autorzy jmalm i scrypt_tokens), wszystko w /tmp:
#   inst_choice    wybor kierowcy: both, cpl, aa, uncpl, unaa, cancel albo nic
#   inst_progress  "SEG od do plik TYTUL": postep czytany z podanego pliku; "PROCENT TEKST"
#   inst_logs      COPYING, potem DONE ile albo ERR ile
#   e90_dziala     numer procesu, ktory teraz pracuje: dopoki zyje, kolko na ekranie sie kreci
#   inst_reboot    plik jest: na koniec trzeba zrestartowac radio
EKRAN=/tmp/instmenu
WYBOR=/tmp/inst_choice
PASEK=/tmp/inst_progress
RESTART=/tmp/inst_reboot
LOGI=/tmp/inst_logs
DZIALA=/tmp/e90_dziala
CZESC=/tmp/e90_postep

. /tmp/e90_wspolne.sh || exit 80

logi_w_tle() {
    echo COPYING >"$LOGI"
    zbierz_logi
    zbierz_logi_aa
    if [ "$ZLYCH" = 0 ]; then echo "DONE $LOGOW" >"$LOGI"; else echo "ERR $LOGOW" >"$LOGI"; fi
}

# Ekran sie skonczyl: galka wraca do radia, takze gdy ekran sam jej nie oddal.
oddaj_galke() {
    wait "$PID_LOGI"
    wait "$PID_EKRAN"
    echo "ekran zakonczony, kod $?"
    "$EKRAN" restore
    echo "galka oddana, kod $?"
    utrwal
}

zrestartuj() {
    utrwal
    if pomocnik; then
        "$DSPLOAD" sysreboot
        echo "restart sie nie udal, kod $?"
    else
        echo "bez dspload nie ma jak zrestartowac radia: wylacz i wlacz zaplon"
    fi
    utrwal
}

# wykonaj SKRYPT TYTUL ARGUMENT [OD DO]: skrypt dziala z /tmp, jego postep widac na pasku, na odcinku od OD do DO procent.
wykonaj() {
    rm -f /tmp/e90_postep
    echo "SEG ${4:-0} ${5:-100} $CZESC $2" >"$PASEK"
    if [ ! -s "$E90_PEN/INSTMENU/$1" ] || ! cp "$E90_PEN/INSTMENU/$1" /tmp/e90_czesc.sh; then
        echo "nie da sie odczytac INSTMENU/$1"
        echo "ERR Brak pliku INSTMENU/$1 na pendrivie" >"$CZESC"
        return 79
    fi
    echo "1 Zaczynam" >"$CZESC"
    E90_POSTEP=$CZESC E90_RESTART=$RESTART ksh /tmp/e90_czesc.sh "$3" &
    PID_CZESCI=$!
    echo "$PID_CZESCI" >"$DZIALA"
    wait "$PID_CZESCI"
    KONIEC=$?
    # Ekran czeka na "100" albo "ERR". Skrypt, ktory padl bez slowa, zostawilby go tak na zawsze.
    OSTATNI=
    [ -s "$CZESC" ] && read OSTATNI <"$CZESC"
    case "$OSTATNI" in
    "ERR "* | "100 "*) ;;
    *)
        echo "skrypt $1 urwal sie, kod $KONIEC, ostatni krok: $OSTATNI"
        echo "ERR Skrypt się urwał (kod $KONIEC). Szczegóły: INSTALL.TXT" >"$CZESC"
        [ "$KONIEC" = 0 ] && KONIEC=85
        ;;
    esac
    return $KONIEC
}
# Oba: najpierw samo sprawdzenie Android Auto, zeby brak certyfikatu nie wyszedl dopiero po wgraniu CarPlay.
oba() {
    wykonaj aa.sh "ANDROID AUTO" sprawdz 0 5 || return $?
    wykonaj cpl.sh CARPLAY "" 5 50 || return $?
    wykonaj aa.sh "ANDROID AUTO" "" 50 100
}

start() {
    echo "CIC Play" >"$E90_PEN/INSTALL.TXT" || exit 80
    exec >>"$E90_PEN/INSTALL.TXT" 2>&1
    date 2>/dev/null
    WERSJA=
    [ -f "$E90_PEN/VERSION" ] && read WERSJA <"$E90_PEN/VERSION"
    echo "paczka ${WERSJA:-bez pliku VERSION}, pendrive $E90_PEN"

    # Na pendrivie moze byc CarPlay, Android Auto albo oba. Usuwanie dziala zawsze.
    MA=
    [ -s "$E90_PEN/CPL/LISTA.TXT" ] && [ -s "$E90_PEN/INSTMENU/cpl.sh" ] && MA=cpl
    [ -s "$E90_PEN/AAP/LISTA.TXT" ] && [ -s "$E90_PEN/INSTMENU/aa.sh" ] && MA="$MA aa"
    echo "na pendrivie: ${MA:-nic}"
    [ -n "$MA" ] || {
        echo "nie ma ani folderu CPL, ani AAP: skopiuj cala paczke"
        utrwal
        exit 81
    }
    rm -f "$E90_PEN/AAINSTALL.TXT"
    JEST=
    [ -f "$WTYCZKI/CPL/CPPlugin.so" ] && JEST="has-cpl"
    [ -f "$WTYCZKI/AAP/AAPlugin.so" ] && JEST="$JEST has-aa"
    echo "w radiu: ${JEST:-nic}"

    # Resztki poprzedniego razu: stare "100" od razu zamkneloby pasek.
    rm -f /tmp/inst_choice /tmp/inst_progress /tmp/inst_reboot /tmp/inst_logs /tmp/e90_postep /tmp/e90_dziala
    if ! cp "$E90_PEN/INSTMENU/instmenu" "$EKRAN" || ! chmod 755 "$EKRAN"; then
        echo "nie da sie uruchomic ekranu"
        utrwal
        exit 82
    fi
    INST_STICK=$E90_PEN
    export INST_STICK
    LD_LIBRARY_PATH=/usr/lib:/lib:/lib/dll:/proc/boot:$LD_LIBRARY_PATH "$EKRAN" $MA $JEST </dev/null >/dev/null 2>&1 &
    PID_EKRAN=$!
    logi_w_tle &
    PID_LOGI=$!

    while [ ! -s "$WYBOR" ] && kill -0 "$PID_EKRAN" 2>/dev/null; do sleep 1; done
    CO=
    [ -s "$WYBOR" ] && read CO <"$WYBOR"
    echo "wybor: ${CO:-brak, ekran sie zamknal}"

    KOD=0
    case "$CO" in
    both | cpl | aa | uncpl | unaa)
        echo "0 FINISHING THE LOG COPY" >"$PASEK"
        echo "$PID_LOGI" >"$DZIALA"
        wait "$PID_LOGI"            # nikt inny nie rusza logow, dopoki sie kopiuja
        ;;
    esac
    case "$CO" in
    both) oba || KOD=$? ;;
    cpl) wykonaj cpl.sh CARPLAY || KOD=$? ;;
    aa) wykonaj aa.sh "ANDROID AUTO" || KOD=$? ;;
    uncpl) wykonaj uninstall.sh CARPLAY cpl || KOD=$? ;;
    unaa) wykonaj uninstall.sh "ANDROID AUTO" aa || KOD=$? ;;
    *)
        oddaj_galke
        [ -f "$RESTART" ] && zrestartuj     # zmiana w Ustawieniach
        exit 0
        ;;
    esac
    echo "koniec czesci $CO, kod $KOD"
    if [ -f "$RESTART" ]; then
        if [ "$KOD" = 0 ]; then
            echo "100 DONE - RESTARTING CIC" >"$PASEK"
            sleep 4
        else
            sleep 8                 # blad ma zostac chwile na ekranie
        fi
        zrestartuj
    fi
    oddaj_galke
    exit 0
}
start
