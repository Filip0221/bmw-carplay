/* "Przypisz przycisk": sama decyzja, co zrobic z wcisnieciem. Bez HmiMain, zeby dalo sie ja sprawdzic na komputerze.
 * Autor: Skupek02, 2026. GPL v3 (jak cpl/).
 *
 * Przypisany jest najwyzej jeden przycisk, zapisany w CPL_PRZYCISK. Dopoki nic nie jest przypisane, niczego nie
 * przejmujemy i radio dziala fabrycznie. Przycisk otwiera CarPlay tylko wtedy, gdy CarPlay nie jest na ekranie. */
#ifndef CIC_PRZYCISK_H
#define CIC_PRZYCISK_H
#define CPL_PRZYCISK CPL_DIR "/przycisk.txt"
#define CPL_PRZYCISK_OFF CPL_DIR "/przycisk.off"    /* plik jest: cala funkcja wylaczona */
#define CPL_PRZYCISK_PROBA CPL_DIR "/przycisk.run"  /* jest tylko przez pierwsze sekundy po starcie (przycisk_start) */
#define CPL_START_OFF CPL_DIR "/start.off"          /* plik jest: bez poprawki startu na "Urzadzenia zewnetrzne" */

/* Skad przyszlo wcisniecie. Numery sa w pliku, wiec ich nie zmieniac. */
enum { PZ_BRAK, PZ_RADIO, PZ_GLOS, PZ_TELEFON, PZ_SKOK, PZ_PANEL, PZ_ROLKA, PZ_ILE };
enum { PRZ_BMW, PRZ_NASZ, PRZ_OTWORZ, PRZ_NAUCZONY };   /* oddaj radiu; polknij; polknij i otworz CarPlay; polknij i zapisz */
enum { PRZ_NAUKA_S = 10, PRZ_ODBICIE_MS = 400, PRZ_ZGUBIONE_MS = 5000 };

struct przycisk { int skad, kod; };
struct przycisk_stan {
    struct przycisk wybrany, nowy, trzymany;    /* trzymany: wcisniety i nasz, az zostanie puszczony */
    int nauka;
    long trzymany_od, otwarte;
};

/* Bez MENU (1), BACK (2), galki (8, 13, 14) i jej przechylen (9-12) nie da sie wrocic do menu BMW: nigdy ich nie bierzemy. */
static int przycisk_wolno(int skad, int kod)
{
    if (skad == PZ_RADIO) return (kod >= 3 && kod <= 7) || (kod >= 15 && kod <= 255);
    if (skad == PZ_SKOK || skad == PZ_PANEL) return kod == 1 || kod == 2;
    return skad > PZ_RADIO && skad < PZ_ILE && kod == 1;
}

/* kod przy puszczeniu: 0, gdy nie wiadomo, ktory (przyciski w lewo i w prawo). */
static int przycisk_zdarzenie(struct przycisk_stan *s, int skad, int kod, int wcisniety, int na_ekranie, long teraz)
{
    int ten = s->trzymany.skad == skad && (s->trzymany.kod == kod || !kod);
    if (!wcisniety) {
        if (!ten) return PRZ_BMW;
        s->trzymany.skad = PZ_BRAK;
        return PRZ_NASZ;
    }
    if (ten && teraz - s->trzymany_od < PRZ_ZGUBIONE_MS) return PRZ_NASZ;   /* radio powtarza kazdy stan */
    if (!przycisk_wolno(skad, kod)) return PRZ_BMW;
    if (s->nauka) {
        s->nauka = 0;
        s->nowy.skad = skad;
        s->nowy.kod = kod;
    } else if (s->wybrany.skad != skad || s->wybrany.kod != kod || na_ekranie) return PRZ_BMW;
    else skad = -skad;
    s->trzymany.skad = skad < 0 ? -skad : skad;
    s->trzymany.kod = kod;
    s->trzymany_od = teraz;
    if (skad > 0) return PRZ_NAUCZONY;
    if (s->otwarte && teraz - s->otwarte < PRZ_ODBICIE_MS) return PRZ_NASZ;
    s->otwarte = teraz ? teraz : 1;
    return PRZ_OTWORZ;
}
/* Czy w ogole patrzec na te wcisniecia. */
static int przycisk_ciekawy(const struct przycisk_stan *s, int skad, int na_ekranie)
{
    return s->nauka || s->trzymany.skad == skad || (s->wybrany.skad == skad && !na_ekranie);
}

/* Plik: "skad kod". Cokolwiek innego: nic nie jest przypisane. */
static int przycisk_liczba(const char *b, int n, int *i)
{
    int v = 0, z = *i;
    while (*i < n && b[*i] >= '0' && b[*i] <= '9' && v < 1000) v = v * 10 + b[(*i)++] - '0';
    return *i == z ? -1 : v;
}
static struct przycisk przycisk_czytaj(const char *b, int n)
{
    struct przycisk p = {PZ_BRAK, 0};
    int i = 0, skad = przycisk_liczba(b, n, &i), kod;
    if (skad < 0 || i >= n || b[i++] != ' ') return p;
    kod = przycisk_liczba(b, n, &i);
    while (i < n && (b[i] == '\n' || b[i] == '\r')) ++i;
    if (i == n && przycisk_wolno(skad, kod)) { p.skad = skad; p.kod = kod; }
    return p;
}

static const char *przycisk_nazwa(struct przycisk p, int pl)
{
    static const char *const r[5][2] = {{"OPTION", "OPTION"}, {"MEDIA (CD)", "MEDIA (CD)"}, {"RADIO", "RADIO"},
        {"TEL", "TEL"}, {"NAV", "NAV"}};
    static const char *const k[PZ_ILE][2] = {{"none", "brak"}, {"other button on the radio", "inny przycisk radia"},
        {"voice, steering wheel", "głos na kierownicy"}, {"phone, steering wheel", "telefon na kierownicy"}, {"", ""}, {"", ""},
        {"roller, steering wheel", "rolka na kierownicy"}};
    static const char *const s[2][2][2] = {{{"next, steering wheel", "następny na kierownicy"},
        {"previous, steering wheel", "poprzedni na kierownicy"}}, {{"previous, radio panel", "poprzedni na panelu"},
        {"next, radio panel", "następny na panelu"}}};
    if (p.skad == PZ_RADIO && p.kod >= 3 && p.kod <= 7) return r[p.kod - 3][pl];
    if ((p.skad == PZ_SKOK || p.skad == PZ_PANEL) && (p.kod == 1 || p.kod == 2)) return s[p.skad - PZ_SKOK][p.kod - 1][pl];
    return k[p.skad > 0 && p.skad < PZ_ILE ? p.skad : 0][pl];
}
#endif
