// OVS — Online Voting System JS

document.addEventListener('DOMContentLoaded', () => {

  // ── Vote option selection ──
  document.querySelectorAll('.vote-option').forEach(opt => {
    opt.addEventListener('click', () => {
      document.querySelectorAll('.vote-option').forEach(o => o.classList.remove('selected'));
      opt.classList.add('selected');
      const radio = opt.querySelector('input[type="radio"]');
      if (radio) radio.checked = true;
    });
  });

  // ── Animate result bars ──
  const bars = document.querySelectorAll('.result-bar-fill[data-pct]');
  if (bars.length) {
    setTimeout(() => {
      bars.forEach(bar => {
        bar.style.width = bar.dataset.pct + '%';
      });
    }, 200);
  }

  // ── Auto-dismiss alerts ──
  document.querySelectorAll('.alert[data-auto-dismiss]').forEach(alert => {
    setTimeout(() => {
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-8px)';
      alert.style.transition = 'all .4s';
      setTimeout(() => alert.remove(), 400);
    }, 4000);
  });

  // ── Confirm dangerous actions ──
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });

  // ── Animate numbers ──
  document.querySelectorAll('.stat-value[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count, 10);
    let current = 0;
    const step = Math.max(1, Math.floor(target / 40));
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString();
      if (current >= target) clearInterval(timer);
    }, 30);
  });

});
