// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text;
using System.Text.Json.Nodes;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>Wszystko, co można zlecić z ekranu. Jedno zadanie naraz.</summary>
static class Zadania
{
    static readonly Dictionary<string, Action<Praca, Zlecenie>> Lista = new()
    {
        ["cic-pendrive"] = CicPendrive,
        ["cic-zgodnosc-pendrive"] = CicZgodnosc,
        ["nbt-pendrive"] = NbtPendrive,
        ["nbt-wgraj"] = NbtWgraj,
        ["nbt-usun"] = NbtUsun,
        ["nbt-sprawdz"] = NbtSprawdz,
        ["nbt-restart"] = NbtRestart,
        ["nbt-logi"] = NbtLogi,
    };

    /// <summary>Dane z ekranu. Brakujące pole to pusty tekst.</summary>
    class Zlecenie(JsonObject dane)
    {
        public string this[string pole] => dane[pole]?.ToString() ?? "";
        public bool Tak(string pole) => this[pole] == "true";
    }

    public static void Start(Praca praca, string akcja, JsonObject dane)
    {
        if (!Lista.TryGetValue(akcja, out var zadanie)) throw new Blad(T("Nieznane polecenie.", "Unknown command."));
        praca.Zacznij(akcja);
        new Thread(() => Wykonaj(praca, zadanie, new(dane))) { IsBackground = true }.Start();
    }

    static void Wykonaj(Praca praca, Action<Praca, Zlecenie> zadanie, Zlecenie dane)
    {
        try
        {
            zadanie(praca, dane);
            praca.Stan = "gotowe";
        }
        catch (Pytanie e)
        {
            praca.Wynik = e.Dane;
            praca.Stan = "pytanie";
        }
        catch (Przerwane)
        {
            praca.OpisBledu = T("Przerwane. Niedokończona wersja nie zostanie uruchomiona.", "Stopped. The unfinished version will not be started.");
            praca.Stan = "blad";
        }
        catch (Exception e)
        {
            praca.Pisz($"{e.GetType().Name}: {e.Message}");
            praca.OpisBledu = e is Blad ? e.Message
                : e is Renci.SshNet.Common.SshException or System.Net.Sockets.SocketException ? T("Połączenie z radiem zostało przerwane. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.", "The connection to the head unit was lost. Check the cable and the ignition, then start again.")
                : T("Coś poszło nie tak. Otwórz szczegóły na dole ekranu.", "Something went wrong. Open the details at the bottom.");
            praca.Stan = "blad";
        }
    }

    // ---------------------------------------------------------------------------------------------- pendrive

    /// <summary>Wybrany pendrive, w razie potrzeby sformatowany. Bez zgody na dokładnie ten dysk nic nie kasuje.</summary>
    static Pendrive Przygotuj(Praca praca, Zlecenie d, string nazwa)
    {
        var pendrive = Pendrive.Wybrany(d["cel"]);
        if (!d.Tak("formatuj"))
            return pendrive.Fat32 ? pendrive : throw new Blad(T($"Pendrive ma format {pendrive.Format}, a radio czyta tylko FAT32.", $"The USB stick is {pendrive.Format}, but the head unit reads only FAT32."));
        if (d["zgodaFormat"] != pendrive.Zgoda)
            throw new Blad(T("To już nie jest ten sam pendrive. Nic nie skasowałem. Wybierz go jeszcze raz.", "This is no longer the same USB stick. Nothing was erased. Choose it again."));
        return pendrive.Sformatuj(nazwa, praca);
    }

    static void CicPendrive(Praca praca, Zlecenie d)
    {
        praca.Etap(T("Sprawdzam pliki do CIC", "Checking the CIC files"));
        var wtyczki = d["wtyczki"] is { Length: > 0 } co ? co : "carplay";
        var pliki = PaczkaCic.Pliki(wtyczki);
        if (wtyczki != "android")
        {
            if (d["mfiKlucz"] != "" || d["mfiCertyfikat"] != "") pliki.InsertRange(0, KluczMfi(d));
            else if (d.Tak("mfiDomyslne"))
            {
                var (cert, klucz) = PaczkaCic.DomyslnyMfi();
                pliki.InsertRange(0, WalidujMfi(cert, klucz));
            }
        }
        if (wtyczki != "carplay")
        {
            if (d["aaKlucz"] != "" || d["aaCertyfikat"] != "") pliki.InsertRange(0, CertyfikatAndroid(d));
            else if (d.Tak("aaDomyslne"))
            {
                var (cert, klucz) = PaczkaCic.DomyslnyAa();
                pliki.InsertRange(0, WalidujAndroid(cert, klucz));
            }
        }
        var pendrive = Przygotuj(praca, d, "CARPLAY");
        var stare = pendrive.Nagraj(pliki, praca, PaczkaCic.Korzen);
        praca.Wynik = new() { ["wersja"] = PaczkaCic.Wersja, ["pliki"] = pliki.Count, ["cel"] = pendrive.Folder, ["stare"] = stare };
    }

    static void CicZgodnosc(Praca praca, Zlecenie d)
    {
        praca.Etap(T("Sprawdzam pliki do CIC", "Checking the CIC files"));
        var pliki = PaczkaCic.PlikiZgodnosci();
        var pendrive = Przygotuj(praca, d, "CARPLAY");
        // stary wynik znika z korzenia, żeby nie dało się go wziąć za nowy
        var stare = pendrive.Nagraj(pliki, praca, Pendrive.PlikZgodnosci, "DIAGNOZA.TXT", "INSTMENU.TXT");
        praca.Wynik = new() { ["pliki"] = pliki.Count, ["cel"] = pendrive.Folder, ["stare"] = stare };
    }

    /// <summary>Klucz MFi podany przez użytkownika (zostaje tylko w pamięci i na pendrivie) albo wbudowany domyślny.</summary>
    static List<Plik> KluczMfi(Zlecenie d)
    {
        try
        {
            return WalidujMfi(Convert.FromBase64String(d["mfiCertyfikat"]), Convert.FromBase64String(d["mfiKlucz"]));
        }
        catch (FormatException)
        {
            throw new Blad(T("Plik identity.pk8 nie jest kluczem MFi (PKCS#8, P-256, bez hasła). Sprawdź, czy wybrałeś dobry plik.", "identity.pk8 is not an MFi key (PKCS#8, P-256, no password). Check that you chose the right file."));
        }
    }

    static List<Plik> WalidujMfi(byte[] certyfikat, byte[] klucz)
    {
        try
        {
            using var ec = ECDsa.Create();
            ec.ImportPkcs8PrivateKey(klucz, out _);
            if (ec.KeySize != 256) throw new CryptographicException("P-256");
        }
        catch (CryptographicException)
        {
            throw new Blad(T("Plik identity.pk8 nie jest kluczem MFi (PKCS#8, P-256, bez hasła). Sprawdź, czy wybrałeś dobry plik.", "identity.pk8 is not an MFi key (PKCS#8, P-256, no password). Check that you chose the right file."));
        }
        if (certyfikat.Length < 100 || certyfikat[0] != 0x30)
            throw new Blad(T("Plik certificate.p7b nie wygląda na certyfikat MFi. Sprawdź, czy wybrałeś dobry plik.", "certificate.p7b does not look like an MFi certificate. Check that you chose the right file."));
        return [new("MFI/certificate.p7b", "600", certyfikat), new("MFI/identity.pk8", "600", klucz)];
    }

    /// <summary>Certyfikat Android Auto podany przez użytkownika albo wbudowany domyślny. Radio czyta pliki PEM z korzenia pendrive'a.</summary>
    static List<Plik> CertyfikatAndroid(Zlecenie d)
    {
        try
        {
            return WalidujAndroid(Convert.FromBase64String(d["aaCertyfikat"]), Convert.FromBase64String(d["aaKlucz"]));
        }
        catch (FormatException)
        {
            throw new Blad(T("Te pliki nie są parą certyfikat i klucz do Android Auto (PEM, bez hasła). Sprawdź, czy wybrałeś dobre pliki.", "These files are not a matching Android Auto certificate and key (PEM, no password). Check that you chose the right files."));
        }
    }

    static List<Plik> WalidujAndroid(byte[] certyfikat, byte[] klucz)
    {
        try
        {
            var certPem = Encoding.ASCII.GetString(certyfikat);
            var kluczPem = Encoding.ASCII.GetString(klucz);
            var span = certPem.AsSpan();
            PemFields cf = default;
            var znaleziono = false;
            while (PemEncoding.TryFind(span, out cf))
            {
                if (span[cf.Label].SequenceEqual("CERTIFICATE")) { znaleziono = true; break; }
                span = span[cf.Location.End..];
            }
            if (!znaleziono) throw new CryptographicException("PEM");
            var der = Convert.FromBase64String(span[cf.Base64Data].ToString().Replace("\r", "").Replace("\n", ""));
            using var cert = X509CertificateLoader.LoadCertificate(der);
            // sprawdza też, czy klucz należy do tego certyfikatu (X509Certificate2.CreateFromPem odrzuca część certyfikatów PEM)
            if (cert.GetRSAPublicKey() is not null)
            {
                using var rsa = RSA.Create();
                rsa.ImportFromPem(kluczPem);
                using var _ = cert.CopyWithPrivateKey(rsa);
            }
            else if (cert.GetECDsaPublicKey() is not null)
            {
                using var ec = ECDsa.Create();
                ec.ImportFromPem(kluczPem);
                using var _ = cert.CopyWithPrivateKey(ec);
            }
            else throw new CryptographicException("ALG");
            return [new("AAHU.CRT", "600", certyfikat), new("AAHU.KEY", "600", klucz)];
        }
        catch (Exception e) when (e is CryptographicException or ArgumentException or FormatException)
        {
            throw new Blad(T("Te pliki nie są parą certyfikat i klucz do Android Auto (PEM, bez hasła). Sprawdź, czy wybrałeś dobre pliki.", "These files are not a matching Android Auto certificate and key (PEM, no password). Check that you chose the right files."));
        }
    }

    static void NbtPendrive(Praca praca, Zlecenie d)
    {
        byte[] obraz;
        if (d.Tak("usuwanie"))
        {
            // przez pendrive nie da się sprawdzić, co jest w radiu, więc pytamy zawsze
            if (d["zgoda"] != "port") throw new Pytanie(new JsonObject { ["zgoda"] = "port" });
            obraz = PlikAktualizacji.Usun();
        }
        else
        {
            praca.Etap(T("Składam plik aktualizacji do NBT", "Building the update file for NBT"));
            var paczka = new PaczkaNbt(d["teksty"], d["ikona"]);
            obraz = PlikAktualizacji.Wgraj(paczka);
            praca.Wynik["wersja"] = paczka.Wersja;
        }
        var pendrive = Przygotuj(praca, d, "NBT");
        praca.Wynik["stare"] = pendrive.Nagraj([new(PlikAktualizacji.Nazwa, "644", obraz)], praca);
        praca.Wynik["cel"] = pendrive.Folder;
    }

    // ---------------------------------------------------------------------------------------------- kabel, tylko NBT

    static Radio Polacz(Praca praca, Zlecenie d) => new(praca, d["host"] is { Length: > 0 } h ? h.Trim() : Radio.DomyslnyAdres,
        int.TryParse(d["port"], out var port) ? port : 0, d["uzytkownik"] is { Length: > 0 } u ? u : "root", d["haslo"]);

    static void NbtWgraj(Praca praca, Zlecenie d)
    {
        praca.Etap(T("Sprawdzam pliki do NBT", "Checking the NBT files"));
        var paczka = new PaczkaNbt(d["teksty"], d["ikona"]);
        using var radio = Polacz(praca, d);
        praca.Wynik = new Nbt(radio, praca).Wgraj(paczka, d["zgoda"]);
    }

    static void NbtUsun(Praca praca, Zlecenie d)
    {
        using var radio = Polacz(praca, d);
        new Nbt(radio, praca).Usun();
    }

    static void NbtSprawdz(Praca praca, Zlecenie d)
    {
        using var radio = Polacz(praca, d);
        praca.Wynik = new Nbt(radio, praca).CzytajSloty().Json();
    }

    static void NbtRestart(Praca praca, Zlecenie d)
    {
        using var radio = Polacz(praca, d);
        praca.Etap(T("Uruchamiam radio ponownie", "Restarting the head unit"));
        if (!radio.Restart())
            throw new Blad(T("W radiu nie ma programu do restartu. Przytrzymaj gałkę głośności około 30 sekund.", "The head unit has no restart program. Hold the volume knob for about 30 seconds."));
    }

    static void NbtLogi(Praca praca, Zlecenie d)
    {
        using var radio = Polacz(praca, d);
        var plik = Path.Combine(Ustawienia.FolderLogow, $"NBT-logi-{DateTime.Now:yyyyMMdd-HHmmss}.zip");
        praca.Wynik["ile"] = Logi.Zapisz(radio, praca, plik);
        praca.Wynik["plik"] = plik;
    }
}
