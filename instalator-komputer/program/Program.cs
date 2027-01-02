// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02, based on the bmw-cic-mmi and nbt-aacp engines
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using BmwCarPlay;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;

// Program pokazuje ekrany we własnym oknie i sam robi całą pracę. Słucha tylko na tym komputerze (127.0.0.1),
// a adres ma losowy klucz, więc inna strona ani program z sieci nie wyda mu polecenia.
var klucz = Convert.ToHexStringLower(RandomNumberGenerator.GetBytes(24));
var praca = new Praca();
var ostatnioWidziany = Stopwatch.GetTimestamp();

var budowa = WebApplication.CreateSlimBuilder();
budowa.Logging.ClearProviders();
budowa.WebHost.ConfigureKestrel(k => k.Listen(System.Net.IPAddress.Loopback, Ustawienia.Port));
var serwer = budowa.Build();
var gospodarz = "";

serwer.Use(async (zapytanie, dalej) =>
{
    var podany = zapytanie.Request.Path == "/" ? zapytanie.Request.Query["k"].ToString() : zapytanie.Request.Headers["X-Klucz"].ToString();
    var swoj = zapytanie.Request.Host.Value == gospodarz && CryptographicOperations.FixedTimeEquals(Encoding.UTF8.GetBytes(podany), Encoding.UTF8.GetBytes(klucz));
    zapytanie.Response.Headers.CacheControl = "no-store";
    zapytanie.Response.Headers.XFrameOptions = "DENY";
    if (!swoj)
    {
        zapytanie.Response.StatusCode = 403;
        return;
    }
    Interlocked.Exchange(ref ostatnioWidziany, Stopwatch.GetTimestamp());
    try
    {
        await dalej();
    }
    catch (Exception e) when (e is Blad or JsonException or InvalidOperationException)
    {
        zapytanie.Response.StatusCode = 400;
        await Odpowiedz(zapytanie, new JsonObject { ["blad"] = e.Message });
    }
});

serwer.MapGet("/", async z =>
{
    using var czytnik = new StreamReader(typeof(Praca).Assembly.GetManifestResourceStream("ekran.html")!);
    z.Response.ContentType = "text/html; charset=utf-8";
    await z.Response.WriteAsync((await czytnik.ReadToEndAsync()).Replace("/*KLUCZ*/null", $"\"{klucz}\""));
});
serwer.MapGet("/api/stan", z => Odpowiedz(z, praca.Json()));
serwer.MapGet("/api/pendrivy", z => Odpowiedz(z, new JsonArray([.. Pendrive.Znajdz().Select(p => (JsonNode)p.Json())])));
serwer.MapPost("/api/start", async z =>
{
    var dane = await JsonNode.ParseAsync(z.Request.Body) as JsonObject ?? throw new Blad("JSON");
    if (!praca.Zajety) Jezyk.Angielski = dane["jezyk"]?.ToString() == "en";
    Zadania.Start(praca, dane["akcja"]?.ToString() ?? "", dane);
    await Odpowiedz(z, new JsonObject { ["ok"] = true });
});
serwer.MapPost("/api/przerwij", z => { praca.Stop = true; return Odpowiedz(z, new JsonObject { ["ok"] = true }); });
serwer.MapPost("/api/otworz", async z =>
{
    var dane = await JsonNode.ParseAsync(z.Request.Body) as JsonObject ?? throw new Blad("JSON");
    var cel = dane["adres"]?.ToString() ?? "";
    if (!Uri.TryCreate(cel, UriKind.Absolute, out var uri) || uri.Scheme is not ("https" or "http"))
        throw new Blad("URL");
    OtworzLink(uri.AbsoluteUri);
    await Odpowiedz(z, new JsonObject { ["ok"] = true });
});
serwer.MapPost("/api/zamknij", async z =>
{
    if (praca.Zajety) throw new Blad(Jezyk.T("Instalator jeszcze pracuje.", "The installer is still working."));
    await Odpowiedz(z, new JsonObject { ["ok"] = true });
    serwer.Lifetime.StopApplication();
});

serwer.StartAsync().GetAwaiter().GetResult();          // bez await: okno na Macu musi powstać w głównym wątku
var adres = serwer.Services.GetRequiredService<IServer>().Features.Get<IServerAddressesFeature>()!.Addresses.First();
gospodarz = new Uri(adres).Authority;
adres += "/?k=" + klucz;

Console.WriteLine($"BMW CarPlay: instalator działa / the installer is running.\n  {adres}");
if (Ustawienia.PlikAdresu is { } plikAdresu) File.WriteAllText(plikAdresu, adres);
if (Ustawienia.PlikAdresu != null && !Ustawienia.OknoDoProb) { }
else if (OperatingSystem.IsMacOS())
{
    serwer.Lifetime.ApplicationStopping.Register(OknoMac.Zamknij);
    OknoMac.Pokaz(adres, () => praca.Zajety);
    return;
}
else
{
    if (OperatingSystem.IsWindows())
    {
        serwer.Lifetime.ApplicationStopping.Register(OknoWindows.Zamknij);
        if (OknoWindows.Pokaz(adres, () => praca.Zajety)) return;
    }
    OtworzPrzegladarke(adres);
}

// Ekran w przeglądarce, zamknięta karta: po 5 minutach program sam się kończy, ale nigdy w trakcie pracy.
_ = Task.Run(async () =>
{
    while (true)
    {
        await Task.Delay(5000);
        if (!praca.Zajety && Stopwatch.GetElapsedTime(Interlocked.Read(ref ostatnioWidziany)).TotalMinutes > 5) serwer.Lifetime.StopApplication();
    }
});
await serwer.WaitForShutdownAsync();

static Task Odpowiedz(HttpContext z, JsonNode tresc)
{
    z.Response.ContentType = "application/json; charset=utf-8";
    return z.Response.WriteAsync(tresc.ToJsonString());
}

static void OtworzPrzegladarke(string adres)
{
    // tylko gdy w Windowsie nie ma WebView2
    if (OperatingSystem.IsWindows())
    {
        try
        {
            Process.Start(new ProcessStartInfo("msedge", $"--app={adres} --window-size=1240,860") { UseShellExecute = true });
            return;
        }
        catch (System.ComponentModel.Win32Exception) { }       // Edge odinstalowany: zwykła przeglądarka
        Process.Start(new ProcessStartInfo(adres) { UseShellExecute = true });
    }
    else Process.Start("xdg-open", adres);
}

static void OtworzLink(string adres)
{
    if (OperatingSystem.IsWindows()) Process.Start(new ProcessStartInfo(adres) { UseShellExecute = true });
    else if (OperatingSystem.IsMacOS()) Process.Start(new ProcessStartInfo("open") { ArgumentList = { adres } });
    else Process.Start(new ProcessStartInfo("xdg-open") { ArgumentList = { adres } });
}

namespace BmwCarPlay
{
    /// <summary>Zmienne środowiskowe tylko do prób na komputerze. Zwykłe uruchomienie ich nie potrzebuje.</summary>
    static class Ustawienia
    {
        static string? Zmienna(string nazwa) => Environment.GetEnvironmentVariable("BMW_TEST_" + nazwa);

        public static int Port => int.Parse(Zmienna("PORT") ?? "0");
        public static string? PlikAdresu => Zmienna("ADRES");
        public static string KorzenRadia => Zmienna("KORZEN") ?? "";
        public static string? PendriveDoProb => Zmienna("PENDRIVE");
        public static bool OknoDoProb => Zmienna("OKNO") != null;
        public static string? SkryptDoProb => Zmienna("SKRYPT");
        public static string? PlikDoProb => Zmienna("PLIK");
        public static string FormatDoProb => Zmienna("FORMAT") ?? "FAT32";
        /// <summary>Po ilu sekundach bez żadnego bajtu przerywamy pracę z radiem.</summary>
        public static int LimitCiszy => int.Parse(Zmienna("CISZA") ?? "60");
        public static string FolderLogow => Zmienna("LOGI") ?? Pulpit();

        static string Pulpit()
        {
            var pulpit = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            return Directory.Exists(pulpit) ? pulpit : Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        }
    }
}
