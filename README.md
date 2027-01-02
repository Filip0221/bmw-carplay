# CarPlay w BMW z radiem CIC lub NBT

[Polski](#polski) · [English](#english)
### [certyfikaty / certificate](https://drive.google.com/drive/folders/1INfVv1GQH0LYqVtYlRYa1vlfdWi_q39P?usp=drive_link)
> [!WARNING]
> Zła instalacja może unieruchomić radio. Robisz to na własne ryzyko.
>
> A failed install can leave the head unit unusable. You do this at your own risk.

## ⬇️ Pobierz instalator na komputer / Download installer

Jeden program do **CIC High** i **NBT** — prowadzi krok po kroku i sam nagrywa pendrive (PL / EN).  
One program for **CIC High** and **NBT** — guides you step by step and writes the USB stick (PL / EN).

| System | Pobierz / Download |
|---|---|
| **Windows 10/11** | ⬇️ **[BMW-CarPlay-Windows.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip)** |
| **Mac M1 i nowsze / M1 and newer** | ⬇️ **[BMW-CarPlay-Mac-M1-i-nowsze.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip)** |
| **Mac Intel** | ⬇️ **[BMW-CarPlay-Mac-Intel.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip)** |

➡️ **[Instrukcja instalacji krok po kroku (PL)](INSTRUKCJA.md)** · **[Step-by-step guide (EN)](INSTALL.md)**

---

<a name="polski"></a>
# Polski

**Masz pytanie albo coś nie działa?** Napisz do mnie na Instagramie: [@Skupek02](https://www.instagram.com/skupek02). Chętnie doradzę przy instalacji, za darmo. Podaj radio (CIC lub NBT), jego wersję i model auta, ale nie wysyłaj klucza `MFI` ani `fs0.img`.

**➡️ [Instrukcja instalacji krok po kroku, z obrazkami](INSTRUKCJA.md):** co trzeba mieć, co zrobić i jak ma być. Zacznij od niej.

## 1. Sprawdź, które masz radio

**Liczy się radio, nie model auta.** Ten sam model mógł wyjść z fabryki z różnymi radiami. Pliki do jednego radia nie pasują do drugiego. Nie mieszaj ich.

| | CIC High (np. E90) | NBT (np. F30) |
|---|---|---|
| **Jak rozpoznać** | iDrive 3, szeroki ekran 8,8", nawigacja Professional (opcja `609`) | iDrive 4. W `Menu > Nawigacja > OPTION > Wersja systemu nawigacji` ostatni wiersz zaczyna się od `NBT_` |
| **Nie pasuje do** | CIC Mid/Business (mały ekran), NBT, EVO | CIC, NBT EVO, EntryNav |
| **Pobierz** | [CIC-Play-pendrive.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/CIC-High/CIC-Play-pendrive.zip) | [NBT-Play-TEST-210.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/NBT/NBT-Play-TEST-210.zip) |
| **Podgląd w przeglądarce** | [CIC-symulator.html](CIC-High/CIC-symulator.html) | [NBT-symulator.html](NBT/NBT-symulator.html) |
| **Instrukcja krok po kroku** | [CIC](INSTRUKCJA.md#cic) | [NBT](INSTRUKCJA.md#nbt) |

Nie wiesz, które masz radio? **Nie wgrywaj niczego**, najpierw zapytaj.

Podgląd: pobierz plik i otwórz go w przeglądarce. Niczego nie instaluje.

W jakich autach to sprawdzono: [Testowane](#testowane).

## 2. Najprościej: jeden instalator na komputer

Pyta, które masz radio, prowadzi krok po kroku i sam nagrywa pendrive. Zna CIC High i NBT, ma w środku wszystkie pliki, nic nie trzeba doinstalować.

| Komputer | Pobierz |
|---|---|
| **Windows 10/11** | [BMW-CarPlay-Windows.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip) |
| **Mac M1 i nowsze** | [BMW-CarPlay-Mac-M1-i-nowsze.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip) |
| **Mac Intel** | [BMW-CarPlay-Mac-Intel.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip) |

1. Rozpakuj ZIP.
2. **Windows:** kliknij dwa razy `BMW-CarPlay.exe`. Gdy pojawi się „System Windows ochronił ten komputer”, kliknij **Więcej informacji**, potem **Uruchom mimo to**. Wersja na Windows nie ma płatnego podpisu.
   **Mac** (macOS 14 lub nowszy): kliknij dwa razy **BMW CarPlay** i raz potwierdź **Otwórz**. Program jest podpisany i sprawdzony przez Apple.
3. Wybierz radio i rób to, co na ekranie.

**Hasło do radia nie jest potrzebne**, gdy w NBT wybierzesz pendrive. Kabel ENET jest dla osób, które mają już dostęp SSH do swojego radia.

**Nie wiesz, czy Twoje radio jest obsługiwane?** Wybierz w programie **Sprawdź zgodność radia**:
1. **CIC High:** program nagrywa pendrive diagnostyczny. Radio pokazuje wynik na ekranie i zapisuje go na pendrivie. Nic nie instaluje i nic nie zmienia w radiu. Sprawdzone w moim E90.
2. **NBT:** wpisujesz wersję z ekranu radia, np. `NBT_I14472A`.

Chcesz najpierw obejrzeć? Pobierz [podgląd](instalator-komputer/BMW-CarPlay-podglad.html) i otwórz go w przeglądarce. Niczego nie nagrywa. Kod programu: [instalator-komputer](instalator-komputer).

Instalator na komputer (0.5.1) ma w środku najnowsze paczki: CIC z 1.01 i NBT z 30.12.

### Co nowego 1.01
**CIC** (`2027.01.01-1-CIC`):
1. Telefon zmieniasz jednym kliknięciem: `Apple CarPlay > Telefony`, wybierz telefon i kliknij „Połącz”. Radio samo rozłącza poprzedni. Wcześniej trzeba było najpierw wcisnąć „Rozłącz”.
2. Gdy wybrany telefon nie odpowie, radio woła następny z listy.
3. Dotyczy CarPlay bez kabla. Telefon na kablu najpierw odłącz. Android Auto bez zmian.

### Co nowego 30.12
**CIC** (`2026.12.30-2-CIC`), silnik z wydania autorów 2026.12.19:
1. CarPlay sam ponawia start, gdy radio po odpaleniu auta było zajęte. Wcześniej zostawało „Oczekiwanie”.
2. Po chwilowym zerwaniu wraca CarPlay zamiast AUX.
3. Instalator sprawdza radio przed pierwszą zmianą i nie kasuje ustawień, gdy za wcześnie wyjmiesz pendrive.

**NBT** (`NBT-Play-TEST-210`), silnik autorów 2026.12.30.210, według nich:
1. CarPlay bez kabla szybciej wraca po zerwaniu.
2. CarPlay zostaje na ekranie po rozmowie i wraca po kamerze cofania.
3. Dwa iPhone'y po kablu mają osobne wpisy. Doszła głośność muzyki przy nawigacji.

Android Auto jest w obu paczkach, tak jak wcześniej.

<a name="cic-pl"></a>
## 3. Ręcznie: radio CIC High (np. E90)

### Co musisz mieć
1. **Zakodowane radio:** `REMOTE_HMI = aktiv` i `SVS = aktiv` (BimmerCode, NCS Expert).
2. **Klucz MFi**, jeśli to pierwszy CarPlay w tym radiu: pliki `certificate.p7b` i `identity.pk8`. **Nie ma ich tutaj i nie mogę ich dać.** Jeśli CarPlay już działa w tym radiu, klucz w nim jest i nic nie robisz.
3. **Pendrive FAT32.**
4. Do CarPlay bez kabla: karta USB z chipem **RTL8821CU**, np. TP-Link Archer **T2UB** Nano (z literą „B”).

Lista zgodnych wersji radia: [cpl/README.md autorów](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds).

### Instalacja, około 15 minut
1. Rozpakuj `CIC-Play-pendrive.zip` i skopiuj **zawartość** na pusty pendrive. Plik `copie_scr.sh` ma być od razu na pendrivie, nie w folderze.
2. Tylko przy pierwszym CarPlay: utwórz na pendrivie folder `MFI` i włóż do niego swoje dwa pliki klucza.
3. Włącz zapłon, poczekaj, aż radio całkiem wstanie. Włóż pendrive do portu USB **w schowku**.
4. Poczekaj na ekran z kafelkami, najwyżej 2 minuty. Gałką wybierz **Zainstaluj CarPlay** albo **Aktualizuj CarPlay** i wciśnij.
5. Nie gaś auta i nie wyjmuj pendrive'a, aż radio samo się zrestartuje.

Potem podłącz iPhone'a dobrym, krótkim kablem do portu w schowku i zaakceptuj „Ufaj”. CarPlay jest w `CD/Multimedia > Apple CarPlay`.

### Gdy coś pójdzie nie tak
| Problem | Co zrobić |
|---|---|
| Ekran się nie pokazał po 2 minutach | Nic się nie wgrało. Sprawdź FAT32, port w schowku i to, czy pliki nie są w folderze |
| Instalator stoi, a kółko się nie kręci | Wyjmij pendrive i zrestartuj radio. |
| CarPlay się nie łączy | Brakuje klucza MFi albo kabel tylko ładuje |
| Nie działa mikrofon lub Siri | Sprawdź kodowanie `SVS` i czy na pendrivie jest pusty plik `CPLSET/nosvs.on`, wgraj jeszcze raz |
| Przeszkadza przycisk, pasek głośności lub poprawka startu | Skopiuj odpowiedni plik z `WYLACZNIKI` do `CPLSET` i wgraj jeszcze raz |
| Chcesz wrócić | Wgraj [wydanie autorów](https://github.com/wdijahah/bmw-cic-mmi/releases) albo wybierz **Odinstaluj CarPlay** na ekranie instalatora |

### Android Auto w CIC (telefon z Androidem)

W paczce CIC możesz wybrać CarPlay, Android Auto albo oba. Działa jedna wtyczka naraz. Według [autora](https://github.com/josemalm32/bmw-cic-androidauto) działa mikrofon i Asystent Google.

1. **Potrzebny jest własny certyfikat Android Auto:** pliki PEM `AAHU.CRT` i `AAHU.KEY`. **Nie ma ich tutaj i nie mogę ich dać.** Bez nich wgrywanie Android Auto nie ruszy.
2. Instalator na komputer zapyta o te pliki. Ręcznie: skopiuj je do głównego folderu pendrive'a, obok `copie_scr.sh`.
3. W radiu wybierz **Zainstaluj Android Auto** albo **Zainstaluj oba**.
4. Tylko po kablu: wyjmij kartę Wi-Fi z USB i podłącz telefon. Android Auto jest w `CD/Multimedia > Android Auto`.
5. Po wgraniu skasuj `AAHU.KEY` z pendrive'a.

<a name="nbt-pl"></a>
## 4. Ręcznie: radio NBT (np. F30)

### Co musisz mieć
1. **Zakodowane radio:** `REMOTE_HMI` aktywne w HU_NBT. `TERMINAL_UI` zostaw bez zmian: jego włączenie wyłączało ekran w kilku autach.
2. **Komputer** z Windows albo Mac.
3. **Prostownik** na akumulator. Zanik prądu podczas wgrywania może uszkodzić radio.
4. Do sposobu A: **kabel ENET** i odblokowany dostęp SSH do radia. Do sposobu B: **pendrive FAT32**.
5. Do CarPlay lub Android Auto bez kabla: karta USB **TP-Link Archer T3U Nano** albo **T2U Nano** (bez „B”).

Klucz MFi nie jest potrzebny.

### Uruchom instalator na komputerze
1. Rozpakuj cały `NBT-Play-TEST-210.zip`.
2. **Windows:** kliknij dwa razy `URUCHOM-Windows.cmd`.
   **Mac:** otwórz Terminal, wpisz `sh` i spację, przeciągnij tam plik `URUCHOM-Mac.command` i naciśnij Enter. Pierwszy raz potrzebny jest internet, trwa to około 1 minuty.
3. W przeglądarce otworzy się ekran z kafelkami.

### Sposób A: kabel ENET, około 20 minut (tylko gdy masz hasło do swojego radia)
1. Podłącz prostownik, włącz zapłon, połącz komputer z autem kablem ENET.
2. Kliknij **Wgraj przez kabel** i wpisz hasło `root` swojego radia.
3. Instalator pokaże, którą starą wersję nadpisze. Potwierdź i nie odłączaj kabla.
4. Gdy pojawi się „Gotowe”, uruchom radio ponownie przyciskiem na ekranie.
5. Zostaw włączony zapłon na **3 minuty**. Radio sprawdza wtedy nową wersję.

### Sposób B: pendrive, bez hasła i bez komputera w aucie (zalecany)
1. Kliknij **Nagraj pendrive** i wybierz pendrive.
2. W aucie: `Menu > Ustawienia > Aktualizacja oprogramowania`. Radio pokaże błąd, np. „Operacja obecnie niedostępna”. Tak ma być.
3. Wyjmij pendrive, zamknij auto i odejdź z kluczykiem na **30 minut**.
4. Włącz zapłon i zostaw go na **3 minuty**.

Potem przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Połączenia`. Wybierz przewodowe albo bezprzewodowe i zaznacz swój telefon. Pierwsze połączenie może potrwać 3 minuty.

### Android Auto (telefon z Androidem)

Paczka NBT obsługuje też Android Auto. Jest w silniku autorów, niczego nie doinstalowujesz. Autorzy mają [zgłoszenia z innych aut z NBT](https://github.com/valinet/nbt-aacp/blob/main/docs/COMPATIBILITY.md).

1. **Po kablu:** podłącz telefon dobrym, krótkim kablem USB, który przesyła dane, i odblokuj go.
   **Bez kabla:** sparuj telefon z Bluetooth auta. Potrzebna jest karta USB z listy wyżej.
2. Przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Połączenia`.
3. Wybierz `Po kablu (USB)` albo `Bezprzewodowo (Bluetooth i Wi-Fi)` i zaznacz swój telefon.
4. Zaakceptuj pytania o Android Auto na telefonie. Pierwsze połączenie może potrwać 3 minuty.

### Zagrożenia
1. **Nie używaj „Odinstaluj” w menu radia ani „Usuń CarPlay”, gdy w radiu działa wersja `2026.12.25.154` lub starsza.** Może to zamknąć dostęp przez kabel (port 31). Najpierw wgraj tę paczkę i zrestartuj radio, dopiero potem usuwaj.
2. **Każde wgranie nadpisuje jedną z dwóch wersji w radiu.** Zanim wgrasz drugi raz, sprawdź, czy obecna działa.
3. Silnik `2026.12.30.210` to **wersja testowa** autorów (Pre-release).

### Droga powrotu
1. **iDrive źle wstaje:** zapisz pusty plik `disable_aacp.txt` na pendrivie FAT32, włóż do auta i zrestartuj radio. CarPlay się wtedy nie załaduje.
2. **iDrive działa, CarPlay nie:** w menu CarPlay otwórz `Ustawienia > System > Informacje` i uruchom radio z drugiego slotu.
3. **Nic nie pomaga:** radio trzeba wgrać od nowa przez E-Sys, u kogoś, kto to robi.

<a name="testowane"></a>
## 5. Testowane

Co działało w moich autach:

| Radio | Moje auto | Co sprawdzono w aucie | Obecna paczka |
|---|---|---|---|
| **CIC High** | E90 325i, HmiMain `B1107-501-1123L` Build 32 | Moja paczka z 30.12 (ten sam silnik CarPlay) wgrała się i CarPlay działa, także sam start po postoju. „Sprawdź zgodność radia” działa. Android Auto działa. Wybór telefonu działał na wcześniejszej. Paczka z 1.01 (zmiana telefonu jednym „Połącz”) jest sprawdzona na komputerze, w aucie jeszcze nie. CarPlay bez kabla, rozmowy i Siri działały na wydaniu autorów `2026.12.16` | `2026.12.30-2-CIC` |
| **NBT** | F30, `NBT_I14472A` | Paczka `NBT-Play-TEST-210` działa. Android Auto działa. Wcześniej CarPlay po kablu działał na starszej wersji silnika. | `NBT-Play-TEST-210` |

**Co zgłaszają autorzy silników** (ich wydania, nie moje paczki):
- **CIC High:** [lista wersji radia](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds), z zaznaczeniem, które sprawdzono w aucie.
- **NBT:** [zgłoszenia właścicieli](https://github.com/valinet/nbt-aacp/blob/main/docs/COMPATIBILITY.md) według modelu i wersji, m.in. F10, F20, F30, F31, F32, F15 i F25.

Udało się w Twoim aucie albo nie? Napisz na Instagramie model, radio i wersję, dopiszę do listy.

## 6. Co jest czyje

Created by **Skupek02** · based on the **bmw-cic-mmi** engine (CIC) and the **nbt-aacp** engine (NBT).

- **CIC, silnik:** [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi), josemalm32, jmalm, scrypt_tokens i współautorzy. Android Auto: [josemalm32/bmw-cic-androidauto](https://github.com/josemalm32/bmw-cic-androidauto).
- **NBT, silnik:** [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp), JayJay3071, nanaisu i współautorzy.
- **Moje:** instalator na komputer (Windows i Mac), ekrany instalatorów z kafelkami, skrypty instalatora CIC, przypisywanie przycisku i poprawka startu w CIC, polskie teksty i ikony w NBT, symulatory.

**Nie wolno na tym zarabiać:** ani sprzedawać, ani brać pieniędzy za instalację. Szczegóły i kod źródłowy: [LICENCJE.md](LICENCJE.md).

Nie wrzucaj do internetu klucza `MFI`, plików `AAHU`, pliku `fs0.img` ani logów z auta. Mogą zawierać VIN i dane telefonu.

---

<a name="english"></a>
# English

**Have a question, or something does not work?** Message me on Instagram: [@Skupek02](https://www.instagram.com/skupek02). I am happy to help with the install, free of charge. Tell me the head unit (CIC or NBT), its version and the car model, but do not send your `MFI` files or `fs0.img`.

The computer installer is in Polish and English. The screens in the head unit and the older NBT Play installer are in Polish. The names you need are given below with their translation.

**➡️ [Step-by-step installation guide with pictures](INSTALL.md):** what you need, what to do and what you should see. Start here.

## 1. Check which head unit you have

**The head unit matters, not the car model.** The same model could leave the factory with different head units. Files for one head unit do not fit the other. Never mix them.

| | CIC High (e.g. E90) | NBT (e.g. F30) |
|---|---|---|
| **How to tell** | iDrive 3, wide 8.8" screen, Navigation Professional (option `609`) | iDrive 4. In `Menu > Navigation > OPTION > Navigation system version` the last line starts with `NBT_` |
| **Does not fit** | CIC Mid/Business (small screen), NBT, EVO | CIC, NBT EVO, EntryNav |
| **Download** | [CIC-Play-pendrive.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/CIC-High/CIC-Play-pendrive.zip) | [NBT-Play-TEST-210.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/NBT/NBT-Play-TEST-210.zip) |
| **Preview in a browser** | [CIC-symulator.html](CIC-High/CIC-symulator.html) | [NBT-symulator.html](NBT/NBT-symulator.html) |
| **Step-by-step guide** | [CIC](INSTALL.md#cic) | [NBT](INSTALL.md#nbt) |

Not sure which head unit you have? **Do not install anything**, ask first.

Preview: download the file and open it in a browser. It installs nothing.

Which cars this was tried in: [Tested](#tested).

## 2. The easiest way: one installer for your computer

It asks which head unit you have, guides you step by step and writes the USB stick itself. It covers CIC High and NBT, contains all the files, and needs nothing else installed. It is in Polish and English.

| Computer | Download |
|---|---|
| **Windows 10/11** | [BMW-CarPlay-Windows.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip) |
| **Mac M1 and newer** | [BMW-CarPlay-Mac-M1-i-nowsze.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip) |
| **Mac Intel** | [BMW-CarPlay-Mac-Intel.zip](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip) |

1. Unzip it.
2. **Windows:** double-click `BMW-CarPlay.exe`. If "Windows protected your PC" appears, click **More info**, then **Run anyway**. The Windows version has no paid signature.
   **Mac** (macOS 14 or newer): double-click **BMW CarPlay** and confirm **Open** once. The program is signed and notarized by Apple.
3. Choose your head unit and follow the screen.

**You do not need the head unit password** if you choose the USB stick on an NBT. The ENET cable is for people who already have SSH access to their own head unit.

**Not sure whether your head unit is supported?** Choose **Check compatibility** in the program:
1. **CIC High:** the program writes a diagnostic stick. The head unit shows the result on its screen and saves it on the stick. It installs nothing and changes nothing in the head unit. Tested in my E90.
2. **NBT:** type in the version shown on the head unit screen, e.g. `NBT_I14472A`.

Want to look first? Download the [preview](instalator-komputer/BMW-CarPlay-podglad.html) and open it in a browser. It writes nothing. Source code: [instalator-komputer](instalator-komputer).

The computer installer (0.5.1) contains the newest packages: CIC of 1 January and NBT of 30 December.

### What is new, 1 January
**CIC** (`2027.01.01-1-CIC`):
1. Switch phones with one click: `Apple CarPlay > Phones`, choose a phone and press "Connect". The head unit disconnects the previous one by itself. Before, you had to press "Disconnect" first.
2. If the chosen phone does not answer, the head unit calls the next one in the list.
3. This is for wireless CarPlay. Unplug a wired phone first. Android Auto is unchanged.

### What is new, 30 December
**CIC** (`2026.12.30-2-CIC`), engine from the authors' release 2026.12.19:
1. CarPlay tries again by itself if the head unit was busy when the car started. Before, it stayed on "Waiting".
2. After a short dropout CarPlay comes back instead of AUX.
3. The installer checks the head unit before it changes anything, and keeps your settings if you pull the stick out too early.

**NBT** (`NBT-Play-TEST-210`), the authors' engine 2026.12.30.210, according to them:
1. Wireless CarPlay comes back faster after a dropout.
2. CarPlay stays on the screen after a call and returns after the reversing camera.
3. Two iPhones on the cable have separate entries. There is a new music volume setting for navigation prompts.

Android Auto is in both packages, as before.

<a name="cic-en"></a>
## 3. By hand: CIC High head unit (e.g. E90)

### What you need
1. **Coding:** `REMOTE_HMI = aktiv` and `SVS = aktiv` (BimmerCode, NCS Expert).
2. **An MFi identity** if this is the first CarPlay in this head unit: `certificate.p7b` and `identity.pk8`. **They are not here and I cannot provide them.** If CarPlay already works in this head unit, the identity is already in it.
3. **A FAT32 USB stick.**
4. For wireless CarPlay: a USB adapter with the **RTL8821CU** chip, e.g. TP-Link Archer **T2UB** Nano (with the "B").

Supported head unit builds: [the authors' cpl/README.md](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds).

### Install, about 15 minutes
1. Unzip `CIC-Play-pendrive.zip` and copy its **contents** to an empty stick. `copie_scr.sh` must be at the root of the stick, not in a folder.
2. First CarPlay only: make a folder named `MFI` on the stick and put your two identity files in it.
3. Turn the ignition on and wait until the head unit has fully started. Plug the stick into the **glovebox** USB port.
4. Wait up to 2 minutes for the tile screen. With the knob choose **Zainstaluj CarPlay** (Install) or **Aktualizuj CarPlay** (Update) and press.
5. Keep the ignition on and the stick in until the head unit restarts by itself.

Then connect the iPhone to the glovebox port with a good, short cable and tap Trust. CarPlay is in `CD/Multimedia > Apple CarPlay`.

### If something goes wrong
| Problem | What to do |
|---|---|
| No tile screen after 2 minutes | Nothing was installed. Check FAT32, the glovebox port, and that the files are not inside a folder |
| The installer stands still and the circle does not turn | Take the stick out and restart the head unit. |
| CarPlay does not connect | The MFi identity is missing, or the cable only charges |
| No microphone or Siri | Check the `SVS` coding and that the empty file `CPLSET/nosvs.on` is on the stick, then install again |
| You don't want the assigned button, the volume bar or the start fix | Copy `przycisk.off`, `volbar.off` or `start.off` from `WYLACZNIKI` to `CPLSET` and install again |
| You want to go back | Install the [authors' release](https://github.com/wdijahah/bmw-cic-mmi/releases), or choose **Odinstaluj CarPlay** (Uninstall) on the installer screen |

### Android Auto on the CIC (Android phones)

With the CIC package you can choose CarPlay, Android Auto or both. One plug-in runs at a time. According to its [author](https://github.com/josemalm32/bmw-cic-androidauto) the microphone and Google Assistant work.

1. **You need your own Android Auto certificate:** the PEM files `AAHU.CRT` and `AAHU.KEY`. **They are not here and I cannot provide them.** Without them the Android Auto install does not start.
2. The computer installer asks for these files. By hand: copy them to the root of the stick, next to `copie_scr.sh`.
3. In the head unit choose **Zainstaluj Android Auto** (Install Android Auto) or **Zainstaluj oba** (Install both).
4. Cable only: take the Wi-Fi adapter out of the USB port and connect the phone. Android Auto is in `CD/Multimedia > Android Auto`.
5. After the install delete `AAHU.KEY` from the stick.

<a name="nbt-en"></a>
## 4. By hand: NBT head unit (e.g. F30)

### What you need
1. **Coding:** `REMOTE_HMI` active in HU_NBT. Leave `TERMINAL_UI` as it is: switching it on turned the screen black in several cars.
2. **A computer** with Windows or macOS.
3. **A battery charger** on the car. Losing power during the install can damage the head unit.
4. For way A: **an ENET cable** and SSH access unlocked on the head unit. For way B: **a FAT32 USB stick**.
5. For wireless CarPlay or Android Auto: a **TP-Link Archer T3U Nano** or **T2U Nano** (without the "B") USB adapter.

No MFi identity is needed.

### Start the installer on the computer
1. Unzip all of `NBT-Play-TEST-210.zip`.
2. **Windows:** double-click `URUCHOM-Windows.cmd`.
   **Mac:** open Terminal, type `sh` and a space, drag `URUCHOM-Mac.command` into the window and press Enter. The first start needs internet and takes about 1 minute.
3. A screen with tiles opens in the browser.

### Way A: ENET cable, about 20 minutes (only if you have your head unit's password)
1. Connect the charger, turn the ignition on, connect the computer to the car with the ENET cable.
2. Click **Wgraj przez kabel** (Install over cable) and enter your head unit's `root` password.
3. The installer shows which old version it will overwrite. Confirm, and leave the cable connected.
4. When it says **Gotowe** (Done), restart the head unit with the button on the screen.
5. Leave the ignition on for **3 minutes** while the head unit checks the new version.

### Way B: USB stick, no password and no computer in the car (recommended)
1. Click **Nagraj pendrive** (Write USB stick) and choose the stick.
2. In the car: `Menu > Settings > Software update`. The head unit shows an error such as "Operation currently not available". That is expected.
3. Take the stick out, lock the car and stay away with the key for **30 minutes**.
4. Turn the ignition on and leave it on for **3 minutes**.

Then hold **BACK**, press **OPTION** and open the settings, then the connections page (`Ustawienia > Połączenia`). Choose wired or wireless and tick your phone. The first connection can take 3 minutes.

### Android Auto (Android phones)

The NBT package also does Android Auto. It is part of the authors' engine, so there is nothing extra to install. The authors have [reports from other cars with an NBT](https://github.com/valinet/nbt-aacp/blob/main/docs/COMPATIBILITY.md).

1. **Wired:** connect the phone with a good, short USB data cable and unlock it.
   **Wireless:** pair the phone with the car's Bluetooth. You need a USB adapter from the list above.
2. Hold **BACK**, press **OPTION** and open settings, connections (`Ustawienia > Połączenia`).
3. Choose wired, `Po kablu (USB)`, or wireless, `Bezprzewodowo (Bluetooth i Wi-Fi)`, and tick your phone.
4. Accept the Android Auto questions on the phone. The first connection can take 3 minutes.

### Risks
1. **Do not use "Uninstall" in the head unit's menu or "Usuń CarPlay" (Remove CarPlay) while version `2026.12.25.154` or older is running.** It may close the access over the cable (port 31). Install this package and restart first, then remove.
2. **Every install overwrites one of the two versions in the head unit.** Before you install a second time, check that the current one works.
3. The engine `2026.12.30.210` is the authors' **test version** (Pre-release).

### The way back
1. **iDrive does not start properly:** put an empty file named `disable_aacp.txt` on a FAT32 stick, plug it into the car and restart the head unit. CarPlay is then not loaded.
2. **iDrive works, CarPlay does not:** in the CarPlay menu open settings, system, about (`Ustawienia > System > Informacje`) and start the head unit from the other slot.
3. **Nothing helps:** the head unit has to be flashed again with E-Sys by someone who does that.

<a name="tested"></a>
## 5. Tested

What worked in my cars:

| Head unit | My car | What was tried in the car | Current package |
|---|---|---|---|
| **CIC High** | E90 325i, HmiMain `B1107-501-1123L` Build 32 | My package of 30 December (same CarPlay engine) installed and CarPlay works, including starting by itself after the car was parked. "Check compatibility" works. Android Auto works. Choosing the phone worked on an earlier one. The package of 1 January (switching phones with one "Connect") is tested on a computer, not yet in a car. Wireless CarPlay, calls and Siri worked on the authors' release `2026.12.16` | `2026.12.30-2-CIC` |
| **NBT** | F30, `NBT_I14472A` | The package `NBT-Play-TEST-210` works. Android Auto works. Before that, wired CarPlay worked on an older engine version. | `NBT-Play-TEST-210` |

**What the engine authors report** (their releases, not my packages):
- **CIC High:** [list of head unit builds](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds), marked with the ones tested in a car.
- **NBT:** [owner reports](https://github.com/valinet/nbt-aacp/blob/main/docs/COMPATIBILITY.md) by model and version, among them F10, F20, F30, F31, F32, F15 and F25.

Did it work in your car, or not? Send me the model, head unit and version on Instagram and I will add it to the list.

## 6. Who made what

Created by **Skupek02** · based on the **bmw-cic-mmi** engine (CIC) and the **nbt-aacp** engine (NBT).

- **CIC engine:** [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi), josemalm32, jmalm, scrypt_tokens and contributors. Android Auto: [josemalm32/bmw-cic-androidauto](https://github.com/josemalm32/bmw-cic-androidauto).
- **NBT engine:** [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp), JayJay3071, nanaisu and contributors.
- **Mine:** the computer installer (Windows and macOS), the tile installer screens, the CIC install scripts, the button assignment and start fix for CIC, the Polish texts and icons for NBT, the simulators.

**Noncommercial use only:** do not sell it and do not charge for installing it. Details and source code: [LICENCJE.md](LICENCJE.md).

Never post your `MFI` or `AAHU` files, `fs0.img` or logs from the car. They can contain the VIN and phone data.

This project is not affiliated with BMW, Apple or Google.
