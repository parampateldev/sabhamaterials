/* ---------- dynamic sections ---------- */
const CAL = /*CAL*/;
const MON = ["January","February","March","April","May","June","July","August","September","October","November","December"];
const DOW = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
const lazyJSON = (() => { const c = {}; return u => c[u] || (c[u] = fetch(u).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(e => { delete c[u]; throw e; })); })();
const seen = new Set();
const refresh = () => { const t = stage.scrollTop; go(cur, false, vi); stage.scrollTop = t; };
const refreshIf = id => { if (slides[cur] && slides[cur].id === id) refresh(); };
const fade = (src, alt, extra) => `<img src="${src}" alt="${esc(alt || "")}" ${extra || ""} decoding="async" class="${seen.has(src) ? "in" : ""}">`;
stage.addEventListener("load", e => { const t = e.target; if (t.tagName === "IMG" && t.closest(".ph, .stagebox")){ seen.add(t.getAttribute("src")); requestAnimationFrame(() => requestAnimationFrame(() => t.classList.add("in"))); } }, true);
const settle = () => stage.querySelectorAll(".ph img:not(.in)").forEach(i => { if (i.complete && i.naturalWidth){ seen.add(i.getAttribute("src")); requestAnimationFrame(() => requestAnimationFrame(() => i.classList.add("in"))); } });
const skeleton = head => `<section class="slide still">${head}<div class="skel"></div><div class="skel" style="height:120px"></div></section>`;
const loadFail = (head, what) => `<section class="slide still">${head}<p class="sub">${what} could not be loaded. These pages read their data from the website, so open this page from <a href="https://sabhamaterials.web.app">sabhamaterials.web.app</a> and check your connection.</p></section>`;

/* ----- schedule ----- */
const calState = { m: 0, flash: 0 };
const HM = /^(Adhik |Nij )?(Posh|Maha|Fagan|Chaitra|Vaishakh|Jeth|Ashadh|Shravan|Bhadarvo|Aso|Kartak|Magshar)\b\s*/;
const KEYEV = /maharaj|swami|jayanti|smrut|diksha|janm|dhamgaman|diwali|utsav|pragji|bhakta|yogi|pramukh|rathyatra|shivratri|holi\b|navratri|raksha|dashmi|ganesh|sankranti|vasant|guru purnima|independence|republic|bhai beej|annakut|laabh|natal/i;
const DULL = /shraddh|shradh|ekadashi/i;
const isKeyEv = e => KEYEV.test(e) && !DULL.test(e);
const dayKey = d => !!d.i || d.e.some(isKeyEv);
function calToday(){ const n = new Date(); return { y: n.getFullYear(), m: n.getMonth() + 1, d: n.getDate() }; }
function calMonth(){ if (!calState.m){ const t = calToday(); calState.m = t.y < CAL.year ? 1 : t.y > CAL.year ? 12 : t.m; } return calState.m; }
function hinduMonths(mo){ const out = []; mo.days.forEach(d => { const m = d.t.match(HM); if (m){ const n = (m[1] || "") + m[2]; if (!out.includes(n)) out.push(n); } }); return out; }
function tithiShort(t){ return t.replace(HM, "").trim(); }
function upcoming(){
  const t = calToday(), out = [];
  if (t.y !== CAL.year) return out;
  const now = new Date(t.y, t.m - 1, t.d);
  for (const mo of CAL.months){
    for (const d of mo.days){
      const dt = new Date(CAL.year, mo.m - 1, d.d);
      if (dt < now || !dayKey(d)) continue;
      const names = d.e.filter(isKeyEv);
      out.push({ mo: mo.m, d, dt, name: names[0] || d.e[0] || "", diff: Math.round((dt - now) / 864e5) });
      if (out.length === 4) return out;
    }
  }
  return out;
}
const inDays = n => n === 0 ? "Today" : n === 1 ? "Tomorrow" : `In ${n} days`;
function renderSchedule(s, head){
  const m = calMonth(), mo = CAL.months.find(x => x.m === m), t = calToday();
  const first = new Date(CAL.year, m - 1, 1).getDay();
  const hms = hinduMonths(mo);
  const vs = m === 11 ? "Vikram Samvat 2082, changing to 2083 on 10 November" : m === 12 ? "Vikram Samvat 2083" : "Vikram Samvat 2082";
  const isNow = t.y === CAL.year && t.m === m;
  const up = upcoming();
  const upHtml = up.length ? `<p class="upl">Coming up</p><div class="upnext">${up.map(u => `<button class="up" data-cm="${u.mo}" data-cd="${u.d.d}">${u.d.i ? `<img src="img/cal/${u.d.i}" alt="" loading="lazy">` : `<span class="ph0">${u.d.d}</span>`}<span><b>${esc(u.name)}</b><small>${DOW[u.dt.getDay()]} ${u.d.d} ${MON[u.mo - 1].slice(0, 3)}, ${inDays(u.diff)}</small></span></button>`).join("")}</div>` : "";
  let cells = DOW.map(x => `<div class="dw">${x}</div>`).join("") + `<div class="cell blank"></div>`.repeat(first);
  mo.days.forEach(d => {
    const key = dayKey(d), sun = (first + d.d - 1) % 7 === 0;
    const nm = d.e.find(isKeyEv) || d.e[0] || "";
    cells += `<button class="cell ${key ? "key" : ""} ${d.e.length ? "has" : ""} ${isNow && t.d === d.d ? "today" : ""} ${sun ? "sun" : ""}" data-cd="${d.d}" aria-label="${d.d} ${MON[m - 1]}${d.e.length ? ": " + esc(d.e.join(", ")) : ""}"><span class="dn">${d.d}</span><span class="tt">${esc(tithiShort(d.t))}</span>${nm ? `<span class="ev">${esc(nm)}</span>` : ""}</button>`;
  });
  const list = mo.days.filter(d => d.e.length).map(d => {
    const dt = new Date(CAL.year, m - 1, d.d);
    return `<article class="cday ${dayKey(d) ? "key" : ""} ${calState.flash === d.d ? "flash" : ""}" id="cd-${d.d}"><div class="cdate"><b>${d.d}</b><span>${DOW[dt.getDay()]}</span></div>${d.i ? `<img src="img/cal/${d.i}" alt="" loading="lazy">` : ""}<div><div class="ctith">${esc(d.t)}</div><div class="chips">${d.e.map(e => `<span class="chip ${isKeyEv(e) ? "k" : ""}">${esc(e)}</span>`).join("")}</div></div></article>`;
  }).join("");
  const chips = CAL.months.map(x => `<button class="pill" data-cm="${x.m}" aria-pressed="${x.m === m}">${MON[x.m - 1].slice(0, 3)}</button>`).join("");
  return `<section class="slide still">${head}<p class="sub">Festivals, tithis and smruti days for ${CAL.year}, from the <a href="${CAL.source}" target="_blank" rel="noopener">BAPS calendar</a>. Tithis follow the Gujarati calendar.</p>
    <div class="monthbar"><button class="ibtn" data-cstep="-1" aria-label="Previous month" ${m === 1 ? "disabled" : ""}>&lsaquo;</button><div class="mchips">${chips}</div><button class="ibtn" data-cstep="1" aria-label="Next month" ${m === 12 ? "disabled" : ""}>&rsaquo;</button></div>
    ${upHtml}
    <div class="mhead"><h2>${MON[m - 1]} ${CAL.year}</h2><p>${esc(hms.join(", "))} &middot; ${esc(vs)}</p></div>
    <div class="cgrid">${cells}</div>
    <div class="clist"><h3>Dates in ${MON[m - 1]}</h3>${list}</div></section>`;
}

/* ----- darshan ----- */
const DZ = "data/darshan/";
const dz = { man: null, day: null, days: {}, err: false, filter: "all", shown: [] };
function dzLoad(){
  if (dz.man || dz.err) return;
  lazyJSON(DZ + "manifest.json").then(m => { dz.man = m; dz.day = dz.day || m.days[0].date; dzDay(dz.day); refreshIf("darshan-feed"); }).catch(() => { dz.err = true; refreshIf("darshan-feed"); });
}
function dzDay(date){
  if (dz.days[date]) return;
  lazyJSON(DZ + `d-${date}.json`).then(j => {
    dz.days[date] = j;
    j.items.slice(0, 8).forEach(it => { const i = new Image(); i.src = it.thumb; });
    refreshIf("darshan-feed");
    const idx = dz.man.days.findIndex(d => d.date === date);
    [idx - 1, idx + 1].forEach(k => { const d = dz.man.days[k]; if (d) lazyJSON(DZ + `d-${d.date}.json`).then(x => x.items.slice(0, 4).forEach(it => { const i = new Image(); i.src = it.thumb; })).catch(() => {}); });
  }).catch(() => { dz.err = true; refreshIf("darshan-feed"); });
}
function dzTrail(days){
  const asc = days.slice().reverse(), out = [];
  asc.forEach(d => { const l = out[out.length - 1]; if (l && l.loc === d.loc) l.to = d; else out.push({ loc: d.loc, from: d, to: d }); });
  return out;
}
const dzShort = d => { const p = d.short.split(" "); return `${p[1]} ${p[2]}`; };
function renderDarshan(s, head){
  dzLoad();
  if (dz.err) return loadFail(head, "The daily photos");
  if (!dz.man) return skeleton(head);
  const m = dz.man, latest = m.days[0], day = m.days.find(d => d.date === dz.day) || latest, data = dz.days[day.date];
  if (!data) dzDay(day.date);
  const trail = dzTrail(m.days);
  const where = `<div class="where"><div class="wl">Where is Mahant Swami Maharaj</div><div class="wloc">${esc(latest.loc)}</div>
    <div class="wm">As of ${esc(latest.label)}, from the latest BAPS Vicharan page. Photos here were last updated ${new Date(m.updated).toLocaleDateString(undefined, { day:"numeric", month:"long", year:"numeric" })}.</div>
    <ul class="trail">${trail.map((t, i) => `<li class="${i === trail.length - 1 ? "now" : ""}">${t.from === t.to ? dzShort(t.from) : dzShort(t.from) + " to " + dzShort(t.to)}: ${esc(t.loc)}</li>`).join("")}</ul></div>`;
  const nav = `<nav class="daynav" aria-label="Choose a day">${m.days.map(d => `<button class="dchip" data-day="${d.date}" aria-pressed="${d.date === day.date}"><span class="dth"><img src="${d.thumb}" alt="" loading="lazy"></span><span><b>${esc(d.short)}</b><small>${esc(d.loc.split(",")[0])}</small></span></button>`).join("")}</nav>`;
  let body = `<div class="skel"></div>`;
  dz.shown = [];
  if (data){
    const items = data.items.map((it, i) => Object.assign({ i }, it));
    const mu = items.filter(x => x.k === "murti"), dd = items.filter(x => x.k !== "murti");
    const showM = dz.filter !== "day", showD = dz.filter !== "murti";
    const tile = x => { const idx = dz.shown.push(x) - 1; return `<button class="tile ${x.k === "murti" ? "m" : ""}" data-z="${idx}"><span class="ph" style="aspect-ratio:${x.w}/${x.h};background:${x.c}">${fade(x.thumb, x.cap, `width="${x.w}" height="${x.h}" loading="${idx < 6 ? "eager" : "lazy"}"`)}</span><span class="cap">${esc(x.cap)}</span></button>`; };
    body = `<h2 class="dzh">${esc(data.label)}<small>${esc(data.loc)}</small></h2>
      ${showM && mu.length ? `<p class="dz3">Murti darshan</p><div class="dmas mg">${mu.map(tile).join("")}</div>` : ""}
      ${showD && dd.length ? `<p class="dz3">${mu.length && showM ? "Swamishri's day" : "Photos from the day"}</p><div class="dmas">${dd.map(tile).join("")}</div>` : ""}
      <p class="dsrc">Photos and captions: <a href="${data.url}" target="_blank" rel="noopener">BAPS Vicharan, ${esc(data.label)}</a>. A selection of ${items.length} photos is shown here.</p>`;
    var counts = [items.length, mu.length, dd.length];
  }
  const f = (k, label, n) => `<button class="pill" data-df="${k}" aria-pressed="${dz.filter === k}">${label}${n === undefined ? "" : ` (${n})`}</button>`;
  const filt = data ? `<div class="pills">${f("all", "All photos", counts[0])}${f("murti", "Murti darshan", counts[1])}${f("day", "Swamishri's day", counts[2])}</div>` : "";
  return `<section class="slide still" id="darshan-feed">${head}${where}${nav}${filt}${body}</section>`;
}
const dlb = document.createElement("div");
dlb.className = "dlb"; dlb.setAttribute("role", "dialog"); dlb.setAttribute("aria-label", "Photo viewer");
dlb.innerHTML = `<button class="lx" aria-label="Close photo">Close</button><div class="stagebox"><button class="lp" aria-label="Previous photo">&lsaquo;</button><img alt=""><button class="ln2" aria-label="Next photo">&rsaquo;</button></div><div class="lcap"></div><div class="lmeta"></div>`;
document.body.appendChild(dlb);
let dli = 0;
function dlbShow(i){
  if (!dz.shown.length) return;
  dli = (i + dz.shown.length) % dz.shown.length;
  const x = dz.shown[dli], im = dlb.querySelector("img");
  im.classList.remove("in"); im.style.backgroundImage = `url(${x.thumb})`; im.alt = x.cap;
  im.onload = () => { seen.add(x.src); requestAnimationFrame(() => im.classList.add("in")); };
  im.src = x.src;
  if (im.complete && im.naturalWidth) im.classList.add("in");
  dlb.querySelector(".lcap").textContent = x.cap;
  dlb.querySelector(".lmeta").textContent = `${dli + 1} of ${dz.shown.length}`;
  const nx = dz.shown[(dli + 1) % dz.shown.length]; if (nx){ const p = new Image(); p.src = nx.src; }
}
const dlbClose = () => dlb.classList.remove("open");
dlb.querySelector(".lx").onclick = dlbClose;
dlb.querySelector(".lp").onclick = () => dlbShow(dli - 1);
dlb.querySelector(".ln2").onclick = () => dlbShow(dli + 1);
dlb.addEventListener("click", e => { if (e.target === dlb || e.target.classList.contains("stagebox")) dlbClose(); });
let lx0 = null;
dlb.addEventListener("touchstart", e => { lx0 = e.touches[0].clientX; }, { passive: true });
dlb.addEventListener("touchend", e => { if (lx0 === null) return; const dx = e.changedTouches[0].clientX - lx0; if (Math.abs(dx) > 50) dlbShow(dli + (dx < 0 ? 1 : -1)); lx0 = null; }, { passive: true });
window.addEventListener("keydown", e => {
  if (!dlb.classList.contains("open")) return;
  if (e.key === "Escape") dlbClose(); else if (e.key === "ArrowRight") dlbShow(dli + 1); else if (e.key === "ArrowLeft") dlbShow(dli - 1); else return;
  e.preventDefault(); e.stopImmediatePropagation();
}, true);

/* ----- kirtans: every kirtan from Anirdesh, with filters ----- */
const kt = { list: null, err: false, q: "", cat: "All", utsav: "All", writer: "All", raag: "All", vid: false, id: null, max: 60 };
const ktIdx = id => slides.findIndex(x => x.id === id);
function ktLoad(){
  if (kt.list || kt.err) return;
  lazyJSON("data/kirtans.json").then(l => {
    const F = { c: {}, u: {}, w: {}, rg: {} }, bump = (o, k) => { if (k) o[k] = (o[k] || 0) + 1; };
    l.forEach(k => { k._n = norm([k.t, k.tg, k.w, k.c, k.rg, k.u.join(" "), k.vs.map(v => v[1].concat(v[2]).join(" ")).join(" ")].join(" ")); bump(F.c, k.c); k.u.forEach(u => bump(F.u, u)); bump(F.w, k.w); bump(F.rg, k.rg); });
    kt.F = F; kt.list = l; kt.S = makeSearcher(l); refreshIf("kirtan"); refreshIf("kirtan-all");
  }).catch(() => { kt.err = true; refreshIf("kirtan"); refreshIf("kirtan-all"); });
}
const ktActive = () => kt.cat !== "All" || kt.utsav !== "All" || kt.writer !== "All" || kt.raag !== "All" || kt.vid;
const ktFiltered = () => {
  kt.r = kt.S.search(kt.q);
  return kt.r.items.filter(k => (kt.cat === "All" || k.c === kt.cat) && (kt.utsav === "All" || k.u.includes(kt.utsav)) && (kt.writer === "All" || k.w === kt.writer) && (kt.raag === "All" || k.rg === kt.raag) && (!kt.vid || k.v));
};
const ktRows = () => {
  const f = ktFiltered();
  const rows = f.slice(0, kt.max).map(k => `<button class="krow" data-k="${k.id}"><b>${esc(k.t)}</b><span class="kg" lang="gu">${esc(k.tg)}</span><small>${[k.w, k.c].filter(Boolean).map(esc).join(" &middot; ")}</small>${k.v ? `<span class="vtag">Video</span>` : ""}</button>`).join("");
  return `${kt.r ? sugBar(kt.r) : ""}<p class="dynnote" style="margin:.2em 0">${f.length} kirtan${f.length === 1 ? "" : "s"}${ktActive() ? ` <button class="sugbtn" data-kclear>Clear filters</button>` : ""}</p><div class="klist">${rows}</div>${f.length > kt.max ? `<p><button class="btn alt" data-kmore>Show more</button></p>` : ""}`;
};
function ktBrowse(){
  ktLoad();
  if (kt.err) return `<p class="sub">The kirtans could not be loaded. Open this page from <a href="https://sabhamaterials.web.app">sabhamaterials.web.app</a>.</p>`;
  if (!kt.list) return `<div class="skel"></div><div class="skel" style="height:120px"></div>`;
  const sel = (key, label, obj) => `<label class="kf"><span>${label}</span><select data-kf="${key}" aria-label="${label}"><option value="All">All</option>${Object.keys(obj).sort((a, b) => obj[b] - obj[a] || a.localeCompare(b)).map(n => `<option value="${esc(n)}"${kt[key] === n ? " selected" : ""}>${esc(n)} (${obj[n]})</option>`).join("")}</select></label>`;
  return `<div class="kbrowse"><div class="ksearch"><input id="kq" type="search" placeholder="Search ${kt.list.length} kirtans by name, writer or any word" value="${esc(kt.q)}" aria-label="Search kirtans"></div>
    <div class="kfilters">${sel("cat", "Group", kt.F.c)}${sel("utsav", "Festival", kt.F.u)}${sel("writer", "Writer", kt.F.w)}${sel("raag", "Raag", kt.F.rg)}<button class="pill" data-kvid aria-pressed="${kt.vid}">Has video</button></div>
    <div id="kres">${ktRows()}</div></div>`;
}
function ktPseudo(k){
  return { sec: "kirtan", kind: "bhajan", dyn: true, title: k.t, first: "", titleGu: k.tg, extra: true, kirtan: k,
    verses: k.vs.map(v => ({ tag: v[0] === "R" ? "Repeat" : v[0], rm: v[2], gu: v[1], e: v[3] || null })) };
}
let ktP = null;
function ktBj(){ if (!ktP || ktP.kirtan.id !== kt.id){ const k = kt.list.find(x => x.id === kt.id); ktP = k ? ktPseudo(k) : null; } return ktP; }
function ktStep(d){
  if (!kt.list || !kt.id) return false;
  const f = ktFiltered(), i = f.findIndex(x => x.id === kt.id), n = f[i + d];
  if (!n) return false;
  kt.id = n.id; go(cur, false, d < 0 ? "last" : 0); return true;
}
function ktVideo(id){
  const m = document.createElement("div"); m.className = "vmodal";
  m.innerHTML = `<div class="vbox"><div class="vbar"><span>BAPS video</span><button class="btn alt" data-vclose>Close</button></div><div class="vframe"><iframe src="https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0" title="Video of this kirtan" allow="accelerometer; autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div></div>`;
  m.onclick = e => { if (e.target === m || e.target.closest("[data-vclose]")) m.remove(); };
  document.body.appendChild(m);
}
function renderKirtans(s, head){
  ktLoad();
  if (kt.id && kt.list){
    const p = ktBj(), k = p && p.kirtan;
    if (k){
      const bits = [k.w, k.c, k.rg ? "Raag " + k.rg : "", k.u.join(", ")].filter(Boolean);
      const meta = `<p class="kmeta">${bits.map(esc).join(" &middot; ")}</p>`;
      const hd = `<div class="kicker"><span>Kirtan</span><span>${esc(k.c)}</span></div><h1 class="title">${esc(k.t)}</h1>`;
      const vid = k.v ? `<button class="btn" data-kvideo="${k.v}">Watch video</button>` : "";
      const find = `<a class="btn alt" target="_blank" rel="noopener" href="${ytSearch(k.t)}">${k.v ? "More videos on YouTube" : "Find video on YouTube"}</a>`;
      const back = `<div class="kback"><button class="btn alt" data-kback>All kirtans</button>${vid}${find}</div>`;
      return renderSong(p, back + hd + meta);
    }
    kt.id = null;
  }
  return renderCover(slides[ktIdx("kirtan")]);
}

/* ----- satsang diksha ----- */
const dk = { list: null, err: false, page: 0 };
const DKN = 5;
function dkLoad(){
  if (dk.list || dk.err) return;
  lazyJSON("data/diksha.json").then(l => { dk.list = l; refreshIf("diksha-read"); }).catch(() => { dk.err = true; refreshIf("diksha-read"); });
}
const dkVerse = x => ({ tag: x.n || "", rm: x.rm, gu: x.gu, e: x.en ? [x.en] : null });
let dkP = null;
const dkBj = () => dkP || (dkP = dkPseudo());
function dkStep(d){
  if (!dk.list || prefs.view === "verse") return false;
  const pages = Math.ceil(dk.list.length / DKN), n = dk.page + d;
  if (n < 0 || n >= pages) return false;
  dk.page = n; go(cur, false); return true;
}
function dkPseudo(){
  const verses = dk.list.map(x => Object.assign(dkVerse(x), { tag: x.n || "End" }));
  return { sec: "diksha", kind: "bhajan", dyn: true, title: "Satsang Diksha", first: "Satsang Diksha", verses, diksha: true };
}
function renderDiksha(s, head){
  dkLoad();
  if (dk.err) return loadFail(head, "The Satsang Diksha");
  if (!dk.list) return skeleton(head);
  const total = dk.list.length, pages = Math.ceil(total / DKN);
  if (prefs.view === "verse"){
    return renderSong(dkBj(), head).replace(/<p class="srcnote">[^<]*<\/p>/, "");
  }
  dk.page = Math.max(0, Math.min(dk.page, pages - 1));
  const slice = dk.list.slice(dk.page * DKN, dk.page * DKN + DKN);
  const opts = Array.from({ length: pages }, (_, i) => { const a = dk.list[i * DKN].n || "End", b = dk.list[Math.min(total, i * DKN + DKN) - 1].n; return `<option value="${i}" ${i === dk.page ? "selected" : ""}>${a === b || !b ? a : a + " to " + b}</option>`; }).join("");
  const cards = slice.map(x => `<div class="verse"><span class="vnum" ${x.n ? "" : `style="width:auto;padding:0 10px"`}>${x.n || "End"}</span><div class="vbody">${verseParts(dkVerse(x))}${x.fn ? `<p class="dkfn">${esc(x.fn)}</p>` : ""}</div></div>`).join("");
  return `<section class="slide still" id="diksha-read">${head}<p class="sub">The shloks of Satsang Diksha with Sanskrit in Gujarati script, English text and the meaning. Switch to Verse by verse for one large shlok at a time.</p>${songBar("diksha")}
    <div class="dkjump"><span class="lbl" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:600">Go to shlok</span><select id="dksel" aria-label="Go to shlok">${opts}</select></div>
    <div class="body"><div><div class="song ${prefs.lang}">${cards}</div>
    <div class="dkpager"><button class="btn alt" data-dkp="-1" ${dk.page === 0 ? "disabled" : ""}>Earlier shloks</button><button class="btn" data-dkp="1" ${dk.page === pages - 1 ? "disabled" : ""}>Next shloks</button></div>
    <p class="srcnote">Source: <a href="https://anirdesh.com/diksha/" target="_blank" rel="noopener">Anirdesh</a>. Satsang Diksha was written by Mahant Swami Maharaj and rendered into Sanskrit by Mahamahopadhyay Sadhu Bhadreshdas. Text and translation are the work of Swaminarayan Aksharpith.</p></div></div></section>`;
}

/* ----- arti audio and video ----- */
const ARTI = {
  only:    { name: "Shri Swaminarayan Arti", note: "The arti by itself, without the stuti ashtaks.", audio: "https://download.baps.org/download.php?file=Data%2FSites%2F1%2FMedia%2FDownloadableFile%2FAudio%2FShri_Swaminarayan_Arti_309021.mp3", yt: "", src: "https://anirdesh.com/kirtan/swaminarayan-arti.php" },
  morning: { name: "Morning arti with ashtak", note: "Arti followed by the morning stuti ashtaks.", audio: "https://ia600702.us.archive.org/21/items/Kirtans/1.%20Arti%20-%20Pratah.mp3", yt: "U5xYAEqDMlc", src: "https://anirdesh.com/kirtan/arti-pratah.php" },
  evening: { name: "Evening arti with ashtak", note: "Arti, dhun and the Swaminarayan ashtak, as sung in the evening.", audio: "https://ia601901.us.archive.org/28/items/Kirtans/Prapti%20Nididhyasan%20and%20Arti.mp3", yt: "6QZZ2ZkgVuU", src: "https://anirdesh.com/kirtan/arti.php" }
};
const ap = { ash: "without", time: "morning", video: false };
function renderArtiPlay(s, head){
  const key = ap.ash === "without" ? "only" : ap.time, a = ARTI[key];
  const seg = (k, opts) => `<div class="seg2" data-aset="${k}">${opts.map(o => `<button data-v="${o[0]}" aria-pressed="${ap[k] === o[0]}">${o[1]}</button>`).join("")}</div>`;
  const vid = a.yt
    ? (ap.video ? `<div class="vframe"><iframe src="https://www.youtube-nocookie.com/embed/${a.yt}" title="${esc(a.name)}" allow="accelerometer; encrypted-media; picture-in-picture; fullscreen" allowfullscreen loading="lazy"></iframe></div>` : `<button class="btn alt" data-avideo>Watch the video</button>`)
    : `<p class="dynnote">A video of the arti on its own is not published by the sources used here. The two with ashtak videos include the arti.</p>`;
  return `<section class="slide still">${head}<p class="sub">Listen to the arti, with or without the ashtaks that follow it.</p>
    <div class="aplay"><div class="opt"><span class="lbl">Version</span>${seg("ash", [["without", "Without ashtak"], ["with", "With ashtak"]])}${ap.ash === "with" ? `<span class="lbl">Time</span>${seg("time", [["morning", "Morning"], ["evening", "Evening"]])}` : ""}</div>
    <div class="apcard"><h3>${esc(a.name)}</h3><p>${esc(a.note)}</p><audio controls preload="none" src="${a.audio}" aria-label="${esc(a.name)} audio"></audio></div>
    <div class="apcard"><h3>Video</h3>${vid}</div>
    <p class="dynnote">Audio and video are played from their original sources: <a href="${a.src}" target="_blank" rel="noopener">Anirdesh Kirtan Muktavali</a>.</p></div></section>`;
}

/* ----- shared handlers ----- */
function dynClick(e){
  const t = e.target, q = sel => t.closest(sel);
  let el;
  if ((el = q("[data-cstep]"))){ calState.m = Math.max(1, Math.min(12, calMonth() + +el.dataset.cstep)); calState.flash = 0; go(cur, false); return; }
  if ((el = q("[data-cm]"))){ calState.m = +el.dataset.cm; calState.flash = 0; if (el.dataset.cd) calState.flash = +el.dataset.cd; go(cur, false); if (calState.flash) dayScroll(calState.flash); return; }
  if ((el = q("[data-cd]"))){ calState.flash = +el.dataset.cd; refresh(); dayScroll(calState.flash); return; }
  if ((el = q("[data-day]"))){ dz.day = el.dataset.day; go(cur, false); const n = stage.querySelector(".dchip[aria-pressed=true]"); if (n) n.scrollIntoView({ block: "nearest", inline: "center" }); return; }
  if ((el = q("[data-df]"))){ dz.filter = el.dataset.df; refresh(); return; }
  if ((el = q("[data-z]"))){ dlb.classList.add("open"); dlbShow(+el.dataset.z); return; }
  if ((el = q("[data-sug]"))){ kt.q = el.dataset.sug; const ki = document.getElementById("kq"); if (ki) ki.value = kt.q; kt.max = 60; document.getElementById("kres").innerHTML = ktRows(); return; }
  if (q("[data-kvid]")){ kt.vid = !kt.vid; kt.max = 60; const b = q("[data-kvid]"); b.setAttribute("aria-pressed", String(kt.vid)); document.getElementById("kres").innerHTML = ktRows(); return; }
  if (q("[data-kclear]")){ kt.cat = kt.utsav = kt.writer = kt.raag = "All"; kt.vid = false; kt.max = 60; go(cur, false); return; }
  if ((el = q("[data-k]"))){ kt.id = el.dataset.k; vi = 0; go(ktIdx("kirtan-all"), true); return; }
  if (q("[data-kmore]")){ kt.max += 60; document.getElementById("kres").innerHTML = ktRows(); return; }
  if (q("[data-kback]")){ kt.id = null; vi = 0; go(ktIdx("kirtan"), true); return; }
  if ((el = q("[data-kvideo]"))){ ktVideo(el.dataset.kvideo); return; }
  if ((el = q("[data-dkp]"))){ dk.page += +el.dataset.dkp; go(cur, false); return; }
  if ((el = q("[data-aset]"))){ const b = t.closest("button"); if (b){ ap[el.dataset.aset] = b.dataset.v; ap.video = false; refresh(); } return; }
  if (q("[data-avideo]")){ ap.video = true; refresh(); }
}
function dayScroll(d){ const n = document.getElementById("cd-" + d); if (n) n.scrollIntoView({ block: "center", behavior: "smooth" }); }
stage.addEventListener("click", dynClick);
stage.addEventListener("input", e => { if (e.target.id === "kq"){ kt.q = e.target.value; kt.max = 60; document.getElementById("kres").innerHTML = ktRows(); } });
stage.addEventListener("change", e => { const kf = e.target.closest("[data-kf]"); if (kf){ kt[kf.dataset.kf] = kf.value; kt.max = 60; document.getElementById("kres").innerHTML = ktRows(); return; } if (e.target.id === "dksel"){ dk.page = +e.target.value; go(cur, false); } });

/* ---------- presenter view: console on this screen, audience window on the other ---------- */
if (/[?&]aud=/.test(location.search)) document.body.classList.add("audience");
const smCh = "BroadcastChannel" in window && !/[?&]pv=1/.test(location.search) ? new BroadcastChannel("sm_present") : null;
const smAud = /[?&]aud=/.test(location.search), smFrame = /[?&]pv=1/.test(location.search);
let smWin = null, smBlank = false, smT0 = 0, smTick = 0, smScreens = null, smMsg = "";
window.smMulti = () => !!screen.isExtended;
const smUpd = () => { const b = document.getElementById("presentBtn"); if (!b) return; const m = smMulti(); b.title = m ? "Present with presenter view (F)" : "Present (F)"; b.setAttribute("aria-label", m ? "Present with presenter view" : "Present full screen"); };
smUpd(); try { screen.addEventListener("change", smUpd); } catch(e){}

function smNextState(){
  const s = slides[cur], bj = bhOf(s);
  if (bj && prefs.view === "verse" && vi + 1 < bj.verses.length) return { i: cur, v: vi + 1 };
  return cur + 1 < slides.length ? { i: cur + 1, v: 0 } : null;
}
function smApply(m){
  if (!m || m.t !== "s") return;
  Object.assign(prefs, m.p); applyPrefs();
  document.body.classList.toggle("blank", !!m.blank);
  go(m.i, false, m.v);
}
if (smAud && !smFrame && smCh){
  smCh.onmessage = e => smApply(e.data);
  smCh.postMessage({ t: "hello" });
  const fsOn = () => { if (!document.fullscreenElement && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {}); };
  document.addEventListener("click", fsOn);
  window.addEventListener("keydown", e => { e.preventDefault(); e.stopImmediatePropagation(); fsOn(); smCh.postMessage({ t: "cmd", k: e.key }); }, true);
}
if (smAud && smFrame){
  window.addEventListener("message", e => { if (e.source === parent) smApply(e.data); });
  parent.postMessage({ t: "hello" }, "*");
}

const smEl = id => document.getElementById(id);
const smClock = () => {
  const el = smEl("pvTime"); if (!el) return;
  const d = Math.floor((Date.now() - smT0) / 1000), p = n => String(n).padStart(2, "0");
  el.textContent = `${p(Math.floor(d / 60))}:${p(d % 60)}`;
  smEl("pvNow").textContent = new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  const w = smEl("pvAudBtn"); if (w) w.textContent = smWin && !smWin.closed ? "Audience window open" : "Open audience window";
};
function smFit(){
  document.querySelectorAll("#pvc .pvcell").forEach(c => {
    const fr = c.querySelector(".pvfr"), r = c.getBoundingClientRect(), lab = c.querySelector(".pvlab");
    const aw = r.width, ah = c.classList.contains("pvmain") ? r.height - (lab ? lab.offsetHeight + 8 : 0) : 1e5;
    const w = Math.max(40, Math.min(aw, ah * 16 / 9)), h = w * 9 / 16;
    fr.style.width = w + "px"; fr.style.height = h + "px";
    fr.firstChild.style.transform = `scale(${w / 1920})`;
  });
}
function smPaint(){
  if (!smEl("pvc")) return;
  const s = slides[cur], bj = bhOf(s), sec = s.sec ? secOf(s.sec) : null;
  smEl("pvTitle").textContent = (sec ? sec.name + ": " : "") + s.title;
  smEl("pvPos").textContent = bj && prefs.view === "verse" ? `Verse ${vi + 1} of ${bj.verses.length}` : `Slide ${cur + 1} of ${slides.length}`;
  let note = "";
  if (bj){ const v = bj.verses[vi] || bj.verses[0]; note = prefs.view === "verse" ? (v.e || []).join(" ") : (s.sub || ""); }
  else note = s.sub || "";
  smEl("pvNotes").textContent = note || "No notes for this slide.";
  const nx = smNextState();
  smEl("pvNextCell").style.visibility = nx ? "visible" : "hidden";
  smEl("pvPrev").disabled = cur === 0 && vi === 0;
  smEl("pvNext").disabled = !nx;
  smEl("pvBlank").setAttribute("aria-pressed", String(smBlank));
}
window.smSync = () => {
  if (!document.body.classList.contains("presenter")) return;
  const st = Object.assign(smState(), { t: "s" });
  if (smCh) smCh.postMessage(st);
  const f = smEl("pvFrameNow"), g = smEl("pvFrameNext"), nx = smNextState();
  if (f && f.contentWindow) f.contentWindow.postMessage(st, "*");
  if (g && g.contentWindow && nx) g.contentWindow.postMessage(Object.assign({}, st, { i: nx.i, v: nx.v, blank: false }), "*");
  smPaint();
};
function smState(){ return { p: Object.assign({}, prefs), i: cur, v: vi, blank: smBlank }; }
if (smCh && !smAud) smCh.onmessage = e => {
  const m = e.data; if (!m || !document.body.classList.contains("presenter")) return;
  if (m.t === "hello") smSync();
  else if (m.t === "cmd"){
    if (m.k === "ArrowRight" || m.k === "PageDown" || m.k === " " || m.k === "Enter") step(1);
    else if (m.k === "ArrowLeft" || m.k === "PageUp" || m.k === "Backspace") step(-1);
    else if (m.k === "b" || m.k === "B" || m.k === ".") smToggleBlank();
    else if (m.k === "Escape") smPresenter(false);
  }
};
window.addEventListener("message", e => { if (e.data && e.data.t === "hello") smSync(); });
function smToggleBlank(){ smBlank = !smBlank; smSync(); }
document.addEventListener("keydown", e => {
  if (!document.body.classList.contains("presenter") || e.target.matches("input") || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "b" || e.key === "B" || e.key === ".") smToggleBlank();
});

async function smOpenAud(){
  if (smWin && !smWin.closed){ smWin.focus(); return; }
  let box = { l: screen.availLeft + screen.availWidth + 10, t: screen.availTop, w: 1280, h: 720 };
  try {
    if (window.getScreenDetails){
      smScreens = smScreens || await getScreenDetails();
      const cs = smScreens.currentScreen, o = smScreens.screens.find(x => x !== cs && (x.left !== cs.left || x.top !== cs.top));
      if (o) box = { l: o.availLeft, t: o.availTop, w: o.availWidth, h: o.availHeight };
    }
  } catch(e){}
  smWin = window.open(`${location.pathname}?aud=1#${slides[cur].id}`, "sm_audience", `popup=yes,left=${box.l},top=${box.t},width=${box.w},height=${box.h}`);
  smMsg = smWin ? "" : "The audience window was blocked. Allow pop-ups for this site, then press Open audience window.";
  smEl("pvMsg") && (smEl("pvMsg").textContent = smMsg);
}
window.smPresenter = async on => {
  const b = document.body;
  if (!on){
    if (!b.classList.contains("presenter")) return;
    b.classList.remove("presenter"); clearInterval(smTick);
    try { smWin && smWin.close(); } catch(e){}
    smWin = null; smBlank = false;
    const o = smEl("pvc"); if (o) o.remove();
    redraw(); return;
  }
  if (b.classList.contains("presenter")) return;
  const u = `${location.pathname}?aud=1&pv=1#`;
  const c = document.createElement("div"); c.id = "pvc"; c.setAttribute("role", "region"); c.setAttribute("aria-label", "Presenter view");
  c.innerHTML = `<div class="pvtop"><div class="pvt"><b id="pvTitle"></b><span id="pvPos"></span></div><div class="pvclk"><span id="pvNow"></span><button id="pvTime" title="Reset timer" aria-label="Elapsed time, press to reset"></button></div></div>
    <div class="pvcell pvmain"><div class="pvlab">Now showing</div><div class="pvfr"><iframe id="pvFrameNow" title="Current slide" src="${u}${slides[cur].id}"></iframe></div></div>
    <div class="pvside"><div class="pvcell" id="pvNextCell"><div class="pvlab">Next</div><div class="pvfr"><iframe id="pvFrameNext" title="Next slide" src="${u}${slides[cur].id}"></iframe></div></div><div class="pvnotes"><div class="pvlab">Meaning</div><div id="pvNotes"></div></div></div>
    <div class="pvbar"><button class="btn alt" id="pvPrev">Back</button><button class="btn" id="pvNext">Next</button><button class="btn alt" id="pvBlank" aria-pressed="false" title="Black screen (B)">Black screen</button><button class="btn alt" id="pvAudBtn"></button><span id="pvMsg"></span><button class="btn alt pvend" id="pvEnd">End presentation</button></div>`;
  b.appendChild(c); b.classList.add("presenter");
  smEl("pvPrev").onclick = () => step(-1); smEl("pvNext").onclick = () => step(1);
  smEl("pvBlank").onclick = smToggleBlank; smEl("pvAudBtn").onclick = smOpenAud; smEl("pvEnd").onclick = () => smPresenter(false);
  smT0 = Date.now(); smEl("pvTime").onclick = () => { smT0 = Date.now(); smClock(); };
  clearInterval(smTick); smTick = setInterval(smClock, 1000); smClock();
  new ResizeObserver(smFit).observe(c); smFit(); smPaint();
  window.addEventListener("pagehide", () => { try { smWin && smWin.close(); } catch(e){} });
  await smOpenAud(); smSync();
};
