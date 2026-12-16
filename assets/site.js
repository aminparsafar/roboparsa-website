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


// Homepage RP-01 image carousel: image 1 stays as the existing hero photo.
const heroGallery = document.querySelector('.hero-gallery');
if (heroGallery) {
  const frame = heroGallery.querySelector('.hero-gallery-frame');
  const mainImage = heroGallery.querySelector('.hero-gallery-main');
  const caption = heroGallery.querySelector('[data-hero-caption]');
  const counter = heroGallery.querySelector('[data-hero-counter]');
  const titles = [
    'نمای کامل بازو',
    'نمای روبه‌رو',
    'نمای جانبی',
    'ورودی برق و درگاه USB-C',
    'محدوده و درجات آزادی مفصل‌ها',
    'نمای انفجاری قطعات',
    'نقشه ابعاد دستگاه'
  ];
  const positions = ['0% 0%', '50% 0%', '100% 0%', '0% 100%', '50% 100%', '100% 100%'];
  let active = 0;
  const faDigits = value => String(value).replace(/\d/g, digit => '۰۱۲۳۴۵۶۷۸۹'[Number(digit)]);
  function showHeroImage(next) {
    active = (next + titles.length) % titles.length;
    const isOriginal = active === 0;
    mainImage.hidden = !isOriginal;
    frame.classList.toggle('is-sprite', !isOriginal);
    if (!isOriginal) frame.style.backgroundPosition = positions[active - 1];
    mainImage.alt = 'تصویر ۱: نمای کامل بازوی رباتیک فیروزه‌ای RP-01 با گیره زرد و پایه ROBO PARSA';
    frame.setAttribute('role', isOriginal ? 'presentation' : 'img');
    frame.setAttribute('aria-label', isOriginal ? '' : 'تصویر ' + faDigits(active + 1) + ': ' + titles[active]);
    caption.textContent = titles[active];
    counter.textContent = faDigits(active + 1) + ' / ' + faDigits(titles.length);
  }
  heroGallery.querySelectorAll('[data-hero-step]').forEach(button => {
    button.addEventListener('click', () => showHeroImage(active + Number(button.dataset.heroStep)));
  });
  showHeroImage(0);
}


// Touch swipe support for the homepage carousel; arrow buttons remain available.
if (heroGallery) {
  const swipeFrame = heroGallery.querySelector('.hero-gallery-frame');
  let touchStartX = null;
  swipeFrame.addEventListener('touchstart', event => {
    if (event.touches.length === 1) touchStartX = event.touches[0].clientX;
  }, { passive: true });
  swipeFrame.addEventListener('touchend', event => {
    if (touchStartX === null || !event.changedTouches.length) return;
    const delta = event.changedTouches[0].clientX - touchStartX;
    if (Math.abs(delta) > 42) {
      const rtlNext = delta < 0 ? 1 : -1;
      heroGallery.querySelector('[data-hero-step="' + rtlNext + '"]').click();
    }
    touchStartX = null;
  }, { passive: true });
  swipeFrame.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      heroGallery.querySelector(event.key === 'ArrowLeft' ? '[data-hero-step="1"]' : '[data-hero-step="-1"]').click();
    }
  });
}
