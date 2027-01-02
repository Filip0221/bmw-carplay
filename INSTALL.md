# Installation, step by step

[Wersja polska](INSTRUKCJA.md) · [Main page](README.md#english)

Go from top to bottom. Every step has a line **✅ You should see**. If you see something else, stop there and look at the table "Something else?" at the end of your part.

> [!WARNING]
> A failed install can leave the head unit unusable. You do this at your own risk.

## First: which head unit do you have?

| Head unit | How to tell | Your part |
|---|---|---|
| **CIC High** (e.g. E90) | iDrive 3, wide 8.8" screen, Navigation Professional | [Go to CIC High](#cic) |
| **NBT** (e.g. F30) | iDrive 4. In `Menu > Navigation > OPTION > Navigation system version` the last line starts with `NBT_` | [Go to NBT](#nbt) |
| Another one, or not sure | small screen, NBT EVO, EntryNav | **Do not install anything.** Ask: [@Skupek02](https://www.instagram.com/skupek02) |

The CIC files do not fit the NBT, and the other way round.

---

<a name="cic"></a>
# CIC High (e.g. E90)

## What you need

Tick everything before you start.

| What | Why | How you know it is right |
|---|---|---|
| ☐ **Coding** `REMOTE_HMI = aktiv` | without it CarPlay does not appear in the menu | you check it in step 2 |
| ☐ **Coding** `SVS = aktiv` | microphone and Siri | a coding program shows it, e.g. BimmerCode or NCS Expert |
| ☐ **MFi key:** `certificate.p7b` and `identity.pk8` | without it the iPhone does not connect. Not needed for Android alone | you have both files **or** CarPlay has already worked on this head unit, because then the key is in it |
| ☐ **USB stick**, ideally up to 32 GB | the install | the program checks the format and asks before formatting |
| ☐ **Short USB cable for the phone** | wired CarPlay | it carries data, not only power |

Only if you want it:
- **Wireless CarPlay:** a **TP-Link Archer T2UB Nano** USB adapter, with the letter "B". Similar ones do not work.
- **Android Auto:** your own certificate, the files `AAHU.CRT` and `AAHU.KEY`.

**The MFi key and the Android Auto certificate are not here, and I cannot give them to you.**

## Step 1. Start the program on your computer (5 minutes)

1. Download and unpack: [Windows](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip), [Mac M1 and newer](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip), [Mac Intel](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip).
2. Double-click **BMW CarPlay** (Windows: `BMW-CarPlay.exe`). A Mac needs macOS 14 or newer.
3. Windows may say "Windows protected your PC". Click **More info**, then **Run anyway**.

**✅ You should see:** the program asks which head unit you have. Click **CIC High**.

<img src="instrukcja/komputer-1-radio-en.png" width="560" alt="The program asks: Which head unit is in your car?">

## Step 2. Check that the head unit fits (10 minutes)

This step installs nothing.

1. In the program click **Check compatibility**, then **Prepare the diagnostic stick**.
2. In the car turn the ignition on and wait until the head unit has fully started.
3. Put the stick into the USB port **in the glovebox**. Wait up to 2 minutes.
4. Read the result on the head unit screen and take the stick out.
5. On the computer click **Read the result** and plug the stick in.

**✅ You should see:** "Compatible", and "REMOTE_HMI active" for the coding.

- "Not compatible": stop here.
- "required: REMOTE_HMI = aktiv": code the head unit first.

## Step 3. Write the USB stick (5 minutes)

1. Click **Install or update**.
2. Choose your phone: **iPhone**, **Android** or **Both**.
3. When asked about the key, answer **Yes, it worked**, or **No, first time** and pick your two files.
4. Click your stick, then **Write**.

<img src="instrukcja/komputer-2-pendrive-en.png" width="560" alt="The chosen stick and the green Write button">

**✅ You should see:** a green tick and the message that the stick is ready.

<img src="instrukcja/komputer-3-gotowe-en.png" width="560" alt="The stick is ready">

## Step 4. Install in the car (15 minutes)

The tiles on the head unit screen are in Polish. The pictures show which one to choose.

1. Turn the ignition on and wait until the head unit has fully started.
2. Put the stick into the USB port **in the glovebox**.
3. Wait for the tiles, up to 2 minutes.

**✅ You should see:** "radio zgodne" (compatible) at the top. The version number may differ from the picture.

<img src="instrukcja/cic-1-kafelki.png" width="640" alt="Head unit screen with tiles: Zainstaluj CarPlay (install), Ustawienia (settings), Zamknij (close)">

4. With the knob choose **Zainstaluj CarPlay** (Install CarPlay) and press it. If CarPlay is already installed, the tile is called **Aktualizuj CarPlay** (Update).
5. Do not switch the car off and do not take the stick out.

**✅ You should see:** the bar grows and the circle turns.

<img src="instrukcja/cic-2-postep.png" width="640" alt="Installing CarPlay, 50%">

At the end it says "Gotowe" (Done) and the head unit restarts by itself. Only then take the stick out. If you installed the key, delete the `MFI` folder from the stick and never give it to anyone.

<img src="instrukcja/cic-3-gotowe.png" width="640" alt="Done, the head unit is about to restart">

## Step 5. Connect the iPhone by cable (5 minutes)

1. Unlock the iPhone and plug it into the port **in the glovebox**.
2. On the phone tap **Trust** and enter the phone's passcode.
3. On the head unit open `CD/Multimedia > Apple CarPlay`.
4. If CarPlay has not started by itself, choose **Connect**.

**✅ You should see:** CarPlay on the head unit screen, with sound from the car's speakers.

**That's it, CarPlay works.** The next steps are optional.

## Step 6. Wireless CarPlay (5 minutes)

1. Unplug the iPhone and put the **T2UB Nano** adapter into the glovebox port. It stays there.
2. Turn on Bluetooth and Wi-Fi on the phone.
3. On the head unit open `Apple CarPlay > Phones > Add a phone` and press **Next**.
4. On the iPhone open `Settings > Bluetooth` and tap **BMW**.
5. Compare the code on the head unit and on the phone, then choose **Yes, pair**.

**✅ You should see:** the phone in the "Phones" list, and CarPlay working without a cable.

**Second phone:** add it the same way. To switch, open `Phones`, choose the phone and press **Connect**.

## Step 7. Android Auto (5 minutes)

It works by cable only. In step 3 you had to choose **Android** or **Both**.

1. Take the Wi-Fi adapter out of the glovebox port.
2. Plug the phone in and accept Android Auto.
3. On the head unit open `CD/Multimedia > Android Auto`.
4. Delete `AAHU.KEY` from the stick and never give it to anyone.

**✅ You should see:** Android Auto on the head unit screen.

## Everyday use

1. CarPlay connects by itself after you start the car.
2. After a short dropout CarPlay comes back, not AUX.
3. Set your own button for CarPlay in `Apple CarPlay > Settings`.

## Something else? (CIC)

| What you see | What to do |
|---|---|
| No screen after 2 minutes | Nothing was installed. Check that it is the **glovebox** port. Then use **Erase and write** in the program |
| "radio niezgodne" (not compatible) | Do not install. This head unit version is not supported |
| "kodowanie: REMOTE_HMI nie jest aktywne" | Code `REMOTE_HMI = aktiv`. Without it CarPlay installs but does not appear in the menu |
| A red error screen | Take a photo. Do not erase the stick, the details are on it |
| The installer stands still and the circle does not turn | Take the stick out and restart the head unit. Then start step 4 again |
| The phone charges but CarPlay does not start | Use another short cable that carries data. Check that the MFi key was installed |
| No microphone or Siri | Check `SVS = aktiv`. The [authors](https://github.com/wdijahah/bmw-cic-mmi#required-cic-coding) describe the other microphone coding |
| The Wi-Fi adapter does not work | It must be a **T2UB** Nano. T2U and T3U fit only the NBT |
| You want to remove CarPlay | Plug in the same stick and choose **Odinstaluj CarPlay** (Uninstall) |

---

<a name="nbt"></a>
# NBT (e.g. F30)

## What you need

Tick everything before you start.

| What | Why | How you know it is right |
|---|---|---|
| ☐ **Coding** `REMOTE_HMI` active in HU_NBT | without it CarPlay does not start | a coding program shows it, e.g. BimmerCode or E-Sys |
| ☐ `TERMINAL_UI` **unchanged** | switching it on turned the screen black in several cars | you do not touch this setting |
| ☐ **Battery charger** | losing power can damage the head unit | it stays on the battery during the whole install |
| ☐ **USB stick**, ideally up to 32 GB | the install | the program checks the format |
| ☐ **Short USB cable for the phone** | the first connection | it carries data, not only power |

Only if you want **wireless:** a **TP-Link Archer T3U Nano** or **T2U Nano** USB adapter, without the letter "B".

**You do not need an MFi key, a head unit password or an ENET cable** when you install from a USB stick. CarPlay and Android Auto are in one package.

## Step 1. Start the program on your computer (5 minutes)

1. Download and unpack: [Windows](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Windows.zip), [Mac M1 and newer](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip), [Mac Intel](https://raw.githubusercontent.com/Filip0221/bmw-carplay/main/instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip).
2. Double-click **BMW CarPlay** (Windows: `BMW-CarPlay.exe`). A Mac needs macOS 14 or newer.
3. Windows may say "Windows protected your PC". Click **More info**, then **Run anyway**.

**✅ You should see:** the program asks which head unit you have. Click **NBT**.

<img src="instrukcja/komputer-1-radio-en.png" width="560" alt="The program asks: Which head unit is in your car?">

## Step 2. Check that the head unit fits (3 minutes)

1. In the car open `Menu > Navigation`, press **OPTION** and choose `Navigation system version`.
2. Write down the last line, e.g. `NBT_I14472A`.
3. In the program click **Check compatibility** and type that version.

**✅ You should see:** "Compatible" or "Probably compatible".

- "Partly compatible": with software from 2012 music from the phone does not play. Update the head unit first.
- "Not compatible": stop here.

## Step 3. Write the USB stick (5 minutes)

1. Click **Install or update**.
2. Choose the **USB stick**.

<img src="instrukcja/komputer-nbt-sposob-en.png" width="560" alt="How to install: USB stick or ENET cable">

3. Choose the menu language and the icon, then continue.
4. Click your stick, then **Write**.

**✅ You should see:** a green tick and the message that the stick is ready.

## Step 4. Install in the car (40 minutes, 30 of them waiting)

1. Connect the charger, turn the ignition on and put the stick into the USB port.
2. Open `Menu > Settings > Software update`.

**✅ You should see:** an error, e.g. "Operation currently not available". That is fine, the files are already in the head unit.

3. Take the stick out, lock the car and walk away with the key for **30 minutes**. The head unit must switch off completely.
4. Turn the ignition on and leave it on for **3 minutes**.

**✅ You should see:** a red text at the bottom, "Checking new version for stability", counting down 2 minutes. Then it turns green for 10 seconds: "Successfully validated". Do not switch the car off before that.

## Step 5. Connect the phone by cable (5 minutes)

1. Unlock the phone and plug it into the car's USB port.
2. iPhone: tap **Trust**. Android: accept Android Auto.
3. Hold **BACK**, press **OPTION** and open `Settings > Connections > Wired (uses USB)`.
4. Tick your phone. You do this only once.

**✅ You should see:** CarPlay or Android Auto on the screen. The first time takes up to 3 minutes, later 10 to 30 seconds.

**That's it, everything works.** The next step is optional.

## Step 6. Wireless (5 minutes)

1. Unplug the cable and put the **T3U Nano** or **T2U Nano** adapter into the USB port. It stays there.
2. Pair the phone with the car's Bluetooth, as for calls. Leave Bluetooth and Wi-Fi on.
3. Hold **BACK**, press **OPTION** and open `Settings > Connections > Wireless (uses Bluetooth and Wi-Fi)`.
4. Tick your phone.

**✅ You should see:** the phone connects by itself after about 30 seconds. You do not pick the Wi-Fi network by hand.

## Everyday use

1. The phone connects by itself after you start the car.
2. Holding **BACK** opens CarPlay or Android Auto. Holding it again goes back to iDrive.
3. It is also in the menu: `Multimedia > CarPlay / Android Auto`.
4. **MENU** opens the BMW menu while the phone keeps working in the background.
5. A phone on the cable goes before a wireless one.

## Something else? (NBT)

| What you see | What to do |
|---|---|
| Nothing changed after the 30 minutes | Do step 4 the other way round: open `Software update` first, then put the stick in |
| Nothing in Multimedia, and BACK does nothing | Check the coding `REMOTE_HMI` and repeat step 4 |
| The phone is plugged in and nothing happens | Tick it in `Settings > Connections` |
| CarPlay drops out | Use another short, good cable, straight into the car's port |
| No music, but calls work | Hold **BACK**, press **OPTION** and open `Settings > Sound > Playback method`. Choose **Legacy (F6)** and restart the head unit |
| iDrive does not start properly | Put an empty file `disable_aacp.txt` on a FAT32 stick, plug it into the car and restart the head unit. CarPlay will not load then |
| iDrive works, CarPlay does not | `Settings > System > About`: start the head unit from the other slot |

**Do not use "Uninstall" in the head unit menu or "Remove CarPlay"** while version `2026.12.25.154` or older is running. It can close the cable access. Install the new version first.

---

## Still stuck?

Write on Instagram: [@Skupek02](https://www.instagram.com/skupek02). Say which head unit, its version, the car model and the **step number** you are at. A photo of the screen helps a lot.

Do not post the `MFI` key, the `AAHU` files, `fs0.img` or logs in public. They can contain the VIN and phone data.
