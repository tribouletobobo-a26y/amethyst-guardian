{
  // menu lateral no celular
  const side = document.getElementById('side'), btn = document.getElementById('menu');
  btn.addEventListener('click', () => { const o = side.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });
  document.addEventListener('click', e => { if (side.classList.contains('open') && !side.contains(e.target) && e.target !== btn) { side.classList.remove('open'); btn.setAttribute('aria-expanded', false); } });

  // busca (índice gerado em busca.json)
  const q = document.getElementById('q'), res = document.getElementById('res');
  let idx = null;
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const esc = s => s.replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const load = () => idx ? Promise.resolve(idx) : fetch('busca.json').then(r => r.json()).then(d => (idx = d.map(e => ({...e, n: norm(e.t + ' ' + (e.p || '')), b: norm(e.x)}))));
  const snippet = (x, w) => {
    const n = norm(x), i = n.indexOf(w); if (i < 0) return esc(x.slice(0, 120)) + '…';
    const a = Math.max(0, i - 50), s = x.slice(a, i + w.length + 70);
    return (a ? '…' : '') + esc(s).replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'i'), '<mark>$1</mark>') + '…';
  };
  const run = () => {
    const t = norm(q.value.trim());
    if (t.length < 2) { res.hidden = true; return; }
    load().then(d => {
      const words = t.split(/\s+/);
      const hits = d.map(e => {
        let sc = 0;
        for (const w of words) { if (e.n.includes(w)) sc += 10; else if (e.b.includes(w)) sc += 2; else return null; }
        return {e, sc: sc + (e.p ? 0 : 3)};
      }).filter(Boolean).sort((a, b) => b.sc - a.sc).slice(0, 12);
      res.innerHTML = hits.length ? hits.map(({e}) => `<a href="${esc(e.u)}">${esc(e.t)}<small>${esc(e.p ? e.p + ' · ' : '')}${esc(e.g)} — ${snippet(e.x, words[0])}</small></a>`).join('')
        : '<a>Nada encontrado.<small>Tente outra palavra, como “escudo”, “receita” ou “santuário”.</small></a>';
      res.hidden = false;
    }).catch(() => { res.innerHTML = '<a>A busca não carregou.<small>Abra a wiki pelo endereço do GitHub Pages.</small></a>'; res.hidden = false; });
  };
  q.addEventListener('input', run);
  q.addEventListener('focus', run);
  q.addEventListener('keydown', e => {
    if (e.key === 'Enter') { const a = res.querySelector('a[href]'); if (a) location.href = a.href; }
    if (e.key === 'Escape') { res.hidden = true; q.blur(); }
  });
  document.addEventListener('click', e => { if (!res.contains(e.target) && e.target !== q) res.hidden = true; });
  document.addEventListener('keydown', e => { if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); } });
}
