# CarPlay w BMW: E90 (CIC) i F30 (NBT)

[Polski](#polski) · [English](#english)

> [!WARNING]
> **Te paczki nie były jeszcze sprawdzone w aucie.** Sprawdzono je tylko na komputerze. Zła instalacja może unieruchomić radio. Robisz to na własne ryzyko.
>
> **These packages have not been tested in a car yet**, only on a computer. A failed install can leave the head unit unusable. You do this at your own risk.

---

<a name="polski"></a>
# Polski

**Masz pytanie albo coś nie działa?** Napisz do mnie na Instagramie: [@Skupek02](https://www.instagram.com/skupek02). Chętnie doradzę przy instalacji, za darmo. Podaj model auta i wersję radia, ale nie wysyłaj klucza `MFI` ani `fs0.img`.

## 1. Sprawdź, które masz radio

**Pliki do jednego radia nie pasują do drugiego. Nie mieszaj ich.**

| | CIC High (np. E90) | NBT (np. F30) |
|---|---|---|
| **Jak rozpoznać** | iDrive 3, szeroki ekran 8,8", nawigacja Professional (opcja `609`) | iDrive 4. W `Menu > Nawigacja > OPTION > Wersja systemu nawigacji` ostatni wiersz zaczyna się od `NBT_` |
| **Nie pasuje do** | CIC Mid/Business (mały ekran), NBT, EVO | CIC, NBT EVO, EntryNav |
| **Pobierz** | [E90-Play-pendrive.zip](E90-CIC/E90-Play-pendrive.zip?raw=true) | [F30-Play-TEST-198.zip](F30-NBT/F30-Play-TEST-198.zip?raw=true) |
| **Podgląd w przeglądarce** | [E90-symulator.html](E90-CIC/E90-symulator.html) | [F30-symulator.html](F30-NBT/F30-symulator.html) |
| **Instrukcja** | [E90](#e90-pl) | [F30](#f30-pl) |

Podgląd: pobierz plik i otwórz go w przeglądarce. Niczego nie instaluje.

<a name="e90-pl"></a>
## 2. Instalacja w E90 (CIC High)

### Co musisz mieć
1. **Zakodowane radio:** `REMOTE_HMI = aktiv` i `SVS = aktiv` (BimmerCode, NCS Expert).
2. **Klucz MFi**, jeśli to pierwszy CarPlay w tym radiu: pliki `certificate.p7b` i `identity.pk8`. **Nie ma ich tutaj i nie mogę ich dać.** Zobacz [FAQ autorów](https://github.com/wdijahah/bmw-cic-mmi/blob/main/FAQ.md#where-do-i-get-the-carplay-mfi-files). Jeśli CarPlay już działa w tym radiu, klucz w nim jest i nic nie robisz.
3. **Pendrive FAT32.**
4. Do CarPlay bez kabla: karta USB z chipem **RTL8821CU**, np. TP-Link Archer **T2UB** Nano (z literą „B”).

Lista zgodnych wersji radia: [cpl/README.md autorów](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds).

### Instalacja, około 15 minut
1. Rozpakuj `E90-Play-pendrive.zip` i skopiuj **zawartość** na pusty pendrive. Plik `copie_scr.sh` ma być od razu na pendrivie, nie w folderze.
2. Tylko przy pierwszym CarPlay: utwórz na pendrivie folder `MFI` i włóż do niego swoje dwa pliki klucza.
3. Włącz zapłon, poczekaj, aż radio całkiem wstanie. Włóż pendrive do portu USB **w schowku**.
4. Poczekaj na ekran z kafelkami, najwyżej 2 minuty. Gałką wybierz **Zainstaluj CarPlay** albo **Aktualizuj CarPlay** i wciśnij.
5. Nie gaś auta i nie wyjmuj pendrive'a, aż radio samo się zrestartuje.

Potem podłącz iPhone'a dobrym, krótkim kablem do portu w schowku i zaakceptuj „Ufaj”. CarPlay jest w `CD/Multimedia > Apple CarPlay`.

### Gdy coś pójdzie nie tak
| Problem | Co zrobić |
|---|---|
| Ekran się nie pokazał po 2 minutach | Nic się nie wgrało. Sprawdź FAT32, port w schowku i to, czy pliki nie są w folderze |
| Instalator stoi, a kółko się nie kręci | Wyjmij pendrive i zrestartuj radio. Wcześniejsza wersja zatrzymała się w aucie na 0% i nic nie zmieniła. Ta ma poprawkę, ale w aucie jeszcze niesprawdzoną |
| CarPlay się nie łączy | Brakuje klucza MFi albo kabel tylko ładuje |
| Nie działa mikrofon lub Siri | Sprawdź kodowanie `SVS` i czy na pendrivie jest pusty plik `CPLSET/nosvs.on`, wgraj jeszcze raz |
| Przeszkadza przycisk, pasek głośności lub poprawka startu | Skopiuj odpowiedni plik z `WYLACZNIKI` do `CPLSET` i wgraj jeszcze raz |
| Chcesz wrócić | Wgraj [wydanie autorów](https://github.com/wdijahah/bmw-cic-mmi/releases) albo wybierz **Odinstaluj CarPlay** na ekranie instalatora |

<a name="f30-pl"></a>
## 3. Instalacja w F30 (NBT)

### Co musisz mieć
1. **Zakodowane radio:** `REMOTE_HMI` aktywne w HU_NBT. `TERMINAL_UI` zostaw bez zmian: jego włączenie wyłączało ekran w kilku autach.
2. **Komputer** z Windows albo Mac.
3. **Prostownik** na akumulator. Zanik prądu podczas wgrywania może uszkodzić radio.
4. Do sposobu A: **kabel ENET** i odblokowany dostęp SSH do radia. Do sposobu B: **pendrive FAT32**.
5. Do CarPlay bez kabla: karta USB **TP-Link Archer T3U Nano** albo **T2U Nano** (bez „B”).

Klucz MFi nie jest potrzebny.

### Uruchom instalator na komputerze
1. Rozpakuj cały `F30-Play-TEST-198.zip`.
2. **Windows:** kliknij dwa razy `URUCHOM-Windows.cmd`.
   **Mac:** otwórz Terminal, wpisz `sh` i spację, przeciągnij tam plik `URUCHOM-Mac.command` i naciśnij Enter. Pierwszy raz potrzebny jest internet, trwa to około 1 minuty.
3. W przeglądarce otworzy się ekran z kafelkami.

### Sposób A: kabel ENET, około 20 minut (zalecany, pokazuje błędy)
1. Podłącz prostownik, włącz zapłon, połącz komputer z autem kablem ENET.
2. Kliknij **Wgraj przez kabel** i wpisz hasło `root` swojego radia.
3. Instalator pokaże, którą starą wersję nadpisze. Potwierdź i nie odłączaj kabla.
4. Gdy pojawi się „Gotowe”, uruchom radio ponownie przyciskiem na ekranie.
5. Zostaw włączony zapłon na **3 minuty**. Radio sprawdza wtedy nową wersję.

### Sposób B: pendrive, bez komputera w aucie
1. Kliknij **Nagraj pendrive** i wybierz pendrive.
2. W aucie: `Menu > Ustawienia > Aktualizacja oprogramowania`. Radio pokaże błąd, np. „Operacja obecnie niedostępna”. Tak ma być.
3. Wyjmij pendrive, zamknij auto i odejdź z kluczykiem na **30 minut**.
4. Włącz zapłon i zostaw go na **3 minuty**.

Potem przytrzymaj **BACK**, wciśnij **OPTION** i wejdź w `Ustawienia > Połączenia`. Wybierz przewodowe albo bezprzewodowe i zaznacz swój telefon. Pierwsze połączenie może potrwać 3 minuty.

### Zagrożenia
1. **Nie używaj „Odinstaluj” w menu radia ani „Usuń CarPlay”, gdy w radiu działa wersja `2026.12.25.154` lub starsza.** Może to zamknąć dostęp przez kabel (port 31). Najpierw wgraj tę paczkę i zrestartuj radio, dopiero potem usuwaj.
2. **Każde wgranie nadpisuje jedną z dwóch wersji w radiu.** Zanim wgrasz drugi raz, sprawdź, czy obecna działa.
3. Silnik `2026.12.29.198` to **wersja testowa** autorów (Pre-release).

### Droga powrotu
1. **iDrive źle wstaje:** zapisz pusty plik `disable_aacp.txt` na pendrivie FAT32, włóż do auta i zrestartuj radio. CarPlay się wtedy nie załaduje.
2. **iDrive działa, CarPlay nie:** w menu CarPlay otwórz `Ustawienia > System > Informacje` i uruchom radio z drugiego slotu.
3. **Nic nie pomaga:** radio trzeba wgrać od nowa przez E-Sys, u kogoś, kto to robi.

## 4. Co jest czyje

Created by **Skupek02** · based on the **bmw-cic-mmi** engine (E90) and the **nbt-aacp** engine (F30).

- **E90, silnik:** [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi), josemalm32, jmalm, scrypt_tokens i współautorzy.
- **F30, silnik:** [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp), JayJay3071, nanaisu i współautorzy.
- **Moje:** ekrany instalatorów z kafelkami, skrypty instalatora E90, przypisywanie przycisku i poprawka startu w E90, polskie teksty i ikony w F30, symulatory.

**Nie wolno na tym zarabiać:** ani sprzedawać, ani brać pieniędzy za instalację. Szczegóły i kod źródłowy: [LICENCJE.md](LICENCJE.md).

Nie wrzucaj do internetu klucza `MFI`, pliku `fs0.img` ani logów z auta. Mogą zawierać VIN i dane telefonu.

---

<a name="english"></a>
# English

**Have a question, or something does not work?** Message me on Instagram: [@Skupek02](https://www.instagram.com/skupek02). I am happy to help with the install, free of charge. Tell me the car model and head unit version, but do not send your `MFI` files or `fs0.img`.

The installer screens are in Polish. The names you need are given below with their translation.

## 1. Check which head unit you have

**Files for one head unit do not fit the other. Never mix them.**

| | CIC High (e.g. E90) | NBT (e.g. F30) |
|---|---|---|
| **How to tell** | iDrive 3, wide 8.8" screen, Navigation Professional (option `609`) | iDrive 4. In `Menu > Navigation > OPTION > Navigation system version` the last line starts with `NBT_` |
| **Does not fit** | CIC Mid/Business (small screen), NBT, EVO | CIC, NBT EVO, EntryNav |
| **Download** | [E90-Play-pendrive.zip](E90-CIC/E90-Play-pendrive.zip?raw=true) | [F30-Play-TEST-198.zip](F30-NBT/F30-Play-TEST-198.zip?raw=true) |
| **Preview in a browser** | [E90-symulator.html](E90-CIC/E90-symulator.html) | [F30-symulator.html](F30-NBT/F30-symulator.html) |
| **Instructions** | [E90](#e90-en) | [F30](#f30-en) |

Preview: download the file and open it in a browser. It installs nothing.

<a name="e90-en"></a>
## 2. Installing in an E90 (CIC High)

### What you need
1. **Coding:** `REMOTE_HMI = aktiv` and `SVS = aktiv` (BimmerCode, NCS Expert).
2. **An MFi identity** if this is the first CarPlay in this head unit: `certificate.p7b` and `identity.pk8`. **They are not here and I cannot provide them.** See the [authors' FAQ](https://github.com/wdijahah/bmw-cic-mmi/blob/main/FAQ.md#where-do-i-get-the-carplay-mfi-files). If CarPlay already works in this head unit, the identity is already in it.
3. **A FAT32 USB stick.**
4. For wireless CarPlay: a USB adapter with the **RTL8821CU** chip, e.g. TP-Link Archer **T2UB** Nano (with the "B").

Supported head unit builds: [the authors' cpl/README.md](https://github.com/wdijahah/bmw-cic-mmi/blob/main/cpl/README.md#supported-hmimain-builds).

### Install, about 15 minutes
1. Unzip `E90-Play-pendrive.zip` and copy its **contents** to an empty stick. `copie_scr.sh` must be at the root of the stick, not in a folder.
2. First CarPlay only: make a folder named `MFI` on the stick and put your two identity files in it.
3. Turn the ignition on and wait until the head unit has fully started. Plug the stick into the **glovebox** USB port.
4. Wait up to 2 minutes for the tile screen. With the knob choose **Zainstaluj CarPlay** (Install) or **Aktualizuj CarPlay** (Update) and press.
5. Keep the ignition on and the stick in until the head unit restarts by itself.

Then connect the iPhone to the glovebox port with a good, short cable and tap Trust. CarPlay is in `CD/Multimedia > Apple CarPlay`.

### If something goes wrong
| Problem | What to do |
|---|---|
| No tile screen after 2 minutes | Nothing was installed. Check FAT32, the glovebox port, and that the files are not inside a folder |
| The installer stands still and the circle does not turn | Take the stick out and restart the head unit. An earlier version stopped at 0% in the car and changed nothing. This one has a fix, not yet tested in a car |
| CarPlay does not connect | The MFi identity is missing, or the cable only charges |
| No microphone or Siri | Check the `SVS` coding and that the empty file `CPLSET/nosvs.on` is on the stick, then install again |
| You don't want the assigned button, the volume bar or the start fix | Copy `przycisk.off`, `volbar.off` or `start.off` from `WYLACZNIKI` to `CPLSET` and install again |
| You want to go back | Install the [authors' release](https://github.com/wdijahah/bmw-cic-mmi/releases), or choose **Odinstaluj CarPlay** (Uninstall) on the installer screen |

<a name="f30-en"></a>
## 3. Installing in an F30 (NBT)

### What you need
1. **Coding:** `REMOTE_HMI` active in HU_NBT. Leave `TERMINAL_UI` as it is: switching it on turned the screen black in several cars.
2. **A computer** with Windows or macOS.
3. **A battery charger** on the car. Losing power during the install can damage the head unit.
4. For way A: **an ENET cable** and SSH access unlocked on the head unit. For way B: **a FAT32 USB stick**.
5. For wireless CarPlay: a **TP-Link Archer T3U Nano** or **T2U Nano** (without the "B") USB adapter.

No MFi identity is needed.

### Start the installer on the computer
1. Unzip all of `F30-Play-TEST-198.zip`.
2. **Windows:** double-click `URUCHOM-Windows.cmd`.
   **Mac:** open Terminal, type `sh` and a space, drag `URUCHOM-Mac.command` into the window and press Enter. The first start needs internet and takes about 1 minute.
3. A screen with tiles opens in the browser.

### Way A: ENET cable, about 20 minutes (recommended, it shows errors)
1. Connect the charger, turn the ignition on, connect the computer to the car with the ENET cable.
2. Click **Wgraj przez kabel** (Install over cable) and enter your head unit's `root` password.
3. The installer shows which old version it will overwrite. Confirm, and leave the cable connected.
4. When it says **Gotowe** (Done), restart the head unit with the button on the screen.
5. Leave the ignition on for **3 minutes** while the head unit checks the new version.

### Way B: USB stick, no computer in the car
1. Click **Nagraj pendrive** (Write USB stick) and choose the stick.
2. In the car: `Menu > Settings > Software update`. The head unit shows an error such as "Operation currently not available". That is expected.
3. Take the stick out, lock the car and stay away with the key for **30 minutes**.
4. Turn the ignition on and leave it on for **3 minutes**.

Then hold **BACK**, press **OPTION** and open the settings, then the connections page (`Ustawienia > Połączenia`). Choose wired or wireless and tick your phone. The first connection can take 3 minutes.

### Risks
1. **Do not use "Uninstall" in the head unit's menu or "Usuń CarPlay" (Remove CarPlay) while version `2026.12.25.154` or older is running.** It may close the access over the cable (port 31). Install this package and restart first, then remove.
2. **Every install overwrites one of the two versions in the head unit.** Before you install a second time, check that the current one works.
3. The engine `2026.12.29.198` is the authors' **test version** (Pre-release).

### The way back
1. **iDrive does not start properly:** put an empty file named `disable_aacp.txt` on a FAT32 stick, plug it into the car and restart the head unit. CarPlay is then not loaded.
2. **iDrive works, CarPlay does not:** in the CarPlay menu open settings, system, about (`Ustawienia > System > Informacje`) and start the head unit from the other slot.
3. **Nothing helps:** the head unit has to be flashed again with E-Sys by someone who does that.

## 4. Who made what

Created by **Skupek02** · based on the **bmw-cic-mmi** engine (E90) and the **nbt-aacp** engine (F30).

- **E90 engine:** [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi), josemalm32, jmalm, scrypt_tokens and contributors.
- **F30 engine:** [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp), JayJay3071, nanaisu and contributors.
- **Mine:** the tile installer screens, the E90 install scripts, the button assignment and start fix in the E90, the Polish texts and icons in the F30, the simulators.

**Noncommercial use only:** do not sell it and do not charge for installing it. Details and source code: [LICENCJE.md](LICENCJE.md).

Never post your `MFI` files, `fs0.img` or logs from the car. They can contain the VIN and phone data.

This project is not affiliated with BMW, Apple or Google.
