# Licencje i kod źródłowy / Licences and source code

**PL:** To zbiór części na różnych licencjach. Całość można udostępniać za darmo, z zachowaniem podpisów i licencji. Nie wolno na niej zarabiać.
**EN:** This is a collection of parts under different licences. It may be shared free of charge with all notices and licences kept. Commercial use is not allowed.

| Część / Part | Licencja / Licence | Kod / Source |
|---|---|---|
| CIC: silnik CarPlay / CarPlay engine (`libcicplay.so`, `CPPlugin.so`, `auxsrc`, `volbar`), skrypty / scripts, `h264blob*.bin` | GPL-3.0 | [CIC-High/zrodla/silnik](CIC-High/zrodla/silnik), [instalator-cic](CIC-High/zrodla/instalator-cic) |
| CIC: `cicaalive`, `dspload` | PolyForm Noncommercial 1.0.0 | [silnik/cpl/src/dsp](CIC-High/zrodla/silnik/cpl/src/dsp) |
| CIC: ekran instalatora / installer screen (`instmenu`) | PolyForm Noncommercial 1.0.0, czcionka / font Inter: OFL 1.1 | [ekran-instalatora-kafelki](CIC-High/zrodla/ekran-instalatora-kafelki) |
| CIC: Android Auto, AAPlugin 1.1.3 (`AAP`, `aa.sh`) | PolyForm Noncommercial 1.0.0; mbed TLS: Apache 2.0 | [kod autora / author's source](https://github.com/josemalm32/bmw-cic-androidauto/tree/1.1.3), [aa.sh](CIC-High/zrodla/instalator-cic/skrypty/aa.sh) |
| CIC: firmware Realtek (`CPL/fw`) | licencja Realtek / Realtek licence | [silnik/com/wireless/realtek](CIC-High/zrodla/silnik/com/wireless/realtek) |
| Instalator na komputer / computer installer (`BMW-CarPlay`) | GPL-3.0; SSH.NET, BouncyCastle, .NET: MIT; czcionka / font Inter: OFL 1.1; pliki do radia w środku jak w tej tabeli / head unit files inside as listed here | [instalator-komputer](instalator-komputer) |
| NBT: silnik nbt-aacp 2026.12.30.210 / engine | PolyForm Noncommercial 1.0.0, części / parts GPL-3.0 | [pełny kod autorów / authors' full source](NBT/zrodla/nbt-aacp-2026.12.30.210-8335a3a7-kod.tar.gz) bez / without `nbt_ssh_unlock.py`, tag [`v2026.12.30.210-8335a3a7`](https://github.com/valinet/nbt-aacp/tree/v2026.12.30.210-8335a3a7) |
| W instalatorze na komputer: starsze paczki / older packages inside the computer installer (CIC 2026.12.29-4, NBT 2026.12.29.198) | jak wyżej / as above | [CIC](https://github.com/Filip0221/bmw-carplay/tree/771795c/CIC-High/zrodla), [NBT](https://github.com/valinet/nbt-aacp/tree/v2026.12.29.198-cc85eb36) |
| NBT: teksty, ikony / texts, icons | PolyForm Noncommercial 1.0.0; instalator i ekran / installer and screen: GPL-3.0, czcionka / font Inter: OFL 1.1 (`CZCIONKA-OFL.txt`) | [nbt-play](NBT/zrodla/nbt-play) |

Pełne teksty licencji i spis cudzych składników są w każdym ZIP-ie: `NOTICE`, `LICENSE`, `*-LICENSE.md` (CIC) oraz `NOTICE.md`, `LICENSE.txt`, `LICENSE-GPL-3.0.txt` (NBT).
The full licence texts and the list of third-party components are in each ZIP, in the files named above.

Required Notice: Copyright (c) 2026 josemalm32 (https://github.com/josemalm32)
Required Notice: Install menu by jmalm and scrypt_tokens
Required Notice: Copyright (c) 2026 the NBT Android Auto contributors
Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD (https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)

## Zmiany względem oryginałów / Changes to the originals (28-30.12.2026)

- **CIC:** nowy ekran i skrypty instalatora, przypisywanie przycisku, poprawka startu i powrotu po zerwaniu, wybór telefonu, pasek głośności autorów (PR 360), własna ikona. Łatki / patches: [cic-play/zmiany](CIC-High/zrodla/cic-play/zmiany).
- **NBT:** nowy ekran instalatora, polskie teksty, własne ikony. Programy radia bez zmian / head unit programs unchanged.

## Czego tu nie ma / Not included

- Oprogramowania BMW, obrazu radia i klucza MFi firmy Apple. / BMW software, head unit images or Apple MFi identities.
- Certyfikatu Android Auto do CIC (`AAHU.CRT`, `AAHU.KEY`): każdy musi mieć własny. / The Android Auto certificate for CIC: everyone needs their own.
- Paczka NBT zawiera testowy certyfikat Android Auto (`cert.pem`, `key.pem`), taki sam jak w publicznych wydaniach autorów. / The NBT package has the Android Auto test certificate from the authors' public releases.
- Modułu autorów NBT do odblokowania SSH (`nbt_ssh_unlock.py`): ma w środku klucze dostępu BMW. / The NBT authors' SSH unlock module: it embeds BMW access keys.
- Biblioteki pobierane przy budowaniu CIC (mbed TLS, FAAD2, lwIP, Monocypher): adresy i dokładne wersje są w / libraries fetched by the CIC build, with exact versions, are in [buduj.py](CIC-High/zrodla/cic-play/buduj.py).

BMW, iDrive, Apple, CarPlay, Android Auto: znaki towarowe ich właścicieli / trademarks of their owners.
