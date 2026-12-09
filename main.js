const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

// ── Landing: type the name (the full text is in the HTML for no-JS and crawlers)
{
  const el = document.getElementById('typed');
  const text = el.dataset.text;
  if (!reduced) {
    el.textContent = '';
    let i = 0;
    const tick = () => {
      el.textContent = text.slice(0, ++i);
      if (i < text.length) setTimeout(tick, /\s/.test(text[i - 1]) ? 220 : 70 + Math.random() * 90);
    };
    setTimeout(tick, 500);
  }
}

// ── Packet diagram: SENSOR_DATA carrying one chunk with one sensor reading
{
  const fields = [
    ['packet_type', 1, 'uint8 · 3 = sensor data', '--fuel'],
    ['version', 1, 'uint8', '--fuel'],
    ['timestamp', 4, 'uint32 · ms', '--fuel'],
    ['num_chunks', 1, 'uint8', '--gn2'],
    ['num_sensors', 1, 'uint8', '--gn2'],
    ['chunk.timestamp', 4, 'uint32 · ms', '--gse-low'],
    ['sensor_id', 1, 'uint8', '--gse-mid'],
    ['data', 4, 'uint32 · raw ADC', '--gse-mid'],
  ];
  const grid = document.getElementById('packet');
  const legend = document.getElementById('packet-legend');
  let off = 0;
  for (const [name, len, desc, c] of fields) {
    const nodes = [];
    for (let i = 0; i < len; i++) {
      const b = document.createElement('div');
      b.className = 'b';
      b.style.setProperty('--c', css(c));
      b.textContent = String(off++).padStart(2, '0');
      grid.append(b);
      nodes.push(b);
    }
    for (const t of [`+${off - len}`, name, desc]) {
      const s = document.createElement('span');
      s.textContent = t;
      legend.append(s);
      nodes.push(s);
    }
    for (const n of nodes) {
      n.addEventListener('mouseenter', () => nodes.forEach((m) => m.classList.add('on')));
      n.addEventListener('mouseleave', () => nodes.forEach((m) => m.classList.remove('on')));
    }
  }
}

// ── Gradescope demo: an event flips when "submitted"
document.querySelectorAll('#cal .ev').forEach((ev) => {
  ev.addEventListener('click', () => {
    const done = ev.classList.toggle('done');
    const name = ev.textContent.replace(/^\S+\s|\s\((Due|Submitted)\)$/g, '');
    ev.textContent = done ? `✅ ${name} (Submitted)` : `⬜ ${name} (Due)`;
  });
});

// ── Gater: the Transmit Mode word the CMX865A driver writes for one DTMF key
{
  const key = { ch: '5', code: 0x5 }; // dtmfSymbolFromChar('5')
  const fields = [ // [name, high bit, low bit, value, meaning, colour]
    ['TX mode', 15, 12, 0b0001, 'DTMF', '--lox'],
    ['TX level', 11, 9, 0b111, '0 dB', '--gse-low'],
    ['reserved', 8, 8, 0, '', '--ink-4'],
    ['DTMF twist', 7, 5, 0b000, 'none', '--gse-mid'],
    ['tone enable', 4, 4, 1, 'on', '--gn2'],
    ['symbol', 3, 0, key.code, `key '${key.ch}'`, '--fuel'],
  ];
  const word = fields.reduce((w, [, hi, lo, v]) => w | (v << lo), 0);
  const hex = (n) => `0x${n.toString(16).toUpperCase().padStart(2, '0')}`;
  document.getElementById('cbus-msb').textContent = hex(word >> 8);
  document.getElementById('cbus-lsb').textContent = hex(word & 0xff);

  const grid = document.getElementById('cbus');
  const legend = document.getElementById('cbus-legend');
  for (const [name, hi, lo, v, meaning, c] of fields) {
    const nodes = [];
    for (let b = hi; b >= lo; b--) {
      const cell = document.createElement('div');
      cell.className = 'b';
      cell.style.setProperty('--c', css(c));
      cell.innerHTML = `<small>b${b}</small>${(word >> b) & 1}`;
      grid.append(cell);
      nodes.push(cell);
    }
    const width = hi - lo + 1;
    const bits = v.toString(2).padStart(width, '0');
    for (const t of [hi === lo ? `b${hi}` : `b${hi}–${lo}`, name, meaning ? `${bits} · ${meaning}` : bits]) {
      const span = document.createElement('span');
      span.textContent = t;
      legend.append(span);
      nodes.push(span);
    }
    for (const n of nodes) {
      n.addEventListener('mouseenter', () => nodes.forEach((m) => m.classList.add('on')));
      n.addEventListener('mouseleave', () => nodes.forEach((m) => m.classList.remove('on')));
    }
  }
}

// ── Respect reduced motion: no autoplaying video
if (reduced) document.querySelectorAll('video[autoplay]').forEach((v) => { v.removeAttribute('autoplay'); v.pause(); v.controls = true; });

// ── Gradescope: live count of people who opened the public setup page (GoatCounter)
// GoatCounter caches each counter URL for 4 h. A different pre-launch start date per
// 10-minute window is a new URL with the same all-time count, so it stays fresh.
const gsStart = new Date(Date.UTC(2000, 0, 1) + (Math.floor(Date.now() / 6e5) % 9000) * 864e5).toISOString().slice(0, 10);
fetch('https://theoparker.goatcounter.com/counter/' + encodeURIComponent('/gradescope/') + '.json?start=' + gsStart)
  .then((r) => (r.ok ? r.json() : Promise.reject()))
  .then(({ count }) => {
    const el = document.getElementById('gs-users');
    el.textContent = `● ${count} visitors`;
    el.hidden = false;
  })
  .catch(() => {}); // counter off or blocked: leave the line hidden
