// MAGI
import { Box3, CylinderGeometry, Mesh, OrthographicCamera, Raycaster, Vector2, Vector3, WebGLRenderer, type Object3D } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export async function mountRoom(
  canvas: HTMLCanvasElement,
  context: WebGL2RenderingContext,
  anchors: HTMLAnchorElement[],
  label: HTMLAnchorElement,
  menu: HTMLDialogElement,
  gallery: HTMLElement,
) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const { scene, cameras } = await loader.loadAsync(`${import.meta.env.BASE_URL}edo.glb`);
  const camera = cameras[0];
  if (!(camera instanceof OrthographicCamera)) throw new Error('Missing orthographic camera');

  const links = new Map<Object3D, HTMLAnchorElement>();
  const centers = new Map<HTMLAnchorElement, Vector3>();
  scene.updateMatrixWorld();
  for (const anchor of anchors) {
    const root = scene.getObjectByName(anchor.dataset.object!);
    if (!root) throw new Error(`Missing object: ${anchor.dataset.object}`);
    centers.set(anchor, new Box3().setFromObject(root, true).getCenter(new Vector3()));
    if (root.name === 'dna_coil_device') {
      const helix = new Mesh(new CylinderGeometry(0.186, 0.186, 1.34, 16));
      helix.name = 'double_helix_hit_area';
      helix.position.set(0.209, 0.799, -0.032);
      helix.visible = false;
      root.add(helix);
    }
    root.traverse((part) => links.set(part, anchor));
  }

  const renderer = new WebGLRenderer({ canvas, context, antialias: true });
  renderer.setClearColor(0x18120d);
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const origin = camera.quaternion.clone();
  const focus = camera.position.clone().addScaledVector(camera.getWorldDirection(new Vector3()), 24);
  const target = new Vector2();
  const offset = new Vector2();
  let frame = 0;

  function draw() {
    frame = 0;
    offset.lerp(target, 0.16);
    if (offset.distanceToSquared(target) < 0.0001) offset.copy(target);
    camera.quaternion.copy(origin);
    camera.rotateY(-offset.x * 0.005);
    camera.rotateX(-offset.y * 0.003);
    camera.position.copy(focus);
    camera.translateZ(24);
    renderer.render(scene, camera);
    if (!offset.equals(target)) frame = requestAnimationFrame(draw);
  }

  function follow(horizontal: number, vertical: number) {
    if (motion.matches) return;
    target.set(horizontal, vertical);
    if (!frame && !offset.equals(target)) frame = requestAnimationFrame(draw);
  }

  motion.addEventListener('change', () => {
    cancelAnimationFrame(frame);
    offset.set(0, 0);
    target.set(0, 0);
    draw();
  });

  const ray = new Raycaster();
  const coordinate = new Vector2();
  const projected = new Vector3();
  function hitTest(clientX: number, clientY: number, touch: boolean) {
    const bounds = canvas.getBoundingClientRect();
    coordinate.set(2 * (clientX - bounds.left) / bounds.width - 1, 1 - 2 * (clientY - bounds.top) / bounds.height);
    ray.setFromCamera(coordinate, camera);
    const [nearest] = ray.intersectObject(scene);
    const direct = nearest && links.get(nearest.object);
    if (direct || !touch) return direct;
    let closest: HTMLAnchorElement | undefined;
    let radius = 22;
    for (const [anchor, center] of centers) {
      projected.copy(center).project(camera);
      const distance = Math.hypot((projected.x - coordinate.x) * bounds.width / 2,
        (projected.y - coordinate.y) * bounds.height / 2);
      if (distance < radius) {
        closest = anchor;
        radius = distance;
      }
    }
    return closest;
  }

  let selected: HTMLAnchorElement | undefined;
  function clearLabel() {
    selected = undefined;
    label.hidden = true;
    canvas.style.cursor = '';
  }

  function showLabel(anchor: HTMLAnchorElement, clientX: number, clientY: number, touch: boolean) {
    if (selected !== anchor) {
      selected = anchor;
      label.querySelector('span')!.textContent = anchor.dataset.label!;
      label.querySelector('img')!.src = anchor.querySelector('img')!.src;
      label.href = anchor.href;
      label.hidden = false;
      canvas.style.cursor = 'pointer';
    }
    label.classList.toggle('touch', touch);
    if (touch) {
      label.classList.toggle('above', clientY > innerHeight - 120);
      label.style.left = label.style.top = '';
      return;
    }
    const gap = 17;
    const left = Math.min(clientX - label.offsetWidth / 2, innerWidth - label.offsetWidth - 10);
    const top = clientY - label.offsetHeight - gap;
    label.style.left = `${Math.max(10, left)}px`;
    label.style.top = `${top < 8 ? clientY + gap : top}px`;
  }

  function reset() {
    clearLabel();
    follow(0, 0);
  }

  function resize() {
    clearLabel();
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const density = Math.min(devicePixelRatio, 2, 2160 / width);
    renderer.setSize(Math.round(width * density), Math.round(height * density), false);
    renderer.render(scene, camera);
  }

  resize();
  new ResizeObserver(resize).observe(canvas);
  canvas.classList.add('loaded');
  gallery.addEventListener('scroll', reset, { passive: true });
  menu.addEventListener('toggle', reset);
  window.addEventListener('blur', reset);
  window.addEventListener('pagehide', reset);
  document.addEventListener('pointerdown', (event) => {
    if (event.target !== canvas && !label.contains(event.target as Node)) reset();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') reset();
  });
  canvas.addEventListener('pointerleave', (event) => {
    if (event.pointerType === 'mouse') reset();
  });
  canvas.addEventListener('pointermove', (event) => {
    if (menu.open || event.pointerType !== 'mouse') return;
    const { clientX, clientY } = event;
    follow(2 * clientX / innerWidth - 1, 2 * clientY / innerHeight - 1);
    const anchor = hitTest(clientX, clientY, false);
    if (anchor) showLabel(anchor, clientX, clientY, false);
    else clearLabel();
  });

  let touch = false;
  canvas.addEventListener('pointerdown', (event) => {
    touch = event.pointerType !== 'mouse';
  });
  canvas.addEventListener('click', (event) => {
    const { clientX, clientY } = event;
    const anchor = hitTest(clientX, clientY, touch);
    if (!anchor) return clearLabel();
    if (touch && anchor !== selected) {
      showLabel(anchor, clientX, clientY, true);
      return;
    }
    reset();
    anchor.click();
  });
}
// /MAGI
