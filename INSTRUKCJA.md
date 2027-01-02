# Instrukcja instalacji, krok po kroku

[English version](INSTALL.md) · [Strona główna](README.md)

Rób po kolei, od góry do dołu. Pod każdym krokiem jest **✅ Ma być tak**. Jeśli u Ciebie jest inaczej, nie idź dalej, tylko zajrzyj do tabeli „Jest inaczej?” na końcu swojej części.

> [!WARNING]
> Zła instalacja może unieruchomić radio. Robisz to na własne ryzyko.

## Najpierw: które masz radio?

| Radio | Jak poznać | Twoja część |
|---|---|---|
| **CIC High** (np. E90) | iDrive 3, szeroki ekran 8,8", nawigacja Professional | [Przejdź do CIC High](#cic) |
| **NBT** (np. F30) | iDrive 4. W `Menu > Nawigacja > OPTION > Wersja systemu nawigacji` ostatni wiersz zaczyna się od `NBT_` | [Przejdź do NBT](#nbt) |
| Inne albo nie wiesz | mały ekran, NBT EVO, EntryNav | **Nic nie wgrywaj.** Zapytaj: [@Skupek02](https://www.instagram.com/skupek02) |

Pliki do CIC nie pasują do NBT i odwrotnie.

---

<a name="cic"></a>
# CIC High (np. E90)

## Co trzeba mieć

Zaznacz wszystko, zanim zaczniesz.

| Co | Po co | Skąd wiesz, że jest dobrze |
|---|---|---|
| ☐ **Kodowanie** `REMOTE_HMI = aktiv` | bez tego CarPlay nie pokaże się w menu | sprawdzisz to w kroku 2 |
| ☐ **Kodowanie** `SVS = aktiv` | mikrofon i Siri | pokazuje je program do kodowania, np. BimmerCode albo NCS Expert |
| ☐ **Klucz MFi:** `certificate.p7b` i `identity.pk8` | bez niego iPhone się nie połączy. Do samego Androida niepotrzebny | [masz oba pliki](https://drive.google.com/drive/folders/1INfVv1GQH0LYqVtYlRYa1vlfdWi_q39P?usp=drive_link) **albo** CarPlay już działał w tym radiu, bo wtedy klucz w nim jest |
| ☐ **Pendrive**, najlepiej do 32 GB | instalacja | program sam sprawdzi format i w razie potrzeby zapyta o sformatowanie |
| ☐ **Krótki kabel USB do telefonu** | CarPlay po kablu | przesyła dane, a nie tylko ładuje |

Tylko jeśli chcesz:
- **CarPlay bez kabla:** karta USB **TP-Link Archer T2UB Nano**, z literą „B”. Inne podobne nie działają.
- **Android Auto:** własny certyfikat, pliki `AAHU.CRT` i `AAHU.KEY`.

**Klucza MFi i certyfikatu Android Auto nie ma tutaj i nie mogę ich dać.**

## Krok 1. Uruchom program na komputerze (5 minut)

1. Pobierz i rozpakuj: [Windows](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip), [Mac M1 i nowsze](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip), [Mac Intel](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip).
2. Kliknij dwa razy **BMW CarPlay** (Windows: `BMW-CarPlay.exe`). Mac musi mieć macOS 14 lub nowszy.
3. Windows może pokazać „System Windows ochronił ten komputer”. Kliknij **Więcej informacji**, potem **Uruchom mimo to**.

**✅ Ma być tak:** program pyta, które masz radio. Kliknij **CIC High**.

<img src="instrukcja/komputer-1-radio-pl.png" width="560" alt="Program pyta: Które radio masz w aucie?">

## Krok 2. Sprawdź, czy radio pasuje (10 minut)

Ten krok nic nie instaluje.

1. W programie kliknij **Sprawdź zgodność radia**, potem **Przygotuj pendrive diagnostyczny**.
2. W aucie włącz zapłon i poczekaj, aż radio całkiem wstanie.
3. Włóż pendrive do portu USB **w schowku**. Poczekaj najwyżej 2 minuty.
4. Przeczytaj wynik na ekranie radia i wyjmij pendrive.
5. Na komputerze kliknij **Odczytaj wynik** i włóż pendrive.

**✅ Ma być tak:** program pokazuje „Radio zgodne”, a przy kodowaniu „REMOTE_HMI aktywne”.

- „Radio niezgodne”: zatrzymaj się tutaj.
- „wymagane: REMOTE_HMI = aktiv”: najpierw zakoduj radio.

## Krok 3. Nagraj pendrive (5 minut)

1. Kliknij **Zainstaluj lub zaktualizuj**.
2. Wybierz telefon: **iPhone**, **Android** albo **Oba**.
3. Na pytanie o klucz odpowiedz **Tak, działał** albo **Nie, to pierwszy raz** i wskaż swoje dwa pliki.
4. Kliknij swój pendrive, potem **Nagraj**.

<img src="instrukcja/komputer-2-pendrive-pl.png" width="560" alt="Wybrany pendrive i zielony przycisk Nagraj">

**✅ Ma być tak:** zielony znak i napis „Pendrive gotowy”.

<img src="instrukcja/komputer-3-gotowe-pl.png" width="560" alt="Pendrive gotowy">

## Krok 4. Wgraj w aucie (15 minut)

1. Włącz zapłon i poczekaj, aż radio całkiem wstanie.
2. Włóż pendrive do portu USB **w schowku**.
3. Poczekaj na kafelki, najwyżej 2 minuty.

**✅ Ma być tak:** na górze jest „radio zgodne”. Numer wersji może być inny niż na obrazku.

<img src="instrukcja/cic-1-kafelki.png" width="640" alt="Ekran radia z kafelkami: Zainstaluj CarPlay, Ustawienia, Zamknij">

4. Gałką wybierz **Zainstaluj CarPlay** i wciśnij. Jeśli CarPlay już jest w radiu, kafelek nazywa się **Aktualizuj CarPlay**.
5. Nie gaś auta i nie wyjmuj pendrive'a.

**✅ Ma być tak:** pasek rośnie i kręci się kółko.

<img src="instrukcja/cic-2-postep.png" width="640" alt="Aktualizuję CarPlay, 50%">

Na końcu jest „Gotowe”, a radio samo się restartuje. Dopiero wtedy wyjmij pendrive. Jeśli wgrywałeś klucz, skasuj z pendrive'a folder `MFI` i nikomu go nie dawaj.

<img src="instrukcja/cic-3-gotowe.png" width="640" alt="Gotowe, radio zaraz się zrestartuje">

## Krok 5. Podłącz iPhone'a kablem (5 minut)

1. Odblokuj iPhone'a i podłącz go kablem do portu **w schowku**.
2. Na telefonie stuknij **Ufaj** i wpisz kod telefonu.
3. W radiu otwórz `CD/Multimedia > Apple CarPlay`.
4. Jeśli CarPlay nie ruszył sam, wybierz **Połącz**.

**✅ Ma być tak:** na ekranie radia widać CarPlay, a dźwięk idzie z głośników auta.

**To koniec, CarPlay działa.** Dalsze kroki są dla chętnych.

## Krok 6. CarPlay bez kabla (5 minut)

1. Odłącz iPhone'a i włóż do portu w schowku kartę **T2UB Nano**. Zostaje tam na stałe.
2. W telefonie włącz Bluetooth i Wi-Fi.
3. W radiu otwórz `Apple CarPlay > Telefony > Dodaj telefon` i wciśnij **Dalej**.
4. W iPhonie otwórz `Ustawienia > Bluetooth` i stuknij **BMW**.
5. Porównaj kod na radiu i na telefonie, potem wybierz **Tak, sparuj**.

**✅ Ma być tak:** telefon jest na liście „Telefony”, a CarPlay działa bez kabla.

**Drugi telefon:** dodaj go tak samo. Potem przełączasz w `Telefony`: wybierz telefon i kliknij **Połącz**.

## Krok 7. Android Auto (5 minut)

Działa tylko po kablu. W kroku 3 trzeba było wybrać **Android** albo **Oba**.

1. Wyjmij kartę Wi-Fi z portu w schowku.
2. Podłącz telefon kablem i zgódź się na Android Auto.
3. W radiu otwórz `CD/Multimedia > Android Auto`.
4. Skasuj z pendrive'a `AAHU.KEY` i nikomu go nie dawaj.

**✅ Ma być tak:** na ekranie radia widać Android Auto.

## Jak to działa na co dzień

1. Po odpaleniu auta CarPlay łączy się sam.
2. Po krótkim zerwaniu wraca CarPlay, nie AUX.
3. Własny przycisk do CarPlay ustawisz w `Apple CarPlay > Ustawienia > Przypisz przycisk`.

## Jest inaczej? (CIC)

| Co widzisz | Co zrobić |
|---|---|
| Nie ma ekranu po 2 minutach | Nic się nie wgrało. Sprawdź, czy to port w **schowku**. Potem w programie użyj **Wyczyść i nagraj** |
| „radio niezgodne” | Nie instaluj. Ta wersja radia nie jest obsługiwana |
| „kodowanie: REMOTE_HMI nie jest aktywne” | Zakoduj `REMOTE_HMI = aktiv`. Bez tego CarPlay się wgra, ale nie będzie go w menu |
| Czerwony ekran z błędem | Zrób zdjęcie. Nie kasuj pendrive'a, bo są na nim szczegóły |
| Instalator stoi, a kółko się nie kręci | Wyjmij pendrive i zrestartuj radio. Potem zacznij krok 4 od nowa |
| Telefon się ładuje, a CarPlay nie rusza | Zmień kabel na krótki, przesyłający dane. Sprawdź, czy klucz MFi był wgrany |
| Nie działa mikrofon albo Siri | Sprawdź `SVS = aktiv`. Resztę kodowania mikrofonu opisują [autorzy](https://github.com/wdijahah/bmw-cic-mmi#required-cic-coding) |
| Karta Wi-Fi nie działa | To musi być **T2UB** Nano. T2U i T3U pasują tylko do NBT |
| Chcesz usunąć CarPlay | Włóż ten sam pendrive i wybierz **Odinstaluj CarPlay** |

---

<a name="nbt"></a>
# NBT (np. F30)

## Co trzeba mieć

Zaznacz wszystko, zanim zaczniesz.

| Co | Po co | Skąd wiesz, że jest dobrze |
|---|---|---|
| ☐ **Kodowanie** `REMOTE_HMI` włączone w HU_NBT | bez tego CarPlay nie ruszy | pokazuje je program do kodowania, np. BimmerCode albo E-Sys |
| ☐ `TERMINAL_UI` **bez zmian** | włączenie go wygasiło ekran w kilku autach | nie ruszasz tego ustawienia |
| ☐ **Prostownik** | zanik prądu może uszkodzić radio | jest podpięty do akumulatora przez całą instalację |
| ☐ **Pendrive**, najlepiej do 32 GB | instalacja | program sam sprawdzi format |
| ☐ **Krótki kabel USB do telefonu** | pierwsze połączenie | przesyła dane, a nie tylko ładuje |

Tylko jeśli chcesz **bez kabla:** karta USB **TP-Link Archer T3U Nano** albo **T2U Nano**, bez litery „B”.

**Klucz MFi, hasło do radia i kabel ENET nie są potrzebne**, gdy wgrywasz pendrive'em. CarPlay i Android Auto są w jednej paczce.

## Krok 1. Uruchom program na komputerze (5 minut)

1. Pobierz i rozpakuj: [Windows](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip), [Mac M1 i nowsze](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip), [Mac Intel](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip).
2. Kliknij dwa razy **BMW CarPlay** (Windows: `BMW-CarPlay.exe`). Mac musi mieć macOS 14 lub nowszy.
3. Windows może pokazać „System Windows ochronił ten komputer”. Kliknij **Więcej informacji**, potem **Uruchom mimo to**.

**✅ Ma być tak:** program pyta, które masz radio. Kliknij **NBT**.

<img src="instrukcja/komputer-1-radio-pl.png" width="560" alt="Program pyta: Które radio masz w aucie?">

## Krok 2. Sprawdź, czy radio pasuje (3 minuty)

1. W aucie otwórz `Menu > Nawigacja`, wciśnij **OPTION** i wybierz `Wersja systemu nawigacji`.
2. Spisz ostatni wiersz, np. `NBT_I14472A`.
3. W programie kliknij **Sprawdź zgodność radia** i wpisz tę wersję.

**✅ Ma być tak:** „Radio zgodne” albo „Radio prawdopodobnie zgodne”.

- „Radio zgodne częściowo”: w oprogramowaniu z 2012 roku nie działa muzyka z telefonu. Najpierw zaktualizuj radio.
- „Radio niezgodne”: zatrzymaj się tutaj.

## Krok 3. Nagraj pendrive (5 minut)

1. Kliknij **Zainstaluj lub zaktualizuj**.
2. Wybierz **Pendrive'em**.

<img src="instrukcja/komputer-nbt-sposob-pl.png" width="560" alt="Jak wgrywamy? Pendrive'em albo kablem ENET">

3. Wybierz język menu i ikonę, potem **Dalej**.
4. Kliknij swój pendrive, potem **Nagraj**.

**✅ Ma być tak:** zielony znak i napis „Pendrive gotowy”.

## Krok 4. Wgraj w aucie (40 minut, z czego 30 to czekanie)

1. Podepnij prostownik, włącz zapłon i włóż pendrive do portu USB.
2. Otwórz `Menu > Ustawienia > Aktualizacja oprogramowania`.

**✅ Ma być tak:** radio pokazuje błąd, np. „Operacja obecnie niedostępna”. To jest dobrze, pliki są już w radiu.

3. Wyjmij pendrive, zamknij auto i odejdź z kluczykiem na **30 minut**. Radio musi się całkiem wyłączyć.
4. Włącz zapłon i zostaw go na **3 minuty**.

**✅ Ma być tak:** na dole ekranu jest czerwony napis „Checking new version for stability” i odliczanie 2 minut. Potem na 10 sekund robi się zielony: „Successfully validated”. Nie gaś auta wcześniej.

## Krok 5. Podłącz telefon kablem (5 minut)

1. Odblokuj telefon i podłącz go kablem do portu USB w aucie.
2. iPhone: stuknij **Ufaj**. Android: zgódź się na Android Auto.
3. Przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Połączenia > Po kablu (USB)`.
4. Zaznacz swój telefon. Robisz to tylko raz.

**✅ Ma być tak:** CarPlay albo Android Auto pokazuje się na ekranie. Pierwszy raz trwa to do 3 minut, potem 10–30 sekund.

**To koniec, wszystko działa.** Dalszy krok jest dla chętnych.

## Krok 6. Bez kabla (5 minut)

1. Odłącz kabel i włóż do portu USB kartę **T3U Nano** albo **T2U Nano**. Zostaje tam na stałe.
2. Sparuj telefon z Bluetooth auta, tak jak do rozmów. Zostaw włączone Bluetooth i Wi-Fi.
3. Przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Połączenia > Bezprzewodowo (Bluetooth i Wi-Fi)`.
4. Zaznacz swój telefon.

**✅ Ma być tak:** po około 30 sekundach telefon łączy się sam. Sieci Wi-Fi nie wybierasz ręcznie.

## Jak to działa na co dzień

1. Po odpaleniu auta telefon łączy się sam.
2. Przytrzymanie **BACK** otwiera CarPlay albo Android Auto. Drugie przytrzymanie wraca do iDrive.
3. Jest też w menu: `Multimedia > CarPlay / Android Auto`.
4. **MENU** otwiera menu BMW, a telefon działa dalej w tle.
5. Telefon na kablu ma pierwszeństwo przed telefonem bez kabla.

## Jest inaczej? (NBT)

| Co widzisz | Co zrobić |
|---|---|
| Po 30 minutach nic się nie zmieniło | Powtórz krok 4 odwrotnie: najpierw otwórz `Aktualizacja oprogramowania`, dopiero potem włóż pendrive |
| Nie ma nic w Multimedia, a BACK nic nie robi | Sprawdź kodowanie `REMOTE_HMI` i powtórz krok 4 |
| Telefon podłączony, nic się nie dzieje | Zaznacz go w `Ustawienia > Połączenia` |
| CarPlay się zrywa | Zmień kabel na krótki i dobry. Podłącz go prosto do portu auta |
| Nie ma muzyki, a rozmowy działają | Przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Dźwięk > Sposób odtwarzania`. Wybierz **Legacy (F6)** i zrestartuj radio |
| iDrive źle wstaje | Zapisz pusty plik `disable_aacp.txt` na pendrivie FAT32, włóż go do auta i zrestartuj radio. CarPlay się wtedy nie załaduje |
| iDrive działa, CarPlay nie | `Ustawienia > System > Informacje`: uruchom radio z drugiego slotu |

**Nie używaj „Odinstaluj” w menu radia ani „Usuń CarPlay”**, gdy działa w nim wersja `2026.12.25.154` lub starsza. Może to zamknąć dostęp przez kabel. Najpierw wgraj nową wersję.

---

## Nadal coś nie działa?

Napisz na Instagramie: [@Skupek02](https://www.instagram.com/skupek02). Podaj radio, jego wersję, model auta i **numer kroku**, na którym stoisz. Zdjęcie ekranu bardzo pomaga.

Nie wysyłaj klucza `MFI`, plików `AAHU`, `fs0.img` ani logów publicznie. Mogą zawierać VIN i dane telefonu.
