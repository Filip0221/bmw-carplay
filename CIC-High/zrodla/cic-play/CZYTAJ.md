# CIC Play: całość do radia CIC High

**Niesprawdzone w aucie.** Sprawdzone na komputerze i w emulatorze procesora radia (qemu-sh4). Gotowy ZIP: `../../CIC-Play-pendrive.zip`.

| Folder | Co |
|---|---|
| `kod/` | nasze nowe pliki: przypisanie przycisku |
| `../silnik/` | cały kod CarPlay autorów, **już ze zmianami** |
| `zmiany/` | te zmiany osobno: `wybor-telefonu`, `pasek-glosnosci` (PR 360 autorów), na nich `silnik-haki` |
| `../instalator-cic/` | nowe skrypty instalatora i ich testy |
| `../ekran-instalatora-kafelki/` | ekran instalatora, wspólne rysowanie i czcionka |
| `emulator/` | uruchamia prawdziwe pliki SH4 na udawanym radiu, z gałką |
| `symulator/` | podgląd w przeglądarce |
| `test/` | testy logiki na komputerze |
| `paczka/` | instrukcja i opis, co jest czyje |

- Budowanie, testy i ZIP: `python3 buduj.py WYJSCIE` (ok. 25 minut). `--szybko` pomija długie próby instalatora, `--bez-testow` pomija wszystkie.
- `dspload`, `cicaalive` i `auxsrc` są celowo niezmienione: to pliki autorów, sprawdzone w aucie.
- Kafelki są tylko w ekranie instalatora. Strona CarPlay i pasek głośności są autorów.
- Wyłączniki w `CPLSET`: `przycisk.off`, `start.off`, `volbar.off`.
- Emulator nie sprawdza: HmiMain (czy strona dostaje ruch gałki, czy da się przejąć przycisk), prawdziwej grafiki, DSP i kodowanego uruchomienia `copie_scr.sh` przez radio.
- Licencje: `kod/` i skrypty GPL v3, ekran instalatora PolyForm Noncommercial 1.0.0, czcionka OFL 1.1.
