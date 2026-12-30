# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Polskie teksty strony CarPlay w NBT (przeróbka Skupek02). Klucz to angielski tekst autorów nbt-aacp.

Teksty są w dwóch miejscach paczki: baza NbtAndroidAuto_ALL_Texts.zip (po jednym pliku na język iDrive) i atrybuty
text="..." w NbtAndroidAuto.xml (pola wyboru biorą tekst tylko stamtąd). Polskiego pliku języka autorzy nie mają i nie
wiadomo, po jaki sięga iDrive ustawione na polski, dlatego polski tekst idzie do wszystkich dziesięciu.
Nazwy i opisy na listach wyboru ("Full screen", "Only at startup"...) są wkompilowane w libNbtAndroidAutoMain.so i bez
QNX zostają po angielsku.
"""
import io
import re
import zipfile
from xml.sax.saxutils import escape, unescape
import xml.etree.ElementTree as ET

PL = {
    'Connect phone via USB': 'Podłącz telefon przez USB',
    'No phone connected': 'Brak telefonu',
    'Starting ...': 'Uruchamianie ...',
    'Device connected': 'Telefon połączony',
    'Reconnect the phone': 'Podłącz telefon ponownie',
    'Unsupported device': 'Nieobsługiwany telefon',
    'Service not running': 'Usługa nie działa',
    'Connect only the phone': 'Podłącz tylko telefon',
    'Picture mode': 'Tryb obrazu',
    'Split screen': 'Podzielony ekran',
    'Full width': 'Pełna szerokość',
    'Tip: 16:9 + split screen': 'Rada: 16:9 + podział',
    'Widescreen: a bit softer': 'Szeroki: mniej ostry',
    'To switch: unplug phone': 'Zmiana: odłącz telefon',
    'Split screen (active)': 'Podzielony (włączony)',
    'Full width (active)': 'Pełna szer. (włączona)',
    'Picture mode saved': 'Tryb obrazu zapisany',
    'Restart service': 'Uruchom usługę ponownie',
    'Service restarting': 'Usługa startuje ponownie',
    'Restart system': 'Uruchom system ponownie',
    'Reboot head unit now?': 'Uruchomić radio ponownie?',
    'Restart now': 'Uruchom teraz',
    'Rebooting ...': 'Ponowne uruchamianie ...',
    'Not yet: 30 s after boot': 'Poczekaj 30 s od startu',
    'Restart already running': 'Radio już startuje ponownie',
    'Open the page again': 'Otwórz stronę ponownie',
    'Diagnostic server not reachable': 'Brak połączenia z diagnostyką',
    'Reset refused by the unit': 'Radio odmówiło restartu',
    'No answer from diagnostic server': 'Diagnostyka nie odpowiada',
    'Start at boot: on': 'Start z radiem: wł.',
    'Start at boot: off': 'Start z radiem: wył.',
    'Setting saved': 'Ustawienie zapisane',
    'Start at boot': 'Start z radiem',
    'Show widget at startup: on': 'Widżet przy starcie: wł.',
    'Show widget at startup: off': 'Widżet przy starcie: wył.',
    'Show widget at startup': 'Widżet przy starcie',
    'Decoder: Software': 'Dekoder: programowy',
    'Decoder: Hardware': 'Dekoder: sprzętowy',
    'Decoder': 'Dekoder',
    'Widget size: Full width': 'Widżet: pełna szerokość',
    'Widget size: Small': 'Widżet: mały',
    'Widget size: Trip only': 'Widżet: tylko podróż',
    'Widget size: Car only': 'Widżet: tylko auto',
    'Widget size': 'Rozmiar widżetu',
    'Please restart the system': 'Uruchom radio ponownie',
    'Settings': 'Ustawienia',
    'Settings.': 'Ustawienia.',
    'Reset': 'Resetuj',
    'Reset all values?': 'Przywrócić wszystkie ustawienia?',
    'Yes': 'Tak',
    'No': 'Nie',
    'Reboot': 'Uruchom ponownie',
    'Listen to CarPlay / Android Auto': 'Słuchaj CarPlay / Android Auto',
    'Listen to Apple CarPlay': 'Słuchaj Apple CarPlay',
    'Listen to Android Auto': 'Słuchaj Android Auto',
    'Press OPTION for': 'Naciśnij OPTION:',
    'Press OPTION for settings': 'OPTION: ustawienia',
    'Options marked * apply after System > Reboot': 'Opcje z * działają po: System > Uruchom ponownie',
    'Hold BACK to go to': 'Przytrzymaj BACK, aby',
    'previous screen in iDrive.': 'wrócić do iDrive.',
    'Hold BACK for iDrive': 'Przytrzymaj BACK: iDrive',
    'USB device not enabled': 'Telefon USB niezaznaczony',
    'About': 'Informacje',
    'Reboot and use slot A': 'Uruchom ponownie ze slotu A',
    'Reboot and use slot B': 'Uruchom ponownie ze slotu B',
    'Reboot head unit and use slot A?': 'Uruchomić radio ze slotu A?',
    'Reboot head unit and use slot B?': 'Uruchomić radio ze slotu B?',
    'Logging': 'Logi',
    '* Applies after a reboot': '* Działa po ponownym uruchomieniu',
    'Dead reckoning': 'Pozycja bez GPS',
    'Reset dead reckoning learning': 'Wyzeruj naukę pozycji bez GPS',
    'Reset dead reckoning learning?': 'Wyzerować naukę pozycji bez GPS?',
    'Connections': 'Połączenia',
    'Display': 'Ekran',
    'Sound': 'Dźwięk',
    'Interaction': 'Sterowanie',
    'Navigation': 'Nawigacja',
    'Wired (uses USB)': 'Po kablu (USB)',
    'Wireless (uses Bluetooth and Wi-Fi)': 'Bezprzewodowo (Bluetooth i Wi-Fi)',
    'Use CarPlay / Android Auto over USB with:': 'CarPlay / Android Auto przez USB z telefonem:',
    'Manage USB devices': 'Zarządzaj urządzeniami USB',
    'Forget the following USB devices:': 'Zapomnij te urządzenia USB:',
    'Use CarPlay / Android Auto wirelessly with:': 'CarPlay / Android Auto bez kabla z telefonem:',
    'Manage Bluetooth devices': 'Zarządzaj urządzeniami Bluetooth',
    'Bring session to front': 'Otwieraj obraz telefonu',
    'Reboot head unit for changes to take effect.': 'Zmiana zadziała po ponownym uruchomieniu radia.',
    'Keep telephone connected': 'Utrzymuj połączenie telefonu',
    'Layout': 'Układ',
    'Driver side': 'Strona kierowcy',
    'Suggested Appearance': 'Wygląd jasny lub ciemny',
    'Overlay': 'Nakładka',
    'Show volume changes': 'Pokazuj zmianę głośności',
    'Playback method': 'Sposób odtwarzania',
    'Forward controller buttons when a session is running': 'Przyciski iDrive sterują telefonem',
    'Forward buttons': 'Przekazywane przyciski',
    'BMW app': 'Ikona auta',
    'Developer Options': 'Opcje zaawansowane',
    'Uninstall': 'Odinstaluj',
    'Uninstall CarPlay / Android Auto support?': 'Odinstalować CarPlay / Android Auto?',
    'Could not queue the uninstall': 'Nie udało się zlecić odinstalowania',
    '(no entries)': '(brak)',
    # tylko w XML
    'Always resume playback when displaying the image': 'Wznawiaj muzykę po powrocie do obrazu',
    'Decode picture in software *': 'Dekoduj obraz programowo *',
    'Enable SSH and SFTP on port 8000': 'Włącz SSH i SFTP na porcie 8000',
    'Enable persistent logging *': 'Zachowuj logi po restarcie *',
    'Enable web interface on port 8000': 'Włącz panel w przeglądarce, port 8000',
    'Hide image': 'Ukryj obraz',
    'Hold BACK button to open CarPlay / Android Auto': 'Przytrzymaj BACK, aby otworzyć CarPlay / Android Auto',
    'Hold steering wheel voice button for Siri / Gemini': 'Przytrzymaj przycisk głosu: Siri / Gemini',
    'Limit display rate to 30 FPS *': 'Ogranicz obraz do 30 kl./s *',
    'Limit supplied power for connected device': 'Ogranicz ładowanie podłączonego telefonu',
    'Logging since the last start': 'Logi od ostatniego uruchomienia',
    'Mute audio when announcing navigation': 'Wycisz muzykę przy komunikatach nawigacji',
    "Offer CarPlay / Android Auto data from vehicle's GPS": 'Podawaj telefonowi pozycję z GPS auta',
    'Phone button shows Favourites first': 'Przycisk telefonu pokazuje najpierw ulubione',
    'Restore audio source when session ends': 'Po rozłączeniu wróć do poprzedniego źródła',
    'Resume playback when session starts': 'Wznawiaj muzykę po połączeniu',
    'Rounded corners in CarPlay': 'Zaokrąglone rogi w CarPlay',
    'Sessions logged: 0': 'Zapisane sesje: 0',
    'Show directions in cluster / HUD': 'Wskazówki trasy na zegarach / HUD',
    'Show frame rate': 'Pokazuj liczbę klatek',
    'Show overlay on the left side': 'Nakładka po lewej stronie',
    'Show speed limit': 'Pokazuj ograniczenie prędkości',
    'Slot A (in use):': 'Slot A (działa):',
    'Space used: 0.0 MB of 20 MB': 'Zajęte: 0.0 MB z 20 MB',
    'Storage: 0 MB free of 0 MB': 'Pamięć: 0 MB wolne z 0 MB',
    'Use controller touchpad in CarPlay / Android Auto': 'Płytka dotykowa iDrive w CarPlay / Android Auto',
}

# Zostają bez zmian: nazwy własne oraz informacje o autorach i licencji
BEZ_ZMIAN = {
    'CarPlay / Android Auto', 'Apple CarPlay', 'Android Auto', 'System', 'OK', 'Slot B:',
    'NBT AACP, CarPlay and Android Auto for BMW NBT', '\u00a9 2026 Valentin Radu. All rights reserved.',
    'https://github.com/valinet/nbt-android-auto', 'This is free software, non-commercial use only.',
}
# Krótkie linie strony głównej: ekran mieści ich ok. 25 znaków (uwaga autorów z auta, 2026-11-08)
KROTKIE = (set(range(2, 10)) | set(range(67, 80)) | {109, 110, 305}) - {10}
LIMIT_LINII = 25
_OGONKI = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ')


def przetlumacz(tekst, ogonki=True):
    """Polski tekst z zachowanymi spacjami z przodu (ustawiają linię na ekranie); KeyError, gdy brak tłumaczenia."""
    goly = tekst.lstrip(' ')
    odstep = tekst[:len(tekst) - len(goly)]
    if not goly or goly in BEZ_ZMIAN:
        return tekst
    for poczatek, polski in (('Android Auto DPI: ', 'Android Auto DPI: '), ('Audio gain: ', 'Wzmocnienie dźwięku: '),
                             ('Music in navigation: ', 'Muzyka przy nawigacji: ')):
        if goly.startswith(poczatek):
            wynik = polski + goly[len(poczatek):]
            break
    else:
        wynik = PL[goly]
    return odstep + (wynik if ogonki else wynik.translate(_OGONKI))


def baza_tekstow(dane, ogonki=True):
    """NbtAndroidAuto_ALL_Texts.zip po polsku: te same pliki i numery, inne teksty."""
    wyjscie = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(dane)) as stary, zipfile.ZipFile(wyjscie, 'w', zipfile.ZIP_DEFLATED) as nowy:
        angielski = stary.read('en-UK.txt').decode('utf-8').splitlines()
        for info in stary.infolist():
            linie = []
            for linia in angielski:
                numer, _, tekst = linia.partition('=')
                linie.append('%s=%s\n' % (numer, info.filename[:-4] if numer == '100000' else przetlumacz(tekst, ogonki)))
            wpis = zipfile.ZipInfo(info.filename, (2026, 1, 1, 0, 0, 0))   # stała data: ta sama paczka za każdym razem
            wpis.compress_type = zipfile.ZIP_DEFLATED
            nowy.writestr(wpis, ''.join(linie).encode('utf-8'))
    return wyjscie.getvalue()


def opis_xml(dane, ogonki=True):
    """NbtAndroidAuto.xml z polskimi atrybutami text; poza nimi ani jeden bajt się nie zmienia."""
    def zamien(m):
        tekst = unescape(m.group(1), {'&quot;': '"', '&apos;': "'", '&#169;': '\u00a9'})
        nowy = przetlumacz(tekst, ogonki)
        return m.group(0) if nowy == tekst else ' text="%s"' % escape(nowy, {'"': '&quot;'})

    # komentarze zostawiamy w spokoju
    kawalki = re.split(r'(<!--.*?-->)', dane.decode('utf-8'), flags=re.S)
    wynik = ''.join(k if k.startswith('<!--') else re.sub(r' text="([^"]*)"', zamien, k) for k in kawalki).encode('utf-8')
    ET.fromstring(wynik)
    return wynik
