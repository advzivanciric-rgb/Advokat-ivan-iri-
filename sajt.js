// Pretraga na početnoj i kopiranje navoda pasusa.
{
  const lat = document.documentElement.lang === 'sr-Latn';
  const $ = (id) => document.getElementById(id);
  const CYR = 'абвгдђежзијклљмнњопрстћуфхцчџш';
  const LAT = 'a b v g d dj e z z i j k l lj m n nj o p r s t c u f h c c dz s'.split(' ');
  // Isto slovo bez obzira na pismo i kvačice: "stečaj", "stecaj" i "стечај" daju isto.
  const svedi = (s) => s.toLowerCase().replace(/[а-џ]/g, (ch) => LAT[CYR.indexOf(ch)] ?? ch).replace(/đ/g, 'dj').normalize('NFD').replace(/[\u0300-\u036f]/g, '');

  const trazi = $('trazi');
  if (trazi) {
    const stavke = [...document.querySelectorAll('.spisak li')].map((el) => ({ el, text: svedi(el.textContent) }));
    const tomovi = [...document.querySelectorAll('[data-tom]')];
    const primeni = () => {
      const reci = svedi(trazi.value).split(/\s+/).filter(Boolean);
      let ima = 0;
      for (const { el, text } of stavke) {
        const da = reci.every((r) => text.includes(r))
          && (!$('vrsta').value || el.dataset.vrsta === $('vrsta').value)
          && (!$('oblast').value || el.dataset.oblast === $('oblast').value);
        el.hidden = !da;
        ima += da;
      }
      document.querySelector('.nema').hidden = ima > 0;
      for (const t of tomovi) t.setAttribute('aria-pressed', String(t.dataset.tom === $('oblast').value));
    };
    const forma = document.querySelector('.filter');
    forma.addEventListener('input', primeni);
    forma.addEventListener('submit', (e) => e.preventDefault());
    for (const t of tomovi) t.addEventListener('click', () => {
      const isti = t.getAttribute('aria-pressed') === 'true';
      forma.reset();
      $('oblast').value = isti ? '' : t.dataset.tom;
      primeni();
      if (!isti) $('radovi').scrollIntoView();
    });
    $('ponisti').addEventListener('click', () => { forma.reset(); primeni(); trazi.focus(); });
    primeni();
  }

  const rad = document.querySelector('.rad');
  if (rad) {
    const obavest = document.querySelector('.obavest');
    let t;
    rad.addEventListener('click', async (e) => {
      const broj = e.target.closest('[data-pasus]');
      if (!broj) return;
      const url = location.href.split('#')[0] + broj.getAttribute('href');
      const n = broj.dataset.pasus;
      const navod = rad.dataset.odluka ? `${rad.dataset.odluka}, ${lat ? 'pasus' : 'пасус'} ${n}, ${url}` : lat
        ? `Ž. Ćirić, „${rad.dataset.naslov}“, ${rad.dataset.godina}, pasus ${n}, ${url}`
        : `Ж. Ћирић, „${rad.dataset.naslov}“, ${rad.dataset.godina}, пасус ${n}, ${url}`;
      let ok = true;
      try { await navigator.clipboard.writeText(navod); } catch { ok = false; }
      obavest.textContent = ok ? (lat ? `Navod pasusa ${n} je kopiran` : `Навод пасуса ${n} је копиран`) : navod;
      obavest.hidden = false;
      clearTimeout(t);
      t = setTimeout(() => { obavest.hidden = true; }, ok ? 2500 : 12000);
    });
  }

  // Mapa se učitava tek na klik, da Google ne dobija podatke o svakom posetiocu.
  const mapa = document.querySelector('.mapa');
  mapa?.querySelector('button').addEventListener('click', () => {
    const okvir = document.createElement('iframe');
    okvir.src = mapa.dataset.mapa;
    okvir.title = 'Google Maps: Panta Mijailovića 1, Zlatibor';
    okvir.referrerPolicy = 'no-referrer-when-downgrade';
    okvir.allowFullscreen = true;
    mapa.replaceChildren(okvir);
  });

  // Tom sa police otvara opis svoje oblasti.
  const otvori = () => { const d = document.getElementById(location.hash.slice(1)); if (d?.tagName === 'DETAILS') { d.open = true; d.scrollIntoView({ block: 'center' }); } };
  addEventListener('hashchange', otvori);
  otvori();
}
