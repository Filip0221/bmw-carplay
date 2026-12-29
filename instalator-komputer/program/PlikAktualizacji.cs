// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02, na podstawie nbt-aacp (nbt_aa_installer.py)
using System.Formats.Tar;
using System.Text;

namespace BmwCarPlay;

/// <summary>
/// Składa UPD12345.BIN do NBT. To archiwum TAR, które radio rozpakowuje przez Ustawienia > Aktualizacja oprogramowania.
/// Pierwszy wpis jest dowiązaniem do /var, dlatego reszta plików trafia do /var. Zlecenie jest ostatnie: bez niego
/// radio nic nie zrobi z resztą.
/// </summary>
static class PlikAktualizacji
{
    public const string Nazwa = "UPD12345.BIN";
    const string Naglowek = "SWIP_000014AF_002_255_077.xml";
    const string Korzen = Naglowek + "/423/114";
    static readonly DateTimeOffset Data = new(2025, 1, 1, 0, 0, 0, TimeSpan.Zero);

    public static byte[] Wgraj(PaczkaNbt paczka) => Zloz([
        .. paczka.Poczekalnia.Select(p => p with { Sciezka = PodVar(PaczkaNbt.FolderZlecen + "/" + p.Sciezka) }),
        .. paczka.Startowe.Select(p => p with { Sciezka = PodVar(p.Sciezka) }),
        Zlecenie("install auto\n")]);

    public static byte[] Usun() => Zloz([Zlecenie("uninstall\n")]);

    static Plik Zlecenie(string tekst) => new(PodVar(PaczkaNbt.FolderZlecen + "/request"), "644", Encoding.ASCII.GetBytes(tekst));
    static string PodVar(string sciezka) => sciezka["/var/".Length..];

    static byte[] Zloz(List<Plik> pliki)
    {
        var wyjscie = new MemoryStream();
        using (var tar = new TarWriter(wyjscie, TarEntryFormat.Gnu, leaveOpen: true))
        {
            Dodaj(tar, new GnuTarEntry(TarEntryType.SymbolicLink, Korzen) { LinkName = "/var" }, "777");
            Dodaj(tar, new GnuTarEntry(TarEntryType.RegularFile, Naglowek), "644");
            foreach (var p in pliki)
                Dodaj(tar, new GnuTarEntry(TarEntryType.RegularFile, Korzen + "/" + p.Sciezka) { DataStream = new MemoryStream(p.Dane) }, p.Prawa);
        }
        // TAR w wydaniach autorów jest dopełniony do pełnych bloków po 10240 bajtów
        wyjscie.SetLength((wyjscie.Length + 10239) / 10240 * 10240);
        var gotowy = wyjscie.ToArray();
        UjednolicDlugieNazwy(gotowy);
        return gotowy;
    }

    /// <summary>
    /// Ścieżki dłuższe niż 100 znaków mają w TAR własny nagłówek "././@LongLink". .NET wpisuje tam prawa i właściciela,
    /// a wydania autorów zera i puste pola. Radio zna tylko te drugie, więc plik ma być identyczny co do bajtu.
    /// </summary>
    static void UjednolicDlugieNazwy(byte[] tar)
    {
        for (var i = 0; i + 512 <= tar.Length && tar[i] != 0;)
        {
            var naglowek = tar.AsSpan(i, 512);
            var rozmiar = Convert.ToInt64(Encoding.ASCII.GetString(naglowek.Slice(124, 11)), 8);
            if (naglowek.StartsWith("././@LongLink"u8))
            {
                naglowek.Slice(100, 7).Fill((byte)'0');            // prawa
                naglowek.Slice(265, 64).Clear();                   // właściciel i grupa
                naglowek.Slice(148, 8).Fill((byte)' ');            // suma kontrolna liczy się ze spacjami w swoim polu
                var suma = 0;
                foreach (var b in naglowek) suma += b;
                Encoding.ASCII.GetBytes(Convert.ToString(suma, 8).PadLeft(6, '0') + "\0 ").CopyTo(naglowek[148..]);
            }
            i += 512 + (int)((rozmiar + 511) / 512 * 512);
        }
    }

    static void Dodaj(TarWriter tar, GnuTarEntry wpis, string prawa)
    {
        wpis.Mode = (UnixFileMode)Convert.ToInt32(prawa, 8);
        wpis.Uid = wpis.Gid = 0;
        wpis.UserName = wpis.GroupName = "root";
        wpis.ModificationTime = Data;
        tar.WriteEntry(wpis);
    }
}
