// The energy receipt: turns the calculator's current answers into a picture that can be saved or shared.
// Every figure comes from UBE.receipt() in the page itself; nothing is calculated here except the layout.
{
const W = 1080, H = 1350, PX = 110, PW = 860, IN = 58;            // the picture, and the paper hanging from its top edge
const PAPER = "#FBFAF5", INK = "#281114", SOFT = "#5F594C", GOLD = "#FFB648";
const SERIF = '"Young Serif",Georgia,serif', SANS = '"Instrument Sans",system-ui,sans-serif';
const ADDRESS = "universalbasicenergy.org/da/calculator";

const picture = (() => { let p; return () => p ??= new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = "../../calculator/art/dawn-1800.jpg"; }); })();

const soon = (p, ms = 2000) => Promise.race([p, new Promise(ok => setTimeout(ok, ms, null))]);   // never wait long for a font or the photograph

function lines(g, text, width) {
  const out = []; let row = "";
  for (const w of text.split(" ")) { const t = row ? row + " " + w : w; if (row && g.measureText(t).width > width) { out.push(row); row = w; } else row = t; }
  return out.concat(row);
}
// figures set in columns: every digit takes the same width
function figure(g, text, right, y) {
  const d = Math.max(..."0123456789".split("").map(c => g.measureText(c).width));
  g.textAlign = "center";
  for (const c of [...text].reverse()) { const w = /\d/.test(c) ? d : g.measureText(c).width; g.fillText(c, right - w / 2, y); right -= w; }
  g.textAlign = "left"; return right;
}

async function draw(R) {
  const photo = soon(picture());
  try { await soon(Promise.all(["400 60px Young Serif", "400 30px 'Instrument Sans'", "500 30px 'Instrument Sans'", "600 30px 'Instrument Sans'"].map(f => document.fonts.load(f)))); } catch (e) {}
  const film = await photo, c = document.createElement("canvas"); c.width = W; c.height = H;
  const g = c.getContext("2d"), L = PX + IN, X = PX + PW - IN, IW = X - L; g.textBaseline = "alphabetic";
  g.fillStyle = "rgb(40,17,20)"; g.fillRect(0, 0, W, H);
  if (film) { const s = H / film.height; g.drawImage(film, -.05 * film.width * s, 0, film.width * s, H); }

  let step = 44;
  const paper = y => {                                             // the paper, torn off at the foot
    g.save(); g.fillStyle = PAPER; g.beginPath(); g.moveTo(PX, -60); g.lineTo(PX, y);
    const n = 43, w = PW / n; for (let i = 0; i < n; i++) { g.lineTo(PX + (i + .5) * w, y + 13); g.lineTo(PX + (i + 1) * w, y); }
    g.lineTo(PX + PW, -60); g.closePath(); g.fill(); g.restore();
  };
  const body = () => {
    let y = 98;
    const rule = (at, dash) => { g.strokeStyle = INK; g.lineWidth = 2; g.setLineDash(dash ? [3, 7] : []); g.beginPath(); g.moveTo(L, at); g.lineTo(X, at); g.stroke(); g.setLineDash([]); };
    const text = (t, font, color, lead, width = IW) => { g.font = font; g.fillStyle = color; for (const row of lines(g, t, width)) { g.fillText(row, L, y); y += lead; } };
    text("Energikvittering", `400 68px ${SERIF}`, INK, 48);
    text(R.about, `500 29px ${SANS}`, INK, 38);
    text(R.kind + " " + R.basis, `400 24px ${SANS}`, SOFT, 32);
    y += 2; rule(y - 14); y += 24;
    g.font = `400 24px ${SANS}`; g.fillStyle = SOFT; g.textAlign = "right"; g.fillText(R.column, X, y); g.textAlign = "left";
    g.font = `600 30px ${SANS}`; g.fillStyle = INK; g.fillText(R.names.floor, L, y);
    const row = ([name, value, note], bold) => {
      y += step; g.font = `${bold ? 600 : 400} 31px ${SANS}`; g.fillStyle = INK; g.fillText(name, L, y); let from = L + g.measureText(name).width;
      if (note) { g.font = `400 23px ${SANS}`; g.fillStyle = SOFT; g.fillText(note, from + 12, y); from += 12 + g.measureText(note).width; g.fillStyle = INK; }
      g.font = `${bold ? 600 : 400} 31px ${SANS}`; const to = figure(g, value, X, y);
      if (!bold) { g.strokeStyle = "rgba(23,18,10,.38)"; g.lineWidth = 2.4; g.lineCap = "round"; g.setLineDash([.1, 9]); g.beginPath(); g.moveTo(from + 14, y - 2); g.lineTo(to - 12, y - 2); g.stroke(); g.setLineDash([]); g.lineCap = "butt"; }
    };
    for (const r of R.rows.filter(r => r.floor)) row([r.name, r.value, r.note]);
    row([R.names.floor + ", i alt", R.floorSum], true);
    y += 14; for (const r of R.rows.filter(r => !r.floor)) row([r.name, r.value, r.note]);
    row([R.names.all + ", i alt", R.sum], true);
    // the total: the range, marked in gold
    y += 26; g.fillStyle = GOLD; g.fillRect(PX, y, PW, 150);
    g.fillStyle = INK; g.font = `600 30px ${SANS}`; g.fillText(R.names.all, L, y + 64); g.font = `400 26px ${SANS}`; g.fillText(R.unit, L, y + 100);
    let size = 104; const wide = () => { g.font = `400 ${size}px ${SERIF}`; return g.measureText(R.range).width; }; while (wide() > IW - 250) size -= 2;
    g.textAlign = "right"; g.fillText(R.range, X, y + 75 + size * .33); g.textAlign = "left"; y += 150;
    // the bar code: one bar for each need, as wide as its energy
    y += 26; const gap = 9, all = R.rows.reduce((a, r) => a + r.kwh, 0), room = IW - gap * (R.rows.length - 1); let x = L;
    for (const r of R.rows) { const w = room * r.kwh / all; if (r.note) for (let i = 0; i < w; i += 9) g.fillRect(x + i, y, Math.min(5, w - i), 62); else g.fillRect(x, y, w, 62); x += w + gap; }
    y += 62 + 30;
    text(R.small, `400 21px ${SANS}`, SOFT, 28);
    y += 14; g.font = `600 29px ${SANS}`; g.fillStyle = INK; g.fillText(ADDRESS, L, y);
    return y + 34;
  };
  g.save(); g.globalAlpha = 0; let foot = body(); while (foot > H - 38 && step > 34) { step--; foot = body(); } g.restore();   // unseen, until the paper is short enough for the picture
  paper(foot); body(); c.foot = foot + 13;
  return c;
}

// ---------- the window that shows it
const css = document.createElement("style");
css.textContent = `.rc{margin:auto;width:min(1000px,calc(100vw - 24px));max-width:none;max-height:calc(100dvh - 24px);padding:0;border:1px solid rgba(255,255,255,.16);border-radius:0;background:rgb(40,17,20);color:#fff;overflow:auto}
html:has(.rc[open]){overflow:hidden}
.rc::backdrop{background:rgba(24,9,11,.78)}
.rc .in{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center}
.rc img{display:block;height:min(82dvh,860px,62vw);aspect-ratio:4/5;width:auto;-webkit-touch-callout:default}
.rc .tx{padding:clamp(20px,3vw,40px)}
.rc h2{font-size:clamp(26px,2.6vw,36px)}.rc p{margin:.7em 0 0;color:rgba(255,255,255,.88)}
.rc .do{display:grid;gap:10px;margin-top:22px}.rc .do .btn{width:100%}.rc .said{min-height:1.5em;font-size:14px;color:rgba(255,255,255,.7)}
@media(max-width:900px) and (max-aspect-ratio:1/1){.rc .in{grid-template-columns:minmax(0,1fr)}.rc img{width:min(100%,56dvh);height:auto;margin:0 auto}.rc .tx{padding:18px 18px 22px}.rc .do{margin-top:14px}}
@media(prefers-reduced-motion:no-preference){.rc[open] img.go{animation:rcprint 1.1s steps(22) both}@keyframes rcprint{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0)}}}`;
document.head.append(css);

const box = document.createElement("dialog"); box.className = "rc"; box.setAttribute("aria-labelledby", "rch");
box.innerHTML = `<div class="in"><img alt="" width="${W}" height="${H}"><div class="tx"><h2 id="rch" tabindex="-1">Din energikvittering</h2><p>Den viser de svar, du gav. Se den igennem, før du deler den.</p><p>Bag den: fiskere på arbejde nær vindmøller. Foto: Pexels.</p>
<div class="do"><button type="button" class="btn" data-do="share">Del</button><button type="button" class="btn" data-do="save">Gem billedet</button><button type="button" class="btn ghost" data-do="copy">Kopiér en billedtekst</button><button type="button" class="btn ghost" data-do="close">Luk</button></div><p class="said" role="status"></p></div></div>`;
document.body.append(box);
const img = box.querySelector("img"), said = box.querySelector(".said"), at = k => box.querySelector(`[data-do=${k}]`);
const say = t => { said.textContent = t; said.scrollIntoView({block: "nearest"}); };
let file = null, R = null, address = "";

async function open() {
  R = window.UBE.receipt(); const c = await draw(R), blob = await new Promise(ok => c.toBlob(ok, "image/png"));
  if (!blob) return;
  file = new File([blob], `energikvittering-${{day: "dag", week: "uge", month: "maaned", year: "aar"}[R.per]}.png`, {type: "image/png"});
  if (address) URL.revokeObjectURL(address); address = URL.createObjectURL(blob);
  img.classList.remove("go"); img.src = address; img.alt = R.alt; said.textContent = "";
  let can = false; try { can = !!navigator.canShare && navigator.canShare({files: [file]}); } catch (e) {}
  at("share").hidden = !can; at("save").classList.toggle("ghost", can);
  try { await img.decode(); } catch (e) {}
  if (!box.open) box.showModal(); void img.offsetWidth; img.classList.add("go"); box.scrollTop = 0; box.querySelector("h2").focus({preventScroll: true});
}
at("share").onclick = async () => { try { await navigator.share({files: [file], text: R.caption}); } catch (e) { if (e.name !== "AbortError") say("Deling kunne ikke åbnes her. Gem billedet i stedet."); } };
at("save").onclick = async () => {
  if (window.UBE_SAVE) { say(await window.UBE_SAVE(file)); return; }   // set only by the preview copy, where the browser's own download is blocked
  const a = Object.assign(document.createElement("a"), {href: address, download: file.name}); document.body.append(a); a.click(); a.remove(); say("Billedet gemmes.");
};
at("copy").onclick = async () => { try { await navigator.clipboard.writeText(R.caption); say("Billedteksten er kopieret."); } catch (e) { say("Kopiér denne tekst: " + R.caption); } };
at("close").onclick = () => box.close();
box.onclick = e => { if (e.target === box) box.close(); };
window.UBE.openReceipt = open; window.UBE.drawReceipt = draw;
document.addEventListener("click", e => { if (e.target.closest("[data-receipt]")) open(); });
}
