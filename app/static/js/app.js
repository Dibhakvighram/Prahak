const CART_KEY = 'prahak_cart_v1';

function readCart() {
  try {
    return JSON.parse(localStorage.getItem(CART_KEY) || '[]');
  } catch (e) {
    return [];
  }
}

function writeCart(cart) {
  try {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
  } catch (e) {}
  updateHeaderBadge();
}

function updateHeaderBadge() {
  const badge = document.getElementById('header-cart-badge');
  if (!badge) return;
  const totalQty = readCart().reduce((sum, item) => sum + item.quantity, 0);
  badge.textContent = String(totalQty);
  badge.classList.toggle('hidden', totalQty === 0);
}

let toastTimer = null;
function showToast(message) {
  const el = document.getElementById('toast');
  if (!el) return;
  el.textContent = message;
  el.classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add('hidden'), 2600);
}

function addItemToCart({ id, name, pricePaise, image }) {
  const cart = readCart();
  const existing = cart.find((x) => x.menu_item_id === id);
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({ menu_item_id: id, name, price_paise: pricePaise, image_url: image, quantity: 1 });
  }
  writeCart(cart);
  showToast(`${name} added to cart.`);
}

document.addEventListener('DOMContentLoaded', () => {
  updateHeaderBadge();

  // Sticky header shadow
  const header = document.getElementById('site-header');
  if (header) {
    window.addEventListener('scroll', () => {
      header.classList.toggle('scrolled', window.scrollY > 30);
    }, { passive: true });
  }

  // Hamburger mobile nav
  const burger = document.getElementById('hamburger-btn');
  const mobileMenu = document.getElementById('mobile-menu');
  if (burger && mobileMenu) {
    burger.addEventListener('click', () => {
      const open = mobileMenu.classList.toggle('open');
      burger.setAttribute('aria-expanded', String(open));
    });
    mobileMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        mobileMenu.classList.remove('open');
        burger.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // Add to Cart buttons
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.add-to-cart-btn');
    if (!btn) return;
    addItemToCart({
      id: Number(btn.dataset.id),
      name: btn.dataset.name,
      pricePaise: Number(btn.dataset.pricePaise),
      image: btn.dataset.image,
    });
  });

  // Menu category tabs & dietary filters
  const menuCards = Array.from(document.querySelectorAll('.menu-card'));
  let selectedCategory = 'All';
  let selectedDiet = 'All';

  function applyMenuFilters() {
    menuCards.forEach((card) => {
      const catOk = selectedCategory === 'All' || card.dataset.category === selectedCategory;
      const dietOk = selectedDiet === 'All' || (card.dataset.diet || '').toLowerCase().includes(selectedDiet.toLowerCase());
      card.classList.toggle('hidden', !(catOk && dietOk));
    });
  }

  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      selectedCategory = btn.dataset.category;
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b === btn));
      applyMenuFilters();
    });
  });

  document.querySelectorAll('.filter-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      selectedDiet = btn.dataset.diet;
      document.querySelectorAll('.filter-btn').forEach((b) => b.classList.toggle('active', b === btn));
      applyMenuFilters();
    });
  });

  // Gallery Lightbox
  const galleryBtns = Array.from(document.querySelectorAll('.gallery-item'));
  const lightbox = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const lbCap = document.getElementById('lightbox-caption');
  let lbIndex = 0;

  function showLightbox(idx) {
    if (!lightbox || !galleryBtns.length) return;
    lbIndex = (idx + galleryBtns.length) % galleryBtns.length;
    const item = galleryBtns[lbIndex];
    lbImg.src = item.dataset.src;
    lbImg.alt = item.dataset.caption;
    lbCap.textContent = item.dataset.caption;
    lightbox.classList.add('open');
  }

  if (lightbox && galleryBtns.length) {
    galleryBtns.forEach((btn) => {
      btn.addEventListener('click', () => showLightbox(Number(btn.dataset.index)));
    });
    document.getElementById('lightbox-close')?.addEventListener('click', () => lightbox.classList.remove('open'));
    document.getElementById('lightbox-prev')?.addEventListener('click', () => showLightbox(lbIndex - 1));
    document.getElementById('lightbox-next')?.addEventListener('click', () => showLightbox(lbIndex + 1));
    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox) lightbox.classList.remove('open');
    });
    document.addEventListener('keydown', (e) => {
      if (!lightbox.classList.contains('open')) return;
      if (e.key === 'Escape') lightbox.classList.remove('open');
      if (e.key === 'ArrowLeft') showLightbox(lbIndex - 1);
      if (e.key === 'ArrowRight') showLightbox(lbIndex + 1);
    });
  }

  // Table Reservation Form -> POST /api/reservations
  const resForm = document.getElementById('reservation-form');
  const resDate = document.getElementById('res-date');
  if (resDate) {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    resDate.min = new Date().toISOString().split('T')[0];
    resDate.value = tomorrow.toISOString().split('T')[0];
  }

  if (resForm) {
    resForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const errBox = document.getElementById('res-error');
      const okBox = document.getElementById('res-success');
      const btn = document.getElementById('res-submit-btn');
      errBox.classList.add('hidden');
      okBox.classList.add('hidden');

      const payload = {
        customer_name: document.getElementById('res-name').value.trim(),
        contact: document.getElementById('res-contact').value.trim(),
        reservation_date: document.getElementById('res-date').value,
        reservation_time: document.getElementById('res-time').value,
        party_size: Number(document.getElementById('res-guests').value),
        special_requests: document.getElementById('res-requests').value.trim() || null,
      };

      btn.disabled = true;
      btn.textContent = 'Booking...';
      try {
        const res = await fetch('/api/reservations', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail?.[0]?.msg || data.detail || 'Could not confirm reservation.');
        }
        okBox.textContent = `Confirmed! Ref ${data.confirmation_code} for ${data.party_size} guest(s) on ${data.reservation_date} at ${data.reservation_time}.`;
        okBox.classList.remove('hidden');
        resForm.reset();
        if (resDate) {
          const tmr = new Date();
          tmr.setDate(tmr.getDate() + 1);
          resDate.value = tmr.toISOString().split('T')[0];
        }
      } catch (err) {
        errBox.textContent = err.message || 'Unable to submit reservation.';
        errBox.classList.remove('hidden');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Confirm Reservation';
      }
    });
  }
});

document.addEventListener('click', async (e) => {
  if (e.target.closest('#logout-btn') || e.target.closest('#mobile-logout-btn')) {
    await fetch('/api/auth/logout', { method: 'POST' });
    window.location.href = '/login';
  }
});
