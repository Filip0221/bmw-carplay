// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02, na podstawie nbt-aacp (nbt_aa_installer.py)
using System.Text;
using System.Text.Json.Nodes;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>
/// Praca z radiem NBT przez kabel. W radiu są dwa miejsca na CarPlay, slot A i slot B: jeden działa, drugi jest zapasem.
/// Instalator odkłada pliki do poczekalni i na końcu zostawia zlecenie. Radio wykonuje je samo przy następnym starcie.
/// Dopóki nie ma zlecenia, stara wersja zostaje nietknięta.
/// </summary>
class Nbt(Radio radio, Praca praca)
{
    /// <summary>Programy startowe, które przy usuwaniu nie kasują cudzego srm.cfg (może otwierać port 31). 2026.12.29.198.</summary>
    static readonly string[] BezpieczneStartowe = ["f2a08750a0e0b20957b37bee4cd4f7ce964a79b4e429e2159677408c688e6c5d"];
    const string InfoOSlocie = "/fs/ram3/nbt-aa-slot-info";

    readonly string _carplay = radio.Korzen + PaczkaNbt.FolderCarPlay;
    readonly string _wtyczka = radio.Korzen + PaczkaNbt.FolderWtyczki;
    readonly string _zlecenia = radio.Korzen + PaczkaNbt.FolderZlecen;

    /// <summary>Dziala: slot uruchomiony teraz ("" gdy nie wiadomo). Wybrany: slot na następny start.</summary>
    public record Sloty(string Dziala, string Wybrany, string WersjaA, string WersjaB)
    {
        public string Wersja(string slot) => slot == "a" ? WersjaA : WersjaB;
        public JsonObject Json() => new() { ["dziala"] = Dziala, ["wybrany"] = Wybrany, ["wersje"] = new JsonObject { ["a"] = WersjaA, ["b"] = WersjaB } };
    }

    public Sloty CzytajSloty()
    {
        praca.Etap(T("Czytam wersje w radiu", "Reading the versions in the head unit"));
        var dziala = radio.CzytajTekst(radio.Korzen + InfoOSlocie).Split('\n')
            .Where(w => w.StartsWith("running=a") || w.StartsWith("running=b")).Select(w => w["running=".Length..][..1]).FirstOrDefault("");
        var wybrany = radio.CzytajTekst(_carplay + "/slot").StartsWith("b", StringComparison.OrdinalIgnoreCase) ? "b" : "a";
        string Wersja(string slot) => radio.CzytajTekst($"{_carplay}/slot-{slot}/version").Split('\n')[0];
        return new(dziala, wybrany, Wersja("a"), Wersja("b"));
    }

    /// <summary>Który slot radio nadpisze i który zostanie ("" gdy żaden). Ta sama reguła co w radiu (aa_svc_auto_slot).</summary>
    (string Nadpisze, string Zostaje) CoZniknie(Sloty sloty)
    {
        bool Dobry(string slot) => radio.Jest($"{_carplay}/slot-{slot}/libNbtAndroidAutoMain.so", 'f') && !radio.Jest($"{_carplay}/slot-{slot}/unproven");
        var inny = sloty.Wybrany == "a" ? "b" : "a";
        var zostaje = Dobry(sloty.Wybrany) ? sloty.Wybrany : Dobry(inny) ? inny : "";
        return (zostaje == "" ? sloty.Wybrany : zostaje == "a" ? "b" : "a", zostaje);
    }

    public JsonObject Wgraj(PaczkaNbt paczka, string zgoda)
    {
        SprawdzCzyToNbt();
        foreach (var inny in new[] { "/opt/hmi/ID5/data/ro/Plugins/NbtAad", "/var/opt/hmi/data/rw/Plugins/NbtAad" })
            if (radio.Jest(radio.Korzen + inny, 'd'))
                throw new Blad(T("W radiu jest już inny program Android Auto (NbtAad). Usuń go najpierw, bo dwa naraz się gryzą. Nic nie zmieniłem.",
                    "Another Android Auto program (NbtAad) is in the head unit. Remove it first, the two do not work together. Nothing was changed."));
        var sloty = CzytajSloty();
        if (sloty.Wersja(sloty.Wybrany) == paczka.Wersja)
            throw new Blad(T($"Ta sama wersja ({paczka.Wersja}) jest już w radiu. Nic nie zmieniłem. Zmień teksty albo ikonę, jeśli chcesz wgrać inną.",
                $"The same version ({paczka.Wersja}) is already in the head unit. Nothing was changed. Change the texts or the icon if you want to install a different one."));

        // Skasowanie starej wersji zawsze za zgodą. Zgoda dotyczy dokładnie tej wersji, którą pokazał ekran.
        var (nadpisze, zostaje) = CoZniknie(sloty);
        if (sloty.Wersja(nadpisze) != "")
        {
            var zapas = zostaje == "" ? "" : sloty.Wersja(zostaje);
            var wymagana = $"{nadpisze}:{sloty.Wersja(nadpisze)}:{zapas}";
            if (zgoda != wymagana)
                throw new Pytanie(new JsonObject { ["zgoda"] = wymagana, ["slot"] = nadpisze, ["zniknie"] = sloty.Wersja(nadpisze), ["zostaje"] = zostaje, ["zapas"] = zapas });
        }

        praca.Calosc = 2 * paczka.Rozmiar;                        // każdy bajt idzie do radia i z powrotem
        praca.Etap(T("Przygotowuję miejsce w radiu", "Preparing space in the head unit"));
        if (!radio.MoznaPisacWFolderze(_carplay, _wtyczka))
            throw new Blad(T("Radio nie pozwala na zapis. Uruchom je ponownie i spróbuj jeszcze raz.", "The head unit does not allow writing. Restart it and try again."));
        radio.Prawa(_carplay, "700");
        radio.UsunFolder(_zlecenia);                              // także stare zlecenie
        foreach (var folder in paczka.Poczekalnia.Select(p => Folder(_zlecenia + "/" + p.Sciezka)).Distinct().Order(StringComparer.Ordinal))
            radio.UtworzFolder(folder);
        foreach (var plik in paczka.Poczekalnia) Wyslij(_zlecenia + "/" + plik.Sciezka, plik);
        WgrajStartowe(paczka);
        Zlec("install auto\n");

        var wynik = sloty.Json();
        wynik["wersja"] = paczka.Wersja;
        return wynik;
    }

    /// <summary>Program startowy i jego opis podmieniane razem, żeby radio nigdy nie widziało jednego starego, a drugiego nowego.</summary>
    void WgrajStartowe(PaczkaNbt paczka)
    {
        var nazwy = paczka.Startowe.Select(p => Nazwa(p.Sciezka)).Order(StringComparer.Ordinal);
        if (radio.Lista(_wtyczka).Order(StringComparer.Ordinal).SequenceEqual(nazwy)
            && paczka.Startowe.All(p => radio.Czytaj(radio.Korzen + p.Sciezka).Wyjscie.AsSpan().SequenceEqual(p.Dane)))
        {
            praca.Pisz(T("Program startowy jest już ten sam", "The start program is already the same"));
            return;
        }
        string nowy = _carplay + "/plugin.new", stary = _carplay + "/plugin.old";
        radio.UsunFolder(nowy);
        radio.UsunFolder(stary);
        radio.UtworzFolder(nowy);
        foreach (var plik in paczka.Startowe) Wyslij(nowy + "/" + Nazwa(plik.Sciezka), plik);
        radio.PodmienFolder(nowy, _wtyczka, stary);
    }

    void Wyslij(string cel, Plik plik)
    {
        praca.Etap(T("Wysyłam i sprawdzam: ", "Sending and checking: ") + Nazwa(cel));
        radio.Zapisz(cel, plik.Dane, plik.Prawa);
    }

    void Zlec(string zlecenie)
    {
        praca.Etap(T("Zostawiam zlecenie dla radia", "Leaving the job for the head unit"));
        praca.ZaPozno = true;
        try
        {
            radio.Zapisz(_zlecenia + "/request", Encoding.ASCII.GetBytes(zlecenie), "644");
        }
        catch (Blad e)
        {
            throw new Blad(e.Message + " " + T("Nie wiem, czy radio przyjęło zlecenie. Zanim je zrestartujesz, powtórz to samo jeszcze raz.",
                "I do not know whether the head unit accepted the job. Repeat this step before you restart it."));
        }
    }

    public void Usun()
    {
        SprawdzCzyToNbt();
        praca.Etap(T("Sprawdzam, czy usuwanie nie zamknie dostępu przez kabel", "Checking that removal does not close the cable access"));
        var startowy = radio.Czytaj(_wtyczka + "/libNbtAndroidAuto.so");
        var umieZlecenia = radio.Jest(radio.Korzen + "/var/opt/sys/libnbt_aa_guard.so", 'f')
            || startowy.Ok && startowy.Wyjscie.AsSpan().IndexOf("NbtAndroidAutoUpdate"u8) >= 0;
        if (!umieZlecenia)
            throw new Blad(T("W radiu nie ma CarPlay albo jest bardzo stara wersja, która nie umie się sama usunąć. Nic nie zmieniłem.",
                "There is no CarPlay in the head unit, or it is a very old version that cannot remove itself. Nothing was changed."));

        // Usuwa program, który już jest w radiu, nie ten z paczki. Wersja 154 i starsze kasują przy tym każdy srm.cfg.
        var srm = radio.Czytaj(radio.Korzen + PaczkaNbt.PlikSrm);
        var srmJestNasz = srm.Wyjscie.AsSpan().IndexOf("libnbt_aa_guard.so"u8) >= 0;
        var srmJest = srm.Ok || radio.Jest(radio.Korzen + PaczkaNbt.PlikSrm);
        if (srmJest && !srmJestNasz && !BezpieczneStartowe.Contains(Archiwum.Suma(startowy.Wyjscie)))
            throw new Blad(T("Zatrzymane, nic nie usunąłem. Wersja, która jest w radiu, przy usuwaniu kasuje plik srm.cfg i może zamknąć dostęp przez kabel (port 31). Najpierw wgraj CarPlay z tego programu i uruchom radio ponownie, potem usuń.",
                "Stopped, nothing was removed. The version in the head unit deletes srm.cfg when it is removed and may close the cable access (port 31). First install CarPlay from this program and restart the head unit, then remove it."));

        praca.Etap(T("Zatrzymuję CarPlay", "Stopping CarPlay"));
        if (radio.Korzen == "")
        {
            radio.ZatrzymajCarPlay();
            Thread.Sleep(3000);
        }
        radio.UtworzFolder(_zlecenia);
        Zlec("uninstall\n");
    }

    void SprawdzCzyToNbt()
    {
        praca.Etap(T("Sprawdzam, czy to radio NBT", "Checking that this is an NBT head unit"));
        var system = radio.Zapytaj("uname -s; uname -m; uname -r").Tekst;
        praca.Pisz("System: " + string.Join(" ", system.Split('\n', StringSplitOptions.RemoveEmptyEntries)));
        if (!system.StartsWith("QNX"))
            throw new Blad(T("To urządzenie nie jest radiem NBT. Nic nie zmieniłem.", "This device is not an NBT head unit. Nothing was changed."));
        // te trzy rzeczy ma tylko NBT: folder menu, odtwarzacz Cinemo i jego ustawienia
        if (!radio.Jest(radio.Korzen + "/var/opt/hmi/data/rw", 'd') || !radio.Jest(radio.Korzen + "/opt/mm/bin/NmeCmdLine", 'x')
            || !radio.Jest(radio.Korzen + "/opt/mm/lib/cinemo/cinemo_classes.xml", 'f'))
            throw new Blad(T("To radio nie jest zgodne. Program działa tylko z NBT, nie z CIC ani EVO. Nic nie zmieniłem.",
                "This head unit is not supported. The program works only with NBT, not CIC or EVO. Nothing was changed."));
    }

    static string Folder(string sciezka) => sciezka[..sciezka.LastIndexOf('/')];
    static string Nazwa(string sciezka) => sciezka[(sciezka.LastIndexOf('/') + 1)..];
}
