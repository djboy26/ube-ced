// One day of a decent life, with a photograph for each hour of the people whose work is behind it (art.js). Scrolling moves the clock.
const UBE_DAY = root => {
  const {S} = UBE, L = UBE.M.lines.map(l => l.id), byNeed = (...n) => UBE.M.lines.filter(l => n.includes(l.need)).map(l => l.id);
  // every line of the model belongs to exactly one hour, so the hours add up to the day
  const shower = [...byNeed("Water"), "H_02", "HY_01", "HY_02", "HY_03", "HY_04"], dress = ["T_01", "T_02", "A_04", "HY_05"], move = byNeed("Transport"), care = byNeed("Healthcare"), phone = byNeed("Communication"),
    eat = [...byNeed("Food"), "A_01", "A_03", "HY_06", "HY_07"], home = L.filter(l => ![shower, dress, move, care, phone, eat].some(a => a.includes(l)));
  const v = (id, r) => r.lines[id], x1 = n => (Math.round(n * 10) / 10).toLocaleString("da-DK");
  const HOURS = [
    {art: "wash", t: 7, tag: "Bad", h: "Du vågner og går i bad.", say: "Varmt vand, sæbe, et rent toilet og rørene og værkerne bag dem.", lines: shower, ctl: a => [el("p", {textContent: "Hvor meget varmt vand om dagen?"}), UI.q.water(a), UI.slide("hotwater", a, "Eller din egen mængde")],
      fact: r => `Toiletpapir kræver omkring ${Math.round(v("HY_01", r) / (v("HY_02", r) + v("HY_03", r) + v("HY_04", r)))} gange så meget energi som sæbe, shampoo og tandpasta tilsammen.`, needs: r => v("HY_01", r) > 2 * (v("HY_02", r) + v("HY_03", r) + v("HY_04", r))},
    {art: "clothes", t: 8, tag: "Tøj", h: "Du tager tøj på.", say: "Nyt tøj og sengetøj, fordelt over de dage, det er i brug, og vasken.", lines: dress, ctl: a => [el("p", {textContent: "Hvor meget nyt tøj?"}), UI.slide("clothes", a, "Nyt tøj", 24)],
      fact: r => `Nyt tøj, butikker regnet med, kræver omkring ${x1(v("T_01", r) / (v("A_04", r) + v("HY_05", r)))} gange så meget energi som vask og tørring, vaskemiddel regnet med.`, needs: r => v("T_01", r) > 1.5 * (v("A_04", r) + v("HY_05", r))},
    {art: "travel", t: 9.3, tag: "Transport", h: "Du skal et sted hen.", say: "Mest med bus og tog, lidt i bil og på cykel.", lines: move, ctl: a => [el("p", {textContent: "Hvor langt rejser du på en dag?"}), UI.q.km(a), UI.slide("km", a, "Eller din egen afstand")],
      // of TR_01L, 1,332 kWh is fuel with its own supply chain; the other 604 is what the transport companies buy and wear out
      fact: () => "Omkring halvdelen er brændstof til busserne, togene og bilerne.", needs: r => Math.abs(.688 * v("TR_01L", r) / move.reduce((s, l) => s + v(l, r), 0) - .5) < .05},
    {art: "care", t: 12, tag: "Sundhed", h: "Et sted er et hospital åbent.", say: "Du får måske ikke brug for det i dag. Læger, klinikker og medicin er fordelt jævnt over hver dag i et liv, og dette første skøn er foreløbigt.", lines: care, ctl: a => [UI.tick("care", a)], fact: () => "", needs: () => false},
    {art: "phone", t: 14.6, tag: "Telefon", h: "Du ser på din telefon.", say: "Telefonen, en bærbar computer, routeren og de net, der bærer det hele.", lines: phone, ctl: a => [el("p", {textContent: "Hvor længe bruger du en telefon?"}), UI.slide("phoneyrs", a, "Telefonen bruges i")],
      fact: r => `En ny telefon, butikken regnet med, kræver omkring ${Math.round(v("CM_04", r) / v("CM_03", r))} gange så meget energi som at oplade den, så længe du har den.`, needs: () => true},
    {art: "dinner", t: 18, tag: "Mad", h: "Du spiser.", say: "Alt på dagens tallerken, gårdene og skibene bag det, butikkerne, køleskabet, madlavningen og affaldet.", lines: eat, ctl: a => [el("p", {textContent: "Hvem spiser?"}), UI.q.eats(a)],
      fact: r => `Butikkerne og engroshandlen, der bringer maden frem, står for ${Math.round(100 * v("F_25", r) / UBE.compute().need.Food)} % af madens energi.`, needs: r => v("F_25", r) < .5 * r.need.Food},
    {art: "home", t: 21, tag: "Hjem", h: "Du kommer hjem til et varmt værelse.", say: "Varme, lys og luft samt bygningen og dens store hvidevarer, fordelt over de år, de holder.", lines: home, ctl: a => [el("p", {textContent: "Hvor mange bor I sammen?"}), UI.q.people(a), UI.slide("area", a, "Gulvareal til hver person")],
      fact: r => "Fordelt over boligens levetid kræver det omkring lige så meget energi at bygge den som at varme den op.", needs: r => Math.abs(v("C_01", r) / (v("H_01", r) + v("H_03", r)) - 1) < .1},
  ];
  { const all = HOURS.flatMap(h => h.lines); if (all.length !== L.length || new Set(all).size !== L.length) throw Error("a line is missing or counted twice"); }
  const sumOf = (h, r) => h.lines.reduce((s, l) => s + r.lines[l], 0) + (h.lines === care ? r.lines.care ?? 0 : 0) + (h.lines === home ? r.lines.electronics ?? 0 : 0);
  // the two extras of the model, when they are switched on, belong to an hour too
  const extra = h => h.lines === care && S.ticks.care ? "care" : h.lines === home && S.ticks.electronics ? "electronics" : null;
  // tenths of a kWh that add up to the day's total, by largest remainders, the same rule as the ten needs
  // travel, care and phone are each one need of the table at the end, so they take the table's own figure; the mixed hours take up the rounding
  const NEED = new Map([[move, "Transport"], [care, "Healthcare"], [phone, "Communication"]]);
  const tenths = r => {
    const nr = within("day", () => UBE.ranges(r).nr), ex = HOURS.map(h => sumOf(h, r) / 365 * 10), out = HOURS.map((h, i) => NEED.has(h.lines) ? Math.round(nr[NEED.get(h.lines)] * 10) : Math.floor(ex[i]));
    let k = Math.round(r.total / 365 * 10) - out.reduce((a, b) => a + b, 0); const free = HOURS.map((h, i) => i).filter(i => !NEED.has(HOURS[i].lines));
    while (k) { const up = Math.sign(k), ok = free.filter(i => out[i] + up >= 0); if (!ok.length) break; out[ok.reduce((a, b) => up * (ex[b] - out[b]) > up * (ex[a] - out[a]) ? b : a)] += up; k -= up; }
    return out;
  };
  let span = "day"; const within = (p, f) => { const was = S.per; S.per = p; try { return f(); } finally { S.per = was; } }, bill = UBE.receipt; S.per = "day"; UBE.receipt = () => within(span, bill);
  UBE.dayParts = () => tenths(UBE.compute());

  // a photograph with its caption; a click opens it large
  const credit = a => a.by ? `Foto: ${a.by}, Pexels.` : "Foto: Pexels.";
  const hang = (k, cls, sizes, eager) => {
    const a = ART[k], img = el("img", {alt: a.alt, width: a.w, height: a.h, sizes, srcset: a.at.map(w => `../../calculator/art/${k}-${w}.jpg ${w}w`).join(", "), src: `../../calculator/art/${k}-${a.at[0]}.jpg`, loading: eager ? "eager" : "lazy", decoding: "async"}), b = el("button", {type: "button", className: "look-at"}, img);
    b.setAttribute("aria-label", `Se fotografiet stort: ${a.title}`); b.style.backgroundColor = a.tone; if (a.pos) img.style.objectPosition = a.pos; b.onclick = () => large(k);
    const f = el("figure", {className: "art " + cls}, b, el("figcaption", {textContent: `${a.title}. ${credit(a)}`})); f.style.setProperty("--ar", a.w / a.h); return f;
  };
  const large = k => {
    const a = ART[k], d = el("dialog", {className: "large"}), from = document.activeElement, x = el("button", {type: "button", className: "btn", textContent: "Luk"}); d.setAttribute("aria-label", a.title); x.onclick = () => d.close();
    d.append(el("img", {alt: a.alt, width: a.w, height: a.h, src: `../../calculator/art/${k}-${a.at.at(-1)}.jpg`}), el("div", {}, el("h2", {textContent: a.title}), el("p", {className: "fine"}, credit(a) + " Frit at bruge, vist her i én farve. ", el("a", {href: a.src, target: "_blank", rel: "noopener", textContent: "Se originalen og dens fotograf"})), x));
    d.onclose = () => { d.remove(); from?.focus({preventScroll: true}); }; d.onclick = e => { if (e.target === d) d.close(); }; document.body.append(d); d.showModal(); x.focus({preventScroll: true});
  };
  const clock = el("div", {className: "clock fig"}), sum = el("span", {className: "fig"}), said = el("span", {className: "yours"}), bar = el("div", {className: "bar"}), strip = el("div", {className: "strip"}, clock, bar, el("p", {className: "hud"}, sum, el("span", {textContent: "kWh indtil nu"}), said));
  bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Gå til en time"); root.append(strip);
  // guess first: seeing the gap between a guess and the answer is what people remember (Kim, Reinecke and Hullman, CHI 2017)
  const MOST = Math.round(UBE.DANES / 365); let guess = Math.round(MOST / 2), guessed = false;   // it counts as a guess once the slider has moved or the day is started
  const gIn = el("input", {type: "range", min: 1, max: MOST, value: guess}), gOut = el("output", {className: "fig"}), told = el("p", {className: "lead"}), setG = () => { guess = +gIn.value; gOut.textContent = guess; gIn.setAttribute("aria-valuetext", guess + " kWh"); gIn.style.setProperty("--p", 100 * (guess - 1) / (MOST - 1) + "%"); said.textContent = guessed ? `du gættede på ${guess}` : ""; };
  gIn.setAttribute("aria-label", "Dit gæt i kWh om dagen"); gIn.oninput = () => { guessed = true; setG(); update(); }; setG();
  const start = el("button", {type: "button", className: "btn on", textContent: "Begynd dagen"});
  const first = el("section", {className: "first"}, hang("dawn", "band", "100vw", true), el("div", {className: "under"}, el("div", {}, el("h1", {textContent: "Hvad kræver én dag med dig?"}), el("p", {className: "say", textContent: "Giv et gæt, og lev så dagen. Hver time lægger energien bag den til, tilbage gennem hver gård, fabrik og hvert kraftværk."})), el("div", {className: "guess"}, el("div", {}, gOut, " kWh"), gIn, el("div", {className: "ends"}, el("span", {textContent: "1"}), el("span", {textContent: `${MOST}, så meget bruger danskerne i dag`})), start)));
  root.append(first);
  const parts = HOURS.map((h, i) => {
    const plus = el("div", {className: "plus fig"}), fact = el("p", {className: "fact"}), more = h.lines.length > 1 ? el("button", {type: "button", className: "look", textContent: `Se alle ${h.lines.length} poster i denne time`}) : null, ctl = el("div", {className: "ctl"});
    const s = el("section", {className: "hour" + (ART[h.art].h > ART[h.art].w ? " tall" : "")}, hang(h.art, "hung", "(max-width:820px) 100vw, 58vw"), el("div", {className: "words"}, el("h2", {textContent: h.h}), plus, el("p", {className: "say", textContent: h.say}), ctl, fact, more));
    if (more) more.onclick = () => { S.per = "day"; UI.all(update, h.lines, h.h, extra(h)); };
    ctl.append(...h.ctl(() => update())); root.append(s);
    const b = el("button", {type: "button"}, el("i"), el("span", {textContent: h.tag})); b.setAttribute("aria-label", h.tag); b.onclick = () => scrollTo({top: s.offsetTop - head(), behavior: CALM ? "instant" : "smooth"}); bar.append(b);
    return {s, plus, fact, more, ctl, b, fill: b.firstChild};
  });
  start.onclick = () => { guessed = true; setG(); update(); parts[0].b.click(); };
  const left = el("div"), right = el("div"), sums = el("div"), needs = el("div"), works = el("div", {className: "words"}), end = el("section", {className: "end"}, hang("night", "band", "100vw"), el("div", {className: "cols"}, left, right), el("div", {className: "hour behind"}, hang("works", "hung", "(max-width:820px) 100vw, 58vw"), works));
  root.append(end);
  const every = () => { S.per = span; UI.all(() => { S.per = "day"; update(); }); };
  const spans = UI.opts("Vis det for en dag, en uge, en måned eller et år", [["day", "En dag"], ["week", "En uge"], ["month", "En måned"], ["year", "Et år"]].map(([k, t]) => [t, "", () => span === k, () => { span = k; }]), () => update()); spans.classList.add("spans");
  const how = [el("h2", {textContent: "Sådan er det talt"}), el("p", {className: "say", textContent: "Alt er talt hele vejen tilbage, gennem gårde, fabrikker, skibe og kraftværker og de maskiner og bygninger, der slides op undervejs. Boligen og telefonen er fordelt over de år, de holder, og hospitalerne over et helt liv. Det er primærenergi, så varmen, der går tabt i kraftværkerne, er også talt med."})];
  let ten = [];
  function update(fromAll) {
    const r = UBE.compute(); ten = tenths(r);
    parts.forEach((p, i) => { if (p.more) p.more.textContent = `Se alle ${HOURS[i].lines.length + (extra(HOURS[i]) ? 1 : 0)} poster i denne time`; p.plus.textContent = "+ " + (ten[i] / 10).toFixed(1).replace(".", ",") + " kWh"; p.fact.textContent = HOURS[i].needs(r) ? HOURS[i].fact(r) : ""; p.b.style.flex = `${ten[i]} 1 0`; for (const c of p.ctl.children) if (c.sync) c.sync(); });
    within(span, () => { sums.replaceChildren(UI.finish(() => { UBE.reset(); S.grid = "dk2023"; span = "day"; spans.sync(); update(); scrollTo({top: 0, behavior: "instant"}); gIn.focus({preventScroll: true}); }, () => update())); sums.querySelector("[data-more]").onclick = every;
      needs.replaceChildren(el("p", {className: "cap", textContent: `Centrale skøn, kWh ${UBE.OM[span]}`}), UI.rows()); });
    for (const c of gridWrap.children) if (c.sync) c.sync();
    { const g = UBE.ranges(r), lo = Math.round(g.lo / 365), hi = Math.round(g.hi / 365); const aDay = span === "day" ? "" : " om dagen"; told.textContent = (guessed ? `Du gættede på ${guess}${aDay}, ${guess < lo ? "under" : guess > hi ? "over" : "inden for"} intervallet${aDay && ` på ${lo} til ${hi} om dagen`}. ` : "") + `Timerne giver tilsammen ${(ten.reduce((a, b) => a + b, 0) / 10).toFixed(1).replace(".", ",")}${aDay}, det centrale skøn.`; sums.querySelector(".lead").after(told); }
    UI.say(within(span, () => `${UBE.ranges(r).all.replace("–", " til ")} kWh ${UBE.OM[span]}`)); place();
  }
  const gridWrap = el("div", {className: "ctl"}); gridWrap.append(el("p", {textContent: "Og hvis dansk elektricitet blev lavet på en anden måde?"}), UI.q.grid(() => update()), el("p", {className: "fine", textContent: UI.GRID}));
  left.append(spans, sums); right.append(needs); works.append(...how, gridWrap, el("p", {className: "fine", textContent: "Fotografierne kommer fra Pexels. Menneskene på dem har ingen forbindelse til projektet. Tryk på et af dem for at se det stort og finde dets fotograf."}));

  // ---------- the clock, moved by scrolling
  const T = [5.9, ...HOURS.map(h => h.t), 23.2]; let hour = T[0];
  const head = () => document.querySelector(".top")?.offsetHeight ?? 0;
  function place() {
    // the hour whose section holds the middle of the screen; its energy is added over the first third of it, and then the clock runs on to the next
    const y = scrollY + innerHeight * .55, secs = [first, ...parts.map(p => p.s), end]; let i = secs.findIndex(s => y < s.offsetTop + s.offsetHeight); if (i < 0) i = secs.length - 1;
    const f = clamp((y - secs[i].offsetTop) / secs[i].offsetHeight, 0, 1);
    hour = i === secs.length - 1 ? T[i] : lerp(T[i], T[i + 1], ease(clamp((f - .6) / .4, 0, 1)));
    root.classList.toggle("at0", i === 0 || i === secs.length - 1);
    const m = Math.round(hour * 60 / 5) * 5; clock.textContent = String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
    let acc = 0; parts.forEach((p, k) => { const on = i - 1 > k ? 1 : i - 1 === k ? clamp(f / .35, 0, 1) : 0; acc += ten[k] * on; p.fill.style.width = 100 * on + "%"; p.b.setAttribute("aria-current", i - 1 === k ? "true" : "false"); });
    sum.textContent = (Math.round(acc) / 10).toFixed(1).replace(".", ",");
  }
  const onS = () => place(); addEventListener("scroll", onS, {passive: true}); addEventListener("resize", onS);
  update();
  // old links: #every-line opened the full list, #questions the first question
  const old = () => { if (location.hash === "#every-line") { end.scrollIntoView({behavior: "instant"}); every(); } else if (location.hash === "#questions") parts[0].b.click(); };
  addEventListener("hashchange", old); old();
};
