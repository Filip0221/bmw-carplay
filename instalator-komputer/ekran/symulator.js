
// Podgląd bez programu: te same ekrany, a pendrive i radio udaje ten kawałek. Nic nie trafia na żaden dysk ani do auta.
const Symulator = {
  dane: null, od: 0, przerwane: false,
  async api(sciezka, dane) {
    if (sciezka === 'start') { this.dane = dane; this.od = performance.now(); this.przerwane = false; }
    if (sciezka === 'przerwij') this.przerwane = true;
    if (sciezka === 'stan') return this.stan();
    if (sciezka !== 'pendrivy') return {};
    const fs = $('scena').value === 'exfat' ? 'exFAT' : 'FAT32';
    return $('scena').value === 'brak' ? [] : [{ cel: 'E:\\', nazwa: 'PENDRIVE', fs, fat32: fs === 'FAT32', rozmiar: 31.2e9, zgoda: 'sym' + fs, mfi: false, zgodnosc: { build: 'CIC_L6_1107_Release B1107-501-1123L Build 32', dsp: '2363004', dysk_kb: '900000', flash_kb: '900', remote_hmi: 'tak', carplay: 'zgodne', android: 'zgodne', powod: '', koniec: 'tak', ...({ stare: { build: 'CIC_L6_1009_Release B1009-500-1019C Build 91', dsp: '2356132-20100420', carplay: 'zalecana', android: 'zalecana', remote_hmi: 'nie' }, niezgodne: { build: 'CIC_L6_Release B0903-500-0846A Build 43', dsp: 'nieznany', carplay: 'niezgodne', android: 'niezgodne', powod: 'wersja' } })[$('scena').value] }, ile: 3, pliki: ['muzyka', 'zdjecia', 'copie_scr.sh'] }];
  },
  stan() {
    const s = (performance.now() - this.od) / 1000, d = this.dane, scena = $('scena').value, kabel = !d.akcja.endsWith('pendrive');
    const odp = (stan, reszta) => ({ stan, akcja: d.akcja, krok: '', blad: '', procent: 0, ruch: Math.floor(s * 5), cisza: 0, liczony: false, zaPozno: false, log: [T('podgląd', 'preview')],
      wynik: { wersja: WERSJE[w.radio] + (kabel ? '-NBT-3c1f0a' : ''), cel: 'E:\\', stare: 'STARE-1', dziala: 'b', wersje: { a: '2026.12.14', b: '2026.12.25.154' }, plik: 'NBT-logi.zip' }, ...reszta });
    if (this.przerwane) return odp('blad', { blad: T('Przerwane. Niedokończona wersja nie zostanie uruchomiona.', 'Stopped. The unfinished version will not be started.') });
    if (kabel && s > 1.5 && scena === 'haslo') return odp('blad', { blad: T('Złe hasło do radia. Jeśli go nie znasz, wgraj CarPlay pendrive’em: hasło nie jest wtedy potrzebne.', 'Wrong head unit password. If you do not know it, install CarPlay with a USB stick: no password is needed then.') });
    if (s < 2) return odp('praca', { krok: kabel ? T('Szukam radia pod adresem ', 'Looking for the head unit at ') + d.host : T('Sprawdzam pliki', 'Checking the files') });
    if (d.akcja === 'nbt-wgraj' && !d.zgoda) return odp('pytanie', { wynik: { zgoda: 'sym', slot: 'a', zniknie: '2026.12.14', zostaje: 'b', zapas: '2026.12.25.154' } });
    if (d.akcja === 'nbt-pendrive' && d.usuwanie && !d.zgoda) return odp('pytanie', { wynik: { zgoda: 'port' } });
    const procent = Math.floor((s - 2) * 14);
    if (procent >= 100) return odp('gotowe', {});
    return odp('praca', { procent, liczony: true, krok: kabel ? T('Wysyłam i sprawdzam: ', 'Sending and checking: ') + 'nbt_carplay' : procent < 50 ? T('Nagrywam: ', 'Writing: ') + 'libcicplay.so' : T('Sprawdzam: ', 'Checking: ') + 'libcicplay.so' });
  },
};
$('symulator').hidden = false;
$('symulator').innerHTML = `Podgląd / preview, nic nie nagrywa. <select id="scena"><option value="ok">wszystko działa / all works</option><option value="brak">nie ma pendrive’a / no stick</option><option value="exfat">pendrive exFAT / exFAT stick</option><option value="stare">CIC: starsze radio / older unit</option><option value="niezgodne">CIC: niezgodne / not compatible</option><option value="haslo">złe hasło / wrong password</option></select>`;
