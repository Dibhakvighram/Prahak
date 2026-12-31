document.addEventListener('DOMContentLoaded', () => {
  const cfgEl = document.getElementById('checkout-config');
  if (!cfgEl) return;

  const gstRate = Number(cfgEl.dataset.gst || 5);
  const deliveryFeePaise = Number(cfgEl.dataset.deliveryFee || 4900);
  const freeThresholdPaise = Number(cfgEl.dataset.freeThreshold || 99900);

  let orderType = 'delivery';
  const formatINR = (paise) => `₹${(paise / 100).toFixed(2)}`;

  function renderCheckout() {
    const cart = readCart();
    const listEl = document.getElementById('checkout-cart-list');
    const subEl = document.getElementById('sum-subtotal');
    const taxEl = document.getElementById('sum-tax');
    const dlvEl = document.getElementById('sum-delivery');
    const totalEl = document.getElementById('sum-total');
    const hintEl = document.getElementById('sum-hint');

    if (cart.length === 0) {
      listEl.innerHTML = `<p style="color:var(--charcoal-muted);text-align:center;padding:2rem 0;">Your cart is empty. <a href="/" style="color:var(--terracotta);font-weight:600;">Browse Godavari &amp; Hak Specials</a></p>`;
      subEl.textContent = '₹0.00';
      taxEl.textContent = '₹0.00';
      dlvEl.textContent = '₹0.00';
      totalEl.textContent = '₹0.00';
      hintEl.textContent = '';
      return;
    }

    let subtotal = 0;
    listEl.innerHTML = cart.map((item) => {
      const line = item.price_paise * item.quantity;
      subtotal += line;
      return `
        <div class="cart-row">
          <div style="display:flex;align-items:center;gap:0.75rem;min-width:0;">
            <img src="${item.image_url}" alt="${item.name}" style="width:54px;height:54px;border-radius:8px;object-fit:cover;flex-shrink:0;" />
            <div style="min-width:0;">
              <strong style="display:block;color:var(--forest);font-size:0.95rem;">${item.name}</strong>
              <span style="font-size:0.78rem;color:var(--charcoal-muted);">${formatINR(item.price_paise)} each</span>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:0.65rem;flex-shrink:0;">
            <div class="qty-controls">
              <button type="button" class="qty-btn" data-action="dec" data-id="${item.menu_item_id}">−</button>
              <span style="font-size:0.85rem;font-weight:600;min-width:16px;text-align:center;">${item.quantity}</span>
              <button type="button" class="qty-btn plus" data-action="inc" data-id="${item.menu_item_id}">+</button>
            </div>
            <strong style="min-width:74px;text-align:right;font-size:0.9rem;">${formatINR(line)}</strong>
            <button type="button" data-action="rem" data-id="${item.menu_item_id}" aria-label="Remove item" style="background:none;border:none;color:#9f1239;cursor:pointer;font-size:1.1rem;">&times;</button>
          </div>
        </div>
      `;
    }).join('');

    const tax = Math.round(subtotal * (gstRate / 100));
    const dlv = orderType === 'delivery' ? (subtotal >= freeThresholdPaise ? 0 : deliveryFeePaise) : 0;
    const total = subtotal + tax + dlv;

    subEl.textContent = formatINR(subtotal);
    taxEl.textContent = formatINR(tax);
    dlvEl.textContent = dlv === 0 ? 'FREE' : formatINR(dlv);
    totalEl.textContent = formatINR(total);

    if (orderType === 'delivery') {
      hintEl.textContent = subtotal < freeThresholdPaise
        ? `Add ${formatINR(freeThresholdPaise - subtotal)} more for free direct delivery.`
        : 'Free direct delivery unlocked!';
    } else {
      hintEl.textContent = '';
    }
  }

  document.getElementById('checkout-cart-list').addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-action]');
    if (!btn) return;
    const id = Number(btn.dataset.id);
    const action = btn.dataset.action;
    let cart = readCart();
    const item = cart.find((x) => x.menu_item_id === id);
    if (!item) return;

    if (action === 'inc') item.quantity += 1;
    if (action === 'dec') item.quantity -= 1;
    if (action === 'rem' || item.quantity <= 0) {
      cart = cart.filter((x) => x.menu_item_id !== id);
    }
    writeCart(cart);
    renderCheckout();
  });

  const addrWrap = document.getElementById('delivery-address-wrap');
  document.querySelectorAll('.order-type-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      orderType = btn.dataset.type;
      document.querySelectorAll('.order-type-btn').forEach((b) => b.classList.toggle('active', b === btn));
      addrWrap.classList.toggle('hidden', orderType !== 'delivery');
      renderCheckout();
    });
  });

  const payBtn = document.getElementById('pay-now-btn');
  const errBox = document.getElementById('checkout-error');

  payBtn.addEventListener('click', async () => {
    errBox.classList.add('hidden');
    const cart = readCart();
    if (!cart.length) {
      errBox.textContent = 'Your cart is empty.';
      errBox.classList.remove('hidden');
      return;
    }

    const name = document.getElementById('cust-name').value.trim();
    const phone = document.getElementById('cust-phone').value.trim();
    const email = document.getElementById('cust-email').value.trim();
    const address = document.getElementById('cust-address').value.trim();

    if (!name || !phone || !email) {
      errBox.textContent = 'Please complete your name, phone, and email.';
      errBox.classList.remove('hidden');
      return;
    }
    if (orderType === 'delivery' && address.length < 8) {
      errBox.textContent = 'Please provide a complete delivery address for direct delivery.';
      errBox.classList.remove('hidden');
      return;
    }

    payBtn.disabled = true;
    payBtn.textContent = 'Proceeding to Payment...';
    try {
      const orderRes = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customer_name: name,
          phone,
          email,
          order_type: orderType,
          delivery_address: orderType === 'delivery' ? address : null,
          items: cart.map((i) => ({ menu_item_id: i.menu_item_id, quantity: i.quantity })),
        }),
      });
      const orderData = await orderRes.json();
      if (!orderRes.ok) {
        throw new Error(orderData.detail?.[0]?.msg || orderData.detail || 'Could not create order.');
      }
      // Redirect directly to the standalone payment page (no Razorpay!)
      window.location.href = `/payment?order_id=${orderData.id}`;
    } catch (err) {
      errBox.textContent = err.message || 'Could not proceed to payment.';
      errBox.classList.remove('hidden');
      payBtn.disabled = false;
      payBtn.textContent = 'Proceed to Payment';
    }
  });

  renderCheckout();
});
