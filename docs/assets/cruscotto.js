/* Spiegazioni al passaggio del mouse, con il focus o con un tocco, per gli elementi con data-tip (#19). */
(function () {
  var tip = null;
  function mostra(el) {
    nascondi();
    tip = document.createElement('div');
    tip.className = 'vc-tip'; tip.setAttribute('role', 'tooltip');
    tip.textContent = el.getAttribute('data-tip');
    document.body.appendChild(tip);
    var r = el.getBoundingClientRect(), w = tip.offsetWidth;
    var x = Math.min(Math.max(8, r.left + window.scrollX), window.scrollX + document.documentElement.clientWidth - w - 8);
    tip.style.left = x + 'px'; tip.style.top = (r.bottom + window.scrollY + 6) + 'px';
  }
  function nascondi() { if (tip) { tip.remove(); tip = null; } }
  function trova(t) { return t && t.closest ? t.closest('[data-tip]') : null; }
  document.addEventListener('mouseover', function (ev) { var el = trova(ev.target); if (el) mostra(el); });
  document.addEventListener('mouseout', function (ev) { if (trova(ev.target)) nascondi(); });
  document.addEventListener('focusin', function (ev) { var el = trova(ev.target); if (el) mostra(el); });
  document.addEventListener('focusout', nascondi);
  document.addEventListener('click', function (ev) { var el = trova(ev.target); if (el) mostra(el); else nascondi(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') nascondi(); });
})();
