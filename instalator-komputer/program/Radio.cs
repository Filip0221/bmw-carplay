// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02, na podstawie nbt-aacp (nbt_aa_installer.py)
using System.Net.Sockets;
using System.Text;
using System.Text.RegularExpressions;
using Renci.SshNet;
using Renci.SshNet.Common;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>
/// Połączenie z radiem NBT kablem ENET (SSH). Radio ma stary serwer OpenSSH 5.2, który zna tylko klucz ssh-rsa
/// i podpis hmac-sha1. SSH.NET to obsługuje.
///
/// Bezpiecznik: polecenia, które coś zmieniają, buduje tylko ta klasa, a każda ścieżka przechodzi przez Moja().
/// Ścieżka poza folderami CarPlay to błąd i nic nie idzie do radia.
/// </summary>
partial class Radio : IDisposable
{
    public const string DomyslnyAdres = "169.254.199.99";
    static readonly int[] Porty = [31, 22];

    readonly SshClient _ssh;
    readonly Praca _praca;
    /// <summary>Tylko do prób: folder, który udaje dysk radia. W aucie pusty.</summary>
    public string Korzen { get; }

    public record Wynik(int Kod, byte[] Wyjscie, byte[] Bledy)
    {
        public bool Ok => Kod == 0;
        public string Tekst => Encoding.UTF8.GetString(Wyjscie);
    }

    public Radio(Praca praca, string adres, int port, string uzytkownik, string haslo)
    {
        _praca = praca;
        Korzen = Ustawienia.KorzenRadia;
        if (!Regex.IsMatch(adres, @"^[0-9A-Za-z.\-]{1,60}$")) throw new Blad(T("Zły adres radia.", "Wrong head unit address."));
        if (haslo == "") throw new Blad(T("Wpisz hasło do radia.", "Enter the head unit password."));

        praca.Etap(T("Szukam radia pod adresem ", "Looking for the head unit at ") + adres);
        port = ZnajdzPort(adres, port);
        praca.Etap(T("Loguję się do radia", "Logging in to the head unit"));

        var klawiatura = new KeyboardInteractiveAuthenticationMethod(uzytkownik);
        klawiatura.AuthenticationPrompt += (_, e) => { foreach (var p in e.Prompts) p.Response = haslo; };
        _ssh = new SshClient(new Renci.SshNet.ConnectionInfo(adres, port, uzytkownik,
            new PasswordAuthenticationMethod(uzytkownik, haslo), klawiatura) { Timeout = TimeSpan.FromSeconds(60) })
        { KeepAliveInterval = TimeSpan.FromSeconds(15) };
        // Klucza radia nie ma z czym porównać (to kabel prosto do auta), dlatego trafia tylko do szczegółów.
        _ssh.HostKeyReceived += (_, e) => praca.Pisz($"SSH {adres}:{port}, {e.HostKeyName} {e.FingerPrintSHA256}");
        try
        {
            _ssh.Connect();
        }
        catch (SshAuthenticationException)
        {
            _ssh.Dispose();
            throw new Blad(T("Złe hasło do radia. Jeśli go nie znasz, wgraj CarPlay pendrive’em: hasło nie jest wtedy potrzebne.", "Wrong head unit password. If you do not know it, install CarPlay with a USB stick: no password is needed then."));
        }
        catch
        {
            _ssh.Dispose();
            throw;
        }
        praca.Rusz();
    }

    static int ZnajdzPort(string adres, int port)
    {
        foreach (var p in port > 0 ? [port] : Porty)
        {
            using var gniazdo = new TcpClient();
            try
            {
                if (gniazdo.ConnectAsync(adres, p).Wait(4000)) return p;
            }
            catch (AggregateException) { }
        }
        throw new Blad(T(
            "Radio nie odpowiada. Sprawdź kabel ENET i włącz zapłon. W ustawieniach sieci komputer powinien mieć adres zaczynający się od 169.254. Jeśli tak ma, dostęp przez kabel (SSH) może być w radiu zamknięty: użyj wtedy pendrive’a.",
            "The head unit does not answer. Check the ENET cable and turn the ignition on. In the network settings the computer should have an address starting with 169.254. If it does, cable access (SSH) may be closed in the head unit: use a USB stick then."));
    }

    public void Dispose() { if (!_rozlaczone) _ssh.Dispose(); }

    static Blad Zerwane() => new(T("Połączenie z radiem zostało przerwane. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.",
        "The connection to the head unit was lost. Check the cable and the ignition, then start again."));

    // ---------------------------------------------------------------------------------------------- odczyt

    /// <summary>Polecenie, które tylko czyta. Dla ścieżek używaj Czytaj, Jest, Lista.</summary>
    public Wynik Zapytaj(string polecenie) => Wykonaj(polecenie);
    public Wynik Czytaj(string sciezka) => Wykonaj($"cat {Cudzyslow(sciezka)}");
    public string CzytajTekst(string sciezka) => Czytaj(sciezka).Tekst.Trim();
    /// <param name="rodzaj">e: cokolwiek, f: plik, d: folder, x: program</param>
    public bool Jest(string sciezka, char rodzaj = 'e') => Wykonaj($"test -{rodzaj} {Cudzyslow(sciezka)}").Ok;
    // ls w radiu pokazuje rootowi także "." i ".."
    public string[] Lista(string folder) => [.. Wykonaj($"ls {Cudzyslow(folder)}").Tekst
        .Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries).Where(n => n is not ("." or "..") && !n.Contains('/'))];

    // ---------------------------------------------------------------------------------------------- zapis

    public void UtworzFolder(string folder) => Wymagaj($"mkdir -p {Moja(folder)}");
    public void UsunFolder(string folder) => Wymagaj($"rm -rf {Moja(folder)}");
    public void Prawa(string sciezka, string prawa) => Wymagaj($"chmod {prawa} {Moja(sciezka)}");
    /// <summary>Tworzy foldery CarPlay i próbuje w pierwszym zapisać plik.</summary>
    public bool MoznaPisacWFolderze(string folder, string drugi)
    {
        var proba = Moja(folder + "/.write-test");
        return Wykonaj($"mkdir -p {Moja(folder)} {Moja(drugi)} && touch {proba} && rm -f {proba}").Ok;
    }

    /// <summary>Podmienia folder jednym poleceniem. Radio skończy je nawet wtedy, gdy kabel właśnie odpadnie.</summary>
    public void PodmienFolder(string nowy, string cel, string stary) => Wymagaj(
        $"(test ! -d {Moja(cel)} || mv {Moja(cel)} {Moja(stary)}) && mv {Moja(nowy)} {Moja(cel)} && rm -rf {Moja(stary)}");

    /// <summary>Zapis przez plik .tmp: wysłanie, odczyt z radia, porównanie i dopiero wtedy właściwa nazwa.</summary>
    public void Zapisz(string cel, byte[] dane, string prawa)
    {
        var tmp = Moja(cel + ".tmp");
        Wymagaj($"cat > {tmp}", dane, licz: true);
        var zRadia = Wymagaj($"cat {tmp}", licz: true).Wyjscie;
        if (!zRadia.AsSpan().SequenceEqual(dane))
        {
            Wykonaj($"rm -f {tmp}");
            throw new Blad(T("Plik dotarł do radia uszkodzony. Sprawdź kabel i zacznij jeszcze raz.",
                "A file reached the head unit damaged. Check the cable and start again."));
        }
        Wymagaj($"chmod {prawa} {tmp} && mv {tmp} {Moja(cel)}");
    }

    /// <summary>Zatrzymuje programy CarPlay. Tylko nasze trzy, nic z BMW.</summary>
    public void ZatrzymajCarPlay()
    {
        foreach (var program in new[] { "native_service", "nbt_cluster", "nbt_remote" }) Wykonaj($"slay -f -Q -s TERM {program}");
    }

    /// <summary>Restart radia programem autorów. Zwraca false, gdy tego programu nie ma w radiu.</summary>
    public bool Restart()
    {
        try
        {
            var wynik = Wykonaj($"R='{PaczkaNbt.FolderCarPlay}'; S=/fs/ram3/nbt-aa-slot; "
                + "test -x $S/nbt_reset || S=$R/slot-`sed 1q $R/slot 2>/dev/null`; test -x $S/nbt_reset || S=$R; "
                + "test -x $S/nbt_reset || exit 127; LD_LIBRARY_PATH=/opt/sys/lib:/lib:/usr/lib $S/nbt_reset", limitCiszy: 30);
            if (wynik.Kod is not (0 or 127)) throw new Blad(T("Radio nie przyjęło restartu. Przytrzymaj gałkę głośności około 30 sekund.",
                "The head unit refused to restart. Hold the volume knob for about 30 seconds."));
            return wynik.Kod == 0;
        }
        catch (ZerwanePolaczenie)
        {
            return true;        // radio już się wyłącza, więc nie zdążyło odpowiedzieć
        }
    }

    class ZerwanePolaczenie() : Blad(Zerwane().Message);

    [GeneratedRegex(@"^/[A-Za-z0-9_./\-]+$")]
    private static partial Regex ZwyklaSciezka();

    static string Cudzyslow(string sciezka)
    {
        // nazwy plików z logów przychodzą z radia, więc cudzysłów też trzeba zabezpieczyć
        return "'" + sciezka.Replace("'", "'\\''") + "'";
    }

    /// <summary>Przepuszcza tylko ścieżki w folderach CarPlay.</summary>
    string Moja(string sciezka)
    {
        string[] dozwolone = [PaczkaNbt.FolderCarPlay, PaczkaNbt.FolderWtyczki, PaczkaNbt.FolderZlecen];
        var dobra = ZwyklaSciezka().IsMatch(sciezka)
            && !sciezka.Split('/').Skip(1).Any(c => c is "" or "." or "..")
            && dozwolone.Any(d => sciezka == Korzen + d || sciezka.StartsWith(Korzen + d + "/"));
        if (!dobra) throw new Blad(T("Zatrzymane, nic nie wysłałem. Ścieżka poza folderem CarPlay: ", "Stopped, nothing was sent. Path outside the CarPlay folder: ") + sciezka);
        return Cudzyslow(sciezka);
    }

    Wynik Wymagaj(string polecenie, byte[]? wejscie = null, bool licz = false)
    {
        var w = Wykonaj(polecenie, wejscie, licz);
        if (w.Ok) return w;
        var opis = Encoding.UTF8.GetString(w.Bledy.Length > 0 ? w.Bledy : w.Wyjscie).Trim();
        _praca.Pisz($"kod {w.Kod}: {polecenie}\n{opis}");
        throw new Blad(opis.Contains("No space", StringComparison.OrdinalIgnoreCase) ? T("W radiu brakuje miejsca.", "The head unit is out of space.")
            : opis.Contains("Read-only", StringComparison.OrdinalIgnoreCase) ? T("Radio nie pozwala na zapis. Uruchom je ponownie i spróbuj jeszcze raz.", "The head unit does not allow writing. Restart it and try again.")
            : T("Radio odrzuciło polecenie. Otwórz szczegóły na dole ekranu.", "The head unit rejected a command. Open the details at the bottom."));
    }

    /// <summary>
    /// Wysyła polecenie i pilnuje ruchu. Każdy kawałek danych zgłasza ruch, a cisza dłuższa niż limit przerywa pracę,
    /// zamiast wisieć bez końca.
    /// </summary>
    Wynik Wykonaj(string polecenie, byte[]? wejscie = null, bool licz = false, int limitCiszy = 0)
    {
        _praca.SprawdzStop();
        _praca.Rusz();
        if (limitCiszy == 0) limitCiszy = Ustawienia.LimitCiszy;
        void Ruch(int bajty) { try { _praca.Rusz(licz ? bajty : 0); } catch (Przerwane) { } }   // przerywa pętla niżej

        SshCommand? cmd = null;
        try
        {
            cmd = _ssh.CreateCommand(polecenie);
            var koniec = cmd.ExecuteAsync();
            var wysylanie = Task.Run(() =>
            {
                using var strumien = cmd.CreateInputStream();       // zamknięcie mówi radiu: koniec danych
                for (var i = 0; i < (wejscie?.Length ?? 0); i += 32768)
                {
                    var ile = Math.Min(32768, wejscie!.Length - i);
                    strumien.Write(wejscie, i, ile);
                    Ruch(ile);
                }
            });
            var wyjscie = Task.Run(() => Odbierz(cmd.OutputStream, Ruch));
            var bledy = Task.Run(() => Odbierz(cmd.ExtendedOutputStream, _ => { }));
            var wszystko = Task.WhenAll(koniec, wysylanie, wyjscie, bledy);

            while (Task.WaitAny([wszystko], 50) < 0)
            {
                // gdy polecenie już się skończyło, wysyłanie na zamknięty kanał nie ma na co czekać
                if (koniec.IsCompleted && wyjscie.IsCompleted && bledy.IsCompleted) break;
                if (_praca.Stop && !_praca.ZaPozno) { Rozlacz(); throw new Przerwane(); }
                if (_praca.Cisza.TotalSeconds > limitCiszy) { Rozlacz(); throw new Blad(T(
                    "Radio przestało odpowiadać. Sprawdź kabel i zapłon, potem zacznij jeszcze raz.",
                    "The head unit stopped answering. Check the cable and the ignition, then start again.")); }
            }
            koniec.GetAwaiter().GetResult();
            if (cmd.ExitStatus is not int kod) throw new ZerwanePolaczenie();
            _praca.Rusz();
            return new(kod, wyjscie.Result, bledy.Result);
        }
        catch (Exception e) when (e is SshException or IOException or SocketException or ObjectDisposedException or InvalidOperationException or AggregateException)
        {
            _praca.Pisz($"{e.GetType().Name}: {e.Message}");
            throw new ZerwanePolaczenie();
        }
        finally
        {
            if (!_rozlaczone) cmd?.Dispose();
        }
    }

    /// <summary>Zamyka w tle: przy odłączonym kablu grzeczne pożegnanie z radiem mogłoby czekać bez końca.
    /// Potem nikt inny już nic nie zamyka, bo dwa zamknięcia naraz potrafią zgłosić błąd, który zasłoni prawdziwy powód.</summary>
    void Rozlacz()
    {
        _rozlaczone = true;
        Task.Run(() => { try { _ssh.Dispose(); } catch (Exception) { } });
    }
    bool _rozlaczone;

    static byte[] Odbierz(Stream strumien, Action<int> ruch)
    {
        var wszystko = new MemoryStream();
        var kawalek = new byte[65536];
        int ile;
        while ((ile = strumien.Read(kawalek)) > 0)
        {
            wszystko.Write(kawalek, 0, ile);
            ruch(ile);
        }
        return wszystko.ToArray();
    }
}
