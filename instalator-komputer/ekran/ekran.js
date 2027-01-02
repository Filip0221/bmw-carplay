'use strict';
// Ekran instalatora. Każdy ekran to jedna funkcja, a idz(funkcja) pamięta drogę dla przycisku Wróć.
// Całą pracę robi program w C#, tu są tylko pytania i wyniki.
const KLUCZ = /*KLUCZ*/null;              // null: podgląd bez programu, odpowiada symulator.js
const WERSJE = /*WERSJE*/null;            // {cic, nbt, cicAndroid, cicKluczMfi, cicKluczAa}
const IKONY = /*IKONY*/null;              // {1, 2, 3}: ikona auta w CarPlay
const E = document.getElementById('ekran'), $ = id => document.getElementById(id);

let jezyk = 'pl';
try { jezyk = localStorage.getItem('jezyk') || (navigator.language.startsWith('pl') ? 'pl' : 'en'); } catch { }
const T = (pl, en) => jezyk === 'en' ? en : pl;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');

// Wybory użytkownika. radio ustawia tylko pierwszy ekran i od niego zależą wszystkie następne.
const w = { radio: '', usuwanie: false, zgodnosc: false, sposob: '', teksty: '', ikona: '1', host: '169.254.199.99', haslo: '', wtyczki: 'carplay', mfi: null, aa: null };

// ------------------------------------------------------------------------------------------------- rysowanie
const kropka = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" stroke="none"/>`;
const RYSUNKI = {
  cic: '<g stroke-width="6"><rect x="6" y="28" width="88" height="38" rx="7"/><path d="M34 82h32"/></g>' + kropka(20, 47, 5) + '<path stroke-width="5" d="M36 42h44M36 53h30"/>',
  nbt: '<g stroke-width="6"><rect x="12" y="18" width="76" height="46" rx="7"/><path d="M50 64v16M34 82h32"/></g><path stroke-width="5" d="M26 34h16v16H26zM56 34h18M56 48h18"/>',
  pytanie: '<path d="M35 36c0-20 32-20 32 0 0 13-17 13-17 27"/>' + kropka(50, 80, 6),
  wgraj: '<path d="M50 18v40M32 44l18 18 18-18M22 82h56"/>',
  usb: '<g stroke-width="7"><rect x="30" y="40" width="40" height="46" rx="8"/><path d="M37 40V16h26v24"/></g><path stroke-width="5" d="M46 26v3M54 26v3"/>',
  kabel: '<g stroke-width="7"><rect x="28" y="14" width="44" height="40" rx="6"/><path d="M50 54v14c0 12-18 6-18 20M40 14v12M50 14v12M60 14v12"/></g>',
  usun: '<g stroke-width="7"><rect x="31" y="35" width="38" height="50" rx="4"/><path d="M20 28h60M42 16h16"/></g><path stroke-width="5" d="M43 48v26M57 48v26"/>',
  serwis: '<path stroke-width="10" d="M50 46v34"/>' + kropka(50, 25, 7),
  logi: '<path stroke-width="7" d="M28 14h30l16 16v56H28z"/><path stroke-width="6" d="M40 46h22M40 58h22M40 70h14"/>',
  restart: '<path stroke-linecap="butt" d="M76 52A26 26 0 1 1 56.700 26.900"/><path d="M56 8v36l26-18z" fill="#fff" stroke="none"/>',
  telefon: '<g stroke-width="7"><rect x="30" y="12" width="40" height="76" rx="9"/></g><path stroke-width="6" d="M45 76h10"/>',
  klucz: '<g stroke-width="7"><circle cx="34" cy="38" r="17"/><path d="M46 50l34 34M66 70l10-10"/></g>',
  lupa: '<g stroke-width="8"><circle cx="43" cy="43" r="24"/><path stroke-width="11" d="M62 62l20 20"/></g><path stroke-width="6" d="M33 43l7 7 13-14"/>',
  ok: '<path stroke-width="10" d="M24 52l19 19 34-40"/>',
  zle: '<path stroke-width="10" d="M50 22v34"/>' + kropka(50, 77, 7),
};
const ik = (nazwa, kolor) => `<span class="ik" style="background:var(--${kolor})"><svg viewBox="0 0 100 100" aria-hidden="true">${RYSUNKI[nazwa]}</svg></span>`;
const kafel = (id, obraz, tytul, opis = '', wcisniety) =>
  `<button class="kafel" data-id="${id}"${wcisniety === undefined ? '' : ` aria-pressed="${wcisniety}"`}>${obraz}<span>${tytul}${opis ? `<small>${opis}</small>` : ''}</span></button>`;
const przycisk = (id, tekst, kolor = '') => `<button type="button" class="p ${kolor}" data-id="${id}">${tekst}</button>`;
const lista = punkty => `<ol class="lista">${punkty.map(p => `<li>${p}</li>`).join('')}</ol>`;
const wroc = () => przycisk('wroc', T('Wróć', 'Back'));

let droga = [], tykanie = 0;
/** Pokazuje ekran. akcje: {id przycisku: funkcja}. "wroc" i "poczatek" działają wszędzie. */
function pokaz(html, akcje = {}) {
  clearInterval(tykanie);
  E.innerHTML = html;
  akcje = { wroc: cofnij, poczatek, ...akcje };
  E.querySelectorAll('[data-id]').forEach(b => b.onclick = () => akcje[b.dataset.id]?.());
  if (KLUCZ !== null) E.querySelectorAll('a[data-link]').forEach(a => a.onclick = e => {
    e.preventDefault();
    api('otworz', { adres: a.dataset.link }).catch(() => { });
  });
  const nazwa = { cic: 'CIC High', nbt: 'NBT' }[w.radio];
  $('gdzie').innerHTML = nazwa ? `${T('Radio', 'Head unit')}: <b>${nazwa}</b>${etap()}` : '<b>BMW CarPlay</b>';
  $('jezyk').textContent = jezyk === 'pl' ? 'English' : 'Polski';
  document.documentElement.lang = jezyk;
}
function idz(ekran) { droga.push(ekran); ekran(); scrollTo(0, 0); }
function cofnij() { droga.pop(); (droga.at(-1) || radio)(); }
function poczatek() { w.radio = ''; w.usuwanie = w.zgodnosc = false; w.sposob = ''; w.haslo = ''; w.wtyczki = 'carplay'; w.mfi = w.aa = null; droga = []; idz(radio); }

/** "krok 2 z 5" dla ekranów, które prowadzą po kolei */
function etap() {
  const kolejne = w.radio === 'cic'
    ? w.usuwanie || w.zgodnosc ? [pendrive] : [...(WERSJE.cicAndroid ? [wyborCic] : []), przygotujCic, ...(zCarPlay() ? [kluczMfi] : []), ...(zAndroidem() ? [certyfikatAa] : []), pendrive]
    : w.usuwanie ? [sposobUsuwania, w.sposob === 'pendrive' ? pendrive : haslo]
      : [przygotujNbt, sposobWgrania, wyglad, w.sposob === 'pendrive' ? pendrive : haslo];
  const nr = kolejne.indexOf(droga.at(-1));
  return nr < 0 ? '' : ` &nbsp;·&nbsp; ${T('krok', 'step')} ${nr + 1} ${T('z', 'of')} ${kolejne.length + 2}`;      // + praca i auto
}

// ------------------------------------------------------------------------------------------------- program
async function api(sciezka, dane) {
  if (KLUCZ === null) return Symulator.api(sciezka, dane);
  const odp = await fetch('/api/' + sciezka, { headers: { 'X-Klucz': KLUCZ }, ...(dane && { method: 'POST', body: JSON.stringify({ jezyk, ...dane }) }) });
  const json = await odp.json();
  if (!odp.ok) throw Error(json.blad || T('Błąd programu', 'Program error'));
  return json;
}

// ------------------------------------------------------------------------------------------------- wybór radia
function radio() {
  pokaz(`<h1>${T('Które radio masz w aucie?', 'Which head unit is in your car?')}</h1>
    <p>${T('Liczy się radio, nie model auta. Pliki do jednego nie pasują do drugiego.', 'The head unit matters, not the car model. Files for one do not fit the other.')}</p>
    <div class="kafle">
      ${kafel('cic', ik('cic', 'niebieski'), 'CIC High', T('np. E90, szeroki ekran 8,8 cala', 'e.g. E90, wide 8.8" screen'))}
      ${kafel('nbt', ik('nbt', 'zielony'), 'NBT', T('np. F30, iDrive 4', 'e.g. F30, iDrive 4'))}
      ${kafel('niewiem', ik('pytanie', 'stal'), T('Nie wiem', 'Not sure'), T('Pokażę, jak sprawdzić', 'I will show you how to check'))}
    </div>
    <p class="ramka">${T('Zła instalacja może unieruchomić radio. Robisz to na własne ryzyko.', 'A failed install can leave the head unit unusable. You do this at your own risk.')}</p>`,
    {
      cic: () => { w.radio = 'cic'; idz(menuCic); },
      nbt: () => { w.radio = 'nbt'; idz(menuNbt); },
      niewiem: () => idz(nieWiem),
    });
}

function nieWiem() {
  pokaz(`<h1>${T('Jak rozpoznać radio', 'How to tell the head unit')}</h1>
    <table>
      <tr><th></th><th>CIC High</th><th>NBT</th></tr>
      <tr><th>${T('Wygląd', 'Look')}</th><td>${T('iDrive 3, szeroki ekran 8,8 cala, nawigacja Professional (opcja 609)', 'iDrive 3, wide 8.8" screen, Navigation Professional (option 609)')}</td><td>iDrive 4</td></tr>
      <tr><th>${T('Sprawdzenie', 'Check')}</th><td>${T('Menu > Nawigacja: wersja nie zaczyna się od NBT', 'Menu > Navigation: the version does not start with NBT')}</td><td>${T('Menu > Nawigacja > OPTION > Wersja systemu nawigacji: ostatni wiersz zaczyna się od NBT_', 'Menu > Navigation > OPTION > Navigation system version: the last line starts with NBT_')}</td></tr>
      <tr><th>${T('Nie pasuje do', 'Does not fit')}</th><td>${T('CIC Mid / Business (mały ekran)', 'CIC Mid / Business (small screen)')}</td><td>NBT EVO, EntryNav</td></tr>
    </table>
    <p class="ostrz">${T('Dalej nie wiesz? Nic nie wgrywaj, najpierw zapytaj.', 'Still not sure? Do not install anything, ask first.')}</p>
    <p>Instagram: <b>@Skupek02</b></p>
    <div class="przyciski">${wroc()}</div>`);
}

// ------------------------------------------------------------------------------------------------- CIC High
function menuCic() {
  w.usuwanie = w.zgodnosc = false;
  pokaz(`<h1>${T('CIC High: wybierz czynność', 'CIC High: choose an action')}</h1>
    <p>${T('Nagram pendrive, a potem poprowadzę Cię krok po kroku w aucie.', 'I will write a USB stick, then guide you step by step in the car.')}<br>CIC Play ${WERSJE.cic}</p>
    <div class="kafle">
      ${kafel('zgodnosc', ik('lupa', 'niebieski'), T('Sprawdź zgodność radia', 'Check compatibility'), T('sam odczyt, bez instalacji', 'read only, nothing is installed'))}
      ${kafel('wgraj', ik('wgraj', 'zielony'), T('Zainstaluj lub zaktualizuj', 'Install or update'), T('około 25 minut razem z autem', 'about 25 minutes including the car'))}
      ${kafel('usun', ik('usun', 'czerwony'), WERSJE.cicAndroid ? T('Usuń z radia', 'Remove from the head unit') : T('Usuń CarPlay', 'Remove CarPlay'), T('ten sam pendrive, inny wybór w aucie', 'the same stick, a different choice in the car'))}
    </div><div class="przyciski">${wroc()}</div>`,
    { zgodnosc: () => idz(zgodnoscCic), wgraj: () => idz(WERSJE.cicAndroid ? wyborCic : przygotujCic), usun: () => { w.usuwanie = true; if (WERSJE.cicAndroid) w.wtyczki = 'oba'; idz(pendrive); } });
}

// ------------------------------------------------------------------------------------------------- zgodność radia
function zgodnoscCic() {
  w.zgodnosc = false;
  pokaz(`<h1>${T('Zgodność radia CIC High', 'CIC High compatibility')}</h1>
    <p>${T('Pendrive diagnostyczny odczytuje wersję oprogramowania radia i zapisuje wynik. Niczego nie instaluje i nie zmienia w radiu.', 'The diagnostic stick reads the head unit software version and saves the result. It installs nothing and changes nothing in the head unit.')}</p>
    <div class="kafle">
      ${kafel('nagraj', ik('usb', 'niebieski'), T('Przygotuj pendrive diagnostyczny', 'Prepare the diagnostic stick'), T('krok 1, przed pójściem do auta', 'step 1, before going to the car'))}
      ${kafel('odczytaj', ik('lupa', 'zielony'), T('Odczytaj wynik', 'Read the result'), T('krok 2, po sprawdzeniu w aucie', 'step 2, after the check in the car'))}
    </div><div class="przyciski">${wroc()}</div>`,
    { nagraj: () => { w.zgodnosc = true; idz(pendrive); }, odczytaj: () => idz(wynikCic) });
}

/** Czeka na pendrive z zapisanym wynikiem i pokazuje go od razu po włożeniu. */
function wynikCic() {
  let poprzednio = '';
  pokaz(`<h1>${T('Włóż pendrive z wynikiem', 'Plug in the stick with the result')}</h1>
    <p id="uwaga" class="ramka">${T('Szukam pendrive’a...', 'Looking for a USB stick...')}</p><div class="przyciski">${wroc()}</div>`);
  async function odswiez() {
    try {
      const dyski = await api('pendrivy'), slad = JSON.stringify(dyski);
      if (droga.at(-1) !== wynikCic || slad === poprzednio) return;
      poprzednio = slad;
      const z = dyski.find(d => d.zgodnosc)?.zgodnosc;
      if (z) return pokazZgodnosc(z);
      if ($('uwaga')) $('uwaga').innerHTML = dyski.length
        ? T('Na tym pendrivie nie ma wyniku. Włóż go do portu USB w schowku auta i poczekaj na ekran „Zgodność radia”.', 'There is no result on this stick. Plug it into the USB port in the glovebox and wait for the “Zgodność radia” screen.')
        : T('Wynik pojawi się automatycznie po włożeniu pendrive’a do komputera.', 'The result appears automatically when the stick is plugged into the computer.');
    } catch (e) { if (droga.at(-1) === wynikCic && $('uwaga')) $('uwaga').textContent = e.message; }
  }
  function pokazZgodnosc(z) {
    clearInterval(tykanie);
    const pelny = z.koniec === 'tak', stan = pelny ? z.carplay : 'nieustalone';
    const [tytul, obraz, kolor] = {
      zgodne: [T('Radio zgodne', 'Compatible'), 'ok', 'zielony'],
      zalecana: [T('Radio zgodne, zalecana aktualizacja', 'Compatible, update recommended'), 'ok', 'pomarancz'],
      niezgodne: [T('Radio niezgodne', 'Not compatible'), 'zle', 'czerwony'],
    }[stan] || [T('Nie ustalono zgodności', 'Compatibility not determined'), 'pytanie', 'stal'];
    const powod = {
      wersja: T('Ta wersja oprogramowania radia nie jest obsługiwana. Instalator nie wgra CarPlay ani Android Auto.', 'This head unit software version is not supported. The installer will not install CarPlay or Android Auto.'),
      aktualizacja: T('Oprogramowanie radia jest zbyt stare i nie obsługuje dodatkowych wtyczek. Wymagana jest aktualizacja oprogramowania BMW.', 'The head unit software is too old and cannot load plug-ins. A BMW software update is required.'),
      dsp: T('Ta wersja układu obrazu (DSP) nie jest obsługiwana.', 'This version of the video processor (DSP) firmware is not supported.'),
    }[z.powod];
    const opis = stan === 'zgodne' ? T('Oprogramowanie radia jest na liście obsługiwanych wersji.', 'The head unit software is on the list of supported versions.')
      : stan === 'zalecana' ? T('Instalacja jest możliwa. To oprogramowanie ma starszą obsługę USB: po zawieszeniu połączenia z telefonem może być konieczny restart radia. Zalecana wersja: B1107 lub nowsza.', 'Installation is possible. This software has an older USB driver: if the phone connection hangs, the head unit may need a restart. Recommended version: B1107 or newer.')
        : stan === 'niezgodne' ? powod : T('Radio nie zapisało pełnego wyniku. Zrestartuj radio i powtórz sprawdzenie.', 'The head unit did not save a complete result. Restart it and repeat the check.');
    const ocena = x => ({ zgodne: T('zgodne', 'compatible'), zalecana: T('zgodne, zalecana aktualizacja', 'compatible, update recommended'), niezgodne: T('niezgodne', 'not compatible') })[x] || T('nie ustalono', 'not determined');
    const kod = { tak: T('REMOTE_HMI aktywne', 'REMOTE_HMI active'), nie: T('<b>wymagane:</b> REMOTE_HMI = aktiv', '<b>required:</b> REMOTE_HMI = aktiv') }[z.remote_hmi] || T('nie odczytano REMOTE_HMI', 'REMOTE_HMI not read');
    const malo = +z.dysk_kb > 0 && +z.dysk_kb < 15000 || +z.flash_kb > 0 && +z.flash_kb < 64;
    const wiersz = (a, b) => `<tr><th>${a}</th><td>${b}</td></tr>`, moze = stan === 'zgodne' || stan === 'zalecana';
    pokaz(`${ik(obraz, kolor)}<h1>${tytul}</h1><p>${opis}</p>
      <table>
        ${wiersz('CarPlay', ocena(stan))}${WERSJE.cicAndroid ? wiersz('Android Auto', ocena(pelny ? z.android : '')) : ''}
        ${wiersz(T('Kodowanie', 'Coding'), pelny ? kod : '–')}
        ${wiersz(T('Oprogramowanie', 'Software'), esc(z.build || z.profil || '–'))}
        ${wiersz('DSP', esc({ nieznany: T('nieznany', 'unknown'), blad: T('nie odczytano', 'not read') }[z.dsp] || z.dsp || '–'))}
        ${malo ? wiersz(T('Wolne miejsce', 'Free space'), T('może nie wystarczyć do instalacji', 'may not be enough for the installation')) : ''}
      </table>
      ${moze ? `<p>${T('Do mikrofonu i Siri potrzebne jest też kodowanie SVS = aktiv. Tego ustawienia ten test nie sprawdza.', 'The microphone and Siri also need the coding SVS = aktiv. This check does not cover it.')}</p>` : ''}
      <div class="przyciski">${wroc()}${moze ? przycisk('dalej', T('Przejdź do instalacji', 'Continue to installation'), 'g') : przycisk('poczatek', T('Początek', 'Start over'), 'g')}</div>`,
      { dalej: () => { droga = [radio, menuCic]; idz(WERSJE.cicAndroid ? wyborCic : przygotujCic); } });
  }
  odswiez();
  tykanie = setInterval(odswiez, 3000);
}

// Raporty właścicieli z docs/COMPATIBILITY.md projektu nbt-aacp, wydanie 2026.12.30.210.
const NBT_ZGODNE = 'O16255A N16094A M16044A M15392A L15325B L15184A L15181A K15072A L14472A I14472A I14375A I14275A L14275A H14202A H14174A H14163B G14024I B13322A B13222A B13185A ALB095 ALB1166 N135675'.split(' ');
/** Ocena wersji przepisanej z ekranu radia: zgodne, prawdopodobne, ograniczone, niezgodne albo ''. */
function ocenaNbt(tekst) {
  const t = tekst.toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (/EVO|^CIC|ENTRYNAV/.test(t)) return 'niezgodne';
  const wersja = t.replace(/^NBT/, '');
  if (NBT_ZGODNE.includes(wersja)) return 'zgodne';
  const rok = +(/^[A-Z](\d\d)\d{3}[A-Z]$/.exec(wersja)?.[1] || 0);
  return rok === 12 ? 'ograniczone' : rok >= 13 && rok <= 16 ? 'prawdopodobne' : '';
}

function zgodnoscNbt() {
  pokaz(`<h1>${T('Zgodność radia NBT', 'NBT compatibility')}</h1>
    ${lista([
      T('W aucie otwórz <b>Menu > Nawigacja</b> i wciśnij <b>OPTION</b>.', 'In the car open <b>Menu > Navigation</b> and press <b>OPTION</b>.'),
      T('Wybierz <b>Wersja systemu nawigacji</b>.', 'Choose <b>Navigation system version</b>.'),
      T('Przepisz ostatni wiersz, np. <b>NBT_I14472A</b>.', 'Type in the last line, e.g. <b>NBT_I14472A</b>.'),
    ])}
    <form><label>${T('Wersja oprogramowania radia', 'Head unit software version')}<input id="wersja" autocomplete="off" spellcheck="false" maxlength="40" placeholder="NBT_I14472A" required></label>
    <div class="przyciski">${wroc()}<button class="p g">${T('Sprawdź', 'Check')}</button></div></form>
    <p id="uwaga" class="ostrz"></p>`);
  $('wersja').focus();
  E.querySelector('form').onsubmit = e => {
    e.preventDefault();
    const wersja = $('wersja').value.trim(), ocena = ocenaNbt(wersja);
    if (!ocena) return $('uwaga').textContent = T('Nie rozpoznano tej wersji. Sprawdź, czy jest przepisana dokładnie. Prawidłowa zaczyna się od NBT_.', 'This version was not recognised. Check that it is typed exactly. A valid one starts with NBT_.');
    idz(() => wynikNbt(wersja, ocena));
  };
}

function wynikNbt(wersja, ocena) {
  const [tytul, obraz, kolor, opis] = {
    zgodne: [T('Radio zgodne', 'Compatible'), 'ok', 'zielony', T('Ta wersja jest na liście wersji, na których właściciele potwierdzili działanie.', 'This version is on the list of versions that owners have confirmed to work.')],
    prawdopodobne: [T('Radio prawdopodobnie zgodne', 'Probably compatible'), 'ok', 'pomarancz', T('Inne wersje z lat 2013–2016 działają, ale dla tej nie ma jeszcze potwierdzenia.', 'Other versions from 2013–2016 work, but this one has not been confirmed yet.')],
    ograniczone: [T('Radio zgodne częściowo', 'Partly compatible'), 'zle', 'pomarancz', T('W oprogramowaniu z 2012 roku nie działa muzyka z telefonu. Zalecana jest aktualizacja oprogramowania BMW przed instalacją.', 'With software from 2012 music from the phone does not play. A BMW software update is recommended before installing.')],
    niezgodne: [T('Radio niezgodne', 'Not compatible'), 'zle', 'czerwony', T('Pliki do NBT nie pasują do CIC, NBT EVO ani EntryNav.', 'The NBT files do not fit CIC, NBT EVO or EntryNav.')],
  }[ocena], moze = ocena !== 'niezgodne';
  pokaz(`${ik(obraz, kolor)}<h1>${tytul}</h1><p class="ramka"><b>${esc(wersja)}</b><br>${opis}</p>
    ${moze ? `<p>${T('Wymagane kodowanie: REMOTE_HMI włączone w HU_NBT. Tego ustawienia nie widać w numerze wersji.', 'Required coding: REMOTE_HMI active in HU_NBT. The version number does not show this setting.')}</p>` : ''}
    <div class="przyciski">${wroc()}${moze ? przycisk('dalej', T('Przejdź do instalacji', 'Continue to installation'), 'g') : przycisk('poczatek', T('Początek', 'Start over'), 'g')}</div>`,
    { dalej: () => { droga = [radio, menuNbt]; idz(przygotujNbt); } });
}

const zCarPlay = () => w.wtyczki !== 'android', zAndroidem = () => w.wtyczki !== 'carplay';

function wyborCic() {
  const wybierz = co => () => { w.wtyczki = co; w.mfi = w.aa = null; idz(przygotujCic); };
  pokaz(`<h1>${T('Jaki masz telefon?', 'Which phone do you have?')}</h1>
    <div class="kafle">
      ${kafel('carplay', ik('telefon', 'niebieski'), 'iPhone', 'CarPlay')}
      ${kafel('android', ik('telefon', 'zielony'), 'Android', T('Android Auto, tylko po kablu', 'Android Auto, cable only'))}
      ${kafel('oba', ik('telefon', 'pomarancz'), T('Oba', 'Both'), T('obie wtyczki, działa jedna naraz', 'both plug-ins, one runs at a time'))}
    </div>
    <p>${T('Android Auto w CIC ma mikrofon i Asystenta Google (według autora).', 'Android Auto on the CIC has the microphone and Google Assistant (according to its author).')}</p>
    <div class="przyciski">${wroc()}</div>`,
    { carplay: wybierz('carplay'), android: wybierz('android'), oba: wybierz('oba') });
}

function przygotujCic() {
  pokaz(`<h1>${T('Przygotuj', 'Get ready')}</h1>
    ${lista([
      T('<b>Pendrive</b>, najlepiej do 32 GB.', '<b>A USB stick</b>, 32 GB or smaller works best.'),
      T('<b>Zakodowane radio:</b> <code>REMOTE_HMI = aktiv</code> i <code>SVS = aktiv</code> (BimmerCode, NCS Expert). Bez tego nic się nie pokaże w menu.', '<b>A coded head unit:</b> <code>REMOTE_HMI = aktiv</code> and <code>SVS = aktiv</code> (BimmerCode, NCS Expert). Without it nothing appears in the menu.'),
      T('<b>Krótki, dobry kabel USB</b> do telefonu.', '<b>A short, good USB cable</b> for the phone.'),
      ...(zCarPlay() ? [T('Do CarPlay bez kabla: karta USB <b>TP-Link Archer T2UB Nano</b> (z literą „B”). Możesz ją dodać później.', 'For wireless CarPlay: the <b>TP-Link Archer T2UB Nano</b> USB adapter (with the "B"). You can add it later.')] : []),
    ])}
    <div class="przyciski">${wroc()}${przycisk('dalej', T('Mam to, dalej', 'I have it, next'), 'g')}</div>`,
    { dalej: () => idz(zCarPlay() ? kluczMfi : certyfikatAa) });
}
const poKluczuMfi = () => idz(zAndroidem() ? certyfikatAa : pendrive);

// Link wyświetlany w oknach klucza MFi (CarPlay) i certyfikatu Android Auto.
const LINK_KLUCZE = 'https://drive.google.com/drive/folders/1INfVv1GQH0LYqVtYlRYa1vlfdWi_q39P?usp=drive_link';
const blokLinku = (link = LINK_KLUCZE) => link
  ? `<p class="ramka">${T('Więcej informacji:', 'More information:')} <a href="${esc(link)}" target="_blank" rel="noopener noreferrer" data-link="${esc(link)}">${esc(link)}</a></p>`
  : '';

function kluczMfi() {
  if (WERSJE.cicKluczMfi) {
    pokaz(`<h1>${T('Klucz MFi do CarPlay', 'MFi key for CarPlay')}</h1>
      <p>${T('CIC potrzebuje klucza MFi. Domyślny jest już w programie — możesz też wskazać własne pliki.', 'The CIC needs an MFi key. A default one is built in — you can also choose your own files.')}</p>
      <div class="kafle">
        ${kafel('domyslny', ik('ok', 'zielony'), T('Wbudowany (domyślny)', 'Built-in (default)'), T('nagra gotowy klucz na pendrive', 'writes the built-in key to the stick'))}
        ${kafel('wlasne', ik('klucz', 'pomarancz'), T('Własne pliki', 'My own files'), T('wskażesz certificate.p7b i identity.pk8', 'choose certificate.p7b and identity.pk8'))}
        ${kafel('pomin', ik('ok', 'stal'), T('Już jest w radiu', 'Already in head unit'), T('pomiń, CarPlay już tu działał', 'skip, CarPlay has worked here'))}
      </div>${blokLinku()}<div class="przyciski">${wroc()}</div>`,
      { domyslny: () => { w.mfi = { mfiDomyslne: true }; poKluczuMfi(); }, wlasne: () => idz(plikiMfi), pomin: () => { w.mfi = null; poKluczuMfi(); } });
    return;
  }
  pokaz(`<h1>${T('Czy CarPlay już działał w tym radiu?', 'Has CarPlay worked in this head unit before?')}</h1>
    <p>${T('CIC potrzebuje klucza MFi. Wgrywa się go raz i zostaje w radiu.', 'The CIC needs an MFi key. It is installed once and stays in the head unit.')}</p>
    <div class="kafle">
      ${kafel('tak', ik('ok', 'zielony'), T('Tak, działał', 'Yes, it has'), T('klucz już jest w radiu', 'the key is already there'))}
      ${kafel('nie', ik('klucz', 'pomarancz'), T('Nie, to pierwszy raz', 'No, first time'), T('wskażesz swoje dwa pliki', 'you will pick your two files'))}
    </div>${blokLinku()}<div class="przyciski">${wroc()}</div>`,
    { tak: () => { w.mfi = null; poKluczuMfi(); }, nie: () => idz(plikiMfi) });
}

function certyfikatAa() {
  if (WERSJE.cicKluczAa) {
    pokaz(`<h1>${T('Certyfikat do Android Auto', 'Android Auto certificate')}</h1>
      <p>${T('CIC potrzebuje certyfikatu Android Auto. Domyślny jest już w programie — możesz też wskazać własne pliki.', 'The CIC needs an Android Auto certificate. A default one is built in — you can also choose your own files.')}</p>
      <div class="kafle">
        ${kafel('domyslny', ik('ok', 'zielony'), T('Wbudowany (domyślny)', 'Built-in (default)'), T('nagra gotowy certyfikat na pendrive', 'writes the built-in certificate to the stick'))}
        ${kafel('wlasne', ik('klucz', 'pomarancz'), T('Własne pliki', 'My own files'), T('wskażesz AAHU.CRT i AAHU.KEY', 'choose AAHU.CRT and AAHU.KEY'))}
        ${kafel('pomin', ik('ok', 'stal'), T('Już jest w radiu', 'Already in head unit'), T('pomiń, Android Auto już tu działał', 'skip, Android Auto has worked here'))}
      </div>${blokLinku()}<div class="przyciski">${wroc()}</div>`,
      { domyslny: () => { w.aa = { aaDomyslne: true }; idz(pendrive); }, wlasne: () => idz(plikiAa), pomin: () => { w.aa = null; idz(pendrive); } });
    return;
  }
  pokaz(`<h1>${T('Czy Android Auto już działał w tym radiu?', 'Has Android Auto worked in this head unit before?')}</h1>
    <p>${T('CIC potrzebuje certyfikatu Android Auto. Wgrywa się go raz i zostaje w radiu.', 'The CIC needs an Android Auto certificate. It is installed once and stays in the head unit.')}</p>
    <div class="kafle">
      ${kafel('tak', ik('ok', 'zielony'), T('Tak, działał', 'Yes, it has'), T('certyfikat już jest w radiu', 'the certificate is already there'))}
      ${kafel('nie', ik('klucz', 'pomarancz'), T('Nie, to pierwszy raz', 'No, first time'), T('wskażesz swoje dwa pliki', 'you will pick your two files'))}
    </div>${blokLinku()}<div class="przyciski">${wroc()}</div>`,
    { tak: () => { w.aa = null; idz(pendrive); }, nie: () => idz(plikiAa) });
}

const wBase64 = plik => new Promise((ok, zle) => {
  const c = new FileReader();
  c.onload = () => ok(c.result.split(',')[1] || '');
  c.onerror = zle;
  c.readAsDataURL(plik);
});

/** Wybór własnego certyfikatu i klucza. Bez obu plików nie da się przejść dalej. */
function dwaPliki(tytul, nazwy, koncowki, brak, gotowe, maDomyslny = false, link = LINK_KLUCZE) {
  const brakOpis = maDomyslny
    ? T('Możesz wrócić i wybrać wbudowany domyślny zestaw.', 'You can go back and choose the built-in default set.')
    : `${T('Nie ma ich w programie i nie mogę ich dać.', 'They are not in the program and I cannot provide them.')} ${brak}`;
  pokaz(`<h1>${tytul}</h1>
    <p>${T('Trafią tylko na pendrive. Program nigdzie ich nie wysyła.', 'They only go to the USB stick. The program does not send them anywhere.')}</p>
    <form>
      <label>${nazwy[0]}<input id="cert" type="file" accept="${koncowki[0]}"></label>
      <label>${nazwy[1]}<input id="klucz" type="file" accept="${koncowki[1]}"></label>
      <div class="przyciski">${wroc()}<button class="p g">${T('Dalej', 'Next')}</button></div>
    </form><p id="uwaga" class="ostrz"></p>
    ${blokLinku(link)}
    <details><summary>${T('Nie mam tych plików', 'I do not have these files')}</summary><p>${brakOpis}</p></details>`);
  E.querySelector('form').onsubmit = async e => {
    e.preventDefault();
    const cert = $('cert').files[0], klucz = $('klucz').files[0];
    if (!cert || !klucz) return $('uwaga').textContent = T('Wybierz oba pliki.', 'Choose both files.');
    if (cert.size > 65536 || klucz.size > 65536) return $('uwaga').textContent = T('Te pliki są za duże. Sprawdź, czy wybrałeś dobre.', 'These files are too large. Check that you chose the right ones.');
    gotowe(await wBase64(cert), await wBase64(klucz));
  };
}

function plikiAa() {
  dwaPliki(T('Wskaż pliki do Android Auto', 'Choose the Android Auto files'), [T('Certyfikat (AAHU.CRT)', 'Certificate (AAHU.CRT)'), T('Klucz (AAHU.KEY)', 'Key (AAHU.KEY)')], ['.crt,.pem', '.key,.pem'],
    T('Bez nich telefon z Androidem nie połączy się z radiem CIC.', 'Without them an Android phone does not connect to the CIC.'),
    (aaCertyfikat, aaKlucz) => { w.aa = { aaCertyfikat, aaKlucz }; idz(pendrive); }, !!WERSJE.cicKluczAa);
}

function plikiMfi() {
  dwaPliki(T('Wskaż pliki klucza MFi', 'Choose the MFi key files'), ['certificate.p7b', 'identity.pk8'], ['.p7b', '.pk8'],
    T('Bez nich CarPlay się wgra, ale nie połączy z telefonem.', 'Without them CarPlay installs but does not connect to the phone.'),
    (mfiCertyfikat, mfiKlucz) => { w.mfi = { mfiCertyfikat, mfiKlucz }; poKluczuMfi(); }, !!WERSJE.cicKluczMfi);
}

// ------------------------------------------------------------------------------------------------- NBT
function menuNbt() {
  w.usuwanie = false;
  pokaz(`<h1>${T('NBT: wybierz czynność', 'NBT: choose an action')}</h1>
    <p>${T('Silnik', 'Engine')} nbt-aacp ${WERSJE.nbt}, <b>${T('wersja testowa autorów', 'the authors’ test version')}</b></p>
    <div class="kafle">
      ${kafel('zgodnosc', ik('lupa', 'niebieski'), T('Sprawdź zgodność radia', 'Check compatibility'), T('na podstawie wersji oprogramowania', 'by software version'))}
      ${kafel('wgraj', ik('wgraj', 'zielony'), T('Zainstaluj lub zaktualizuj', 'Install or update'), T('CarPlay i Android Auto', 'CarPlay and Android Auto'))}
      ${kafel('serwis', ik('serwis', 'pomarancz'), T('Serwis', 'Service'), T('wersja w radiu, logi, restart', 'version, logs, restart'))}
      ${kafel('usun', ik('usun', 'czerwony'), T('Usuń CarPlay', 'Remove CarPlay'), T('najpierw sprawdzę, czy to bezpieczne', 'I will check first if it is safe'))}
    </div><div class="przyciski">${wroc()}</div>`,
    { zgodnosc: () => idz(zgodnoscNbt), wgraj: () => idz(przygotujNbt), serwis: () => idz(serwis), usun: () => { w.usuwanie = true; idz(sposobUsuwania); } });
}

function przygotujNbt() {
  pokaz(`<h1>${T('Przygotuj', 'Get ready')}</h1>
    ${lista([
      T('<b>Zakodowane radio:</b> <code>REMOTE_HMI</code> włączone w HU_NBT. <code>TERMINAL_UI</code> zostaw bez zmian, bo w kilku autach jego włączenie wygasiło ekran.', '<b>A coded head unit:</b> <code>REMOTE_HMI</code> active in HU_NBT. Leave <code>TERMINAL_UI</code> as it is: switching it on turned the screen black in several cars.'),
      T('<b>Prostownik</b> na akumulator. Zanik prądu podczas wgrywania może uszkodzić radio.', '<b>A battery charger.</b> Losing power during the install can damage the head unit.'),
      T('<b>Pendrive</b>. Kabel ENET tylko wtedy, gdy masz już hasło do swojego radia.', '<b>A USB stick</b>. An ENET cable only if you already have the password of your head unit.'),
      T('<b>iPhone albo telefon z Androidem</b> i dobry kabel USB. W NBT jedno wgranie obsługuje oba.', '<b>An iPhone or an Android phone</b> and a good USB cable. On the NBT one install covers both.'),
      T('Bez kabla: karta USB <b>TP-Link Archer T3U Nano</b> albo <b>T2U Nano</b> (bez „B”). Możesz ją dodać później.', 'For wireless: the <b>TP-Link Archer T3U Nano</b> or <b>T2U Nano</b> USB adapter (without the "B"). You can add it later.'),
    ])}
    <div class="przyciski">${wroc()}${przycisk('dalej', T('Mam to, dalej', 'I have it, next'), 'g')}</div>`,
    { dalej: () => idz(sposobWgrania) });
}

const wybierzSposob = (sposob, dalej) => () => { w.sposob = sposob; idz(dalej); };

function sposobWgrania() {
  pokaz(`<h1>${T('Jak wgrywamy?', 'How shall we install it?')}</h1>
    <div class="kafle">
      ${kafel('pendrive', ik('usb', 'zielony'), T('Pendrive’em', 'USB stick'), T('zalecane: bez hasła i bez komputera w aucie', 'recommended: no password, no computer in the car'))}
      ${kafel('kabel', ik('kabel', 'stal'), T('Kablem ENET', 'ENET cable'), T('tylko gdy masz hasło do swojego radia', 'only if you have the password of your head unit'))}
    </div>
    <p>${T('Nie znasz hasła albo nie wiesz, o co chodzi? Wybierz pendrive. Kabel jest dla osób, które mają już odblokowany dostęp SSH do swojego radia.', 'No password, or not sure what this is? Choose the USB stick. The cable is for people who already have SSH access to their own head unit.')}</p>
    <div class="przyciski">${wroc()}</div>`,
    { kabel: wybierzSposob('kabel', wyglad), pendrive: wybierzSposob('pendrive', wyglad) });
}

function sposobUsuwania() {
  pokaz(`<h1>${T('Usunąć CarPlay z NBT?', 'Remove CarPlay from the NBT?')}</h1>
    <p>${T('Znikną obie wersje, ustawienia i zapamiętane telefony. Przez kabel najpierw sprawdzę, czy to nie zamknie dostępu do radia (port 31). Pendrive tego nie sprawdzi.', 'Both versions, the settings and the remembered phones will be removed. Over the cable I first check that this does not close access to the head unit (port 31). A USB stick cannot check that.')}</p>
    <div class="kafle">
      ${kafel('kabel', ik('kabel', 'czerwony'), T('Usuń przez kabel', 'Remove over cable'), T('zalecane, gdy masz hasło do radia', 'recommended if you have the head unit password'))}
      ${kafel('pendrive', ik('usb', 'czerwony'), T('Usuń pendrive’em', 'Remove with a USB stick'), T('bez hasła', 'no password'))}
    </div><div class="przyciski">${wroc()}</div>`,
    { kabel: wybierzSposob('kabel', haslo), pendrive: wybierzSposob('pendrive', pendrive) });
}

function wyglad() {
  if (!w.teksty) w.teksty = T('polskie', 'oryginalne');
  const teksty = (id, nazwa, opis) => kafel(id, ik('logi', id === 'oryginalne' ? 'stal' : 'niebieski'), nazwa, opis, w.teksty === id);
  const ikona = (nr, opis) => kafel('ikona' + nr, `<span class="ik"><img src="${IKONY[nr]}" alt=""></span>`, opis, '', w.ikona === nr);
  const ustaw = (co, na) => () => { w[co] = na; wyglad(); E.querySelector(`[data-id="${co === 'ikona' ? 'ikona' + na : na}"]`).focus(); };
  pokaz(`<h1>${T('Teksty w menu radia', 'Texts in the head unit menu')}</h1>
    <div class="kafle male">
      ${teksty('polskie', T('Polskie', 'Polish'), 'ą, ę, ł')}
      ${teksty('bez-ogonkow', T('Polskie bez ogonków', 'Polish, plain letters'), T('gdy ą, ę, ł się psują', 'if ą, ę, ł look broken'))}
      ${teksty('oryginalne', T('Angielskie', 'English'), T('oryginalne', 'original'))}
    </div>
    <h1>${T('Ikona auta w CarPlay', 'Car icon in CarPlay')}</h1>
    <div class="kafle male">${ikona('1', T('Kierownica', 'Steering wheel'))}${ikona('2', T('Napis NBT', 'NBT sign'))}${ikona('3', T('Droga', 'Road'))}</div>
    <div class="przyciski">${wroc()}${przycisk('dalej', T('Dalej', 'Next'), 'g')}</div>`,
    {
      polskie: ustaw('teksty', 'polskie'), 'bez-ogonkow': ustaw('teksty', 'bez-ogonkow'), oryginalne: ustaw('teksty', 'oryginalne'),
      ikona1: ustaw('ikona', '1'), ikona2: ustaw('ikona', '2'), ikona3: ustaw('ikona', '3'),
      dalej: () => idz(w.sposob === 'kabel' ? haslo : pendrive),
    });
}

function serwis() {
  const pytaj = akcja => () => { w.akcjaSerwisu = akcja; idz(haslo); };
  pokaz(`<h1>${T('Serwis NBT', 'NBT service')}</h1>
    <div class="kafle">
      ${kafel('wersja', ik('serwis', 'niebieski'), T('Sprawdź wersję', 'Check the version'), T('nic nie zmienia', 'changes nothing'))}
      ${kafel('logi', ik('logi', 'stal'), T('Zapisz logi', 'Save logs'), T('plik ZIP na pulpicie', 'a ZIP file on the desktop'))}
      ${kafel('restart', ik('restart', 'pomarancz'), T('Uruchom radio ponownie', 'Restart the head unit'))}
    </div><p>${T('Te trzy rzeczy działają tylko przez kabel ENET i wymagają hasła do radia. Do samego wgrania CarPlay nie są potrzebne.', 'These three work only over the ENET cable and need the head unit password. You do not need them to install CarPlay.')}</p>
    <div class="przyciski">${wroc()}</div>`,
    { wersja: pytaj('nbt-sprawdz'), logi: pytaj('nbt-logi'), restart: pytaj('nbt-restart') });
}

function haslo() {
  const zSerwisu = droga.at(-2) === serwis;
  const akcja = zSerwisu ? w.akcjaSerwisu : w.usuwanie ? 'nbt-usun' : 'nbt-wgraj';
  pokaz(`<h1>${T('Podłącz kabel ENET', 'Connect the ENET cable')}</h1>
    ${lista([
      ...(zSerwisu ? [] : [T('Podepnij <b>prostownik</b> do akumulatora.', 'Connect the <b>charger</b> to the battery.')]),
      T('Włącz <b>zapłon</b> i poczekaj, aż radio wstanie.', 'Turn the <b>ignition</b> on and wait until the head unit has started.'),
      T('Połącz komputer z gniazdem <b>OBD</b> kablem ENET.', 'Connect the computer to the <b>OBD</b> socket with the ENET cable.'),
    ])}
    <form>
      <label>${T('Hasło root do radia', 'Head unit root password')}<input id="haslo" type="password" autocomplete="off" required></label>
      <p>${zSerwisu ? T('To hasło, które masz od odblokowania dostępu do swojego radia. Bez niego ta funkcja nie zadziała.', 'This is the password you got when access to your head unit was unlocked. Without it this function does not work.') : T('To hasło, które masz od odblokowania dostępu do swojego radia. Nie masz go? Użyj pendrive’a.', 'This is the password you got when access to your head unit was unlocked. No password? Use a USB stick.')}</p>
      <details><summary>${T('Adres radia', 'Head unit address')}</summary><label><input id="host" autocomplete="off" aria-label="IP"></label></details>
      <div class="przyciski">${wroc()}${zSerwisu ? '' : przycisk('bezHasla', T('Nie mam hasła', 'I have no password'))}<button class="p ${akcja === 'nbt-usun' ? 'r' : 'g'}">${akcja === 'nbt-usun' ? T('Usuń CarPlay', 'Remove CarPlay') : akcja === 'nbt-wgraj' ? T('Wgraj', 'Install') : 'Start'}</button></div>
    </form>${akcja === 'nbt-wgraj' ? `<p>${T('Zanim skasuję starą wersję, zapytam.', 'I will ask before I erase an old version.')}</p>` : ''}`,
    { bezHasla: () => { w.sposob = 'pendrive'; droga.pop(); idz(pendrive); } });
  $('haslo').value = w.haslo;
  $('host').value = w.host;
  $('haslo').focus();
  E.querySelector('form').onsubmit = e => {
    e.preventDefault();
    w.haslo = $('haslo').value;
    w.host = $('host').value.trim();
    zlec({ akcja, haslo: w.haslo, host: w.host, teksty: w.teksty, ikona: w.ikona });
  };
}

// ------------------------------------------------------------------------------------------------- pendrive
const gb = bajty => (bajty / 1e9).toFixed(bajty < 1e10 ? 1 : 0).replace('.', T(',', '.')) + ' GB';
const nazwaDysku = d => `${esc(d.nazwa || T('bez nazwy', 'no name'))} (${esc(d.cel)})`;

function pendrive() {
  let dyski = null, wybrany = null, poprzednio = '';
  const zlecenie = d => w.zgodnosc ? { akcja: 'cic-zgodnosc-pendrive', cel: d.cel } : ({ akcja: w.radio + '-pendrive', cel: d.cel, usuwanie: w.usuwanie, teksty: w.teksty, ikona: w.ikona, ...(w.radio === 'cic' && { wtyczki: w.wtyczki, ...(!w.usuwanie && { ...w.mfi, ...w.aa }) }) });

  function rysuj() {
    const d = wybrany;
    let opis = '';
    if (!dyski) opis = `<p>${T('Szukam pendrive’a...', 'Looking for a USB stick...')}</p>`;
    else if (!dyski.length) opis = `<p class="ramka">${T('Włóż pendrive do komputera. Pojawi się tu sam.', 'Plug the USB stick into the computer. It will show up here by itself.')}</p>`;
    else if (!d) opis = `<p>${T('Kliknij swój pendrive.', 'Click your USB stick.')}</p>`;
    else if (!d.fat32) opis = `<p class="ramka">${T(`Ten pendrive ma format <b>${esc(d.fs)}</b>, a radio czyta tylko <b>FAT32</b>. Trzeba go sformatować, a to kasuje całą zawartość.`, `This stick is <b>${esc(d.fs)}</b>, but the head unit reads only <b>FAT32</b>. It has to be formatted, which erases everything on it.`)}</p>`;
    else opis = `<p class="ramka">${d.ile ? T('Twoje pliki zostają. Stare pliki instalatora trafią do folderu STARE.', 'Your files stay. Old installer files go to a folder named STARE.') : T('Pendrive jest pusty i gotowy.', 'The stick is empty and ready.')}</p>`;
    // bez skasowanych danych, jeśli się da: formatowanie jest wtedy drugim, spokojnym przyciskiem
    const guziki = !d ? '' : d.fat32
      ? (d.ile ? przycisk('format', T('Wyczyść i nagraj', 'Erase and write')) : '') + przycisk('nagraj', T('Nagraj', 'Write'), 'g')
      : przycisk('format', T('Sformatuj i nagraj', 'Format and write'), 'g');
    pokaz(`<h1>${w.zgodnosc ? T('Pendrive diagnostyczny do CIC High', 'Diagnostic stick for CIC High') : w.usuwanie && w.radio === 'nbt' ? T('Pendrive do usunięcia CarPlay z NBT', 'USB stick that removes CarPlay from the NBT') : T(`Pendrive do ${w.radio === 'cic' ? 'CIC High' : 'NBT'}`, `USB stick for ${w.radio === 'cic' ? 'CIC High' : 'NBT'}`)}</h1>
      <div class="kafle">${(dyski || []).map((x, i) => kafel('dysk' + i, ik('usb', 'niebieski'), nazwaDysku(x), `${gb(x.rozmiar)} · ${esc(x.fs)}`, x.zgoda === d?.zgoda)).join('')}</div>
      ${opis}<div class="przyciski">${wroc()}${guziki}</div>`,
      {
        nagraj: () => zlec(zlecenie(d)),
        format: () => idz(() => potwierdzFormat(d, zlecenie(d))),
        ...Object.fromEntries((dyski || []).map((x, i) => ['dysk' + i, () => { wybrany = x; rysuj(); E.querySelector(`[data-id=dysk${i}]`).focus(); }])),
      });
    tykanie = setInterval(odswiez, 3000);
  }

  async function odswiez() {
    const ekran = droga.at(-1);
    try {
      const nowe = await api('pendrivy'), slad = JSON.stringify(nowe);
      if (droga.at(-1) !== ekran || ekran !== pendrive || slad === poprzednio) return;
      poprzednio = slad;
      dyski = nowe;
      wybrany = nowe.find(x => x.zgoda === wybrany?.zgoda) || (nowe.length === 1 ? nowe[0] : null);
      rysuj();
    } catch (e) {
      if (droga.at(-1) === pendrive) E.querySelector('p').textContent = e.message;
    }
  }
  rysuj();
  odswiez();
}

function potwierdzFormat(d, zlecenie) {
  pokaz(`${ik('zle', 'czerwony')}<h1>${T('Skasować wszystko z tego pendrive’a?', 'Erase everything on this USB stick?')}</h1>
    <p class="krok-auto"><b>${nazwaDysku(d)}</b>, ${gb(d.rozmiar)}</p>
    <p class="ramka">${d.ile ? `${T('Znikną', 'These will be gone')} (${d.ile}): ${d.pliki.map(esc).join(', ')}${d.ile > d.pliki.length ? '...' : ''}` : T('Nie widzę na nim plików.', 'I see no files on it.')}<br>${T('Tego nie da się cofnąć.', 'This cannot be undone.')}</p>
    <div class="przyciski">${wroc()}${przycisk('tak', T('Skasuj i nagraj', 'Erase and write'), 'r')}</div>
    ${navigator.userAgent.includes('Windows') ? `<p>${T('Windows zapyta o zgodę na zmiany. Kliknij Tak.', 'Windows will ask for permission to make changes. Click Yes.')}</p>` : ''}`,
    { tak: () => { droga.pop(); zlec({ ...zlecenie, formatuj: true, zgodaFormat: d.zgoda }); } });
  E.querySelector('[data-id=wroc]').focus();
}

// ------------------------------------------------------------------------------------------------- praca
const PRACA = () => ({
  'cic-pendrive': [T('Nagrywam pendrive do CIC', 'Writing the CIC stick'), 'usb', 'niebieski'],
  'cic-zgodnosc-pendrive': [T('Nagrywam pendrive diagnostyczny', 'Writing the diagnostic stick'), 'usb', 'niebieski'],
  'nbt-pendrive': [T('Nagrywam pendrive do NBT', 'Writing the NBT stick'), 'usb', 'niebieski'],
  'nbt-wgraj': [T('Wgrywam CarPlay do NBT', 'Installing CarPlay in the NBT'), 'wgraj', 'zielony'],
  'nbt-usun': [T('Usuwam CarPlay z NBT', 'Removing CarPlay from the NBT'), 'usun', 'pomarancz'],
  'nbt-sprawdz': [T('Sprawdzam radio', 'Checking the head unit'), 'serwis', 'niebieski'],
  'nbt-logi': [T('Zapisuję logi', 'Saving logs'), 'logi', 'stal'],
  'nbt-restart': [T('Uruchamiam radio ponownie', 'Restarting the head unit'), 'restart', 'pomarancz'],
});
const KROPKI = [[0, -13], [9, -9], [13, 0], [9, 9], [0, 13], [-9, 9], [-13, 0], [-9, -9]];
let zlecone = null, ruch = { nr: -1, czas: 0, polaczony: true, odpowiedz: 0 }, krokOd = 0, krokTeraz = '', obrot = 0, klatka = 0;

async function zlec(dane) {
  zlecone = dane;
  try {
    await api('start', dane);
  } catch (e) {
    return blad({ blad: e.message, log: [] });
  }
  const [tytul, rysunek, kolor] = PRACA()[dane.akcja], kabel = !dane.akcja.endsWith('pendrive');
  pokaz(`<div class="praca">${ik(rysunek, kolor)}<div><h1>${tytul}</h1><p id="krok"></p></div><span class="proc" id="proc"></span>
      <div class="pasek" id="pasek" role="progressbar" aria-valuemin="0" aria-valuemax="100"><i style="width:0;background:var(--${kolor === 'stal' ? 'niebieski' : kolor})"></i></div>
      <div class="kolko" id="kolko" aria-live="off"><svg viewBox="-17 -17 34 34" aria-hidden="true">${KROPKI.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3"/>`).join('')}</svg><span id="czas"></span></div></div>
    <p class="ostrz">${kabel ? T('Nie wyłączaj zapłonu i nie odłączaj kabla', 'Do not turn the ignition off or unplug the cable') : T('Nie wyjmuj pendrive’a', 'Do not take the USB stick out')}</p>
    ${przycisk('stop', T('Przerwij', 'Stop'))}
    <details><summary>${T('Szczegóły', 'Details')}</summary><pre id="log"></pre></details>`,
    { stop: () => api('przerwij', {}).catch(() => { }) });
  ruch = { nr: -1, czas: performance.now(), polaczony: true, odpowiedz: performance.now() };
  krokTeraz = '';
  cancelAnimationFrame(klatka);
  klatka = requestAnimationFrame(kolko);
  czytajStan();
}

/** Kółko obraca się tylko przez chwilę po prawdziwym ruchu danych. Gdy stoi, to naprawdę nic nie płynie. */
function kolko(teraz) {
  const k = $('kolko');
  if (!k) return;
  const cisza = teraz - ruch.czas, stoi = !ruch.polaczony || cisza > 8000;
  if (cisza < 1200 && ruch.polaczony) obrot = teraz / 100;
  [...k.querySelectorAll('circle')].forEach((c, i) => c.setAttribute('fill', stoi ? '#54586a' : ['#fff', '#b2b6c4', '#969aa8'][(Math.floor(obrot) - i) & 7] || '#54586a'));
  const s = Math.max(0, Math.floor((teraz - krokOd) / 1000));
  k.className = 'kolko' + (stoi ? ' stoi' : '');
  const tekst = !ruch.polaczony ? T('Program instalatora został zamknięty. Uruchom go jeszcze raz.', 'The installer program was closed. Start it again.')
    : stoi ? T(`Brak ruchu od ${Math.floor(cisza / 1000)} s.`, `No activity for ${Math.floor(cisza / 1000)} s.`)
      : T('Pracuje. Ten krok trwa ', 'Working. This step has taken ') + Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  if ($('czas').textContent !== tekst) $('czas').textContent = tekst;
  klatka = requestAnimationFrame(kolko);
}

async function czytajStan() {
  let s;
  try {
    s = await api('stan');
    ruch.polaczony = true;
    ruch.odpowiedz = performance.now();
  } catch {
    if (performance.now() - ruch.odpowiedz > 3000) ruch.polaczony = false;
    return setTimeout(czytajStan, 500);
  }
  if (!$('kolko')) return;
  if (s.stan === 'gotowe') return gotowe(s);
  if (s.stan === 'pytanie') return pytanie(s.wynik);
  if (s.stan !== 'praca') return blad(s);
  if (s.ruch !== ruch.nr) { ruch.nr = s.ruch; ruch.czas = performance.now() - s.cisza * 1000; }
  if (s.krok !== krokTeraz) { krokTeraz = s.krok; krokOd = performance.now(); }
  $('krok').textContent = s.krok;
  $('proc').textContent = s.liczony ? s.procent + '%' : '';
  $('pasek').firstElementChild.style.width = (s.liczony ? s.procent : 0) + '%';
  $('pasek').setAttribute('aria-valuenow', s.procent);
  $('log').textContent = s.log.join('\n');
  E.querySelector('[data-id=stop]').disabled = s.zaPozno;
  setTimeout(czytajStan, 250);
}

function pytanie(p) {
  if (p.zgoda === 'port') pokaz(`${ik('zle', 'pomarancz')}<h1>${T('To może zamknąć dostęp przez kabel', 'This may close the cable access')}</h1>
      <p>${T('Jeśli w radiu działa wersja 154 lub starsza, usuwanie pendrive’em może zamknąć port 31. Bezpieczniej: wgraj CarPlay z tego programu, uruchom radio ponownie i dopiero wtedy usuń.', 'If version 154 or older is running, removing with a USB stick may close port 31. Safer: install CarPlay from this program, restart the head unit and only then remove it.')}</p>
      <div class="przyciski">${przycisk('nie', T('Wróć, nic nie zmieniaj', 'Go back, change nothing'))}${przycisk('tak', T('Nagraj mimo to', 'Write it anyway'), 'r')}</div>`, akcje());
  else pokaz(`${ik('zle', 'pomarancz')}<h1>${T('Ta wersja zniknie z radia', 'This version will be erased')}</h1>
      <p class="ramka">${T('Zniknie', 'Erased')}: <b>${esc(p.zniknie)}</b> (slot ${esc(p.slot).toUpperCase()})<br>${p.zostaje ? `${T('Zostanie jako zapas', 'Kept as a fallback')}: <b>${esc(p.zapas)}</b> (slot ${esc(p.zostaje).toUpperCase()})` : `<b>${T('Nie zostanie żadna działająca wersja zapasowa.', 'No working fallback version will be left.')}</b>`}</p>
      ${p.zostaje ? `<p>${T('Kontynuuj tylko, jeśli wiesz, że wersja, która zostaje, działa w aucie.', 'Continue only if you know that the version being kept works in the car.')}</p>` : ''}
      <div class="przyciski">${przycisk('nie', T('Wróć, nic nie zmieniaj', 'Go back, change nothing'))}${przycisk('tak', T('Kontynuuj', 'Continue'), 'g')}</div>`, akcje());
  function akcje() { return { nie: () => droga.at(-1)(), tak: () => zlec({ ...zlecone, zgoda: p.zgoda }) }; }
  E.querySelector('[data-id=nie]').focus();
}

const szczegoly = s => s.log?.length ? `<details><summary>${T('Szczegóły', 'Details')}</summary><pre>${esc(s.log.join('\n'))}</pre></details>` : '';

function blad(s) {
  pokaz(`${ik('zle', 'czerwony')}<h1>${T('Nie udało się', 'It did not work')}</h1><p class="ramka">${esc(s.blad)}</p>
    <div class="przyciski">${przycisk('poczatek', T('Początek', 'Start over'))}${przycisk('jeszcze', T('Spróbuj jeszcze raz', 'Try again'), 'g')}</div>${szczegoly(s)}`,
    { jeszcze: () => droga.at(-1)() });
}

function gotowe(s) {
  const r = s.wynik, akcja = s.akcja;
  if (akcja.endsWith('pendrive')) return pokaz(`${ik('ok', 'zielony')}<h1>${T('Pendrive gotowy', 'The USB stick is ready')}</h1>
      <p>${T('Wszystkie pliki odczytałem z pendrive’a i sprawdziłem.', 'I read all files back from the stick and checked them.')}${r.stare ? ' ' + T(`Poprzednie są w folderze <b>${esc(r.stare)}</b>.`, `The previous ones are in the folder <b>${esc(r.stare)}</b>.`) : ''}</p>
      <p class="krok-auto">${T('Wysuń pendrive i idź do auta. Zrób zdjęcie następnych kroków albo weź laptop.', 'Eject the stick and go to the car. Take a photo of the next steps or bring the laptop.')}</p>
      <div class="przyciski">${przycisk('auto', T('Co robić w aucie', 'What to do in the car'), 'g')}</div>${szczegoly(s)}`,
    { auto: () => wAucie(akcja === 'cic-zgodnosc-pendrive' ? krokiZgodnosc() : akcja === 'cic-pendrive' ? krokiCic() : krokiNbtPendrive()) });

  if (akcja === 'nbt-wgraj' || akcja === 'nbt-usun') return pokaz(`${ik('ok', 'zielony')}<h1>${akcja === 'nbt-wgraj' ? T('CarPlay czeka w radiu', 'CarPlay is waiting in the head unit') : T('Usuwanie zlecone', 'Removal is scheduled')}</h1>
      <p>${akcja === 'nbt-wgraj' ? T(`Wersja <b>${esc(r.wersja)}</b> ruszy po ponownym uruchomieniu radia.`, `Version <b>${esc(r.wersja)}</b> starts after the head unit restarts.`) : T('CarPlay zniknie po ponownym uruchomieniu radia.', 'CarPlay will be gone after the head unit restarts.')}</p>
      <p class="ostrz">${T('Zostaw włączony zapłon jeszcze przez 3 minuty po restarcie', 'Leave the ignition on for 3 minutes after the restart')}</p>
      <div class="przyciski">${przycisk('restart', T('Uruchom radio ponownie', 'Restart the head unit'), 'g')}</div>${szczegoly(s)}`,
    { restart: () => { w.poWgraniu = akcja === 'nbt-wgraj'; zlec({ akcja: 'nbt-restart', haslo: w.haslo, host: w.host }); } });

  if (akcja === 'nbt-restart') {
    const poWgraniu = w.poWgraniu;
    w.poWgraniu = false;
    if (poWgraniu) return wAucie(krokiNbtPoRestarcie());
    return pokaz(`${ik('ok', 'zielony')}<h1>${T('Radio uruchamia się ponownie', 'The head unit is restarting')}</h1><p>${T('Zostaw włączony zapłon przez 3 minuty.', 'Leave the ignition on for 3 minutes.')}</p><div class="przyciski">${przycisk('poczatek', T('Początek', 'Start over'))}</div>`);
  }
  const slot = x => `Slot ${x.toUpperCase()}: <b>${esc(r.wersje[x] || T('pusty', 'empty'))}</b>${r.dziala === x ? ' ' + T('(działa teraz)', '(running now)') : ''}`;
  pokaz(`${ik('ok', 'zielony')}<h1>${akcja === 'nbt-logi' ? T('Logi zapisane', 'Logs saved') : T('Wersje w radiu', 'Versions in the head unit')}</h1>
    <p class="ramka">${akcja === 'nbt-logi' ? `${esc(r.plik)}<br>${T('Usunąłem znane dane osobowe, ale przejrzyj plik, zanim komuś go wyślesz.', 'I removed the known personal data, but look through the file before you send it to anyone.')}` : slot('a') + '<br>' + slot('b')}</p>
    <div class="przyciski">${przycisk('serwis', T('Serwis', 'Service'))}${przycisk('poczatek', T('Początek', 'Start over'))}</div>${szczegoly(s)}`,
    { serwis: () => cofnij() });
}

// ------------------------------------------------------------------------------------------------- w aucie
/** Jedna czynność na ekran. kroki: [tekst, dopisek]; pomoc: lista problemów. */
function wAucie({ kroki, pomoc }) {
  let nr = 0;
  const ekran = () => {
    const [tekst, dopisek] = kroki[nr], ostatni = nr === kroki.length - 1;
    pokaz(`<div class="numer">${nr + 1}</div><p class="krok-auto">${tekst}${dopisek ? `<small>${dopisek}</small>` : ''}</p>
      <div class="przyciski">${nr ? przycisk('poprzedni', T('Wróć', 'Back')) : ''}${ostatni ? przycisk('poczatek', T('Koniec', 'Finish'), 'g') : przycisk('nastepny', T('Zrobione, dalej', 'Done, next'), 'g')}</div>
      <p>${T('W aucie: krok', 'In the car: step')} ${nr + 1} ${T('z', 'of')} ${kroki.length}</p>
      <details><summary>${T('Wszystkie kroki naraz', 'All steps at once')}</summary>${lista(kroki.map(([a, b]) => a + (b ? `<br>${b}` : '')))}</details>
      <details><summary>${T('Coś poszło nie tak', 'Something went wrong')}</summary><ul>${pomoc.map(p => `<li>${p}</li>`).join('')}</ul></details>`,
      { nastepny: () => { nr++; ekran(); }, poprzedni: () => { nr--; ekran(); } });
    E.querySelector('.p.g').focus();
  };
  droga.push(ekran);
  ekran();
}

/** Tak nazywa się wybór na kafelkach w radiu. */
const kafelWRadiu = () => ({ carplay: 'CarPlay', android: 'Android Auto', oba: 'oba' })[w.wtyczki];
const krokiCic = () => ({
  kroki: [
    [T('Włącz zapłon i poczekaj, aż radio całkiem wstanie.', 'Turn the ignition on and wait until the head unit has fully started.')],
    [T('Włóż pendrive do portu USB <b>w schowku</b>.', 'Plug the stick into the USB port <b>in the glovebox</b>.'), T('Ekran z kafelkami pokaże się najdalej po 2 minutach.', 'The tile screen appears within 2 minutes.')],
    w.usuwanie ? [WERSJE.cicAndroid ? T('Gałką wybierz <b>Odinstaluj CarPlay</b> albo <b>Odinstaluj Android Auto</b>, wciśnij i potwierdź: <b>Odinstaluj</b>.', 'With the knob choose <b>Odinstaluj CarPlay</b> or <b>Odinstaluj Android Auto</b> (Uninstall), press and confirm with <b>Odinstaluj</b>.')
      : T('Gałką wybierz <b>Odinstaluj CarPlay</b> i wciśnij.', 'With the knob choose <b>Odinstaluj CarPlay</b> (Uninstall) and press.')]
      : [T(`Gałką wybierz <b>Zainstaluj ${kafelWRadiu()}</b> albo <b>Aktualizuj ${kafelWRadiu()}</b> i wciśnij.`, `With the knob choose <b>Zainstaluj ${kafelWRadiu()}</b> (Install${w.wtyczki === 'oba' ? ' both' : ''}) or <b>Aktualizuj ${kafelWRadiu()}</b> (Update${w.wtyczki === 'oba' ? ' both' : ''}) and press.`), T('„Aktualizuj” jest wtedy, gdy wtyczka już jest w radiu.', '"Aktualizuj" is shown when the plug-in is already in the head unit.')],
    [T('Nie gaś auta i nie wyjmuj pendrive’a, aż radio samo się zrestartuje.', 'Keep the ignition on and the stick in until the head unit restarts by itself.'), T('Dopóki kółko się kręci, instalator pracuje.', 'While the circle turns, the installer is working.')],
    w.usuwanie ? [T('Wyjmij pendrive. Wybrana wtyczka zniknęła z radia.', 'Take the stick out. The plug-in you chose is gone from the head unit.')]
      : [`${T('Wyjmij pendrive i podłącz telefon kablem do portu w schowku.', 'Take the stick out and connect the phone to the glovebox port with the cable.')} ${zCarPlay() ? T('iPhone: wybierz „Ufaj”.', 'iPhone: tap Trust.') : ''} ${zAndroidem() ? T('Android: zgódź się na Android Auto.', 'Android: allow Android Auto.') : ''}`,
        [zCarPlay() && T('CarPlay jest w CD/Multimedia > Apple CarPlay.', 'CarPlay is in CD/Multimedia > Apple CarPlay.'),
          zAndroidem() && T('Android Auto jest w CD/Multimedia > Android Auto. Działa tylko po kablu: kartę Wi-Fi wyjmij wtedy z USB.', 'Android Auto is in CD/Multimedia > Android Auto. It works over the cable only: take the Wi-Fi adapter out of the USB port first.'),
          (w.mfi || w.aa) && T(`Skasuj z pendrive’a ${[w.mfi && 'folder MFI', w.aa && 'pliki AAHU'].filter(Boolean).join(' i ')} i nikomu ich nie dawaj.`, `Delete ${[w.mfi && 'the MFI folder', w.aa && 'the AAHU files'].filter(Boolean).join(' and ')} from the stick and do not give them to anyone.`),
        ].filter(Boolean).join('<br>')],
  ],
  pomoc: [
    T('<b>Nie ma ekranu po 2 minutach:</b> nic się nie wgrało. Sprawdź, czy to port w schowku, wyjmij pendrive i włóż go jeszcze raz.', '<b>No screen after 2 minutes:</b> nothing was installed. Check that it is the glovebox port, take the stick out and plug it in again.'),
    T('<b>Kółko stoi:</b> wyjmij pendrive i zrestartuj radio.', '<b>The circle stands still:</b> take the stick out and restart the head unit.'),
    ...(zCarPlay() ? [T('<b>CarPlay się nie łączy:</b> w radiu nie ma klucza MFi albo kabel tylko ładuje.', '<b>CarPlay does not connect:</b> the MFi key is missing or the cable only charges.')] : []),
    ...(zAndroidem() ? [T('<b>Android Auto się nie łączy:</b> w radiu nie ma certyfikatu AAHU, kabel tylko ładuje albo w USB została karta Wi-Fi.', '<b>Android Auto does not connect:</b> the AAHU certificate is missing, the cable only charges, or the Wi-Fi adapter is still in the USB port.')] : []),
    T('<b>Nie działa mikrofon lub Siri:</b> sprawdź kodowanie SVS.', '<b>No microphone or Siri:</b> check the SVS coding.'),
    T('Na pendrivie zostają logi (CPLOGS, INSTALL.TXT). Nie kasuj ich, gdy coś nie działa, i nie wrzucaj do internetu.', 'The stick keeps logs (CPLOGS, INSTALL.TXT). Do not delete them if something fails, and do not post them online.'),
  ],
});

const krokiZgodnosc = () => ({
  kroki: [
    [T('Włącz zapłon i poczekaj, aż radio całkiem wstanie.', 'Turn the ignition on and wait until the head unit has fully started.')],
    [T('Włóż pendrive do portu USB <b>w schowku</b>.', 'Plug the stick into the USB port <b>in the glovebox</b>.'), T('Ekran „Zgodność radia” pojawi się najdalej po 2 minutach. Nic nie trzeba wybierać.', 'The “Zgodność radia” screen appears within 2 minutes. There is nothing to choose.')],
    [T('Odczytaj wynik na ekranie radia i wyjmij pendrive.', 'Read the result on the head unit screen and take the stick out.'), T('Ekran znika po wyjęciu pendrive’a albo po 2 minutach.', 'The screen closes when the stick is removed or after 2 minutes.')],
    [T('Szczegóły zobaczysz na komputerze: <b>CIC High > Sprawdź zgodność radia > Odczytaj wynik</b>.', 'For the details, on the computer open <b>CIC High > Check compatibility > Read the result</b>.')],
  ],
  pomoc: [
    T('<b>Brak ekranu po 2 minutach:</b> sprawdź, czy to port w schowku, i włóż pendrive ponownie. Jeśli to nie pomoże, radio może nie być CIC High.', '<b>No screen after 2 minutes:</b> check that it is the glovebox port and plug the stick in again. If that does not help, the head unit may not be a CIC High.'),
    T('<b>Nie udało się ustalić zgodności:</b> zrestartuj radio, przytrzymując gałkę głośności, i powtórz sprawdzenie.', '<b>Compatibility could not be determined:</b> restart the head unit by holding the volume knob and repeat the check.'),
  ],
});

const pierwszePolaczenieNbt = () => [
  [T('Podłącz telefon kablem do portu USB w aucie i odblokuj go. Do połączenia bez kabla sparuj go z Bluetooth auta.', 'Connect the phone to the car’s USB port with the cable and unlock it. For wireless, pair it with the car’s Bluetooth instead.'), T('iPhone: wybierz „Ufaj”. Android: zgódź się na Android Auto, gdy telefon o to zapyta.', 'iPhone: tap Trust. Android: allow Android Auto when the phone asks.')],
  [T('Przytrzymaj <b>BACK</b>, wciśnij <b>OPTION</b> i wejdź w ustawienia, potem Połączenia. Zaznacz swój telefon.', 'Hold <b>BACK</b>, press <b>OPTION</b>, open the settings, then Connections. Tick your phone.'), T('Pierwsze połączenie może potrwać 3 minuty.', 'The first connection can take 3 minutes.')],
];
const pomocNbt = () => [
  T('<b>iDrive źle wstaje:</b> zapisz pusty plik <code>disable_aacp.txt</code> na pendrivie FAT32, włóż go do auta i zrestartuj radio. CarPlay się wtedy nie załaduje.', '<b>iDrive does not start properly:</b> put an empty file named <code>disable_aacp.txt</code> on a FAT32 stick, plug it into the car and restart the head unit. CarPlay is then not loaded.'),
  T('<b>iDrive działa, CarPlay nie:</b> w menu CarPlay otwórz Ustawienia > System > Informacje i uruchom radio z drugiego slotu.', '<b>iDrive works, CarPlay does not:</b> in the CarPlay menu open settings, System, About and start the head unit from the other slot.'),
  T('<b>Nie używaj „Odinstaluj” w menu radia</b>, dopóki działa w nim wersja 154 lub starsza. Może to zamknąć dostęp przez kabel.', '<b>Do not use Uninstall in the head unit menu</b> while version 154 or older is running. It may close the cable access.'),
];
const krokiNbtPoRestarcie = () => ({
  kroki: [[T('Poczekaj <b>3 minuty</b> przy włączonym zapłonie. Radio sprawdza nową wersję.', 'Wait <b>3 minutes</b> with the ignition on. The head unit is checking the new version.')], ...pierwszePolaczenieNbt()],
  pomoc: pomocNbt(),
});
const krokiNbtPendrive = () => ({
  kroki: [
    [T('Podepnij prostownik, włącz zapłon i włóż pendrive do portu USB w aucie.', 'Connect the charger, turn the ignition on and plug the stick into the car’s USB port.')],
    [T('W iDrive otwórz <b>Menu > Ustawienia > Aktualizacja oprogramowania</b>.', 'In iDrive open <b>Menu > Settings > Software update</b>.'), T('Radio pokaże błąd, np. „Operacja obecnie niedostępna”. Tak ma być.', 'The head unit shows an error such as "Operation currently not available". That is expected.')],
    [T('Wyjmij pendrive, zamknij auto i odejdź z kluczykiem na <b>30 minut</b>.', 'Take the stick out, lock the car and stay away with the key for <b>30 minutes</b>.'), T('Radio musi się całkiem wyłączyć.', 'The head unit has to switch off completely.')],
    [T('Włącz zapłon i zostaw go na <b>3 minuty</b>.', 'Turn the ignition on and leave it on for <b>3 minutes</b>.')],
    ...(w.usuwanie ? [[T('Gotowe. CarPlay zniknął z radia.', 'Done. CarPlay is gone from the head unit.')]] : pierwszePolaczenieNbt()),
  ],
  pomoc: pomocNbt(),
});

// ------------------------------------------------------------------------------------------------- start
$('jezyk').onclick = () => {
  if ($('kolko')) return;                   // w trakcie pracy opisy przychodzą z programu w jednym języku
  jezyk = jezyk === 'pl' ? 'en' : 'pl';
  try { localStorage.setItem('jezyk', jezyk); } catch { }
  (droga.at(-1) || radio)();
};
document.addEventListener('keydown', e => {
  const kafle = [...E.querySelectorAll('.kafel')], i = kafle.indexOf(document.activeElement);
  const o = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
  if (i >= 0 && o) { e.preventDefault(); kafle[(i + o + kafle.length) % kafle.length].focus(); }
});
// Program kończy się sam, gdy przez 5 minut nikt go nie pyta. Otwarte okno daje znać, że dalej jest potrzebny.
if (KLUCZ !== null) setInterval(() => api('stan').catch(() => { }), 20000);
function start() { poczatek(); }
