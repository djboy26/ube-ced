// A day by the sea off Copenhagen. The sun follows its path over Copenhagen on 21 March; scrolling moves the clock.
const UBE_DAY = root => {
  const {S} = UBE, L = UBE.M.lines.map(l => l.id), byNeed = (...n) => UBE.M.lines.filter(l => n.includes(l.need)).map(l => l.id);
  // every line of the model belongs to exactly one hour, so the hours add up to the day
  const shower = [...byNeed("Water"), "H_02", "HY_01", "HY_02", "HY_03", "HY_04"], dress = ["T_01", "T_02", "A_04", "HY_05"], move = byNeed("Transport"), care = byNeed("Healthcare"), phone = byNeed("Communication"),
    eat = [...byNeed("Food"), "A_01", "A_03", "HY_06", "HY_07"], home = L.filter(l => ![shower, dress, move, care, phone, eat].some(a => a.includes(l)));
  const v = (id, r) => r.lines[id], x1 = n => (Math.round(n * 10) / 10).toLocaleString("en-GB");
  const HOURS = [
    {t: 7, tag: "Shower", h: "You wake up and wash.", say: "Hot water, soap, a clean toilet, and the pipes and plants behind them.", lines: shower, ctl: a => [el("p", {textContent: "How much hot water a day?"}), UI.q.water(a), UI.slide("hotwater", a, "Or your own amount")],
      fact: r => `Toilet paper takes about ${Math.round(v("HY_01", r) / (v("HY_02", r) + v("HY_03", r) + v("HY_04", r)))} times as much energy as soap, shampoo and toothpaste together.`, needs: r => v("HY_01", r) > 2 * (v("HY_02", r) + v("HY_03", r) + v("HY_04", r))},
    {t: 8, tag: "Clothes", h: "You get dressed.", say: "New clothes and bedding, spread over the days you wear them, and the washing.", lines: dress, ctl: a => [el("p", {textContent: "How many new clothes?"}), UI.slide("clothes", a, "New clothes", 24)],
      fact: r => `New clothes, shops included, take about ${x1(v("T_01", r) / (v("A_04", r) + v("HY_05", r)))} times as much energy as washing and drying, detergent included.`, needs: r => v("T_01", r) > 1.5 * (v("A_04", r) + v("HY_05", r))},
    {t: 9.3, tag: "Travel", h: "You go somewhere.", say: "Mostly by bus and train, with a little car and a bicycle.", lines: move, ctl: a => [el("p", {textContent: "How far do you travel in a day?"}), UI.q.km(a), UI.slide("km", a, "Or your own distance")],
      // of TR_01L, 1,332 kWh is fuel with its own supply chain; the other 604 is what the transport companies buy and wear out
      fact: () => "About half of this is fuel for the buses, trains and cars.", needs: r => Math.abs(.688 * v("TR_01L", r) / move.reduce((s, l) => s + v(l, r), 0) - .5) < .05},
    {t: 12, tag: "Care", h: "Somewhere, a hospital is open.", say: "You may not need it today. Doctors, clinics and medicines are counted evenly over every day of a life, and this first estimate is provisional.", lines: care, ctl: a => [UI.tick("care", a)], fact: () => "", needs: () => false},
    {t: 14.6, tag: "Phone", h: "You look at your phone.", say: "The phone, a laptop, the router and the networks that carry it all.", lines: phone, ctl: a => [el("p", {textContent: "How long do you keep a phone?"}), UI.slide("phoneyrs", a, "Phone kept for")],
      fact: r => `A new phone, shop included, takes about ${Math.round(v("CM_04", r) / v("CM_03", r))} times as much energy as charging it for as long as you keep it.`, needs: () => true},
    {t: 18, tag: "Dinner", h: "You eat.", say: "Everything on the plate today, the farms and ships behind it, the shops, the fridge and the cooking.", lines: eat, ctl: a => [el("p", {textContent: "Who is eating?"}), UI.q.eats(a)],
      fact: r => `The shops and wholesalers that bring the food are ${Math.round(100 * v("F_25", r) / UBE.compute().need.Food)} % of the food’s energy.`, needs: () => true},
    {t: 21, tag: "Home", h: "You come home to a warm room.", say: "Heating, light and air, and the building itself spread over its life.", lines: home, ctl: a => [el("p", {textContent: "How many people share your home?"}), UI.q.people(a), UI.slide("area", a, "Floor space for each person")],
      fact: r => "Spread over its life, building the home takes about as much energy as heating it.", needs: r => Math.abs(v("C_01", r) / (v("H_01", r) + v("H_03", r)) - 1) < .1},
  ];
  { const all = HOURS.flatMap(h => h.lines); if (all.length !== L.length || new Set(all).size !== L.length) throw Error("a line is missing or counted twice"); }
  const sumOf = (h, r) => h.lines.reduce((s, l) => s + r.lines[l], 0) + (h.lines === care ? r.lines.care ?? 0 : 0) + (h.lines === home ? r.lines.electronics ?? 0 : 0);
  // the two extras of the model, when they are switched on, belong to an hour too
  const extra = h => h.lines === care && S.ticks.care ? "care" : h.lines === home && S.ticks.electronics ? "electronics" : null;
  // tenths of a kWh that add up to the day's total, by largest remainders, the same rule as the ten needs
  const tenths = r => { const ex = HOURS.map(h => sumOf(h, r) / 365 * 10), out = ex.map(Math.floor); let k = Math.round(r.total / 365 * 10) - out.reduce((a, b) => a + b, 0); for (const i of ex.map((e, i) => i).sort((a, b) => ex[b] % 1 - ex[a] % 1)) if (k-- > 0) out[i]++; return out; };
  let span = "day"; const within = (p, f) => { const was = S.per; S.per = p; try { return f(); } finally { S.per = was; } }, bill = UBE.receipt; S.per = "day"; UBE.receipt = () => within(span, bill);
  UBE.dayParts = () => tenths(UBE.compute());

  const sky = el("canvas", {id: "sky"}), farm = el("canvas", {id: "farm"}), clock = el("div", {className: "clock fig"}), sum = el("div", {className: "fig"}), said = el("p"), hud = el("div", {className: "hud"}, sum, el("p", {textContent: "kWh so far today"}), said), bar = el("div", {className: "bar"});
  bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Go to an hour"); root.append(sky, farm, clock, hud, bar); sky.ariaHidden = farm.ariaHidden = "true";
  // guess first: seeing the gap between a guess and the answer is what people remember (Kim, Reinecke and Hullman, CHI 2017)
  const MOST = Math.round(UBE.DANES / 365); let guess = Math.round(MOST / 2);
  const gIn = el("input", {type: "range", min: 1, max: MOST, value: guess}), gOut = el("output", {className: "fig"}), told = el("p", {className: "lead"}), setG = () => { guess = +gIn.value; gOut.textContent = guess; gIn.setAttribute("aria-valuetext", guess + " kWh"); gIn.style.setProperty("--p", 100 * (guess - 1) / (MOST - 1) + "%"); said.textContent = `you guessed ${guess}`; };
  gIn.setAttribute("aria-label", "Your guess in kWh a day"); gIn.oninput = () => { setG(); update(); }; setG();
  const start = el("button", {type: "button", className: "btn on", textContent: "Start the day"});
  const first = el("section", {className: "first"}, el("div", {className: "hold"}, el("h1", {textContent: "What does one day of you take?"}), el("p", {textContent: "Make a guess, then live the day. Each hour adds the energy behind it, back through every farm, factory and power plant."}), el("div", {className: "guess"}, el("div", {}, gOut, " kWh"), gIn, el("div", {className: "ends"}, el("span", {textContent: "1"}), el("span", {textContent: `${MOST}, what Danes use today`}))), start));
  root.append(first);
  const parts = HOURS.map((h, i) => {
    const plus = el("div", {className: "plus fig"}), fact = el("p", {className: "fact"}), more = h.lines.length > 1 ? el("button", {type: "button", className: "look", textContent: `See all ${h.lines.length} items in this hour`}) : null, ctl = el("div", {className: "ctl"});
    const s = el("section", {}, el("div", {className: "hold"}, el("div", {className: "cols"}, el("div", {}, plus, el("h2", {textContent: h.h}), el("p", {className: "say", textContent: h.say}), fact, more), ctl)));
    if (more) more.onclick = () => { S.per = "day"; UI.all(update, h.lines, h.h, extra(h)); };
    ctl.append(...h.ctl(() => update())); root.append(s);
    const b = el("button", {type: "button"}, el("i"), el("span", {textContent: h.tag})); b.setAttribute("aria-label", h.tag); b.onclick = () => scrollTo({top: s.offsetTop + s.offsetHeight * .22, behavior: CALM ? "instant" : "smooth"}); bar.append(b);
    return {s, plus, fact, more, ctl, b, fill: b.firstChild};
  });
  start.onclick = () => parts[0].b.click();
  const left = el("div"), right = el("div"), sums = el("div"), needs = el("div"), end = el("section", {className: "end"}, el("div", {className: "hold"}, el("div", {className: "cols"}, left, el("div", {}, right))));
  root.append(end);
  const every = () => { S.per = span; UI.all(() => { S.per = "day"; update(); }); };
  const spans = UI.opts("Show it for a day, a week, a month or a year", [["day", "A day"], ["week", "A week"], ["month", "A month"], ["year", "A year"]].map(([k, t]) => [t, "", () => span === k, () => { span = k; }]), () => update()); spans.classList.add("spans");
  const how = el("details", {className: "how"}, el("summary", {textContent: "How this is counted"}), el("p", {textContent: "Things bought rarely, like the home, a phone or a hospital stay, are spread evenly over every day of their life. Everything is counted the whole way back, through farms, factories, ships and power plants and the machines and buildings worn out on the way."}));
  let ten = [], shownSum = 0;
  function update(fromAll) {
    const r = UBE.compute(); ten = tenths(r);
    parts.forEach((p, i) => { if (p.more) p.more.textContent = `See all ${HOURS[i].lines.length + (extra(HOURS[i]) ? 1 : 0)} items in this hour`; p.plus.textContent = "+ " + (ten[i] / 10).toFixed(1) + " kWh"; p.fact.textContent = HOURS[i].needs(r) ? HOURS[i].fact(r) : ""; p.b.style.flex = `${ten[i]} 1 0`; for (const c of p.ctl.children) if (c.sync) c.sync(); });
    within(span, () => { sums.replaceChildren(UI.finish(() => { UBE.reset(); S.grid = "dk2023"; span = "day"; spans.sync(); update(); scrollTo({top: 0, behavior: "instant"}); gIn.focus({preventScroll: true}); }, () => update())); sums.querySelector("[data-more]").onclick = every;
      needs.replaceChildren(el("p", {className: "cap", textContent: `Middle estimates, kWh a ${span}`}), UI.rows()); });
    for (const c of gridWrap.children) if (c.sync) c.sync();
    { const g = UBE.ranges(r), lo = Math.round(g.lo / 365), hi = Math.round(g.hi / 365); told.textContent = `You guessed ${guess}${span === "day" ? "" : " a day"}, ${guess < lo ? "below" : guess > hi ? "above" : "inside"} the range${span === "day" ? "" : ` of ${lo} to ${hi} a day`}.`; sums.querySelector(".lead").after(told); }
    UI.say(within(span, () => `${UBE.ranges(r).all.replace("–", " to ")} kWh a ${span}`)); dirty = true; place();
  }
  const gridWrap = el("div", {className: "ctl"}); gridWrap.style.marginTop = "18px"; gridWrap.append(el("p", {textContent: "And if Danish electricity were made another way?"}), UI.q.grid(() => update()), el("p", {className: "fine", textContent: UI.GRID}));
  left.append(spans, sums, how); right.append(needs, gridWrap);

  // ---------- the clock, moved by scrolling
  const T = [5.9, ...HOURS.map(h => h.t), 23.2]; let hour = T[0], dirty = true, at = -1;
  function place() {
    const y = scrollY, secs = [first, ...parts.map(p => p.s), end]; let i = secs.findIndex(s => y < s.offsetTop + s.offsetHeight); if (i < 0) i = secs.length - 1;
    const f = clamp((y - secs[i].offsetTop) / secs[i].offsetHeight, 0, 1); at = i;
    hour = i === secs.length - 1 ? T[i] : lerp(T[i], T[i + 1], ease(clamp((f - .45) / .55, 0, 1)));
    root.classList.toggle("at0", i === 0 || i === secs.length - 1 || (i === secs.length - 2 && f > .5));
    // the words of an hour fade before they reach the clock, and the next ones fade in, with open sea between them
    for (const s of secs.slice(0, -1)) { const h = s.firstElementChild, H = innerHeight, d = y - s.offsetTop, o = Math.min(1 - clamp((d - s.offsetHeight + h.offsetHeight) / H / .14, 0, 1), 1 - clamp(-d / H / .24, 0, 1)); h.style.opacity = o; h.style.pointerEvents = o < .4 ? "none" : ""; }
    const m = Math.round(hour * 60 / 5) * 5; clock.textContent = String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
    let acc = 0; parts.forEach((p, k) => { const on = i - 1 > k ? 1 : i - 1 === k ? clamp(f / .22, 0, 1) : 0; acc += ten[k] * on; p.fill.style.width = 100 * on + "%"; p.b.setAttribute("aria-current", i - 1 === k ? "true" : "false"); });
    shownSum = acc; sum.textContent = (Math.round(acc) / 10).toFixed(1); dirty = true;
  }

  // ---------- where the sun stands: Copenhagen, 55.7 north, 21 March, solar noon 12:17
  const rad = Math.PI / 180, sunAt = h => { const la = 55.68 * rad, de = .1 * rad, H = (h - 12.29) * 15 * rad, e = Math.asin(Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(H)); return {e, a: Math.atan2(Math.cos(de) * Math.sin(H), Math.cos(H) * Math.cos(de) * Math.sin(la) - Math.sin(de) * Math.cos(la))}; };   // a: from south, west positive
  const gl = sky.getContext("webgl", {antialias: false, alpha: false}); let U = null;
  if (gl) {
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o; }, p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}"));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision highp float;
uniform vec2 R;uniform float T,hz,f,cam,ex,nt;uniform vec3 S,sc;
const float Re=6371e3,Ra=6451e3;const vec3 bR=vec3(5.8e-6,13.5e-6,30e-6);const float bM=9e-6;
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float noise(vec2 p){vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*noise(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float ext(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;return h<0.?-1.:-b+sqrt(h);}
vec3 sky(vec3 d){
  vec3 o=vec3(0.,Re+60.,0.);d.y=max(d.y,.002);d=normalize(d);float tm=ext(o,d,Ra),n=12.,t0=0.;vec3 sR=vec3(0.),sM=vec3(0.);float oR=0.,oM=0.,oO=0.;const vec3 bO=vec3(1.1e-6,3.6e-6,.12e-6);
  for(int i=0;i<12;i++){float t1=tm*pow((float(i)+1.)/n,2.2),dt=t1-t0;vec3 q=o+d*(t0+dt*.5);t0=t1;float h=length(q)-Re,hr=exp(-h/8000.)*dt,hm=exp(-h/1200.)*dt;oR+=hr;oM+=hm;oO+=max(0.,1.-abs(h-25e3)/15e3)*dt;
    float b=dot(q,S),c=dot(q,q)-Re*Re;float lit=smoothstep(-2e10,2e10,b>0.?1e11:c-b*b);
    float tl=ext(q,S,Ra)/5.,lR=0.,lM=0.,lO=0.;for(int j=0;j<5;j++){vec3 w=q+S*tl*(float(j)+.5);float hh=max(length(w)-Re,0.);lR+=exp(-hh/8000.)*tl;lM+=exp(-hh/1200.)*tl;lO+=max(0.,1.-abs(hh-25e3)/15e3)*tl;}
    vec3 a=exp(-(bR*(oR+lR)+bM*1.1*(oM+lM)+bO*(oO+lO)))*lit;sR+=a*hr;sM+=a*hm;}
  float mu=dot(d,S),g=.77,pR=.0597*(1.+mu*mu),pM=.119*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5));
  return 22.*(sR*bR*pR+sM*bM*pM);}
float oct(vec2 u,float k){u+=noise(u);vec2 w=1.-abs(sin(u)),s=abs(cos(u));w=mix(w,s,w);return pow(1.-pow(w.x*w.y,.65),k);}
float sea(vec2 p){p.x*=.75;float q=.17,a=.55,k=3.6,h=0.;for(int i=0;i<4;i++){h+=(oct((p+T*.9)*q,k)+oct((p-T*.8)*q,k))*a;p=mat2(1.6,1.2,-1.2,1.6)*p;q*=1.9;a*=.24;k=mix(k,1.,.2);}return h;}
void main(){
  vec2 uv=(gl_FragCoord.xy-vec2(.5*R.x,hz*R.y))/R.y;float ca=cos(cam),sa=sin(cam);vec3 d=normalize(vec3(uv.x,uv.y,f));d.xz=mat2(ca,-sa,sa,ca)*d.xz;vec3 col;
  if(d.y>=0.){col=sky(d);float m=dot(d,S);col+=sc*smoothstep(.99989,.99994,m)*60.+sc*pow(max(m,0.),900.)*.9;
    vec2 cp=d.xz/(d.y+.09)*1.3;float cl=smoothstep(.5,.86,fbm(cp*vec2(.55,1.9)+T*.004))*smoothstep(0.,.05,d.y)*smoothstep(.75,.2,d.y);col=mix(col,col*.72+vec3(dot(col,vec3(.33)))*.25+sc*(.16*smoothstep(0.,.3,S.y)+.7*pow(max(m,0.),10.)),cl*.6);
    vec2 g=vec2(atan(d.x,d.z),asin(d.y))*150.,id=floor(g);float r=hash(id);vec2 c=fract(g)-.5-(vec2(hash(id+3.),hash(id+7.))-.5)*.7;col+=nt*step(.955,r)*smoothstep(.09,.0,length(c))*vec3(.9,.82,.74)*(r-.94)*9./max(ex,1.)*smoothstep(0.,.12,d.y);}
  else{float dist=6./-d.y;vec2 p=d.xz*dist;float fade=1./(1.+dist*.006),ep=max(.02,dist*dist*.00006);vec2 e=vec2(ep,0.);
    float w=sea(p);vec3 n=normalize(vec3((w-sea(p+e.xy))*fade,e.x*1.5,(w-sea(p+e.yx))*fade));w*=.55;
    vec3 r=reflect(d,n);r.y=abs(r.y);float fr=.03+.97*pow(1.-max(dot(-d,n),0.),5.);
    col=sky(r)*fr*.92+vec3(.02,.014,.016)*sky(vec3(0.,1.,0.))*1.6;
    float gl=pow(max(dot(normalize(r),S),0.),mix(260.,1400.,fade));col+=sc*gl*4.5*fr*(.35+.65*w);}
  col*=ex;col+=vec3(.021,.0095,.012)*(nt*.9+.12);col=1.-exp(-col);col=pow(col,vec3(1./2.2));
  float l=dot(col,vec3(.3,.59,.11));col=mix(vec3(l),col,1.08);col*=mix(vec3(1.03,.985,.96),vec3(1.12,.9,.86),smoothstep(.34,.02,S.y)*(1.-nt));col+=(hash(gl_FragCoord.xy+fract(T))-.5)/160.;gl_FragColor=vec4(col,1.);}`));
    gl.linkProgram(p); gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(p, "p"), 2, gl.FLOAT, false, 0, 0);
    const loc = {}; U = n => loc[n] ??= gl.getUniformLocation(p, n);
  } else sky.style.cssText = "background:linear-gradient(rgba(40,17,20,.42),rgba(40,17,20,.42)),url(../film/wind_poster.jpg) 58% 38%/cover";
  // twenty turbines in a gentle curve on the horizon, as off Copenhagen
  const TURB = [...Array(34)].map((_, i) => ({a: (-118 + i * 7.1) * rad, k: .84 - .2 * Math.sin(i * .55), ph: i * 2.4, sp: .9 + .16 * Math.sin(i * 3.1)}));
  let raf = 0, last = 0, qk = 1, slow = 33, sm = T[0], t0 = performance.now(), dead = false;
  function frame(now) {
    if (dead) return; raf = requestAnimationFrame(frame); if (COVERED()) { last = now; return; } if (now - last < 30) return;
    const dt = Math.min(.1, (now - last) / 1000); slow = lerp(slow, Math.min(now - last, 200), .06); if (slow > 52 && qk > .7) { qk *= .8; slow = 36; } last = now;   // a slow phone gets a softer picture, not a slower one
    const moving = Math.abs(sm - hour) > .002; if (!moving && !dirty && CALM) return;
    sm = CALM ? hour : lerp(sm, hour, 1 - Math.exp(-dt * 5)); dirty = false;
    const W = innerWidth, H = sky.clientHeight || innerHeight, q = Math.min(devicePixelRatio || 1, 2) * (W * H > 9e5 ? .6 : .75) * qk, s = sunAt(sm), wide = W / H, hz = wide > 1 ? .47 : .56, f = wide > 1 ? .95 : 1.05, cam = clamp(s.a, -95 * rad, 100 * rad) * (wide > 1 ? .8 : .93), el0 = s.e / rad;
    const night = clamp((-el0 - 3) / 9, 0, 1), ex = (el0 > 0 ? lerp(1.4, .6, clamp(el0 / 24, 0, 1)) : Math.min(16, 1.5 * Math.exp(-el0 * .32))), am = 1 / (Math.sin(Math.max(s.e, -.012)) + .5057 * Math.pow(Math.max(s.e, -.012) / rad + 6.08, -1.6364)), tr = [.046, .108, .24].map(b => Math.exp(-b * 1.15 * am) * clamp((el0 + .9) / 1.2, 0, 1));
    if (gl) { const w = Math.round(W * q), h = Math.round(H * q); if (sky.width !== w || sky.height !== h) { sky.width = w; sky.height = h; } gl.viewport(0, 0, w, h);
      gl.uniform2f(U("R"), w, h); gl.uniform1f(U("T"), CALM ? 8 : (now - t0) / 1000); gl.uniform1f(U("hz"), hz); gl.uniform1f(U("f"), f); gl.uniform1f(U("cam"), cam); gl.uniform1f(U("ex"), ex); gl.uniform1f(U("nt"), night);
      gl.uniform3f(U("S"), Math.cos(s.e) * Math.sin(s.a), Math.sin(s.e), Math.cos(s.e) * Math.cos(s.a)); gl.uniform3f(U("sc"), ...tr); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    // turbines
    const d = Math.min(devicePixelRatio || 1, 2), c = farm.getContext("2d"); if (farm.width !== Math.round(W * d) || farm.height !== Math.round(H * d)) { farm.width = Math.round(W * d); farm.height = Math.round(H * d); } c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    if (gl) for (const t of TURB) { const r = t.a - cam; if (Math.abs(r) > 1.2) continue; const x = W / 2 + Math.tan(r) * f * H, y = H * (1 - hz), h = H * .115 * t.k; if (x < -h || x > W + h) continue;
      const shade = `rgba(${lerp(46, 13, night) | 0},${lerp(30, 7, night) | 0},${lerp(32, 10, night) | 0},.94)`; c.fillStyle = shade; c.beginPath(); c.moveTo(x - h * .019, y + 1); c.lineTo(x - h * .011, y - h); c.lineTo(x + h * .011, y - h); c.lineTo(x + h * .019, y + 1); c.fill(); c.fillRect(x - h * .02, y - h * 1.012, h * .04, h * .03);
      const an = t.ph + (CALM ? 0 : (now - t0) / 1000 * t.sp); for (let k = 0; k < 3; k++) { c.save(); c.translate(x, y - h); c.rotate(an + k * Math.PI * 2 / 3); c.beginPath(); c.moveTo(-h * .008, 0); c.quadraticCurveTo(-h * .022, -h * .14, -h * .003, -h * .58); c.lineTo(h * .003, -h * .58); c.lineTo(h * .01, 0); c.fill(); c.restore(); }
      if (night > .3) { c.fillStyle = `rgba(255,96,70,${.75 * night})`; c.beginPath(); c.arc(x, y - h * 1.03, 1.3, 0, 7); c.fill(); } }
  }
  const onS = () => place(); addEventListener("scroll", onS, {passive: true}); addEventListener("resize", onS);
  sky.addEventListener("webglcontextlost", () => { const still = el("div", {id: "sky"}); still.style.cssText = "background:linear-gradient(rgba(40,17,20,.42),rgba(40,17,20,.42)),url(../film/wind_poster.jpg) 58% 38%/cover"; sky.replaceWith(still); });   // the photograph instead
  update(); raf = requestAnimationFrame(frame);
  // old links: #every-line opened the full list, #questions the first question
  const old = () => { if (location.hash === "#every-line") { end.scrollIntoView({behavior: "instant"}); every(); } else if (location.hash === "#questions") parts[0].b.click(); };
  addEventListener("hashchange", old); old();
};
