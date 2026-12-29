Required Notice: Copyright (c) 2026 josemalm32 (https://github.com/josemalm32)
Required Notice: Install menu by jmalm and scrypt_tokens

The install menu (instmenu) is licensed under the PolyForm Noncommercial License 1.0.0 (LICENSE.md).
Its screen code (the layer-manager displayable, libgf drawing and the 5x7 font) comes from AAPlugin's
installer progress screen (aa/src/aapsplash/aapsplash.c), whose Required Notice is above.
Its read of REMOTE_HMI with codingtool (src/instmenu_cic.h) follows the codingtool check of josemalm32's
bmw-cic-androidauto (feat/codingauto), also under PolyForm Noncommercial 1.0.0.

Not included and not covered by this license: BMW firmware (HmiMain, system libraries; only symbol
names and code patterns are referenced).

Zmiany (28.12.2026): nowy ekran z kafelkami, polskie teksty, czcionka, ikony i `uruchom.h` (katalog `ekran/`), autor Skupek02.
Kod w `silnik/` jest autorow instmenu, zmieniony tylko tam, gdzie laczy sie z nowym ekranem. Calosc zostaje na licencji
PolyForm Noncommercial 1.0.0. Czcionka Inter: SIL Open Font License 1.1 (`ekran/CZCIONKA-OFL.txt`).
