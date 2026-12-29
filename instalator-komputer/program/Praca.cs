// SPDX-License-Identifier: GPL-3.0-only · Created by Skupek02
using System.Diagnostics;
using System.Text.Json.Nodes;

namespace BmwCarPlay;

/// <summary>Teksty w dwóch językach obok siebie: T("polski", "english"). Język wybiera ekran.</summary>
static class Jezyk
{
    public static bool Angielski;
    public static string T(string pl, string en) => Angielski ? en : pl;
}

/// <summary>Błąd z gotowym opisem dla użytkownika.</summary>
class Blad(string opis) : Exception(opis);

/// <summary>Użytkownik kliknął Przerwij.</summary>
class Przerwane : Exception;

/// <summary>Zadanie czeka na zgodę. Ekran pokazuje dane, a zgoda wraca jako "zgoda" przy następnym starcie.</summary>
class Pytanie(JsonObject dane) : Exception
{
    public JsonObject Dane => dane;
}

/// <summary>
/// Stan jednego zadania. Ruch rośnie tylko wtedy, gdy przeszły dane albo skończył się krok.
/// Ekran kręci kółkiem wyłącznie na podstawie tej liczby, nigdy z zegara.
/// </summary>
class Praca
{
    readonly Lock _blokada = new();
    readonly List<string> _log = [];
    long _ruch, _zrobione, _czasRuchu = Stopwatch.GetTimestamp();

    public string Stan = "wolny";      // wolny, praca, gotowe, pytanie, blad
    public string Akcja = "", Krok = "", OpisBledu = "";
    public long Calosc;                // ile bajtów ma przejść; 0 = nie wiadomo, pasek bez procentów
    public JsonObject Wynik = [];
    public volatile bool Stop;
    /// <summary>Od wysłania zlecenia do radia nie ma już czego przerywać.</summary>
    public volatile bool ZaPozno;

    public bool Zajety => Stan == "praca";
    public TimeSpan Cisza => Stopwatch.GetElapsedTime(Interlocked.Read(ref _czasRuchu));

    public void Zacznij(string akcja)
    {
        lock (_blokada)
        {
            if (Zajety) throw new Blad(Jezyk.T("Instalator już pracuje.", "The installer is already working."));
            Stan = "praca"; Akcja = akcja; Krok = Jezyk.T("Zaczynam", "Starting"); OpisBledu = "";
            Calosc = 0; _zrobione = 0; Wynik = []; Stop = false; ZaPozno = false;
            _log.Clear();
        }
        Rusz();
    }

    /// <summary>Zgłasza ruch. Tu też działa przycisk Przerwij.</summary>
    public void Rusz(long bajty = 0)
    {
        Interlocked.Increment(ref _ruch);
        Interlocked.Add(ref _zrobione, bajty);
        Interlocked.Exchange(ref _czasRuchu, Stopwatch.GetTimestamp());
        SprawdzStop();
    }

    public void SprawdzStop()
    {
        if (Stop && !ZaPozno) throw new Przerwane();
    }

    public void Pisz(string tekst)
    {
        lock (_blokada) _log.Add($"{DateTime.Now:HH:mm:ss}  {tekst}");
    }

    public void Etap(string tekst)
    {
        Krok = tekst;
        Pisz(tekst);
        Rusz();
    }

    public JsonObject Json()
    {
        lock (_blokada)
        {
            var procent = Stan == "gotowe" ? 100 : Calosc > 0 ? Math.Min(99, Interlocked.Read(ref _zrobione) * 100 / Calosc) : 0;
            return new JsonObject
            {
                ["stan"] = Stan, ["akcja"] = Akcja, ["krok"] = Krok, ["blad"] = OpisBledu, ["procent"] = procent,
                ["ruch"] = Interlocked.Read(ref _ruch), ["cisza"] = Math.Round(Cisza.TotalSeconds, 1),
                ["liczony"] = Calosc > 0, ["zaPozno"] = ZaPozno, ["wynik"] = Wynik.DeepClone(),
                ["log"] = new JsonArray([.. _log.TakeLast(200).Select(w => (JsonNode)w)]),
            };
        }
    }
}
