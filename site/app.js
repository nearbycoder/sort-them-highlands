const $ = id => document.getElementById(id), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const rnd = (a, b) => a + Math.random() * (b - a);

// The wee coos along the bottom of the page can be sorted: click one and it hops up onto the shelf.
const row = $('row'), shelf = $('shelf'), ALL = 3251;
let left = ALL;
try { left = +localStorage.coosLeft || left; } catch {}
$('left').textContent = left.toLocaleString('en-US');
const moos = ['media/moo1.mp3', 'media/moo2.mp3'].map(s => Object.assign(new Audio(s), { preload: 'none', volume: .45 }));
function sort(c) {
  if (c.classList.contains('up')) return;
  c.classList.add('up');
  const m = moos[Math.floor(Math.random() * moos.length)];
  m.currentTime = 0;
  m.playbackRate = rnd(1.05, 1.3);
  m.play().catch(() => {});
  left = Math.max(1, left - 1);
  $('left').textContent = left.toLocaleString('en-US');
  const n = ALL - left;
  $('say').textContent = n < 5 ? 'wee coos to sort.' : n < 15 ? 'wee coos to sort. The game has bigger arms.' : 'wee coos to sort. Hamish says thank you.';
  try { localStorage.coosLeft = left; } catch {}
  // a copy sits on the shelf for a while, then hops back down for someone else to sort
  const sat = c.cloneNode(true);
  sat.className = 'coo sat';
  sat.style.left = c.style.left;
  shelf.append(sat);
  setTimeout(() => { sat.classList.add('gone'); setTimeout(() => sat.remove(), 600); c.classList.remove('up'); }, rnd(4000, 8000));
}
function herd() {
  const gap = Math.min(130, Math.max(64, innerWidth * .085)), n = Math.ceil(innerWidth / gap) + 1;
  row.replaceChildren(...Array.from({ length: n }, (_, i) => {
    const c = document.createElement('div');
    c.className = 'coo';
    c.style.cssText = `left:${(i + rnd(-.12, .12)) * gap}px;--tilt:${rnd(-7, 7)}deg;--bob:${rnd(0, 2).toFixed(2)}s;scale:${rnd(.86, 1.08)}`;
    c.innerHTML = `<img src="img/coo${1 + i % 14}.webp" alt="">`;
    c.onclick = () => sort(c);
    return c;
  }));
  shelf.replaceChildren();
}
herd();
let wide = innerWidth;
addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; herd(); } });

// Clips load and play only while they are on screen.
const seen = new IntersectionObserver(l => l.forEach(({ target: v, isIntersecting: on }) => {
  if (on && !v.src) v.src = v.dataset.src;
  if (on && !still) v.play().catch(() => {}); else v.pause();
}), { rootMargin: '120px' });
document.querySelectorAll('.shop video').forEach(v => seen.observe(v));
if (still) document.querySelector('.sky').pause();

// The game, in the page.
$('start').onclick = () => {
  if (matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches) return location.assign('play/'); // a phone or tablet needs the whole screen
  const f = Object.assign(document.createElement('iframe'), { src: 'play/', title: 'Sort Them Highlands', allow: 'fullscreen; gamepad; autoplay' });
  $('screen').replaceChildren(f);
  const b = Object.assign(document.createElement('button'), { className: 'btn quiet full', type: 'button', textContent: 'Full screen' });
  b.onclick = () => { f.requestFullscreen?.(); f.focus(); };
  if (f.requestFullscreen) $('screen').after(b);
  $('screen').scrollIntoView({ block: 'center' });
  f.onload = () => f.focus();
};

// Hamish says hello.
$('voice').onclick = () => {
  const a = $('hello');
  if (a.paused) { a.currentTime = 0; a.play(); $('voice').textContent = 'Stop'; }
  else { a.pause(); $('voice').textContent = 'Hear Hamish'; }
};
$('hello').onended = () => { $('voice').textContent = 'Hear Hamish'; };

// Point at the right download.
const u = navigator.userAgent, os = /Android/i.test(u) ? 'android' : /Windows/.test(u) ? 'windows' : /Macintosh/.test(u) && navigator.maxTouchPoints < 2 ? 'mac' : /Linux/.test(u) ? 'linux' : '';
const mine = document.querySelector(`[data-os="${os}"]`);
if (mine) {
  mine.classList.add('mine');
  if (os === 'android') {
    $('get').href = '#droiddeck';
    $('get').textContent = 'Install on DroidDeck';
  } else {
    $('get').href = mine.querySelector('a').href;
    $('get').textContent = mine.querySelector('a').textContent;
  }
}

// One-tap copy for DroidDeck's Add -> GitHub flow.
document.querySelectorAll('[data-copy]').forEach(btn => {
  const label = btn.textContent;
  btn.addEventListener('click', () => {
    const text = btn.dataset.copy;
    const done = () => {
      btn.textContent = 'Copied ' + text;
      btn.classList.add('copied');
      clearTimeout(btn._t);
      btn._t = setTimeout(() => { btn.textContent = label; btn.classList.remove('copied'); }, 2400);
    };
    const fallback = () => {
      const ta = Object.assign(document.createElement('textarea'), { value: text, style: 'position:fixed;opacity:0' });
      document.body.append(ta); ta.select(); try { document.execCommand('copy'); } catch {} ta.remove(); done();
    };
    if (navigator.clipboard?.writeText) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  });
});
