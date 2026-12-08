/* Formulaires (newsletter, contact) envoyés par FormSubmit vers la boîte mail de l'équipe. */
(function () {
  'use strict';
  var BOITE = 'mediflow.eip@gmail.com';
  var ENVOI = 'https://formsubmit.co/ajax/' + BOITE;
  var SUJETS = { newsletter: 'Mediflow · nouvelle inscription à la newsletter', contact: 'Mediflow · nouveau message de contact' };

  function dire(el, txt, cls, mailto) {
    el.className = 'msg ' + (cls || '');
    el.textContent = txt;
    if (mailto) {
      el.appendChild(document.createTextNode(' '));
      var a = document.createElement('a');
      a.href = 'mailto:' + BOITE + '?subject=' + encodeURIComponent(mailto);
      a.textContent = 'Écrire directement à ' + BOITE;
      el.appendChild(a);
    }
  }

  Array.prototype.forEach.call(document.querySelectorAll('form[data-form]'), function (form) {
    var type = form.getAttribute('data-form');
    var msg = form.querySelector('.msg');
    var bouton = form.querySelector('button[type=submit]');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.checkValidity()) {
        var bad = form.querySelector(':invalid');
        dire(msg, bad && bad.type === 'email' ? 'Cette adresse mail ne semble pas valide.' : 'Merci de remplir les champs obligatoires.', 'err');
        if (bad) bad.focus();
        return;
      }
      var champs = {};
      Array.prototype.forEach.call(form.elements, function (el) { if (el.name) champs[el.name] = el.value.trim(); });
      if (champs._honey) return;
      delete champs._honey;
      champs._subject = SUJETS[type] || 'Mediflow · formulaire du site';
      champs._template = 'table';
      champs.page = location.href;
      bouton.disabled = true;
      dire(msg, 'Envoi…');
      fetch(ENVOI, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(champs) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || 'refus'); }); })
        .then(function () {
          form.reset();
          dire(msg, type === 'newsletter' ? 'C\'est noté, vous recevrez nos prochaines nouvelles.' : 'Merci, votre message est bien parti. Nous vous répondons rapidement.', 'ok');
        })
        .catch(function () {
          dire(msg, 'L\'envoi n\'a pas fonctionné.', 'err', type === 'newsletter' ? 'Inscription à la newsletter' : 'Contact depuis le site');
        })
        .then(function () { bouton.disabled = false; });
    });
  });

  Array.prototype.forEach.call(document.querySelectorAll('[data-copy]'), function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-copy'), txt = b.textContent;
      var fini = function () { b.textContent = 'Lien copié'; setTimeout(function () { b.textContent = txt; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(fini, function () { prompt('Copiez ce lien :', url); });
      else prompt('Copiez ce lien :', url);
    });
  });
})();
