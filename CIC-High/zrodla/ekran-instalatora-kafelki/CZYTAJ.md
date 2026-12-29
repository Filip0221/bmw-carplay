# Ekran instalatora z kafelkami (radio CIC High)

Roboczo „CIC Play”. **Jeszcze niesprawdzony w aucie.** Nazwa i podpis: dwa wiersze na początku `ekran/teksty.h`.

| Katalog | Czyje | Co robi |
|---|---|---|
| `ekran/` | nasze, napisane od nowa | wygląd, kafelki, teksty, czcionka, ikony, uruchamianie `codingtool` |
| `silnik/` | autorów CIC MMI (`com/instmenu`) | gałka iDrive, rozpoznanie radia, ustawienia, kopia pamięci, okno na ekranie |

Silnik zostaje, bo sięga do pamięci programu BMW i jest sprawdzony w autach. Licencja całości: PolyForm Noncommercial (można udostępniać za darmo, z `LICENSE.md` i `NOTICE.md`).

- Budowanie: `python3 buduj.py KOD_CIC_MMI WYJSCIE` (kompilator qnx6-sh4 w `/opt/qnx6-sh4`).
- Test i zrzuty wszystkich ekranów: `python3 test/zrzuty.py KATALOG`.
- Użycie: gotowy `instmenu` zastępuje `INSTMENU/instmenu` na pendrivie z paczką CarPlay. Reszty pendrive'a nie zmienia.
- Powrót: oryginalny `INSTMENU/instmenu` z folderu `STARE-INSTALATORY` nie ma; weź go z wydania autorów.
- Symulator do przeglądarki: `symulator/buduj.py`. Wygląd rysuje ten sam kod `ekran/`, przebieg menu jest odtworzony w `symulator/symulator.c`. Niczego nie instaluje.
- Podpis: „Created by Skupek02 · based on the bmw-cic-mmi engine”, pod nim „installer: jmalm & scrypt_tokens” i nicki autorów.
