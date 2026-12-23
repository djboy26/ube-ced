// Buttons, sliders, the list of every item and the ending. Every figure comes from UBE (model.js).
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids.filter(k => k != null)); return n; };
const CALM = matchMedia("(prefers-reduced-motion:reduce)").matches;
const COVERED = () => document.hidden || !!document.querySelector("dialog[open]");   // nothing behind an open window needs drawing
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
// items that move with another amount
const HINT = {...Object.fromEntries(["C_01", "C_03", "V_01", "H_01", "H_03"].map(k => [k, "follows floor space"])), TR_01L: "follows km", TR_01E: "follows km", TR_02: "follows km", ...Object.fromEntries(["C_04", "A_02", "A_03", "CM_02", "CM_05", "CM_06"].map(k => [k, "shared by the home"])), F_25: "follows the food"};
// under the slider of an amount that needs a word
const WHY = {area: "Until you set it, 10 m² for each person, 20 m² shared, and the walls on top.", km: "80 % by bus and train, 15 % by car, 5 % by bicycle."};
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
  unit: f => f.unit === "years" ? "years" : UBE.unitOf(f),
  GRID: "This changes only the electricity made in Denmark. District heat fuels and things made abroad stay as they are.",
  slide(id, after, label, top, typed) {
    const f = UBE.F[id], S = UBE.S, big = Math.max(top ?? UI.top(f), S.vals[id]);
    const r = el("input", {type: "range", min: UBE.toShow(f, f.min), max: UBE.toShow(f, big), step: "any"}), o = el("output"), name = label ?? UBE.labOf(f), w = el(typed ? "div" : "label", {className: "sl"}, el("span", {textContent: name}), o, r);
    const box = typed ? el("input", {type: "number", className: "num", min: 0, step: "any", inputMode: "decimal"}) : null;
    if (box) { const said = label ? typed : name; r.setAttribute("aria-label", said); box.setAttribute("aria-label", `${said}, ${UI.unit(f)}`); o.append(box, " " + UI.unit(f)); box.onchange = () => { const v = parseFloat(box.value); if (Number.isFinite(v)) UI.set(f, UBE.fromShow(f, v)); w.sync(); after(id); }; }
    w.sync = () => {
      const v = UBE.shown(f, S.vals[id]); r.value = UBE.toShow(f, S.vals[id]); const said = v.toLocaleString("en-GB") + " " + UI.unit(f); if (box) box.value = v; else o.textContent = said;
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
    people: a => UI.opts("People sharing your home", [["Danish average", "2.13 people", () => UBE.near(UBE.S.vals.hh, 2.13), () => UI.home(2.13)], ...[1, 2, 3, 4, 5].map(n => [n === 1 ? "Just me" : n + " people", "", () => UBE.near(UBE.S.vals.hh, n), () => UI.home(n)])], a),
    eats: a => UI.opts("Who is this for", [["An average Dane", "children included", () => UBE.eats() === "average", () => UBE.setAdult(false)], ["An adult", "eats a little more", () => UBE.eats() === "adult", () => UBE.setAdult(true)]], a),
    km: a => UI.opts("Travel", [[5000, "the minimum"], [8540, "what Danes travel"]].map(([k, t]) => [UBE.fmt(k * UBE.D()) + " km", t, () => UBE.S.vals.km === k, () => { UBE.S.vals.km = k; }]), a),
    water: a => UI.opts("Hot water a day", [[20, "the minimum"], [41, "what Danes use"]].map(([k, t]) => [k + " litres", t, () => UBE.S.vals.hotwater === k, () => { UBE.S.vals.hotwater = k; }]), a),
    grid: a => UI.opts("Where Danish electricity comes from", [["dk2023", "As in 2023", ""], ["wind_sun", "Wind and sun", ""], ["fossil", "Fossil fuel", ""]].map(([k, l, t]) => [l, t, () => UBE.S.grid === k, () => { UBE.S.grid = k; }]), a),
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
      el("p", {className: "lead", textContent: `kWh a ${per}, for ${less ? "the amounts you chose" : "your decent life in Denmark"}. Food, water, warmth, a home and its electricity, clothes, hygiene and healthcare alone take ${R.floor.replace("–", " to ")}.`}),
      el("p", {className: "lead", textContent: `Danes use about ${UBE.fmt(+(UBE.DANES * UBE.D()).toPrecision(3))} a ${per} today, counted the same way. Your middle estimate is ${Math.round(R.pct)} % of that. Your range is about ${a === b ? a : a + " to " + b} wind shares in Copenhagen’s Middelgrunden cooperative.`}));
    const more = el("button", {type: "button", className: "btn", textContent: "See all 59 items"}), rec = el("button", {type: "button", className: "btn on", textContent: "Get your receipt"}), st = el("button", {type: "button", className: "btn", textContent: "Start again"});
    rec.dataset.receipt = ""; more.dataset.more = ""; st.onclick = again;
    w.append(el("div", {className: "btns"}, rec, more, st),
      el("p", {className: "fine"}, "Universal Basic Energy is every person’s lifelong energy share of clean generation, sized to run every supply chain behind their basic needs. ", el("a", {href: "../#owners", textContent: "Who would own it?"})),
      el("p", {className: "fine"}, "Primary energy, a model estimate for Denmark on 2023 data. " + (UBE.presetNow() === "floor" && S.grid === "dk2023" ? "Nine in ten model runs fall inside the range." : "The range is scaled from the average person’s, where nine in ten model runs fall inside.") + " Single needs are middle estimates. Healthcare is provisional. One wind share has made about 900 kWh a year since 2016. Model v0.3.3, ", el("a", {href: "https://doi.org/10.5281/zenodo.25518884", target: "_blank", rel: "noopener", textContent: "open data and code"}), "."));
    return w;
  },
  // small amounts keep two decimals, so that nothing reads as nothing
  fine: n => UBE.S.per !== "day" && UBE.S.per !== "week" || n >= .95 || n === 0 ? UBE.fk(n) : n < .005 ? "under 0.01" : n.toFixed(2),
  // a window with every item of the model, by need. only: just the items of one hour, title: its heading
  all(changed, only, title, extra) {
    const {M, S} = UBE, d = el("dialog", {className: "all"}), head = el("div"), inn = el("div", {className: "in"}), marks = [], h = title ?? "All 59 items", from = document.activeElement;
    d.setAttribute("aria-label", h);
    const close = el("button", {type: "button", className: "btn", textContent: "Done"}); close.onclick = () => d.close();
    d.append(el("header", {}, head, close), inn); inn.append(el("h2", {textContent: h}));
    const sync = () => { const r = UBE.compute(), g = UBE.ranges(r); head.replaceChildren(el("span", {className: "fig", textContent: g.all}), el("small", {textContent: `kWh a ${S.per}, ${UBE.receipt().less ? "as you chose" : "decent living"}`})); for (const [n, get] of marks) n.textContent = get(r, g); for (const x of inn.querySelectorAll(".sl,.opts")) if (x.sync) x.sync(); UI.say(`${g.all.replace("–", " to ")} kWh a ${S.per}`); };
    const ticked = k => { const v = el("b"); marks.push([v, r => UI.fine((r.lines[k] ?? 0) * UBE.D()) + " kWh"]); return el("div", {className: "it"}, el("div", {className: "h"}, UI.tick(k, sync), v)); };
    const item = (l, done) => {
      const v = el("b"), it = el("div", {className: "it"}, el("div", {className: "h"}, M.ticks[l.id] ? UI.tick(l.id, sync) : el("span", {textContent: l.label}), v)), f = M.fields.filter(f => f.lines[l.id]).pop(); marks.push([v, r => UI.fine(r.lines[l.id] * UBE.D()) + " kWh"]);
      if (!M.ticks[l.id] && f && !done.has(f.id)) { done.add(f.id); it.append(UI.slide(f.id, sync, UBE.labOf(f) === l.label ? "Amount" : undefined, undefined, l.label)); if (WHY[f.id]) it.append(el("p", {className: "why", textContent: WHY[f.id]})); }
      const why = HINT[l.id] ?? ""; if (why) it.firstChild.firstChild.append(el("em", {textContent: " " + why}));
      return it;
    };
    if (only) { const done = new Set(); inn.append(el("p", {className: "note", textContent: "Middle estimates for one day, the largest first."})); const r = UBE.compute(); for (const l of M.lines.filter(l => only.includes(l.id)).sort((a, b) => r.lines[b.id] - r.lines[a.id])) inn.append(item(l, done)); if (extra) inn.append(ticked(extra)); }
    else {
      inn.append(el("p", {className: "note", textContent: "Start from a person, then open a need. Slide an amount or type it. A few items are fixed."}), UI.opts("Start from", Object.entries(M.presets).map(([k, p]) => [p.label, p.sub, () => UBE.presetNow() === k, () => UBE.applyPreset(k)]), sync));
      for (const need of UBE.NEEDS.concat(UBE.EXTRA)) {
        const sum = el("b"), box = el("details", {}, el("summary", {}, el("span", {textContent: UBE.NEED_LABEL[need] ?? need}, need === "Healthcare" ? el("em", {textContent: " provisional"}) : null), sum)), done = new Set(); marks.push([sum, (r, g) => UBE.fk(g.nr[need] ?? 0) + " kWh"]);
        for (const l of M.lines.filter(l => l.need === need)) box.append(item(l, done));
        for (const [k, n] of [["electronics", UBE.EXTRA], ["care", "Healthcare"]]) if (n === need) box.append(ticked(k));
        inn.append(box);
      }
      inn.append(el("p", {className: "note", textContent: "Electricity made in Denmark", style: "margin-top:26px"}), UI.q.grid(sync), el("p", {className: "note", textContent: UI.GRID}));
    }
    d.onclose = () => { d.remove(); changed(); (from?.isConnected ? from : document.querySelector("[data-more]"))?.focus({preventScroll: true}); }; d.onclick = e => { if (e.target === d) d.close(); };
    document.body.append(d); sync(); d.showModal(); UI.say(""); close.focus({preventScroll: true});
  },
  tick(k, after) { const c = el("input", {type: "checkbox", checked: UBE.S.ticks[k]}), w = el("label", {className: "tick sl"}, c, UBE.M.ticks[k].label); w.sync = () => { c.checked = UBE.S.ticks[k]; }; c.onchange = () => { UBE.S.ticks[k] = c.checked; after(); }; return w; },
  // the ten needs as rows with bars, adding up to the total
  rows() {
    const g = UBE.ranges(), w = el("div", {className: "rows"}), names = UBE.rowsOf(UBE.compute()), mx = Math.max(...names.map(n => g.nr[n]));
    const row = n => { const d = el("div", {className: n === "Healthcare" ? "p" : ""}, el("span", {textContent: UBE.NEED_LABEL[n] ?? n}), el("b", {textContent: UBE.fk(g.nr[n])})); if (n === "Healthcare") d.firstChild.append(" ", el("em", {textContent: "provisional"})); const i = el("i"); i.style.width = 100 * g.nr[n] / mx + "%"; d.append(i); return d; };
    const by = l => l.sort((a, b) => g.nr[b] - g.nr[a]).map(row), t = (a, b) => el("div", {className: "t"}, el("span", {textContent: a}), el("b", {textContent: b}));
    w.append(...by(UBE.SURV.slice()), t(UBE.receipt().names.floor, UBE.fk(g.surv)), ...by(names.filter(n => !UBE.SURV.includes(n))), t(UBE.receipt().names.all, UBE.fk(g.sum)));
    return w;
  },
};
