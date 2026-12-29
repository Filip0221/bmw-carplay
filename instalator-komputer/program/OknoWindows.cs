// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.Runtime.InteropServices;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>
/// Własne okno programu na Windowsie. Ekrany pokazuje WebView2, czyli część systemu Windows 10 i 11.
/// Program rozmawia z nim wprost przez jego interfejs COM. Numery w Wolaj() to pozycje metod z oficjalnego WebView2.h.
/// </summary>
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
static unsafe partial class OknoWindows
{
    static Func<bool> _zajety = () => false;
    static string _adres = "";
    static nint _okno, _kontroler, _strona;
    static bool _blad;

    /// <summary>Otwiera okno i wraca po jego zamknięciu. Zwraca false, gdy w tym Windowsie nie ma WebView2.</summary>
    public static bool Pokaz(string adres, Func<bool> zajety)
    {
        (_adres, _zajety) = (adres, zajety);
        var watek = new Thread(Petla);
        watek.SetApartmentState(ApartmentState.STA);         // tego wymaga WebView2
        watek.Start();
        watek.Join();
        return !_blad;
    }

    /// <summary>Zamyka okno z dowolnego wątku.</summary>
    public static void Zamknij()
    {
        if (_okno != 0) PostMessageW(_okno, WM_CLOSE, 0, 0);
    }

    static void Petla()
    {
        SetProcessDpiAwarenessContext(-4);                    // ostry obraz także na ekranie ze skalowaniem
        var program = GetModuleHandleW(0);
        fixed (char* nazwa = "BmwCarPlayOkno")
        {
            var klasa = new KlasaOkna
            {
                Rozmiar = (uint)sizeof(KlasaOkna), Funkcja = (nint)(delegate* unmanaged<nint, uint, nint, nint, nint>)&Komunikat, Program = program,
                Ikona = LoadImageW(program, 32512, 1, 0, 0, 0x8040), Kursor = LoadCursorW(0, 32512), Tlo = CreateSolidBrush(TLO), Nazwa = (nint)nazwa,
            };
            RegisterClassExW(&klasa);
        }
        var skala = GetDpiForSystem() / 96.0;
        Ramka ekran;
        SystemParametersInfoW(48, 0, &ekran, 0);              // ekran bez paska zadań
        int w = Math.Min((int)(1240 * skala), ekran.Prawo - ekran.Lewo), h = Math.Min((int)(860 * skala), ekran.Dol - ekran.Gora);
        _okno = CreateWindowExW(0, "BmwCarPlayOkno", "BMW CarPlay", 0x02CF0000, ekran.Lewo + (ekran.Prawo - ekran.Lewo - w) / 2, ekran.Gora + (ekran.Dol - ekran.Gora - h) / 2, w, h, 0, 0, program, 0);
        var ciemny = 1;
        DwmSetWindowAttribute(_okno, 20, &ciemny, 4);

        ShowWindow(_okno, 1);                                 // od razu, bo start WebView2 trwa
        SetForegroundWindow(_okno);
        UpdateWindow(_okno);

        var dane = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "BMW-CarPlay");
        try
        {
            if (CreateCoreWebView2EnvironmentWithOptions(0, dane, 0, Odbiorca(&Srodowisko)) < 0) _blad = true;
        }
        catch (DllNotFoundException) { _blad = true; }
        if (!_blad)
        {
            Wiadomosc m;
            while (GetMessageW(&m, 0, 0, 0) > 0)
            {
                TranslateMessage(&m);
                DispatchMessageW(&m);
            }
        }
        if (_okno != 0) DestroyWindow(_okno);
    }

    [UnmanagedCallersOnly]
    static int Srodowisko(nint ja, int wynik, nint srodowisko)
    {
        if (wynik < 0 || ((delegate* unmanaged<nint, nint, nint, int>)Metoda(srodowisko, 3))(srodowisko, _okno, Odbiorca(&Kontroler)) < 0) Porazka();
        return 0;
    }

    [UnmanagedCallersOnly]
    static int Kontroler(nint ja, int wynik, nint kontroler)
    {
        if (wynik < 0) { Porazka(); return 0; }
        ((delegate* unmanaged<nint, uint>)Metoda(kontroler, 1))(kontroler);                    // AddRef: potrzebny do końca programu
        _kontroler = kontroler;
        nint strona, ustawienia;
        ((delegate* unmanaged<nint, nint*, int>)Metoda(kontroler, 25))(kontroler, &strona);
        _strona = strona;
        if (((delegate* unmanaged<nint, nint*, int>)Metoda(strona, 3))(strona, &ustawienia) >= 0)
            foreach (var wylacz in (ReadOnlySpan<int>)[10, 12, 14])                            // pasek stanu, narzędzia programisty, menu przeglądarki
                ((delegate* unmanaged<nint, int, int>)Metoda(ustawienia, wylacz))(ustawienia, 0);
        Dopasuj();
        fixed (char* a = _adres) ((delegate* unmanaged<nint, char*, int>)Metoda(strona, 5))(strona, a);
        Skup();
        return 0;
    }

    static void Porazka()
    {
        _blad = true;
        PostQuitMessage(1);
    }

    static void Dopasuj()
    {
        if (_kontroler == 0) return;
        Ramka r;
        GetClientRect(_okno, &r);
        ((delegate* unmanaged<nint, Ramka, int>)Metoda(_kontroler, 6))(_kontroler, r);
    }

    static void Skup()
    {
        if (_kontroler != 0) ((delegate* unmanaged<nint, int, int>)Metoda(_kontroler, 12))(_kontroler, 0);
    }

    [UnmanagedCallersOnly]
    static nint Komunikat(nint okno, uint co, nint w, nint l)
    {
        switch (co)
        {
            case 0x0005: Dopasuj(); return 0;                                                  // WM_SIZE
            case 0x000F when _kontroler == 0:                                                  // WM_PAINT: pierwszy start WebView2 trwa kilka sekund
                Rysowanie rys;
                Ramka cale;
                var plotno = BeginPaint(okno, &rys);
                GetClientRect(okno, &cale);
                var stara = SelectObject(plotno, CreateFontW((int)(-26 * GetDpiForWindow(okno) / 96), 0, 0, 0, 600, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI"));
                SetTextColor(plotno, 0xFFFFFF);
                SetBkMode(plotno, 1);
                DrawTextW(plotno, "Otwieram… / Opening…", -1, &cale, 0x25);                    // na środku
                DeleteObject(SelectObject(plotno, stara));
                EndPaint(okno, &rys);
                return 0;
            case 0x0007: Skup(); return 0;                                                     // WM_SETFOCUS
            case 0x0003:                                                                       // WM_MOVE: listy rozwijane idą za oknem
                if (_kontroler != 0) ((delegate* unmanaged<nint, int>)Metoda(_kontroler, 23))(_kontroler);
                return 0;
            case 0x02E0:                                                                       // WM_DPICHANGED: przeniesione na inny monitor
                var r = (Ramka*)l;
                SetWindowPos(okno, 0, r->Lewo, r->Gora, r->Prawo - r->Lewo, r->Dol - r->Gora, 0x14);
                return 0;
            case WM_CLOSE:
                // w trakcie wgrywania okna nie da się zamknąć przypadkiem
                if (_zajety())
                {
                    MessageBoxW(okno, T("Instalator jeszcze pracuje. Poczekaj, aż skończy, albo kliknij Przerwij.", "The installer is still working. Wait until it finishes, or click Stop."), "BMW CarPlay", 0x30);
                    return 0;
                }
                if (_kontroler != 0) ((delegate* unmanaged<nint, int>)Metoda(_kontroler, 24))(_kontroler);
                _kontroler = 0;
                DestroyWindow(okno);
                return 0;
            case 0x0002:                                                                       // WM_DESTROY
                _okno = 0;
                PostQuitMessage(0);
                return 0;
        }
        return DefWindowProcW(okno, co, w, l);
    }

    // ---------------------------------------------------------------------------------------------- COM

    static nint Metoda(nint obiekt, int numer) => (*(nint**)obiekt)[numer];

    /// <summary>Najprostszy obiekt COM: tabela czterech funkcji, ostatnia dostaje wynik. Żyje do końca programu.</summary>
    static nint Odbiorca(delegate* unmanaged<nint, int, nint, int> wynik)
    {
        var p = (nint*)NativeMemory.Alloc(5, (nuint)sizeof(nint));
        p[0] = (nint)(p + 1);
        p[1] = (nint)(delegate* unmanaged<nint, Guid*, nint*, int>)&Zapytaj;
        p[2] = p[3] = (nint)(delegate* unmanaged<nint, uint>)&Licznik;
        p[4] = (nint)wynik;
        return (nint)p;
    }

    [UnmanagedCallersOnly] static uint Licznik(nint ja) => 1;

    [UnmanagedCallersOnly]
    static int Zapytaj(nint ja, Guid* co, nint* wynik)
    {
        var znany = *co == new Guid("00000000-0000-0000-c000-000000000046") || *co == new Guid("4e8a3389-c9d8-4bd2-b6b5-124fee6cc14d") || *co == new Guid("6c4819f3-c9b7-4260-8127-c9f5bde7f68c");
        *wynik = znany ? ja : 0;
        return znany ? 0 : unchecked((int)0x80004002);
    }

    // ---------------------------------------------------------------------------------------------- Windows

    const uint WM_CLOSE = 0x0010;
    const uint TLO = 0x1A1312;                                // kolor tła ekranów, zapisany jako BGR

    [StructLayout(LayoutKind.Sequential)] struct Ramka { public int Lewo, Gora, Prawo, Dol; }
    [StructLayout(LayoutKind.Sequential)] struct Wiadomosc { public nint Okno; public uint Co; public nint W, L; public uint Czas; public int X, Y; public uint Reszta; }
    [StructLayout(LayoutKind.Sequential)] struct Rysowanie { public nint Plotno; public int Tlo; public Ramka Co; public int A, B; public fixed byte Reszta[32]; }
    [StructLayout(LayoutKind.Sequential)]
    struct KlasaOkna { public uint Rozmiar, Styl; public nint Funkcja; public int A, B; public nint Program, Ikona, Kursor, Tlo, Menu, Nazwa, MalaIkona; }

    [LibraryImport("WebView2Loader.dll", StringMarshalling = StringMarshalling.Utf16)] private static partial int CreateCoreWebView2EnvironmentWithOptions(nint przegladarka, string dane, nint opcje, nint odbiorca);
    [LibraryImport("kernel32")] private static partial nint GetModuleHandleW(nint nazwa);
    [LibraryImport("gdi32")] private static partial nint CreateSolidBrush(uint kolor);
    [LibraryImport("gdi32")] private static partial nint SelectObject(nint plotno, nint co);
    [LibraryImport("gdi32")] private static partial int DeleteObject(nint co);
    [LibraryImport("gdi32")] private static partial uint SetTextColor(nint plotno, uint kolor);
    [LibraryImport("gdi32")] private static partial int SetBkMode(nint plotno, int tryb);
    [LibraryImport("gdi32", StringMarshalling = StringMarshalling.Utf16)] private static partial nint CreateFontW(int h, int w, int a, int b, int grubosc, uint c, uint d, uint e, uint znaki, uint f, uint g, uint jakosc, uint i, string nazwa);
    [LibraryImport("user32")] private static partial nint BeginPaint(nint okno, Rysowanie* r);
    [LibraryImport("user32")] private static partial int EndPaint(nint okno, Rysowanie* r);
    [LibraryImport("user32", StringMarshalling = StringMarshalling.Utf16)] private static partial int DrawTextW(nint plotno, string tekst, int ile, Ramka* gdzie, uint jak);
    [LibraryImport("user32")] private static partial uint GetDpiForWindow(nint okno);
    [LibraryImport("dwmapi")] private static partial int DwmSetWindowAttribute(nint okno, int co, int* wartosc, int rozmiar);
    [LibraryImport("user32")] private static partial int SetProcessDpiAwarenessContext(nint tryb);
    [LibraryImport("user32")] private static partial uint GetDpiForSystem();
    [LibraryImport("user32")] private static partial int SystemParametersInfoW(uint co, uint a, Ramka* r, uint b);
    [LibraryImport("user32")] private static partial nint LoadImageW(nint program, nint nazwa, uint rodzaj, int w, int h, uint opcje);
    [LibraryImport("user32")] private static partial nint LoadCursorW(nint program, nint nazwa);
    [LibraryImport("user32")] private static partial ushort RegisterClassExW(KlasaOkna* klasa);
    [LibraryImport("user32", StringMarshalling = StringMarshalling.Utf16)] private static partial nint CreateWindowExW(uint styl2, string klasa, string tytul, uint styl, int x, int y, int w, int h, nint rodzic, nint menu, nint program, nint dane);
    [LibraryImport("user32")] private static partial int ShowWindow(nint okno, int jak);
    [LibraryImport("user32")] private static partial int UpdateWindow(nint okno);
    [LibraryImport("user32")] private static partial int SetForegroundWindow(nint okno);
    [LibraryImport("user32")] private static partial int DestroyWindow(nint okno);
    [LibraryImport("user32")] private static partial int GetClientRect(nint okno, Ramka* r);
    [LibraryImport("user32")] private static partial int SetWindowPos(nint okno, nint za, int x, int y, int w, int h, uint opcje);
    [LibraryImport("user32")] private static partial int GetMessageW(Wiadomosc* m, nint okno, uint od, uint @do);
    [LibraryImport("user32")] private static partial int TranslateMessage(Wiadomosc* m);
    [LibraryImport("user32")] private static partial nint DispatchMessageW(Wiadomosc* m);
    [LibraryImport("user32")] private static partial int PostMessageW(nint okno, uint co, nint w, nint l);
    [LibraryImport("user32")] private static partial void PostQuitMessage(int kod);
    [LibraryImport("user32")] private static partial nint DefWindowProcW(nint okno, uint co, nint w, nint l);
    [LibraryImport("user32", StringMarshalling = StringMarshalling.Utf16)] private static partial int MessageBoxW(nint okno, string tekst, string tytul, uint rodzaj);
}
