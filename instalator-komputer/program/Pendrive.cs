// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using System.Xml.Linq;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>Jeden pendrive widoczny w systemie. Folder: "E:\" albo "/Volumes/CARPLAY". Dysk: "disk4" (tylko Mac).</summary>
record Pendrive(string Folder, string Nazwa, string Format, long Rozmiar, long Wolne, string Dysk = "")
{
    public const long NajwiekszyFat32 = 32L << 30;     // większych Windows nie sformatuje jako FAT32

    public const string PlikZgodnosci = "ZGODNOSC.TXT";
    static readonly string[] PolaZgodnosci = ["program", "dsp", "dysk_kb", "flash_kb", "w_radiu", "build", "profil", "remote_hmi", "carplay", "android", "powod", "koniec"];

    public bool Fat32 => Format.Equals("FAT32", StringComparison.OrdinalIgnoreCase);
    /// <summary>Zgoda na skasowanie dotyczy dokładnie tego pendrive'a: litery, nazwy i rozmiaru.</summary>
    public string Zgoda => $"{Folder}|{Dysk}|{Nazwa}|{Rozmiar}";
    string W(string nazwa) => Path.Combine(Folder, nazwa);

    public JsonObject Json()
    {
        var pliki = Pliki();
        return new()
        {
            ["cel"] = Folder, ["nazwa"] = Nazwa, ["fs"] = Format, ["fat32"] = Fat32, ["rozmiar"] = Rozmiar, ["zgoda"] = Zgoda,
            ["mfi"] = File.Exists(W("MFI/certificate.p7b")) && File.Exists(W("MFI/identity.pk8")),
            ["zgodnosc"] = Zgodnosc(),
            ["ile"] = pliki.Length, ["pliki"] = new JsonArray([.. pliki.Take(6).Select(n => (JsonNode)n)]),
        };
    }

    /// <summary>Wynik sprawdzenia, który radio zapisało na pendrivie (wiersze klucz=wartość), albo null. Bierze tylko znane pola.</summary>
    JsonObject? Zgodnosc()
    {
        try
        {
            var plik = new FileInfo(W(PlikZgodnosci));
            if (!plik.Exists || plik.Length is 0 or > 4096) return null;
            var wynik = new JsonObject();
            foreach (var wiersz in File.ReadAllLines(plik.FullName))
                if (wiersz.Split('=', 2) is [var pole, var wartosc] && PolaZgodnosci.Contains(pole)) wynik[pole] = wartosc.Trim();
            return wynik.Count == 0 ? null : wynik;
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException) { return null; }
    }

    string[] Pliki()
    {
        try
        {
            return [.. Directory.EnumerateFileSystemEntries(Folder).Select(p => Path.GetFileName(p))
                .Where(n => !n.StartsWith('.') && n != "System Volume Information").Order()];
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException) { return []; }
    }

    // ---------------------------------------------------------------------------------------------- szukanie

    /// <summary>Tylko nośniki wymienne. Dysków komputera nie ma na liście, więc nie da się ich wybrać ani skasować.</summary>
    public static List<Pendrive> Znajdz()
    {
        if (Ustawienia.PendriveDoProb is { } proba) return [new(proba, "PROBA", Ustawienia.FormatDoProb, 8_000_000_000, 1_000_000_000)];
        return OperatingSystem.IsWindows() ? ZnajdzWindows() : OperatingSystem.IsMacOS() ? ZnajdzMac() : [];
    }

    public static Pendrive Wybrany(string folder) => Znajdz().Find(p => p.Folder == folder)
        ?? throw new Blad(T("Nie widzę tego pendrive’a. Włóż go i wybierz z listy.", "I cannot see this USB stick. Plug it in and choose it from the list."));

    static List<Pendrive> ZnajdzWindows()
    {
        var lista = new List<Pendrive>();
        foreach (var d in DriveInfo.GetDrives().Where(d => d.DriveType == DriveType.Removable))
        {
            try
            {
                if (d.IsReady) lista.Add(new(d.Name, d.VolumeLabel, d.DriveFormat, d.TotalSize, d.AvailableFreeSpace));
            }
            catch (IOException) { }                    // właśnie wyjęty
        }
        return lista;
    }

    static List<Pendrive> ZnajdzMac()
    {
        var lista = new List<Pendrive>();
        foreach (var folder in Directory.GetDirectories("/Volumes").Order())
        {
            var (kod, tekst) = Uruchom("diskutil", ["info", "-plist", folder], 10);
            if (kod != 0) continue;
            var info = Plist(tekst);
            string Tekst(string klucz) => info.GetValueOrDefault(klucz)?.Value ?? "";
            bool Tak(string klucz) => info.GetValueOrDefault(klucz)?.Name.LocalName == "true";
            // RemovableMedia: pendrive tak, dysk zewnętrzny na USB nie
            if (Tak("Internal") || !Tak("RemovableMedia") || Tekst("BusProtocol") != "USB") continue;
            var opis = Tekst("FilesystemName") + Tekst("FilesystemUserVisibleName");
            var format = opis.Contains("FAT32") ? "FAT32" : Tekst("FilesystemUserVisibleName") is { Length: > 0 } f ? f : "?";
            lista.Add(new(folder, Tekst("VolumeName"), format, new DriveInfo(folder).TotalSize, new DriveInfo(folder).AvailableFreeSpace, Tekst("ParentWholeDisk")));
        }
        return lista;
    }

    static Dictionary<string, XElement> Plist(string xml)
    {
        // DOCTYPE wskazuje stronę Apple, a tu nic nie pobieramy
        var elementy = XDocument.Parse(Regex.Replace(xml, "<!DOCTYPE[^>]*>", "")).Root!.Element("dict")!.Elements().ToList();
        return Enumerable.Range(0, elementy.Count - 1).Where(i => elementy[i].Name == "key").ToDictionary(i => elementy[i].Value, i => elementy[i + 1]);
    }

    // ---------------------------------------------------------------------------------------------- formatowanie

    /// <summary>Kasuje cały pendrive i robi FAT32. Wołane dopiero po zgodzie z ekranu.</summary>
    public Pendrive Sformatuj(string nowaNazwa, Praca praca)
    {
        if (Rozmiar > NajwiekszyFat32 && OperatingSystem.IsWindows())
            throw new Blad(T("Ten pendrive ma ponad 32 GB, a Windows nie zrobi na nim FAT32. Weź mniejszy pendrive.",
                "This USB stick is larger than 32 GB and Windows cannot format it as FAT32. Use a smaller one."));
        praca.Etap(T($"Formatuję {Folder}", $"Formatting {Folder}"));
        if (OperatingSystem.IsWindows()) SformatujWindows(nowaNazwa, praca);
        else if (OperatingSystem.IsMacOS()) SformatujMac(nowaNazwa, praca);
        else throw new Blad(T("Formatowanie działa tylko na Windowsie i Macu.", "Formatting works only on Windows and Mac."));

        // system potrzebuje paru sekund, żeby pokazać nowy dysk
        for (var i = 0; i < 40; i++)
        {
            var nowy = Znajdz().Find(p => p.Fat32 && (Dysk == "" ? p.Folder == Folder : p.Dysk == Dysk));
            if (nowy != null) return nowy;
            praca.SprawdzStop();
            Thread.Sleep(500);
        }
        throw new Blad(T("Po formatowaniu nie widzę pendrive’a. Wyjmij go, włóż i wybierz jeszcze raz.", "I cannot see the USB stick after formatting. Take it out, plug it in and choose it again."));
    }

    void SformatujWindows(string nowaNazwa, Praca praca)
    {
        var litera = Folder[0];
        if (!char.IsAsciiLetter(litera) || char.ToUpper(litera) == 'C') throw new Blad("C:");
        // Formatowanie wymaga zgody administratora, dlatego robi je osobny PowerShell. Sam jeszcze raz sprawdza,
        // czy pod tą literą dalej jest ten sam wymienny dysk.
        var skrypt = $"$ErrorActionPreference='Stop'; try {{ $v=Get-Volume -DriveLetter {litera}; "
            + $"if ($v.DriveType -ne 'Removable' -or [math]::Abs($v.Size-{Rozmiar}) -gt 1MB) {{ exit 3 }}; "
            + $"Format-Volume -DriveLetter {litera} -FileSystem FAT32 -NewFileSystemLabel {nowaNazwa} -Confirm:$false -Force | Out-Null; exit 0 }} catch {{ exit 4 }}";
        try
        {
            using var proces = Process.Start(new ProcessStartInfo("powershell.exe", $"-NoProfile -NonInteractive -EncodedCommand {Convert.ToBase64String(System.Text.Encoding.Unicode.GetBytes(skrypt))}")
                { UseShellExecute = true, Verb = "runas", WindowStyle = ProcessWindowStyle.Hidden })!;
            Czekaj(proces, praca, 300);
            if (proces.ExitCode == 0) return;
            praca.Pisz($"Format-Volume: kod {proces.ExitCode}");
        }
        catch (System.ComponentModel.Win32Exception e)
        {
            praca.Pisz(e.Message);
            throw new Blad(T("Windows nie dostał zgody na formatowanie. Spróbuj jeszcze raz i kliknij Tak.", "Windows was not allowed to format. Try again and click Yes."));
        }
        throw new Blad(T("Windows nie sformatował pendrive’a. Zamknij okna, które go używają, i spróbuj jeszcze raz.", "Windows did not format the USB stick. Close the windows that use it and try again."));
    }

    void SformatujMac(string nowaNazwa, Praca praca)
    {
        if (!Regex.IsMatch(Dysk, "^disk[0-9]+$") || Dysk == "disk0") throw new Blad("Zły dysk / wrong disk: " + Dysk);
        var (kod, tekst) = Uruchom("diskutil", ["eraseDisk", "FAT32", nowaNazwa, "MBRFormat", "/dev/" + Dysk], 300, praca);
        praca.Pisz(tekst);
        if (kod != 0) throw new Blad(T("Mac nie sformatował pendrive’a. Zamknij okna, które go używają, i spróbuj jeszcze raz.", "The Mac did not format the USB stick. Close the windows that use it and try again."));
    }

    static void Czekaj(Process proces, Praca praca, int sekundy)
    {
        // formatowania nie wolno urwać w połowie, więc Przerwij działa dopiero po nim; ruch znaczy: system dalej formatuje
        praca.ZaPozno = true;
        for (var i = 0; !proces.WaitForExit(500); i++)
        {
            praca.Rusz();
            if (i > sekundy * 2) throw new Blad(T("Formatowanie trwa za długo.", "Formatting takes too long."));
        }
        praca.ZaPozno = false;
    }

    static (int Kod, string Tekst) Uruchom(string program, string[] argumenty, int sekundy, Praca? praca = null)
    {
        using var proces = Process.Start(new ProcessStartInfo(program, argumenty) { RedirectStandardOutput = true, RedirectStandardError = true })!;
        var bledy = proces.StandardError.ReadToEndAsync();
        var tekst = proces.StandardOutput.ReadToEndAsync();
        if (praca != null) Czekaj(proces, praca, sekundy);
        if (!Task.WhenAll(tekst, bledy).Wait(sekundy * 1000)) throw new Blad(program + ": timeout");
        proces.WaitForExit();
        return (proces.ExitCode, tekst.Result + bledy.Result);
    }

    // ---------------------------------------------------------------------------------------------- nagrywanie

    /// <summary>
    /// Nagrywa pliki i sprawdza każdy po odczytaniu z pendrive'a. Plik, który uruchamia radio, musi być na liście
    /// ostatni: dostaje właściwą nazwę dopiero, gdy cała reszta jest sprawdzona.
    /// </summary>
    /// <param name="odlozTez">Pliki i foldery w korzeniu, które też są stare, choć nowych pod tą nazwą nie będzie.</param>
    /// <returns>Folder z poprzednimi plikami albo "".</returns>
    public string Nagraj(List<Plik> pliki, Praca praca, params string[] odlozTez)
    {
        var bajty = pliki.Sum(p => (long)p.Dane.Length);
        // FAT32 zajmuje miejsce całymi klastrami, najwyżej 32 KB na plik
        if (Wolne < bajty + pliki.Count * 32768L + (1 << 20))
            throw new Blad(T($"Na pendrivie brakuje miejsca. Potrzeba około {bajty / 1_000_000 + 3} MB.", $"The USB stick is full. About {bajty / 1_000_000 + 3} MB is needed."));
        if (!Fat32) throw new Blad(T($"Pendrive ma format {Format}, a radio czyta tylko FAT32.", $"The USB stick is {Format}, but the head unit reads only FAT32."));
        praca.Calosc = 2 * bajty;
        try
        {
            var stare = OdlozStare(pliki, odlozTez, praca);
            foreach (var plik in pliki)
            {
                var gotowy = W(plik.Sciezka);
                var tymczasowy = plik == pliki[^1] ? W("NAGRYWAM.TMP") : gotowy;
                praca.Etap(T("Nagrywam: ", "Writing: ") + plik.Sciezka);
                Directory.CreateDirectory(Path.GetDirectoryName(gotowy)!);
                ZapiszPlik(tymczasowy, plik.Dane, praca);
            }
            foreach (var plik in pliki)
            {
                praca.Etap(T("Sprawdzam: ", "Checking: ") + plik.Sciezka);
                var naPendrivie = CzytajZNosnika(plik == pliki[^1] ? W("NAGRYWAM.TMP") : W(plik.Sciezka), praca);
                if (!naPendrivie.AsSpan().SequenceEqual(plik.Dane))
                    throw new Blad(T($"Plik {plik.Sciezka} nagrał się z błędem. Użyj innego pendrive’a.", $"File {plik.Sciezka} was written with an error. Use another USB stick."));
            }
            File.Move(W("NAGRYWAM.TMP"), W(pliki[^1].Sciezka));
            return stare;
        }
        catch (UnauthorizedAccessException e)
        {
            praca.Pisz(e.Message);
            throw new Blad(T("System nie pozwala pisać na pendrivie. Sprawdź blokadę zapisu, a na Macu zgodę na dostęp do dysków wymiennych.",
                "The system does not allow writing to the USB stick. Check its write lock and, on a Mac, the permission for removable volumes."));
        }
        catch (IOException e)
        {
            praca.Pisz(e.Message);
            throw new Blad(T("Zapis na pendrivie się nie udał. Nie wyjmuj go w trakcie. Jeśli to się powtórzy, użyj innego.", "Writing to the USB stick failed. Do not remove it while working. If it happens again, use another one."));
        }
        finally
        {
            try { File.Delete(W("NAGRYWAM.TMP")); } catch (Exception e) when (e is IOException or UnauthorizedAccessException) { }
        }
    }

    /// <summary>Stare pliki tej paczki i każdy plik, który uruchamia któreś z radii, idą do folderu STARE-1, STARE-2...
    /// Reszta zostaje na miejscu, także klucz MFI i logi.</summary>
    string OdlozStare(List<Plik> nowe, string[] takze, Praca praca)
    {
        var nasze = nowe.Select(p => p.Sciezka.Split('/')[0]).Concat(takze).Append("copie_scr.sh").ToHashSet(StringComparer.OrdinalIgnoreCase);
        var doOdlozenia = Directory.EnumerateFileSystemEntries(Folder).Select(p => Path.GetFileName(p))
            .Where(n => nasze.Contains(n) || Regex.IsMatch(n, @"^UPD.*\.BIN$", RegexOptions.IgnoreCase))
            .OrderByDescending(n => n.Equals("copie_scr.sh", StringComparison.OrdinalIgnoreCase)).ToList();
        if (doOdlozenia.Count == 0) return "";

        var nr = 1;
        while (Directory.Exists(W("STARE-" + nr))) nr++;
        var stare = "STARE-" + nr;
        praca.Etap(T("Odkładam poprzednie pliki do folderu ", "Moving the previous files to the folder ") + stare);
        Directory.CreateDirectory(W(stare));
        foreach (var n in doOdlozenia)
        {
            // końcówka .BAK: żadne radio nie weźmie starego pliku za aktualizację
            var cel = W($"{stare}/{n}{(Regex.IsMatch(n, @"\.(BIN|sh)$", RegexOptions.IgnoreCase) ? ".BAK" : "")}");
            if (Directory.Exists(W(n))) Directory.Move(W(n), cel); else File.Move(W(n), cel);
        }
        return stare;
    }

    static void ZapiszPlik(string sciezka, byte[] dane, Praca praca)
    {
        using var plik = new FileStream(sciezka, FileMode.Create, FileAccess.Write, FileShare.None, 1, FileOptions.WriteThrough);
        for (var i = 0; i < dane.Length; i += 1 << 18)
        {
            var ile = Math.Min(1 << 18, dane.Length - i);
            plik.Write(dane, i, ile);
            plik.Flush(flushToDisk: true);              // ruch znaczy: naprawdę zapisane, a nie czeka w pamięci
            praca.Rusz(ile);
        }
    }

    /// <summary>Czyta z samego pendrive'a, z pominięciem pamięci Windowsa, która oddałaby to, co przed chwilą dostała.</summary>
    static unsafe byte[] CzytajZNosnika(string sciezka, Praca praca)
    {
        const int Kawalek = 1 << 18, Rowno = 4096;       // odczyt bez pamięci podręcznej wymaga równych adresów i długości
        var opcje = OperatingSystem.IsWindows() ? (FileOptions)0x20000000 : FileOptions.None;      // FILE_FLAG_NO_BUFFERING
        using var plik = File.OpenHandle(sciezka, options: opcje);
        var wynik = new MemoryStream();
        var pamiec = (byte*)NativeMemory.AlignedAlloc(Kawalek, Rowno);
        try
        {
            while (true)
            {
                var ile = RandomAccess.Read(plik, new Span<byte>(pamiec, Kawalek), wynik.Length);
                if (ile == 0) return wynik.ToArray();
                wynik.Write(new ReadOnlySpan<byte>(pamiec, ile));
                praca.Rusz(ile);
                if (ile < Kawalek) return wynik.ToArray();
            }
        }
        finally
        {
            NativeMemory.AlignedFree(pamiec);
        }
    }
}
