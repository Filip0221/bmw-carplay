// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.Runtime.InteropServices;
using static BmwCarPlay.Jezyk;

namespace BmwCarPlay;

/// <summary>
/// Własne okno programu na Macu. Pokazuje te same ekrany co przeglądarka, przez WKWebView, czyli część systemu.
/// Rozmawia z macOS wprost przez objc_msgSend, dlatego nie trzeba dołączać żadnej dodatkowej biblioteki.
/// </summary>
static unsafe partial class OknoMac
{
    static Func<bool> _zajety = () => false;
    static nint _program, _strona;

    /// <summary>Otwiera okno i wraca dopiero po jego zamknięciu. Trzeba to wywołać z głównego wątku.</summary>
    public static void Pokaz(string adres, Func<bool> zajety)
    {
        _zajety = zajety;
        NativeLibrary.Load("/System/Library/Frameworks/AppKit.framework/AppKit");
        NativeLibrary.Load("/System/Library/Frameworks/WebKit.framework/WebKit");
        Wyslij(Wyslij(Klasa("NSAutoreleasePool"), "alloc"), "init");

        _program = Wyslij(Klasa("NSApplication"), "sharedApplication");
        Wyslij(_program, "setActivationPolicy:", 0);                  // zwykły program z ikoną w Docku
        var opiekun = Wyslij(Wyslij(NowaKlasa(), "alloc"), "init");
        Wyslij(_program, "setDelegate:", opiekun);
        Menu();
        // bez tego macOS usypia program, którego okno jest zasłonięte, a on może właśnie wgrywać pliki do radia
        Wyslij(Wyslij(Wyslij(Klasa("NSProcessInfo"), "processInfo"), "beginActivityWithOptions:reason:", 0x00FFFFFF, Napis("BMW CarPlay")), "retain");

        var ramka = new Ramka(0, 0, 1240, 860);
        var okno = WyslijRamka(Wyslij(Klasa("NSWindow"), "alloc"), Sel("initWithContentRect:styleMask:backing:defer:"), ramka, 1 | 2 | 4 | 8, 2, 0);
        Wyslij(okno, "setReleasedWhenClosed:", 0);
        Wyslij(okno, "setTitle:", Napis("BMW CarPlay"));
        Wyslij(okno, "setDelegate:", opiekun);
        var strona = WyslijRamka(Wyslij(Klasa("WKWebView"), "alloc"), Sel("initWithFrame:configuration:"), ramka, Wyslij(Wyslij(Klasa("WKWebViewConfiguration"), "alloc"), "init"));
        Wyslij(strona, "setUIDelegate:", opiekun);
        Wyslij(okno, "setContentView:", strona);
        Wyslij(strona, "loadRequest:", Wyslij(Klasa("NSURLRequest"), "requestWithURL:", Wyslij(Klasa("NSURL"), "URLWithString:", Napis(adres))));
        Wyslij(okno, "center");
        Wyslij(okno, "makeKeyAndOrderFront:", 0);
        Wyslij(_program, "activateIgnoringOtherApps:", 1);
        if (Ustawienia.SkryptDoProb is { } skrypt)
        {
            _strona = strona;
            WyslijCzas(opiekun, Sel("performSelector:withObject:afterDelay:"), Sel("probaSkryptu:"), Wyslij(Napis(skrypt), "retain"), 3);
        }
        Wyslij(_program, "run");
    }

    /// <summary>Zamyka okno z dowolnego wątku.</summary>
    public static void Zamknij()
    {
        if (_program != 0) Wyslij(_program, "performSelectorOnMainThread:withObject:waitUntilDone:", Sel("terminate:"), 0, 0);
    }

    // Bez menu Edycja nie działałoby Cmd+V, na przykład przy haśle do radia.
    static void Menu()
    {
        var pasek = Wyslij(Wyslij(Klasa("NSMenu"), "alloc"), "init");
        Grupa(pasek, "BMW CarPlay", ("Zakończ / Quit", "terminate:", "q"));
        Grupa(pasek, "Edycja / Edit", ("Wytnij / Cut", "cut:", "x"), ("Kopiuj / Copy", "copy:", "c"), ("Wklej / Paste", "paste:", "v"), ("Zaznacz wszystko / Select All", "selectAll:", "a"));
        Wyslij(_program, "setMainMenu:", pasek);
    }

    static void Grupa(nint pasek, string nazwa, params (string Nazwa, string Akcja, string Klawisz)[] pozycje)
    {
        var menu = Wyslij(Wyslij(Klasa("NSMenu"), "alloc"), "initWithTitle:", Napis(nazwa));
        foreach (var p in pozycje) Wyslij(menu, "addItemWithTitle:action:keyEquivalent:", Napis(p.Nazwa), Sel(p.Akcja), Napis(p.Klawisz));
        var pozycja = Wyslij(Wyslij(Klasa("NSMenuItem"), "alloc"), "init");
        Wyslij(pozycja, "setSubmenu:", menu);
        Wyslij(pasek, "addItem:", pozycja);
    }

    // ---------------------------------------------------------------------------------------------- odpowiedzi na pytania macOS

    static nint NowaKlasa()
    {
        var klasa = objc_allocateClassPair(Klasa("NSObject"), "BmwCarPlayOpiekun", 0);
        class_addMethod(klasa, Sel("applicationShouldTerminateAfterLastWindowClosed:"), (nint)(delegate* unmanaged<nint, nint, nint, byte>)&PoZamknieciuOkna, "c@:@");
        class_addMethod(klasa, Sel("windowShouldClose:"), (nint)(delegate* unmanaged<nint, nint, nint, byte>)&CzyZamknacOkno, "c@:@");
        class_addMethod(klasa, Sel("applicationShouldTerminate:"), (nint)(delegate* unmanaged<nint, nint, nint, nint>)&CzyZakonczyc, "Q@:@");
        class_addMethod(klasa, Sel("webView:runOpenPanelWithParameters:initiatedByFrame:completionHandler:"), (nint)(delegate* unmanaged<nint, nint, nint, nint, nint, nint, void>)&WybierzPlik, "v@:@@@@?");
        if (Ustawienia.SkryptDoProb != null) class_addMethod(klasa, Sel("probaSkryptu:"), (nint)(delegate* unmanaged<nint, nint, nint, void>)&ProbaSkryptu, "v@:@");
        objc_registerClassPair(klasa);
        return klasa;
    }

    [UnmanagedCallersOnly]
    static void ProbaSkryptu(nint ja, nint sel, nint skrypt)
    {
        if ((byte)Wyslij(_strona, "isLoading") != 0) WyslijCzas(ja, Sel("performSelector:withObject:afterDelay:"), sel, skrypt, 1);
        else Wyslij(_strona, "evaluateJavaScript:completionHandler:", skrypt);
    }

    [UnmanagedCallersOnly] static byte PoZamknieciuOkna(nint ja, nint sel, nint program) => 1;
    [UnmanagedCallersOnly] static byte CzyZamknacOkno(nint ja, nint sel, nint okno) => (byte)(Pracuje() ? 0 : 1);

    [UnmanagedCallersOnly] static nint CzyZakonczyc(nint ja, nint sel, nint program) => Pracuje() ? 0 : 1;

    /// <summary>W trakcie wgrywania okna nie da się zamknąć przypadkiem: najpierw trzeba kliknąć Przerwij.</summary>
    static bool Pracuje()
    {
        if (!_zajety()) return false;
        var komunikat = Wyslij(Wyslij(Klasa("NSAlert"), "alloc"), "init");
        Wyslij(komunikat, "setMessageText:", Napis(T("Instalator jeszcze pracuje", "The installer is still working")));
        Wyslij(komunikat, "setInformativeText:", Napis(T("Poczekaj, aż skończy, albo kliknij Przerwij.", "Wait until it finishes, or click Stop.")));
        Wyslij(komunikat, "runModal");
        return true;
    }

    /// <summary>Strona prosi o plik (klucz MFi, certyfikat). Bez tego przycisk wyboru pliku nic by nie robił.</summary>
    [UnmanagedCallersOnly]
    static void WybierzPlik(nint ja, nint sel, nint strona, nint parametry, nint ramka, nint odpowiedz)
    {
        nint pliki = 0;
        if (Ustawienia.PlikDoProb is { } plik) pliki = Wyslij(Klasa("NSArray"), "arrayWithObject:", Wyslij(Klasa("NSURL"), "fileURLWithPath:", Napis(plik)));
        else
        {
            var panel = Wyslij(Klasa("NSOpenPanel"), "openPanel");
            if (Wyslij(panel, "runModal") == 1) pliki = Wyslij(panel, "URLs");
        }
        // odpowiedz to blok Objective-C: adres funkcji leży 16 bajtów od początku
        ((delegate* unmanaged<nint, nint, void>)(*(nint*)(odpowiedz + 16)))(odpowiedz, pliki);
    }

    // ---------------------------------------------------------------------------------------------- Objective-C

    [StructLayout(LayoutKind.Sequential)]
    readonly record struct Ramka(double X, double Y, double Szerokosc, double Wysokosc);

    static nint Klasa(string nazwa) => objc_getClass(nazwa) is var k and not 0 ? k : throw new InvalidOperationException(nazwa);
    static nint Sel(string nazwa) => sel_registerName(nazwa);
    static nint Napis(string tekst)
    {
        var bajty = Marshal.StringToCoTaskMemUTF8(tekst);
        try { return Wyslij(Klasa("NSString"), "stringWithUTF8String:", bajty); }
        finally { Marshal.FreeCoTaskMem(bajty); }
    }
    static nint Wyslij(nint obiekt, string polecenie, nint a = 0, nint b = 0, nint c = 0) => objc_msgSend(obiekt, Sel(polecenie), a, b, c);

    const string ObjC = "/usr/lib/libobjc.A.dylib";
    [LibraryImport(ObjC, StringMarshalling = StringMarshalling.Utf8)] private static partial nint objc_getClass(string nazwa);
    [LibraryImport(ObjC, StringMarshalling = StringMarshalling.Utf8)] private static partial nint sel_registerName(string nazwa);
    [LibraryImport(ObjC, StringMarshalling = StringMarshalling.Utf8)] private static partial nint objc_allocateClassPair(nint rodzic, string nazwa, nint dodatkowe);
    [LibraryImport(ObjC, StringMarshalling = StringMarshalling.Utf8)] private static partial byte class_addMethod(nint klasa, nint sel, nint funkcja, string typy);
    [LibraryImport(ObjC)] private static partial void objc_registerClassPair(nint klasa);
    [LibraryImport(ObjC)] private static partial nint objc_msgSend(nint obiekt, nint sel, nint a, nint b, nint c);
    [LibraryImport(ObjC, EntryPoint = "objc_msgSend")] private static partial nint WyslijRamka(nint obiekt, nint sel, Ramka r, nint styl, nint bufor, nint odloz);
    [LibraryImport(ObjC, EntryPoint = "objc_msgSend")] private static partial nint WyslijRamka(nint obiekt, nint sel, Ramka r, nint ustawienia);
    [LibraryImport(ObjC, EntryPoint = "objc_msgSend")] private static partial void WyslijCzas(nint obiekt, nint sel, nint polecenie, nint dane, double sekundy);
}
