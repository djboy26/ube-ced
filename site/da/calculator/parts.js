// Buttons, sliders, the list of every item and the ending. Every figure comes from UBE (model.js).
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids.filter(k => k != null)); return n; };
const CALM = matchMedia("(prefers-reduced-motion:reduce)").matches;
const COVERED = () => document.hidden || !!document.querySelector("dialog[open]");   // nothing behind an open window needs drawing
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
// items that move with another amount
const HINT = {...Object.fromEntries(["C_01", "C_03", "V_01", "H_01", "H_03"].map(k => [k, "følger gulvarealet"])), TR_01L: "følger antal km", TR_01E: "følger antal km", TR_02: "følger antal km", ...Object.fromEntries(["C_04", "A_02", "A_03", "CM_02", "CM_05", "CM_06"].map(k => [k, "deles i hjemmet"])), F_25: "følger maden"};
// under the slider of an amount that needs a word
const WHY = {area: "Indtil du ændrer det: 10 m² til hver person, 20 m² fælles og væggene oveni.", km: "80 % med bus og tog, 15 % i bil, 5 % på cykel."};
const UI = {
  // one row of choices: [label, small print, is it chosen, choose it]
  opts(label, list, after) {
    const w = el("div", {className: "opts"}); w.setAttribute("role", "group"); w.setAttribute("aria-label", label);
    const mark = () => list.forEach((o, i) => w.children[i].setAttribute("aria-pressed", o[2]() ? "true" : "false"));
    for (const o of list) { const b = el("button", {type: "button"}, o[0]); if (o[1]) b.append(el("small", {textContent: o[1]})); b.onclick = () => { o[3](); mark(); after(); }; w.append(b); }
    w.sync = mark; mark(); return w;
  },
  // a slider for one amount of the model, in the period shown. top: the largest value on the slider, in the model's own unit; typed: the item's name, adds a box to type in
  // where a slider stops: whole people, litres and half years, everything else as it comes
  step: f => f.id === "hh" || f.id === "hotwater" ? 1 : f.unit === "years" ? f.step : 0,
  set(f, v) { v = clamp(v, f.min, f.max); if (f.id === "hh") UI.home(v); else { UBE.S.vals[f.id] = v; if (f.id === "area") UBE.S.areaTouched = true; } },   // the floor space follows the people until it is set by hand
  unit: f => UBE.unitOf(f),
  GRID: "Det ændrer kun den elektricitet, der laves i Danmark. Brændsler til fjernvarme og ting fremstillet i udlandet forbliver, som de er.",
  slide(id, after, label, top, typed) {
    const f = UBE.F[id], S = UBE.S, big = Math.max(top ?? UI.top(f), S.vals[id]);
    const r = el("input", {type: "range", min: UBE.toShow(f, f.min), max: UBE.toShow(f, big), step: "any"}), o = el("output"), name = label ?? UBE.labOf(f), w = el(typed ? "div" : "label", {className: "sl"}, el("span", {textContent: name}), o, r);
    const box = typed ? el("input", {type: "number", className: "num", min: 0, step: "any", inputMode: "decimal"}) : null;
    if (box) { const said = label ? typed : name; r.setAttribute("aria-label", said); box.setAttribute("aria-label", `${said}, ${UI.unit(f)}`); o.append(box, " " + UI.unit(f)); box.onchange = () => { const v = parseFloat(box.value); if (Number.isFinite(v)) UI.set(f, UBE.fromShow(f, v)); w.sync(); after(id); }; }
    w.sync = () => {
      const v = UBE.shown(f, S.vals[id]); r.value = UBE.toShow(f, S.vals[id]); const said = v.toLocaleString("da-DK") + " " + UI.unit(f); if (box) box.value = v; else o.textContent = said;
      r.style.setProperty("--p", (100 * (r.value - r.min) / (r.max - r.min)) + "%"); r.setAttribute("aria-valuetext", said);
    };
    r.oninput = () => { UI.set(f, UI.snap(f, UBE.fromShow(f, +r.value))); w.sync(); after(id); };
    r.onkeydown = e => { const d = {ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1}[e.key]; if (!d) return; e.preventDefault(); UI.set(f, UI.step(f) ? Math.round((S.vals[id] + d * UI.step(f)) / UI.step(f)) * UI.step(f) : S.vals[id] + d * (big - f.min) / 50); w.sync(); after(id); };
    w.sync(); return w;
  },
  snap: (f, v) => Math.abs(v - f.q0) < (UI.top(f) - f.min) * .012 ? f.q0 : UI.step(f) ? Math.round(v / UI.step(f)) * UI.step(f) : v,
  top: f => ({hh: 6, area: 80, hotwater: 80, km: 20000, phoneyrs: 10, laptopyrs: 12, bike: 40}[f.id] ?? f.q0 * 4),
  home(n) { const S = UBE.S; S.vals.hh = n; if (!S.areaTouched) S.vals.area = UBE.near(n, UBE.F.hh.q0) ? UBE.F.area.q0 : UBE.AREA(n); },
  q: {
    people: a => UI.opts("Personer i din bolig", [["Dansk gennemsnit", "2,13 personer", () => UBE.near(UBE.S.vals.hh, 2.13), () => UI.home(2.13)], ...[1, 2, 3, 4, 5].map(n => [n === 1 ? "Kun mig" : n + " personer", "", () => UBE.near(UBE.S.vals.hh, n), () => UI.home(n)])], a),
    eats: a => UI.opts("Hvem gælder det", [["En gennemsnitsdansker", "børn regnet med", () => UBE.eats() === "average", () => UBE.setAdult(false)], ["En voksen", "spiser lidt mere", () => UBE.eats() === "adult", () => UBE.setAdult(true)]], a),
    km: a => UI.opts("Transport", [[5000, "minimum"], [8540, "så langt rejser danskerne"]].map(([k, t]) => [UBE.fmt(k * UBE.D()) + " km", t, () => UBE.S.vals.km === k, () => { UBE.S.vals.km = k; }]), a),
    water: a => UI.opts("Varmt vand om dagen", [[20, "minimum"], [41, "så meget bruger danskerne"]].map(([k, t]) => [k + " liter", t, () => UBE.S.vals.hotwater === k, () => { UBE.S.vals.hotwater = k; }]), a),
    grid: a => UI.opts("Hvor dansk elektricitet kommer fra", [["dk2023", "Som i 2023", ""], ["wind_sun", "Vind og sol", ""], ["fossil", "Fossilt brændsel", ""]].map(([k, l, t]) => [l, t, () => UBE.S.grid === k, () => { UBE.S.grid = k; }]), a),
  },
  // tells a screen reader the new total, once the reader has stopped moving things
  say(t) {
    const at = document.querySelector("dialog[open]") ?? document.body; let n = at.querySelector(":scope > .sr"); clearTimeout(UI.said);
    if (!n) { n = el("p", {className: "sr"}); n.setAttribute("role", "status"); n.dataset.t = t; at.append(n); return; }
    UI.said = setTimeout(() => { if (n.dataset.t !== t) n.textContent = n.dataset.t = t; }, 700);
  },
  // the ending
  finish(again, changed) {
    const R = UBE.ranges(), S = UBE.S, less = UBE.receipt().less, per = S.per, w = el("div"), [a, b] = R.winds;
    w.append(el("div", {className: R.all.length > 9 ? "fig long" : "fig", textContent: R.all}),
      el("p", {className: "lead", textContent: `kWh ${UBE.OM[per]}, til ${less ? "de mængder, du valgte" : "dit anstændige liv i Danmark"}. Mad, vand, varme, en bolig med elektricitet, tøj, hygiejne og sundhed kræver alene ${R.floor.replace("–", " til ")}.`}),
      el("p", {className: "lead", textContent: `Danskerne bruger omkring ${UBE.fmt(+(UBE.DANES * UBE.D()).toPrecision(3))} ${UBE.OM[per]} i dag, talt på samme måde. Dit centrale skøn er ${Math.round(R.pct)} % af det. Dit interval svarer til omkring ${a === b ? a : a + " til " + b} vindandele i Middelgrundens Vindmøllelaug i København.`}));
    const more = el("button", {type: "button", className: "btn", textContent: "Se alle 59 poster"}), rec = el("button", {type: "button", className: "btn on", textContent: "Hent din kvittering"}), st = el("button", {type: "button", className: "btn", textContent: "Begynd forfra"});
    rec.dataset.receipt = ""; more.dataset.more = ""; st.onclick = again;
    w.append(el("div", {className: "btns"}, rec, more, st),
      el("p", {className: "fine"}, "Universal Basic Energy er hvert menneskes livslange energiandel i ren energiproduktion, stor nok til at drive hver forsyningskæde bag dets grundlæggende behov. ", el("a", {href: "../#owners", textContent: "Hvem skal eje den?"})),
      el("p", {className: "fine"}, "Primærenergi, et modelskøn for Danmark på data fra 2023. " + (UBE.presetNow() === "floor" && S.grid === "dk2023" ? "Ni ud af ti modelkørsler falder inden for intervallet." : "Intervallet er skaleret fra gennemsnitspersonens, hvor ni ud af ti modelkørsler falder inden for.") + " Enkelte behov er centrale skøn. Sundhed er foreløbig. Én vindandel har lavet omkring 900 kWh om året siden 2016. Model v0.3.3, ", el("a", {href: "https://doi.org/10.5281/zenodo.25518884", target: "_blank", rel: "noopener", textContent: "åbne data og åben kode"}), "."));
    return w;
  },
  // small amounts keep two decimals, so that nothing reads as nothing
  fine: n => UBE.S.per !== "day" && UBE.S.per !== "week" || n >= .95 || n === 0 ? UBE.fk(n) : n < .005 ? "under 0,01" : n.toFixed(2).replace(".", ","),
  // a window with every item of the model, by need. only: just the items of one hour, title: its heading
  all(changed, only, title, extra) {
    const {M, S} = UBE, d = el("dialog", {className: "all"}), head = el("div"), inn = el("div", {className: "in"}), marks = [], h = title ?? "Alle 59 poster", from = document.activeElement;
    d.setAttribute("aria-label", h);
    const close = el("button", {type: "button", className: "btn", textContent: "Færdig"}); close.onclick = () => d.close();
    d.append(el("header", {}, head, close), inn); inn.append(el("h2", {textContent: h}));
    const sync = () => { const r = UBE.compute(), g = UBE.ranges(r); head.replaceChildren(el("span", {className: "fig", textContent: g.all}), el("small", {textContent: `kWh ${UBE.OM[S.per]}, ${UBE.receipt().less ? "som du valgte" : "et anstændigt liv"}`})); for (const [n, get] of marks) n.textContent = get(r, g); for (const x of inn.querySelectorAll(".sl,.opts")) if (x.sync) x.sync(); UI.say(`${g.all.replace("–", " til ")} kWh ${UBE.OM[S.per]}`); };
    const ticked = k => { const v = el("b"); marks.push([v, r => UI.fine((r.lines[k] ?? 0) * UBE.D()) + " kWh"]); return el("div", {className: "it"}, el("div", {className: "h"}, UI.tick(k, sync), v)); };
    const item = (l, done) => {
      const v = el("b"), it = el("div", {className: "it"}, el("div", {className: "h"}, M.ticks[l.id] ? UI.tick(l.id, sync) : el("span", {textContent: l.label}), v)), f = M.fields.filter(f => f.lines[l.id]).pop(); marks.push([v, r => UI.fine(r.lines[l.id] * UBE.D()) + " kWh"]);
      if (!M.ticks[l.id] && f && !done.has(f.id)) { done.add(f.id); it.append(UI.slide(f.id, sync, UBE.labOf(f) === l.label ? "Mængde" : undefined, undefined, l.label)); if (WHY[f.id]) it.append(el("p", {className: "why", textContent: WHY[f.id]})); }
      const why = HINT[l.id] ?? ""; if (why) it.firstChild.firstChild.append(el("em", {textContent: " " + why}));
      return it;
    };
    if (only) { const done = new Set(); inn.append(el("p", {className: "note", textContent: "Centrale skøn for én dag, de største først."})); const r = UBE.compute(); for (const l of M.lines.filter(l => only.includes(l.id)).sort((a, b) => r.lines[b.id] - r.lines[a.id])) inn.append(item(l, done)); if (extra) inn.append(ticked(extra)); }
    else {
      inn.append(el("p", {className: "note", textContent: "Begynd med en person, og åbn så et behov. Træk i en mængde, eller skriv den. Nogle få poster ligger fast."}), UI.opts("Begynd med", Object.entries(M.presets).map(([k, p]) => [p.label, p.sub, () => UBE.presetNow() === k, () => UBE.applyPreset(k)]), sync));
      for (const need of UBE.NEEDS.concat(UBE.EXTRA)) {
        const sum = el("b"), box = el("details", {}, el("summary", {}, el("span", {textContent: UBE.NEED_LABEL[need] ?? need}, need === "Healthcare" ? el("em", {textContent: " foreløbig"}) : null), sum)), done = new Set(); marks.push([sum, (r, g) => UBE.fk(g.nr[need] ?? 0) + " kWh"]);
        for (const l of M.lines.filter(l => l.need === need)) box.append(item(l, done));
        for (const [k, n] of [["electronics", UBE.EXTRA], ["care", "Healthcare"]]) if (n === need) box.append(ticked(k));
        inn.append(box);
      }
      inn.append(el("p", {className: "note", textContent: "Elektricitet lavet i Danmark", style: "margin-top:26px"}), UI.q.grid(sync), el("p", {className: "note", textContent: UI.GRID}));
    }
    d.onclose = () => { d.remove(); changed(); (from?.isConnected ? from : document.querySelector("[data-more]"))?.focus({preventScroll: true}); }; d.onclick = e => { if (e.target === d) d.close(); };
    document.body.append(d); sync(); d.showModal(); UI.say(""); close.focus({preventScroll: true});
  },
  tick(k, after) { const c = el("input", {type: "checkbox", checked: UBE.S.ticks[k]}), w = el("label", {className: "tick sl"}, c, UBE.M.ticks[k].label); w.sync = () => { c.checked = UBE.S.ticks[k]; }; c.onchange = () => { UBE.S.ticks[k] = c.checked; after(); }; return w; },
  // the ten needs as rows with bars, adding up to the total
  rows() {
    const g = UBE.ranges(), w = el("div", {className: "rows"}), names = UBE.rowsOf(UBE.compute()), mx = Math.max(...names.map(n => g.nr[n]));
    const row = n => { const d = el("div", {className: n === "Healthcare" ? "p" : ""}, el("span", {textContent: UBE.NEED_LABEL[n] ?? n}), el("b", {textContent: UBE.fk(g.nr[n])})); if (n === "Healthcare") d.firstChild.append(" ", el("em", {textContent: "foreløbig"})); const i = el("i"); i.style.width = 100 * g.nr[n] / mx + "%"; d.append(i); return d; };
    const by = l => l.sort((a, b) => g.nr[b] - g.nr[a]).map(row), t = (a, b) => el("div", {className: "t"}, el("span", {textContent: a}), el("b", {textContent: b}));
    w.append(...by(UBE.SURV.slice()), t(UBE.receipt().names.floor, UBE.fk(g.surv)), ...by(names.filter(n => !UBE.SURV.includes(n))), t(UBE.receipt().names.all, UBE.fk(g.sum)));
    return w;
  },
};
