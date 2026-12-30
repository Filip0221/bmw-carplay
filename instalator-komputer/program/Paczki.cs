// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json.Nodes;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>Jeden plik paczki: ścieżka, prawa dostępu (np. "755") i zawartość.</summary>
record Plik(string Sciezka, string Prawa, byte[] Dane);

/// <summary>Pliki wbudowane w program. Każdy ZIP ma spis.json z sumami SHA-256, robi go buduj.py.</summary>
class Archiwum
{
    readonly Dictionary<string, byte[]> _pliki = [];
    public JsonObject Spis { get; }

    Archiwum(string nazwa, string radio)
    {
        using var zip = new ZipArchive(typeof(Archiwum).Assembly.GetManifestResourceStream(nazwa)!);
        foreach (var wpis in zip.Entries)
        {
            using var strumien = wpis.Open();
            var pamiec = new MemoryStream();
            strumien.CopyTo(pamiec);
            _pliki[wpis.FullName] = pamiec.ToArray();
        }
        Spis = JsonNode.Parse(_pliki["spis.json"])!.AsObject();
        // paczka CIC nigdy nie może trafić do kodu NBT ani odwrotnie
        if (Spis["radio"]!.GetValue<string>() != radio) throw new Blad($"{nazwa}: zła paczka / wrong package");
        foreach (var (sciezka, suma) in Spis["sumy"]!.AsObject())
            if (!_pliki.TryGetValue(sciezka, out var dane) || Suma(dane) != suma!.GetValue<string>())
                throw new Blad(T("Program jest uszkodzony. Pobierz go jeszcze raz.", "The program is damaged. Download it again."));
    }

    public static readonly Lazy<Archiwum> Cic = new(() => new("cic.zip", "CIC"));
    public static readonly Lazy<Archiwum> Nbt = new(() => new("nbt.zip", "NBT"));

    public byte[] this[string sciezka] => _pliki[sciezka];
    public IEnumerable<string> Nazwy(string folder) => _pliki.Keys.Where(n => n.StartsWith(folder));
    public static string Suma(byte[] dane) => Convert.ToHexStringLower(SHA256.HashData(dane));
}

static class PaczkaCic
{
    public static string Wersja => Encoding.UTF8.GetString(Archiwum.Cic.Value["pliki/VERSION"]).Trim();

    /// <summary>Początki ścieżek wtyczki, której nie wybrano. Spis robi buduj.py z pliku SKLADNIKI.json w paczce CIC.</summary>
    static string[] Pominiete(string wtyczki)
    {
        var skladniki = Archiwum.Cic.Value.Spis["skladniki"];
        if (wtyczki is not ("carplay" or "android" or "oba") || (skladniki == null && wtyczki != "carplay"))
            throw new Blad(T("Nieznane ustawienie.", "Unknown setting."));
        if (skladniki == null || wtyczki == "oba") return [];
        return [.. skladniki[wtyczki == "carplay" ? "android" : "carplay"]!.AsArray().Select(s => s!.GetValue<string>())];
    }

    /// <summary>Pliki i foldery z korzenia całej paczki, także te od niewybranej wtyczki.</summary>
    public static string[] Korzen => [.. Archiwum.Cic.Value.Nazwy("pliki/").Select(n => n.Split('/')[1]).Distinct()];

    /// <summary>Czy program ma wbudowane domyślne klucze CIC (MFi / Android Auto).</summary>
    public static bool MaDomyslnyMfi => Archiwum.Cic.Value.Spis["domyslne"]?["mfi"]?.GetValue<bool>() == true;
    public static bool MaDomyslnyAa => Archiwum.Cic.Value.Spis["domyslne"]?["aa"]?.GetValue<bool>() == true;

    public static (byte[] Certyfikat, byte[] Klucz) DomyslnyMfi() => MaDomyslnyMfi
        ? (Archiwum.Cic.Value["domyslne/MFI/certificate.p7b"], Archiwum.Cic.Value["domyslne/MFI/identity.pk8"])
        : throw new Blad(T("Ten program nie ma wbudowanego klucza MFi. Wskaż własne pliki.", "This program has no built-in MFi key. Choose your own files."));

    public static (byte[] Certyfikat, byte[] Klucz) DomyslnyAa() => MaDomyslnyAa
        ? (Archiwum.Cic.Value["domyslne/AAHU.CRT"], Archiwum.Cic.Value["domyslne/AAHU.KEY"])
        : throw new Blad(T("Ten program nie ma wbudowanego certyfikatu Android Auto. Wskaż własne pliki.", "This program has no built-in Android Auto certificate. Choose your own files."));

    /// <summary>Wszystko, co ma być na pendrivie. copie_scr.sh jest ostatni: radio uruchamia tylko ten plik,
    /// więc niedokończony pendrive nic w aucie nie zrobi.</summary>
    /// <param name="wtyczki">carplay, android albo oba. Plików niewybranej wtyczki nie ma na pendrivie.</param>
    public static List<Plik> Pliki(string wtyczki) =>
        [.. Archiwum.Cic.Value.Nazwy("pliki/")
            .Where(n => !Pominiete(wtyczki).Any(n["pliki/".Length..].StartsWith))
            .Select(n => new Plik(n["pliki/".Length..], "644", Archiwum.Cic.Value[n]))
            .OrderBy(p => p.Sciezka == "copie_scr.sh").ThenBy(p => p.Sciezka, StringComparer.Ordinal)];

    /// <summary>Pendrive, który tylko odczytuje wersję radia i zapisuje wynik w ZGODNOSC.TXT. Nie ma na nim nic do zainstalowania.</summary>
    public static List<Plik> PlikiZgodnosci() =>
        [.. Archiwum.Cic.Value.Nazwy("zgodnosc/")
            .Select(n => new Plik(n["zgodnosc/".Length..], "644", Archiwum.Cic.Value[n]))
            .OrderBy(p => p.Sciezka == "copie_scr.sh").ThenBy(p => p.Sciezka, StringComparer.Ordinal)];
}

/// <summary>Paczka NBT: programy autorów bajt w bajt, zmienia się tylko wygląd (teksty w menu radia i ikona auta).</summary>
class PaczkaNbt
{
    public const string FolderCarPlay = "/var/opt/hmi/data/rw/NbtAndroidAutoRT";
    public const string FolderWtyczki = "/var/opt/hmi/data/rw/Plugins/NbtAndroidAuto";
    public const string FolderZlecen = "/var/opt/hmi/data/rw/NbtAndroidAutoUpdate";
    public const string PlikSrm = "/var/opt/sys/srm.cfg";
    const string Ikona = FolderCarPlay + "/carplay.oem-icon.png";
    static readonly string[] PlikiSrm = [PlikSrm, "/var/opt/sys/libnbt_aa_guard.so"];

    public string Wersja { get; }
    /// <summary>Pliki do poczekalni w radiu. Ścieżki względem FolderZlecen. Radio wstawia je na miejsce przy starcie.</summary>
    public List<Plik> Poczekalnia { get; } = [];
    /// <summary>Program startowy, który musi być na miejscu od razu. Ścieżki pełne.</summary>
    public List<Plik> Startowe { get; } = [];

    public static string WersjaSilnika => Archiwum.Nbt.Value.Spis["wersja"]!.GetValue<string>();

    /// <param name="teksty">polskie, bez-ogonkow albo oryginalne</param>
    /// <param name="ikona">1, 2 albo 3</param>
    public PaczkaNbt(string teksty, string ikona)
    {
        if (teksty is not ("polskie" or "bez-ogonkow" or "oryginalne") || ikona is not ("1" or "2" or "3"))
            throw new Blad(T("Nieznane ustawienie.", "Unknown setting."));
        var zip = Archiwum.Nbt.Value;
        var sumyZmienionych = new List<byte>();
        foreach (var wpis in zip.Spis["pliki"]!.AsArray())
        {
            var zrodlo = wpis!["source"]!.GetValue<string>();
            var cel = wpis["target"]!.GetValue<string>();
            var prawa = wpis["mode"]!.GetValue<string>();
            if (PlikiSrm.Contains(cel)) continue;      // potrzebne tylko w autach bez kodowania REMOTE_HMI

            var zamiennik = cel == Ikona ? $"ikony/ikona-{ikona}.png"
                : teksty != "oryginalne" && zip.Nazwy($"teksty/{teksty}/").Contains($"teksty/{teksty}/{NazwaPliku(cel)}") ? $"teksty/{teksty}/{NazwaPliku(cel)}"
                : null;
            var dane = zip[zamiennik ?? "pliki/" + zrodlo];
            if (zamiennik != null) sumyZmienionych.AddRange(SHA256.HashData(dane));

            if (cel.StartsWith("{slot}/")) Poczekalnia.Add(new("slot/" + cel["{slot}/".Length..], prawa, dane));
            else if (cel.StartsWith(FolderCarPlay + "/")) Poczekalnia.Add(new("rt/" + cel[(FolderCarPlay.Length + 1)..], prawa, dane));
            else if (cel.StartsWith(FolderWtyczki + "/"))
            {
                Poczekalnia.Add(new("plugin/" + cel[(FolderWtyczki.Length + 1)..], prawa, dane));
                Startowe.Add(new(cel, prawa, dane));
            }
            else throw new Blad("Nieznany plik w paczce / unknown file: " + cel);
        }
        // Inna zawartość musi mieć inną nazwę wersji, inaczej radio uzna, że już ją ma, i po cichu ją pominie.
        // Wzór jest ten sam co w NBT Play, więc te same ustawienia dają tę samą nazwę.
        var suma = Archiwum.Suma([.. Encoding.UTF8.GetBytes(WersjaSilnika), .. sumyZmienionych]);
        Wersja = $"{WersjaSilnika.Split('-')[0]}-NBT-{suma[..6]}";
        Poczekalnia.Add(new("slot/version", "644", Encoding.ASCII.GetBytes(Wersja + "\n")));
    }

    public long Rozmiar => Poczekalnia.Concat(Startowe).Sum(p => (long)p.Dane.Length);
    static string NazwaPliku(string sciezka) => sciezka[(sciezka.LastIndexOf('/') + 1)..];
}
