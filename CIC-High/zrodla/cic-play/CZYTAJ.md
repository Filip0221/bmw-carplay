# CIC Play: CarPlay i Android Auto do radia CIC High

Sprawdzone na komputerze i w emulatorze procesora radia (qemu-sh4). Gotowy ZIP: `../../CIC-Play-pendrive.zip`.

| Folder | Co |
|---|---|
| `kod/` | nasze nowe pliki: przypisanie przycisku |
| `../silnik/` | cały kod CarPlay autorów, **już ze zmianami** |
| `zmiany/` | te zmiany osobno: `na-2026.12.19.patch`, na wydanie autorów 2026.12.19 (commit `bc395d9`), razem z paskiem głośności z PR 360 |
| `../instalator-cic/` | nowe skrypty instalatora i ich testy |
| `../android-auto/` | programy AAPlugin 1.1.3 autora (josemalm32), bez zmian, bez certyfikatu. [Kod autora](https://github.com/josemalm32/bmw-cic-androidauto/tree/1.1.3) |
| `../ekran-instalatora-kafelki/` | ekran instalatora, wspólne rysowanie i czcionka |
| `emulator/` | uruchamia prawdziwe pliki SH4 na udawanym radiu, z gałką |
| `symulator/` | podgląd w przeglądarce |
| `test/` | testy logiki na komputerze |
| `paczka/` | instrukcja i opis, co jest czyje |

- Budowanie, testy i ZIP: `python3 buduj.py WYJSCIE` (ok. 25 minut). `--bez-silnika` bierze CarPlay bez zmian z gotowego ZIP-a i buduje tylko ekran (ok. 4 minuty). `--szybko` pomija długie próby instalatora, `--bez-testow` pomija wszystkie.
- `dspload`, `cicaalive` i `auxsrc` są celowo niezmienione: to pliki autorów z wydania 2026.12.19, razem z dekoderami `h264blob*.bin`. Muszą być z tego samego wydania.
- Certyfikat Android Auto (`AAHU.CRT`, `AAHU.KEY`) każdy ma własny. Budowanie zatrzyma się, gdy trafi do paczki.
- `SKLADNIKI.json` mówi programowi na komputer, które foldery należą do której wtyczki. Gdy folderu `CPL` albo `AAP` nie ma na pendrivie, radio nie proponuje jego wgrania, ale usunąć go da się zawsze.
- Długie próby Android Auto w częściach: `python3 ../instalator-cic/test/testuj_aa.py mksh 0brak`.
- Kafelki są tylko w ekranie instalatora. Strona CarPlay i pasek głośności są autorów.
- Wyłączniki w `CPLSET`: `przycisk.off`, `start.off`, `volbar.off`.
- Emulator nie sprawdza: HmiMain (czy strona dostaje ruch gałki, czy da się przejąć przycisk), prawdziwej grafiki, DSP i kodowanego uruchomienia `copie_scr.sh` przez radio.
- Licencje: `kod/` i skrypty GPL v3, `aa.sh`, wtyczka Android Auto i ekran instalatora PolyForm Noncommercial 1.0.0, czcionka OFL 1.1.
