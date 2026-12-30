# NBT Play: własny instalator CarPlay do NBT

Tylko do radia NBT. Nazwa robocza. Stan 30.12.2026.

- `instalator/`: program (`instalator.py`) i ekran z kafelkami (`ekran.html`). Ten sam ekran jest symulatorem.
- `teksty/polski.py`: polskie teksty menu. Listy wyboru („Full screen” itd.) są wkompilowane, bez QNX zostają po angielsku.
- `instalator/ekran.html`: wygląd jak w CIC Play (te same kolory, wymiary i kształty ikon), `instalator/czcionka/`: podzbiór czcionki Inter (OFL 1.1).
- `ikony/`: trzy ikony auta do CarPlay, SVG i PNG 192×192. Domyślna: 1, kierownica.
- `paczka/`: pliki uruchamiające i licencje.
- Ikona ze znakiem BMW z paczki autorów jest zastąpiona własną.
- `test/testuj.py`: próby na udawanym radiu (OpenSSH ze starymi algorytmami, zerwany kabel, pendrive).

## Paczki
| Paczka | Silnik | Po co |
|---|---|---|
| `NBT-Play` | 2026.12.25.154, wydanie zwykłe | starsza, bez poprawek karty T3U Nano; tu nie ma gotowej paczki |
| `NBT-Play-TEST-198` | 2026.12.29.198, **testowe** | poprawki do karty T3U Nano (RTL8812BU): numerowanie ramek, szyfrowanie w karcie, odczyt bez przerw, wznowienie po zamilknięciu karty |
| `NBT-Play-TEST-210` | 2026.12.30.210, **testowe** | **najnowsza, zastępuje 198**: szybszy powrót CarPlay bez kabla, CarPlay zostaje po rozmowie i wraca po kamerze, osobne wpisy dla dwóch iPhone'ów, głośność muzyki przy nawigacji |

„Usuń CarPlay” w 154 kasuje też `srm.cfg` od HU Tool, czyli może zamknąć SSH na porcie 31. W 198 autorzy to poprawili, ale usuwa zawsze loader, który jest **już w radiu**. Dlatego instalator sprawdza jego sumę (`LOADERY_OK`) i zatrzymuje usuwanie przez kabel; przy pendrivie ostrzega. Po nowej wersji silnika sprawdź `aa_svc_do_uninstall` i dopisz sumę loadera (w 210 loader i `aa_svc_do_uninstall` są te same co w 198).

Silnik 210 ma też odblokowanie SSH z kluczami dostępu BMW (`nbt_ssh_unlock.py`). NBT Play go nie używa, więc `buduj.py` go pomija. Z tego samego powodu nie ma go w archiwum z kodem silnika obok. Silnik zmienia też nazwy funkcji między wersjami (lista pendrive'ów: `list_drives` do 198, `usb_drives` w 210).

## Zbudowanie
1. Pobierz `NBT-AndroidAuto-Installer-WERSJA-python.zip` z wydań `valinet/nbt-aacp`. `buduj.py` przyjmuje tylko wersje z listy `WERSJE`.
2. `node ikony/buduj.js` (tylko po zmianie ikon).
3. `python3 buduj.py TEN.zip wyjscie --windows`

## Ważne
- Przesyłanie, kontrola poleceń i programy radia są autorów, niezmienione. Do radia nie trafia żaden własny skrypt.
- Każdy zestaw tekstów i ikony ma własną nazwę wersji (`2026.12.25.154-NBT-…`). Bez tego radio uznałoby paczkę za już wgraną i pominęło.
- Wgrywanie idzie do niedziałającego slotu, działający zostaje jako zapas. Instalator pokazuje, która wersja zniknie, i pyta o zgodę. Ikona jest wspólna dla obu slotów.
- Kółko kręci się tylko od przesłanych danych. Po 60 s ciszy instalator przerywa z błędem.
- Stary `UPD*.BIN` na pendrivie dostaje nazwę `STARY1.BAK`, bo plik odblokowujący SSH nazywa się tak samo.
- Licencja: PolyForm Noncommercial 1.0.0, części GPL v3. Bez zarabiania, z podpisami autorów.
