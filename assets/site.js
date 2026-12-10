const menu = document.querySelector('.menu');
const nav = document.querySelector('#primary-nav');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}

menu.hidden = false;
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') === 'false'));
nav.addEventListener('click', (event) => {
  if (event.target.closest('a')) setMenu(false);
});

const dialog = document.querySelector('.lightbox');
const photos = [...document.querySelectorAll('[data-gallery]')];
const image = dialog?.querySelector('img');
const caption = dialog?.querySelector('figcaption');
let current = 0;
let trigger;

function showPhoto(index) {
  current = (index + photos.length) % photos.length;
  const photo = photos[current];
  image.src = photo.href;
  image.alt = photo.querySelector('img').alt;
  caption.textContent = image.alt;
}

if (typeof dialog?.showModal === 'function') {
  photos.forEach((photo, index) => {
    photo.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      trigger = photo;
      showPhoto(index);
      dialog.showModal();
    });
  });
  dialog.querySelectorAll('[data-step]').forEach((button) => {
    button.addEventListener('click', () => showPhoto(current + Number(button.dataset.step)));
  });
  dialog.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      showPhoto(current + (event.key === 'ArrowLeft' ? 1 : -1));
    }
  });
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => trigger?.focus());
}

nav.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});

const brandLink = document.querySelector('.brand');
const legacySections = new Set(['features', 'gallery', 'video', 'specs', 'anatomy', 'development', 'support', 'faq']);
if (brandLink && location.pathname === new URL(brandLink.href).pathname && legacySections.has(location.hash.slice(1))) {
  location.replace(new URL('products/rp-01/' + location.hash, brandLink.href));
}
