// Card behaviour: QR to the main website, full-screen QR, native share with copy fallback.
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var site = document.body.dataset.site || location.origin;
  var target = site.replace(/\/$/, '') + '/';
  var name = document.body.dataset.name;

  function qrSvg() {
    var q = qrcode(0, 'M');
    q.addData(target);
    q.make();
    return q.createSvgTag({ cellSize: 4, margin: 8, scalable: true, title: 'QR code to ' + target });
  }
  try { var svg = qrSvg(); $('qrbox').innerHTML = svg; $('fullqr').innerHTML = svg; }
  catch (e) { $('qrbox').textContent = target; }

  var lock = null;
  function openFull() {
    $('full').hidden = false;
    if (navigator.wakeLock) navigator.wakeLock.request('screen').then(function (l) { lock = l; }).catch(function () {});
    $('close').focus();
  }
  function closeFull() {
    $('full').hidden = true;
    if (lock) { lock.release().catch(function () {}); lock = null; }
    $('qr').focus();
  }
  $('qr').addEventListener('click', openFull);
  $('close').addEventListener('click', closeFull);
  $('full').addEventListener('click', function (e) { if (e.target === $('full')) closeFull(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !$('full').hidden) closeFull(); });

  var t;
  function toast(msg) { $('toast').textContent = msg; clearTimeout(t); t = setTimeout(function () { $('toast').textContent = ''; }, 3000); }

  $('share').addEventListener('click', function () {
    var url = location.href.split('#')[0].split('?')[0];
    var data = { title: name + ' · Cahaya Mahligai', text: name + ' from Cahaya Mahligai kompang. Save my contact or book us here:', url: url };
    if (navigator.share) {
      navigator.share(data).catch(function (e) { if (e && e.name !== 'AbortError') copy(url); });
    } else copy(url);
  });
  function copy(url) {
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () { toast('Link copied. Paste it into WhatsApp or a message.'); }, function () { toast(url); });
    else toast(url);
  }
})();
