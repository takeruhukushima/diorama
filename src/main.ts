// MAGI
import { menu } from './menu';

const gallery = document.querySelector<HTMLElement>('#gallery')!;
const room = document.querySelector<HTMLElement>('#room')!;
const canvas = document.querySelector('canvas')!;
const label = document.querySelector<HTMLAnchorElement>('#label')!;
const hint = document.querySelector<HTMLElement>('#hint')!;
const anchors = Array.from(menu.querySelectorAll<HTMLAnchorElement>('a[data-object]'));
const [smaller, larger] = document.querySelectorAll<HTMLButtonElement>('#zoom button');
const scales = [1, 1.5, 2.25];
let level = 0;

function zoom(next: number) {
  const centerX = (gallery.scrollLeft + gallery.clientWidth / 2) / gallery.scrollWidth;
  const centerY = (gallery.scrollTop + gallery.clientHeight / 2) / gallery.scrollHeight;
  level = next;
  smaller.disabled = level === 0;
  larger.disabled = level === scales.length - 1;
  gallery.classList.toggle('enlarged', level > 0);
  room.style.setProperty('--zoom', String(scales[level]));
  gallery.scrollTo(centerX * gallery.scrollWidth - gallery.clientWidth / 2,
    centerY * gallery.scrollHeight - gallery.clientHeight / 2);
}

smaller.addEventListener('click', () => zoom(level - 1));
larger.addEventListener('click', () => zoom(level + 1));
document.querySelector('.crest')!.addEventListener('click', (event) => {
  event.preventDefault();
  zoom(0);
});

function showFallback() {
  room.classList.remove('ready');
  label.hidden = true;
  hint.hidden = true;
  if (!menu.open) menu.showModal();
}

async function start() {
  const context = canvas.getContext('webgl2', { antialias: true, powerPreference: 'low-power' });
  if (!context) return showFallback();
  canvas.addEventListener('webglcontextlost', showFallback, { once: true });
  const { mountRoom } = await import('./scene');
  await mountRoom(canvas, context, anchors, label, menu, gallery);
  if (!context.isContextLost()) {
    room.classList.add('ready');
    hint.hidden = false;
  }
}

start().catch((error) => {
  console.error('書斎の3D表示を読み込めませんでした。', error);
  showFallback();
});
// /MAGI
