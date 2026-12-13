// MAGI
export const menu = document.querySelector<HTMLDialogElement>('#menu')!;

document.querySelector('#open-menu')!.addEventListener('click', () => menu.showModal());
menu.addEventListener('click', (event) => {
  if (event.target === menu) menu.close();
});
// /MAGI
