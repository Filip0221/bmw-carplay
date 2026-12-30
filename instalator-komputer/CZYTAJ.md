# BMW CarPlay: jeden instalator do CIC High i NBT

Program na Windows i Maca w C# (.NET 10). Pyta o radio i prowadzi krok po kroku: nagrywa pendrive (CIC albo NBT), a do NBT wgrywa też kablem ENET.

| Plik | Co robi |
|---|---|
| `program/Program.cs` | start, strona na `127.0.0.1` z losowym kluczem, zamykanie |
| `program/OknoMac.cs`, `program/OknoWindows.cs` | własne okno programu: WKWebView na Macu, WebView2 na Windowsie |
| `program/Zadania.cs` | lista wszystkiego, co można zlecić z ekranu |
| `program/Pendrive.cs` | szukanie, formatowanie i nagrywanie pendrive'a |
| `program/Radio.cs` | połączenie SSH z NBT i bezpiecznik ścieżek |
| `program/Nbt.cs` | wgrywanie, usuwanie i sloty w NBT |
| `program/Paczki.cs` | wbudowane pliki CIC i NBT, sumy, nazwa wersji |
| `program/PlikAktualizacji.cs` | `UPD12345.BIN` do NBT |
| `program/Logi.cs` | logi z NBT z zatartymi danymi osobowymi |
| `zgodnosc/` | pendrive diagnostyczny CIC: `start.sh` i `instmenu` |
| `ekran/` | ekrany (`ekran.js`, `ekran.css`) i podgląd bez programu (`symulator.js`) |
| `buduj.py` | składa dane i buduje programy |
| `test/testuj.py` | próby na udawanym radiu i pendrivie |
| `test/zgodnosc.py` | pendrive diagnostyczny na udawanym radiu CIC (qemu) |
| `test/okno.py` | próba okna na prawdziwym Macu i Windowsie (`okno_windows.py`) |
| `gotowe/` | gotowe programy do pobrania |
| `BMW-CarPlay-podglad.html` | gotowy podgląd: pobierz i otwórz w przeglądarce |

Licencja kodu programu: GPL-3.0. Pliki do radia w środku mają swoje licencje: [LICENCJE.md](../LICENCJE.md).

**Budowanie** (Python 3 i .NET SDK 10, w tym folderze): `python3 buduj.py ../CIC-High/CIC-Play-pendrive.zip ../NBT/NBT-Play-TEST-210.zip wyjscie`. Sama strona i podgląd: dopisz `--tylko-dane`.

Wersje na Maca w `gotowe/` to te same programy w `BMW CarPlay.app`, podpisane i sprawdzone przez Apple. Zbudowane samodzielnie nie mają podpisu Apple, więc macOS zablokuje je po pobraniu z internetu.

## Sprawdź zgodność radia

- **CIC:** radio pokazuje wynik i zapisuje `ZGODNOSC.TXT`, a program go odczytuje. Zgodność ustala ta sama lista odcisków HmiMain co w instalatorze, do tego model DSP i kodowanie REMOTE_HMI. Pamięć programu BMW jest otwarta tylko do odczytu, kopia pamięci radia nie powstaje.
- **NBT:** użytkownik przepisuje wersję z ekranu radia. Lista pochodzi z `docs/COMPATIBILITY.md` projektu nbt-aacp, wydanie 2026.12.30.210.
- `zgodnosc/instmenu` buduje `../CIC-High/zrodla/ekran-instalatora-kafelki/buduj.py` (wersja `zgodnosc-1`).

## Zabezpieczenia
1. Lista pokazuje tylko nośniki wymienne. Formatowanie wymaga zgody na dokładnie ten dysk (litera, nazwa, rozmiar).
2. Każdy plik jest odczytywany z pendrive'a i porównywany. Plik, który uruchamia radio, dostaje swoją nazwę na końcu.
3. Stare pliki idą do `STARE-1`, `STARE-2`. Plik startowy drugiego radia też, więc pendrive pasuje zawsze do jednego.
4. NBT: pytanie przed skasowaniem starej wersji i blokada usuwania, które mogłoby zamknąć port 31.
5. W programach z `gotowe/` nie ma klucza MFi ani certyfikatu Android Auto. `buduj.py` odmówi, gdy znajdzie je w paczce CIC. Do własnego użytku można wbudować swoje pliki z folderu `klucze/` (git go pomija). Takiego programu nikomu nie dawaj, bo klucze da się z niego wyjąć. `--bez-kluczy` pomija ten folder.

## Android Auto

- **NBT:** jest w tym samym silniku co CarPlay, więc nic nie trzeba wybierać.
- **CIC:** osobna wtyczka. Ekran wyboru pokazuje się sam, gdy paczka CIC ma w korzeniu `SKLADNIKI.json`, np. `{"carplay": ["CPL/"], "android": ["AAP/"]}` (początki ścieżek, reszta jest wspólna). Bez tego pliku program wgrywa tylko CarPlay.
- Kluczy i certyfikatów nie ma w programie. Użytkownik wskazuje własne pliki, a `buduj.py` zatrzyma się, gdy znajdzie je w paczce.

---

**English:** one installer for CIC High and NBT, written in C# (.NET 10), for Windows and macOS. Build it with the command above. The code is GPL-3.0; the head unit files inside keep their own licences.
