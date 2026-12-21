/* Modulo di adesione (#29): invia al servizio del progetto, senza account GitHub. Nessuna libreria, nessun altro dominio tranne l'indirizzo del servizio. */
(function () {
  var f = document.getElementById("adesione"); if (!f) return;
  var esito = document.getElementById("adesione-esito"), invia = f.querySelector("button[type=submit]");
  f.elements.aperto.value = String(Date.now());
  function tipo() { var r = f.querySelector("input[name=tipo]:checked"); return r ? r.value : ""; }
  function mostra() {
    var t = tipo();
    Array.prototype.forEach.call(f.querySelectorAll("[data-per]"), function (b) {
      var si = b.getAttribute("data-per") === t; b.hidden = !si;
      Array.prototype.forEach.call(b.querySelectorAll("input,textarea"), function (c) { c.disabled = !si; });
    });
  }
  f.addEventListener("change", mostra); mostra();
  function dire(testo, errore) { esito.textContent = testo; esito.className = errore ? "text-danger" : "text-success"; esito.focus(); }
  f.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!tipo()) return dire("Scegli prima se sei un'associazione o un'azienda.", true);
    if (!f.checkValidity()) { f.reportValidity(); return; }
    var d = {}; Array.prototype.forEach.call(f.elements, function (c) {
      if (!c.name || c.disabled || c.type === "submit") return;
      if (c.type === "radio") { if (c.checked) d[c.name] = c.value; } else if (c.type === "checkbox") d[c.name] = c.checked; else d[c.name] = c.value;
    });
    invia.disabled = true; dire("Invio in corso…", false);
    fetch(f.getAttribute("data-endpoint"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
      .then(function (r) {
        if (r.ok) {
          f.reset(); f.elements.aperto.value = String(Date.now()); mostra();
          dire("Grazie! Abbiamo ricevuto la richiesta" + (r.ticket ? " (ticket n. " + r.ticket + ")" : "") + ". Entra anche nel gruppo Telegram per dire come vuoi contribuire.", false);
        } else { dire(r.errore || "Non siamo riusciti a inviare. Scrivici nel gruppo Telegram.", true); }
      })
      .catch(function () { dire("Non siamo riusciti a inviare. Scrivici nel gruppo Telegram.", true); })
      .then(function () { invia.disabled = false; });
  });
})();
