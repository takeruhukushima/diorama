// MAGI
const gallery = document.querySelector<HTMLElement>('#gallery')!;
const room = document.querySelector<HTMLElement>('#room')!;
const canvas = document.querySelector('canvas')!;
const menu = document.querySelector('details')!;
const overview = document.querySelector<HTMLButtonElement>('#overview')!;
const pan = document.querySelector<HTMLElement>('#pan')!;
const thumb = pan.querySelector('span')!;
const fallback = menu.querySelector<HTMLElement>('.fallback')!;
const label = document.querySelector<HTMLElement>('#label')!;
const anchors = Array.from(menu.querySelectorAll<HTMLAnchorElement>('a[data-object]'));

menu.open = false;
fallback.hidden = true;
let center = 0.47;

function sizeGallery() {
  const width = gallery.clientWidth;
  const fullWidth = gallery.clientHeight * 1.5;
  const canPan = fullWidth > width + 1;
  overview.hidden = !canPan;
  if (!canPan) gallery.classList.remove('overview');
  const fit = gallery.classList.contains('overview');
  overview.setAttribute('aria-pressed', String(fit));
  overview.setAttribute('aria-label', fit ? '部屋を拡大' : '部屋全体を表示');
  pan.hidden = !canPan || fit;
  if (!pan.hidden) {
    gallery.scrollLeft = fullWidth * center - width / 2;
    thumb.style.width = `${100 * width / fullWidth}%`;
    updatePosition();
  }
}

function updatePosition() {
  if (pan.hidden) return;
  const width = gallery.clientWidth;
  center = (gallery.scrollLeft + width / 2) / gallery.scrollWidth;
  thumb.style.transform = `translateX(${100 * gallery.scrollLeft / width}%)`;
}

gallery.addEventListener('scroll', updatePosition, { passive: true });
new ResizeObserver(sizeGallery).observe(gallery);
sizeGallery();
overview.addEventListener('click', () => {
  gallery.classList.toggle('overview');
  sizeGallery();
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.open) {
    menu.open = false;
    menu.querySelector('summary')!.focus();
  }
});
document.addEventListener('click', (event) => {
  if (menu.open && !menu.contains(event.target as Node)) {
    event.stopPropagation();
    menu.open = false;
  }
}, { capture: true });

function showFallback() {
  room.classList.remove('ready');
  label.hidden = true;
  fallback.hidden = false;
  menu.open = true;
}

async function start() {
  const context = canvas.getContext('webgl2', { antialias: true, powerPreference: 'low-power' });
  if (!context) return showFallback();
  canvas.addEventListener('webglcontextlost', showFallback, { once: true });
  const { mountRoom } = await import('./scene');
  await mountRoom(canvas, context, anchors, label, menu, gallery);
  if (!context.isContextLost()) room.classList.add('ready');
}

start().catch((error) => {
  console.error('書斎の3D表示を読み込めませんでした。', error);
  showFallback();
});
// /MAGI
