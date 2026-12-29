// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02, na podstawie nbt-aacp (nbt_aa_installer.py)
using System.IO.Compression;
using System.Text;
using System.Text.RegularExpressions;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>Zbiera logi z radia NBT do jednego ZIP-a i zaciera w nich dane osobowe. W radiu niczego nie zmienia.</summary>
static class Logi
{
    const string Ram = "/fs/ram3", Native = Ram + "/nbt-aa-native";

    public static int Zapisz(Radio radio, Praca praca, string plik)
    {
        praca.Etap(T("Szukam logów", "Looking for logs"));
        var zmiany = new List<string>();
        var ile = 0;
        var czesc = plik + ".part";
        try
        {
            using (var zip = ZipFile.Open(czesc, ZipArchiveMode.Create))
            {
                void Dodaj(string nazwa, byte[] dane)
                {
                    var (czyste, usuniete) = Prywatnosc.Wyczysc(dane);
                    if (usuniete.Count > 0) zmiany.Add($"{nazwa}: {string.Join(", ", usuniete.OrderBy(z => z.Key).Select(z => $"{z.Key} x{z.Value}"))}");
                    using var wpis = zip.CreateEntry(nazwa).Open();
                    wpis.Write(czyste);
                }

                foreach (var sciezka in Sciezki(radio))
                {
                    praca.Etap(T("Kopiuję: ", "Copying: ") + sciezka[(sciezka.LastIndexOf('/') + 1)..]);
                    var log = radio.Czytaj(sciezka);
                    if (!log.Ok) continue;
                    Dodaj(sciezka.TrimStart('/'), log.Wyjscie);
                    ile++;
                }
                praca.Etap(T("Zapisuję stan radia", "Saving the head unit state"));
                var rt = radio.Korzen + PaczkaNbt.FolderCarPlay;
                Dodaj("overview.txt", radio.Zapytaj($"uname -a; ls -l {rt} {rt}/slot-a {rt}/slot-b {radio.Korzen}{PaczkaNbt.FolderWtyczki} /var/dump /var/dump/save; "
                    + "pidin 2>&1 | grep -e native_service -e nbt_ -e NmeCmdLine; pidin ttimes; aps show -v").Wyjscie);
                Dodaj("slog.txt", radio.Zapytaj("sloginfo 2>/dev/null | tail -3000").Wyjscie);
                if (radio.Korzen == "")
                {
                    Dodaj("knob.txt", radio.Zapytaj($"tail -4000 {Native}/knob.log").Wyjscie);
                    // dlaczego system dźwięku BMW odmawia źródła: baza multimediów
                    string[] pytania = ["SELECT * FROM slots", "SELECT * FROM outputdevices", "SELECT * FROM zoneoutputs", "SELECT * FROM _custom_info_"];
                    Dodaj("media.txt", radio.Zapytaj(string.Join("; ", pytania.Select(p => $"LD_LIBRARY_PATH=/lib:/usr/lib /bin/qdbc -dmme \"{p}\""))).Wyjscie);
                }
                Dodaj("privacy.txt", Encoding.UTF8.GetBytes("Personal data removed from the files of this zip (the head unit keeps its files as they are).\n"
                    + "Only known kinds are found: please look through the files before posting them.\n\n"
                    + (zmiany.Count > 0 ? string.Join("\n", zmiany) : "nothing found") + "\n"));
            }
            File.Move(czesc, plik, overwrite: true);
        }
        finally
        {
            File.Delete(czesc);
        }
        return ile;
    }

    static List<string> Sciezki(Radio radio)
    {
        var rt = radio.Korzen + PaczkaNbt.FolderCarPlay;
        var zlecenia = radio.Korzen + PaczkaNbt.FolderZlecen;
        IEnumerable<string> Z(string folder, Func<string, bool>? warunek = null) => radio.Lista(folder).Where(warunek ?? (_ => true)).Select(n => folder + "/" + n);

        var lista = new List<string>();
        foreach (var folder in new[] { "logs", "logs.prev", "snapshots" }) lista.AddRange(Z(rt + "/" + folder));
        lista.AddRange([$"{Ram}/nbt-aa-plugin.log", $"{Ram}/nbt-aa-boot.log", $"{Ram}/nbt-aa-state", $"{Ram}/nbt-cluster.log",
            $"{Native}/native.log", $"{Native}/wifi.log", $"{Native}/wifi.log.1", $"{Native}/iapgate.log", $"{Native}/btlink.log",
            $"{Ram}/nbt-keygen.log", $"{Ram}/nbt-aa-slot-info", $"{Ram}/nbt-aa-srm", "/dev/shmem/nbt-aa-srm-hook.log", $"{Ram}/nbt-reboot.log",
            radio.Korzen + PaczkaNbt.PlikSrm, $"{rt}/slot", $"{rt}/slot-a/version", $"{rt}/slot-b/version", $"{rt}/vid.dpi",
            $"{zlecenia}/request", $"{zlecenia}/slot/version"]);
        if (radio.Korzen != "") return lista;

        lista.AddRange(Z(Native, n => n.EndsWith(".log") && (n.StartsWith("carplay-") || n.StartsWith("nbt_decoder-") || n.StartsWith("capture-"))));
        foreach (var folder in new[] { "/var/dump", "/var/dump/save" }) lista.AddRange(Z(folder, n => n.EndsWith(".log")));
        // ostatnie zawieszenie obrazu: pierwszy i ostatni zapis
        if (radio.Lista(rt).Where(n => n.StartsWith("freeze-")).Order(StringComparer.Ordinal).LastOrDefault() is { } zawias)
        {
            var zapisy = radio.Lista($"{rt}/{zawias}").Order(StringComparer.Ordinal).ToArray();
            foreach (var zapis in new[] { zapisy.FirstOrDefault(), zapisy.LastOrDefault() }.OfType<string>().Distinct()) lista.AddRange(Z($"{rt}/{zawias}/{zapis}"));
        }
        return lista;
    }
}

/// <summary>Reguły autorów nbt-aacp (PRIVACY_RULES), przeniesione bez zmian: co zniknie z logów, zanim ktoś je komuś wyśle.</summary>
static class Prywatnosc
{
    static readonly (string Co, Regex Wzor, string Zamiana)[] Reguly =
    [
        ("device address", new(@"(?<![0-9A-Fa-f:-])((?:[0-9A-Fa-f]{2}[:-]){2}[0-9A-Fa-f]{2})(?:[:-][0-9A-Fa-f]{2}){3}(?![0-9A-Fa-f:-])"), @"${1}:xx:xx:xx"),
        ("device address", new(@"(?i)(?<![0-9a-f:])fe80:[0-9a-f:]*[0-9a-f](?:%[0-9a-z]+)?"), @"fe80::<removed>"),
        ("street name", new(@"(\[NAV\] [^\r\n]{0,300}? road=')([^\r\n]+)(')"), @""),
        ("street name", new(@"(\[cluster\] big arrow: [^\r\n]{0,80}?, next: type -?[0-9]+ ')([^\r\n]+)(')"), @""),
        ("Wi-Fi name", new(@"((?:\bssid=|\baccess point |\bwifi: |\bWi-Fi |\bmdns: |\bre-announced )"")[^\r\n]+(""(?: ch=| up | on channel |, channel |, the head unit| \())"), @"${1}<removed>${2}"),
        ("car's name with the VIN's last 5", new(@"(?<![A-Za-z0-9])BMW (?=[A-Z]{0,4}[0-9])[A-HJ-NPR-Z0-9]{5}(?![A-Za-z0-9])"), @"BMW xxxxx"),
        ("password", new(@"(?i)(?<![a-z])(passphrase|password|psk)(""?[ \t]*[:=][ \t]*""?)[^\s"",}]+"), @"${1}${2}<removed>"),
        ("phone name", new(@"(?<![A-Za-z])name: ""[^\r\n]*?""(?=, [A-Za-z]+: |[ \t]*[}\r\n]|$)"), @"name: ""<removed>"""),
        ("phone name", new(@"(?<![A-Za-z])iPhone ""[^\r\n]*""(?= \()"), @"iPhone ""<removed>"""),
        ("telephone list", new(@"(\[Cluster\] (?:recent calls|favourites|incoming call|dialling|call|call ended) \([^)\r\n]*\), list [0-9A-Fa-f]{2}: )[^\r\n]*(?=; focus [0-9])"), @"${1}<removed>"),
        ("telephone number", new(@"(\[Cluster\] to the iPhone: dial )[^\r\n]*"), @"${1}<removed>"),
        ("telephone number", new(@"(\[Cluster\] push on ""dial )[^\r\n]*(?="" \()"), @"${1}<removed>"),
        ("telephone number", new(@"(?i)(?<![a-z])(tel:)[+0-9(][0-9 ().%-]{3,}"), @"${1}<removed>"),
        ("telephone number", new(@"(?<![0-9A-Za-z])\+[0-9]{9,15}(?![0-9])"), @"<number removed>"),
        ("pairing identifier", new(@"\bHostID [^\s)]+"), @"HostID <removed>"),
        ("pairing identifier", new(@"(airplay: (?:new )?identity) [^\s,]+(?:, key [0-9A-Fa-f]+\.*)?"), @"${1} <removed>"),
        ("pairing identifier", new(@"(pair-setup M5|pair-verify(?: done)?): iPhone [^\s,]+"), @"${1}: iPhone <removed>"),
        ("serial number", new(@"(?i)(?<![a-z])(serial(?:[ _]?number)?|udid|imei)(""?[ \t]*[:=][ \t]*""?)[^\s"",}]+"), @"${1}${2}<removed>"),
        ("position", new(@"(?i)(?<![a-z])(lat(?:itude)?|lon(?:gitude)?|lng)(""?[ \t]*[:=][ \t]*""?)-?[0-9]{1,3}\.[0-9]{3,}"), @"${1}${2}<removed>"),
        ("position", new(@"(\$G[A-Z](?:GGA|RMC|GLL),)[^\r\n]*"), @"${1}<removed>"),
        ("VIN", new(@"(?<![A-Za-z0-9])(?=[A-Z]*[0-9])(?=[0-9]*[A-Z])[A-HJ-NPR-Z0-9]{17}(?![A-Za-z0-9])"), @"<VIN removed>"),
    ];

    public static (byte[] Czyste, Dictionary<string, int> Usuniete) Wyczysc(byte[] dane)
    {
        // Latin1: jeden znak to dokładnie jeden bajt, więc reszta pliku nie zmieni się ani o bajt
        var tekst = Encoding.Latin1.GetString(dane);
        var usuniete = new Dictionary<string, int>();
        foreach (var (co, wzor, zamiana) in Reguly)
        {
            var ile = 0;
            tekst = wzor.Replace(tekst, m =>
            {
                ile++;
                if (zamiana != "") return m.Result(zamiana);
                var litery = Encoding.UTF8.GetString(Encoding.Latin1.GetBytes(m.Groups[2].Value)).Length;
                return $"{m.Groups[1].Value}<{litery} letters>{m.Groups[3].Value}";       // sama długość nazwy ulicy
            });
            if (ile > 0) usuniete[co] = usuniete.GetValueOrDefault(co) + ile;
        }
        return (Encoding.Latin1.GetBytes(tekst), usuniete);
    }
}
