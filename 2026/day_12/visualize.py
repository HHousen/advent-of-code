# Created with Claude Code to visualize 2026 day 12

"""Build visualization.html, an interactive replay of day12.py.

Usage (from this folder): python3 visualize.py

The rooms and every door-to-door table come from running day12.py itself. The page
only re-runs one Dijkstra at a time, to animate the order in which nodes are settled.
"""
import json

import day12

SIDES = [day12.U, day12.L, day12.R, day12.D]  # same order Python sorts the tuples in
PAIRS = [(a, b) for a in range(4) for b in range(a + 1, 4)]


def build_data():
    N = day12.N
    text = lambda grid: "".join(grid[x, y] for x in range(N) for y in range(N))
    levels = [{name: day12.mundane_table(mundane) for name, (_, mundane) in day12.rooms.items()}]
    for _ in range(1 + 8):
        levels.append({name: day12.recursive_table(grid, levels[-1]) for name, (grid, _) in day12.rooms.items()})
    assert levels[-1]["T"][day12.L][day12.R] == day12.part1_solution
    return {
        "N": N,
        "rooms": {name: [text(recursive), text(mundane)] for name, (recursive, mundane) in day12.rooms.items()},
        # tables[level][room] = distances for UL, UR, UD, LR, LD, RD (null = blocked)
        "tables": [
            {name: [table[SIDES[a]].get(SIDES[b]) for a, b in PAIRS] for name, table in level.items()}
            for level in levels
        ],
    }


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Day 12: Unfathomable Workshop, replayed</title>
<style>
:root {
  color-scheme: light;
  --page:#f9f9f9; --surface:#ffffff; --ink:#191919; --ink2:#666666; --line:#e7e7e7; --axis:#c2c2c2;
  --wall:#c2c2c2; --idle:#efefef; --path:#f47230; --accent:#257de0; --wash:#edf5fe;
  --ramp:#cce3fd,#9dc8f7,#6aabf1,#338ced,#2370cd,#1757ac,#0e3d7e;
}
@media (prefers-color-scheme: dark) { :root {
  color-scheme: dark;
  --page:#0b0b0b; --surface:#191919; --ink:#efefef; --ink2:#9c9c9c; --line:#303030; --axis:#474747;
  --wall:#474747; --idle:#242424; --path:#e76624; --accent:#338ced; --wash:#1c2a3a;
  --ramp:#0e3d7e,#1757ac,#2370cd,#338ced,#6aabf1,#9dc8f7,#cce3fd;
} }
* { box-sizing:border-box }
body { margin:0; background:var(--page); color:var(--ink); font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif }
main { max-width:1180px; margin:0 auto; padding:28px 20px 48px }
h1 { font-size:26px; line-height:1.2; margin:0 0 6px } h2 { font-size:15px; margin:0 0 6px }
p { margin:0; max-width:72ch } .muted { color:var(--ink2) }
.app { display:grid; grid-template-columns:minmax(0,1fr) 350px; gap:24px; margin-top:22px; align-items:start }
.controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:12px }
button, select { font:inherit; color:var(--ink); background:var(--surface); border:1px solid var(--axis); border-radius:6px; padding:5px 12px; cursor:pointer }
button:hover { border-color:var(--accent) } button.primary { background:var(--accent); border-color:var(--accent); color:#fff }
:focus-visible { outline:2px solid var(--accent); outline-offset:2px }
#crumbs { display:flex; flex-wrap:wrap; gap:4px; align-items:center; min-height:30px; margin-bottom:6px; font-size:13px }
#crumbs button { padding:1px 8px }
#stage { position:relative; aspect-ratio:1; max-width:720px; background:var(--surface) }
canvas { display:block; width:100%; height:100% } #cv { cursor:pointer }
.under { max-width:720px }
#scrub { width:100%; margin:10px 0 2px; accent-color:var(--accent) }
#status { min-height:3em; font-variant-numeric:tabular-nums }
.legend { display:flex; flex-wrap:wrap; gap:6px 18px; font-size:13px; color:var(--ink2); margin-top:8px }
.legend span { display:inline-flex; align-items:center; gap:6px } .legend i { display:inline-block; width:14px; height:14px }
.side section { margin-bottom:22px }
table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums }
th { text-align:left; font-weight:500; color:var(--ink2) } td,th { padding:4px 6px; border-bottom:1px solid var(--line) }
td:last-child, th:last-child { text-align:right } td { white-space:nowrap }
tbody tr { cursor:pointer } tbody tr:hover { background:var(--wash) }
tbody tr[aria-selected=true] { background:var(--wash); font-weight:600; box-shadow:inset 3px 0 var(--accent) }
#gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(66px,1fr)); gap:6px; margin-top:12px }
#gallery button { padding:4px; display:flex; flex-direction:column; align-items:center; font-weight:600; border-color:var(--line) }
#gallery button[aria-pressed=true] { border-color:var(--accent); background:var(--wash) }
#gallery svg { width:44px; height:44px }
#tip { position:fixed; pointer-events:none; background:var(--surface); border:1px solid var(--axis); border-radius:6px; padding:7px 10px; font-size:13px; font-variant-numeric:tabular-nums; z-index:5; box-shadow:0 2px 10px #0003 }
@media (max-width:900px) { .app { grid-template-columns:minmax(0,1fr) } }
</style>
</head>
<body><main>
<h1>Day 12: from a 19×19 room to <span id="answer"></span> steps</h1>
<p class="muted">The full map is <span id="mapside"></span> cells wide, so the code never builds it. It measures each room door to door, then uses those measurements as edge costs one level up, nine times.</p>
<div class="app">
  <div>
    <div class="controls">
      <button class="primary" id="tour"></button><button id="play"></button>
      <label>Room <select id="room"></select></label>
      <label>Speed <select id="speed"><option value=".5">0.5×</option><option value="1" selected>1×</option><option value="3">3×</option></select></label>
    </div>
    <nav id="crumbs" aria-label="Zoom path"></nav>
    <div id="stage"><canvas id="cv" role="img"></canvas></div>
    <div class="under">
      <input id="scrub" type="range" min="0" value="0" aria-label="Nodes settled">
      <p id="status"></p>
      <div class="legend" id="legend"></div>
    </div>
  </div>
  <div class="side">
    <section><h2 id="lh"></h2><table><thead><tr><th>Level</th><th>Room width</th><th>Steps</th></tr></thead><tbody id="levels"></tbody></table></section>
    <section><h2 id="ph"></h2><table><thead><tr><th>Doors</th><th>Steps</th></tr></thead><tbody id="pairs"></tbody></table></section>
  </div>
</div>
<section style="margin-top:28px"><h2 id="gh"></h2>
<p class="muted">Lines join doors that can reach each other. This is all the next level needs to know about a room.</p>
<div id="gallery"></div></section>
</main><div id="tip" hidden></div>
<script>
const DATA = __DATA__;
const {N, rooms, tables} = DATA, TOP = tables.length - 1, MID = N >> 1;
// Side order U, L, R, D matches Python's tuple ordering, so heap ties break identically.
const U = 0, L = 1, R = 2, D = 3, DELTA = [[-1,0],[0,-1],[0,1],[1,0]];
const SIDE = ["top","left","right","bottom"], DOOR = [[0,MID],[MID,0],[MID,N-1],[N-1,MID]];
const PAIRS = [[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
const $ = id => document.getElementById(id), fmt = n => n.toLocaleString("en-US");
const cost = (level, room, a, b) => { const p = PAIRS.findIndex(([x,y]) => x === Math.min(a,b) && y === Math.max(a,b)); return p < 0 ? null : tables[level][room][p]; };
const inside = (r, c) => r >= 0 && c >= 0 && r < N && c < N;

function neighbors(level, room, id) {
  const out = [];
  if (level === 0) {
    const r = Math.floor(id / N), c = id % N;
    for (const [dr, dc] of DELTA) if (inside(r+dr, c+dc) && rooms[room][1][(r+dr)*N + c+dc] === ".") out.push([(r+dr)*N + c+dc, 1]);
    return out;
  }
  const cell = id >> 2, side = id & 3, r = Math.floor(cell / N), c = cell % N, name = rooms[room][0][cell];
  for (let b = 0; b < 4; b++) { const d = cost(level-1, name, side, b); if (d !== null) out.push([cell*4 + b, d]); }
  const [dr, dc] = DELTA[side];
  if (inside(r+dr, c+dc)) out.push([((r+dr)*N + c+dc)*4 + 3-side, 1]);
  return out;
}
const doorId = (level, s) => { const i = DOOR[s][0]*N + DOOR[s][1]; return level ? i*4 + s : i; };

function dijkstra(level, room, start) {
  const dist = new Map(), heap = [], less = (a, b) => a[0] < b[0] || (a[0] === b[0] && a[1] < b[1]);
  const push = x => { let i = heap.push(x) - 1; while (i) { const p = (i-1) >> 1; if (!less(heap[i], heap[p])) break; [heap[i], heap[p]] = [heap[p], heap[i]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { let m = i; for (const k of [2*i+1, 2*i+2]) if (k < heap.length && less(heap[k], heap[m])) m = k; if (m === i) break; [heap[i], heap[m]] = [heap[m], heap[i]]; i = m; } } return top; };
  push([0, start]);
  while (heap.length) {
    const [d, id] = pop();
    if (dist.has(id)) continue;
    dist.set(id, d);
    for (const [n, w] of neighbors(level, room, id)) if (!dist.has(n)) push([d + w, n]);
  }
  return dist;
}
const cache = new Map();
function getRun(v) {
  const key = [v.level, v.room, v.from, v.to].join();
  if (cache.has(key)) return cache.get(key);
  const dist = dijkstra(v.level, v.room, doorId(v.level, v.from)), order = [...dist.keys()], path = [];
  let id = doorId(v.level, v.to);
  if (dist.has(id)) {
    path.push(id);
    while (dist.get(id) > 0) { id = neighbors(v.level, v.room, id).find(([n, w]) => dist.has(n) && dist.get(n) + w === dist.get(id))[0]; path.unshift(id); }
  }
  const run = {dist, order, path, max: dist.get(order.at(-1)) || 1};
  cache.set(key, run); return run;
}
function view(room, level, from = L, to = R) {
  if (cost(level, room, from, to) === null) { const p = PAIRS.find(([a, b]) => cost(level, room, a, b) !== null); if (p) [from, to] = p; }
  // recursive_table() never starts from the right door: it reuses the reversed result.
  if (level > 0 && from === R) [from, to] = [to, from];
  return {room, level, from, to};
}

// ---- drawing ----
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
let C, ramp;
function theme() { C = {}; for (const k of ["surface","ink","ink2","line","wall","idle","path"]) C[k] = css("--"+k);
  const st = css("--ramp").split(",").map(h => [1,3,5].map(i => parseInt(h.slice(i, i+2), 16)));
  ramp = Array.from({length:101}, (_, i) => { const x = i/100*(st.length-1), k = Math.min(st.length-2, Math.floor(x)); return `rgb(${st[k].map((v, j) => Math.round(v + (st[k+1][j]-v)*(x-k)))})`; }); }
const color = (d, max) => ramp[Math.round(100*d/max)];

function paint(ctx, v, S, settled, pathFrac) {
  const run = getRun(v), w = S/N;
  ctx.fillStyle = C.surface; ctx.fillRect(0, 0, S, S);
  if (v.level === 0) {
    for (let i = 0; i < N*N; i++) { ctx.fillStyle = rooms[v.room][1][i] === "#" ? C.wall : C.idle; ctx.fillRect(i%N*w, Math.floor(i/N)*w, w+.5, w+.5); }
    for (let k = 0; k < settled; k++) { const i = run.order[k]; ctx.fillStyle = color(run.dist.get(i), run.max); ctx.fillRect(i%N*w, Math.floor(i/N)*w, w+.5, w+.5); }
  } else {
    const g = Math.max(.5, w*.04);
    const tri = (id, fill) => {
      const cell = id >> 2, s = id & 3, x = cell%N*w + g, y = Math.floor(cell/N)*w + g, q = w - 2*g;
      const p = [[x,y],[x,y+q],[x+q,y],[x+q,y+q]], [a, b] = [[0,2],[0,1],[2,3],[1,3]][s];
      ctx.fillStyle = fill; ctx.beginPath(); ctx.moveTo(...p[a]); ctx.lineTo(...p[b]); ctx.lineTo(x+q/2, y+q/2); ctx.fill();
    };
    for (let i = 0; i < N*N; i++) { ctx.fillStyle = C.idle; ctx.fillRect(i%N*w+g, Math.floor(i/N)*w+g, w-2*g, w-2*g); }
    for (let k = 0; k < settled; k++) tri(run.order[k], color(run.dist.get(run.order[k]), run.max));
  }
  if (run.path.length && pathFrac > 0) {
    const pts = [], at = id => { if (v.level === 0) return [(id%N+.5)*w, (Math.floor(id/N)+.5)*w]; const c = id >> 2, [dr, dc] = DELTA[id&3]; return [(c%N+.5+dc*.5)*w, (Math.floor(c/N)+.5+dr*.5)*w]; };
    const edge = s => [(DOOR[s][1]+.5+DELTA[s][1]*.5)*w, (DOOR[s][0]+.5+DELTA[s][0]*.5)*w];
    pts.push(edge(v.from));
    run.path.forEach((id, i) => { const prev = run.path[i-1]; if (v.level && i && prev >> 2 === id >> 2) { const c = id >> 2; pts.push([(c%N+.5)*w, (Math.floor(c/N)+.5)*w]); } pts.push(at(id)); });
    pts.push(edge(v.to));
    const n = Math.max(2, Math.ceil(pts.length*pathFrac));
    for (const [col, lw] of [[C.surface, .34], [C.path, .2]]) { ctx.strokeStyle = col; ctx.lineWidth = w*lw; ctx.lineJoin = ctx.lineCap = "round"; ctx.beginPath(); pts.slice(0, n).forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.stroke(); }
  }
  if (v.level) {
    const onPath = new Set(run.path.slice(0, Math.ceil(run.path.length*pathFrac)).map(id => id >> 2));
    ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = `600 ${w*.36}px system-ui,sans-serif`;
    for (let i = 0; i < N*N; i++) { const x = (i%N+.5)*w, y = (Math.floor(i/N)+.5)*w; ctx.fillStyle = C.surface; ctx.beginPath(); ctx.arc(x, y, w*.25, 0, 7); ctx.fill(); if (onPath.has(i)) { ctx.strokeStyle = C.path; ctx.lineWidth = w*.1; ctx.stroke(); } ctx.fillStyle = C.ink; ctx.fillText(rooms[v.room][0][i], x, y + w*.02); }
  }
}

// ---- state ----
const cv = $("cv"), ctx = cv.getContext("2d");
let cur, stack = [], pos = 0, playing = false, zooming = false, touring = false, token = 0, last = 0;
const PATH_T = .25;             // the path is drawn after the search, over this extra share of the timeline
const parts = () => ({settled: Math.min(getRun(cur).order.length, Math.floor(pos*getRun(cur).order.length)), frac: Math.max(0, Math.min(1, (pos-1)/PATH_T))});
const END = 1 + PATH_T;

function draw() {
  if (zooming) return;
  const {settled, frac} = parts(); paint(ctx, cur, cv.width, settled, frac);
  const run = getRun(cur); $("scrub").max = run.order.length; $("scrub").value = settled;
  $("play").textContent = playing ? "Pause" : pos >= END ? "Replay this search" : "Play this search";
  let s; const fn = cur.level ? "recursive_table" : "mundane_table", total = cost(cur.level, cur.room, cur.from, cur.to);
  if (settled < run.order.length) {
    const id = run.order[Math.max(0, settled-1)], i = cur.level ? id >> 2 : id, where = `row ${Math.floor(i/N)}, col ${i%N}`;
    s = `${fn}(): settled ${fmt(settled)} of ${fmt(run.order.length)} reachable nodes. ` + (settled ? `Latest: ${where}${cur.level ? ` (room ${rooms[cur.room][0][i]}, ${SIDE[id&3]} door)` : ""} at ${fmt(run.dist.get(id))} steps.` : "");
  } else if (total === null) s = `${fn}(): no two doors of room ${cur.room} connect, so its table is empty.`;
  else s = `${fn}(): ${SIDE[cur.from]} to ${SIDE[cur.to]} takes ${fmt(total)} steps. ` + (cur.level ? `Click a cell to zoom into that room at level ${cur.level-1}.` : "These are real floor tiles, the bottom of the recursion.");
  $("status").textContent = s;
}
function row(cells, sel, onclick) { const tr = document.createElement("tr"); tr.tabIndex = 0; tr.setAttribute("aria-selected", sel); cells.forEach(t => tr.insertCell().textContent = t); tr.onclick = onclick; tr.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onclick(); } }; return tr; }
const show = n => n === null ? "no path" : fmt(n);
function panels() {
  const {room, level, from, to} = cur;
  $("room").value = room; $("tour").textContent = touring ? "Stop tour" : "Play full tour";
  $("lh").textContent = `Room ${room}, ${SIDE[from]} to ${SIDE[to]}, by level`;
  $("levels").replaceChildren(...tables.map((_, k) => row([k ? k : "0 (tiles)", fmt(N**(k+1)), show(cost(k, room, from, to))], k === level, () => user(() => go(view(room, k, from, to))))));
  $("ph").textContent = `Table for room ${room} at level ${level}`;
  $("pairs").replaceChildren(...PAIRS.map(([a, b]) => row([`${SIDE[a]} ↔ ${SIDE[b]}`, show(cost(level, room, a, b))], a === Math.min(from, to) && b === Math.max(from, to), () => user(() => { if (cost(level, room, a, b) !== null) go(view(room, level, a, b)); }))));
  $("gh").textContent = `All ${Object.keys(rooms).length} room tables at level ${level}`;
  const P = [[22,4],[4,22],[40,22],[22,40]];
  $("gallery").replaceChildren(...Object.keys(rooms).map(n => { const b = document.createElement("button"); b.setAttribute("aria-pressed", n === room); b.setAttribute("aria-label", `Open room ${n}`);
    const lines = PAIRS.filter(([x, y]) => cost(level, n, x, y) !== null).map(([x, y]) => `<path d="M${P[x]}Q22,22 ${P[y]}" fill="none" stroke="var(--accent)" stroke-width="2"/>`).join("");
    b.innerHTML = `<svg viewBox="0 0 44 44" aria-hidden="true"><rect x="4" y="4" width="36" height="36" fill="none" stroke="var(--axis)"/>${lines}${P.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="2.5" fill="var(--ink2)"/>`).join("")}</svg>${n}`;
    b.onclick = () => user(() => go(view(n, level))); return b; }));
  $("crumbs").replaceChildren(...[...stack, cur].flatMap((v, i, all) => { const b = document.createElement(i < all.length-1 ? "button" : "strong"); b.textContent = `${v.room} · level ${v.level}`; if (i < all.length-1) b.onclick = () => user(() => up(i)); return i ? [" › ", b] : [b]; }));
  $("legend").innerHTML = `<span><i style="width:70px;background:linear-gradient(90deg,var(--ramp))"></i>near to far from the ${SIDE[from]} door</span><span><i style="background:var(--idle);border:1px solid var(--axis)"></i>not reached</span>` + (level ? "" : `<span><i style="background:var(--wall)"></i>wall</span>`) + `<span><i style="height:4px;background:var(--path)"></i>a shortest path</span>` + (level ? `<span>each cell's 4 triangles are its 4 doors</span>` : "");
  cv.setAttribute("aria-label", `Room ${room} at level ${level}: search from the ${SIDE[from]} door`);
}
function go(v, {keep = false, done = false} = {}) { if (!keep) stack = []; cur = v; pos = done ? END : 0; playing = !done; $("tip").hidden = true; panels(); draw(); }

function snapshot(v) { const c = document.createElement("canvas"); c.width = c.height = cv.width; paint(c.getContext("2d"), v, cv.width, getRun(v).order.length, 1); return c; }
const still = matchMedia("(prefers-reduced-motion: reduce)");
function zoom(parent, child, cell, inward) {
  const S = cv.width, w0 = S/N, r = Math.floor(cell/N), c = cell%N, A = snapshot(parent), B = snapshot(child), my = token, t0 = performance.now(), ms = still.matches ? 1 : 900/ +$("speed").value;
  zooming = true;
  return new Promise(res => requestAnimationFrame(function f(now) {
    if (my !== token) return res(false); // user() already reset the zooming flag
    let t = Math.max(0, Math.min(1, (now-t0)/ms)); const end = t === 1; t = t*t*(3-2*t); if (!inward) t = 1-t;
    const w = w0*N**t, p = (w-w0)/(S-w0), x = c*w0*(1-p), y = r*w0*(1-p);
    ctx.fillStyle = C.surface; ctx.fillRect(0, 0, S, S); ctx.drawImage(A, x-c*w, y-r*w, w*N, w*N);
    ctx.globalAlpha = Math.min(1, t*1.6); ctx.drawImage(B, x, y, w, w); ctx.globalAlpha = 1;
    if (end) { zooming = false; res(true); } else requestAnimationFrame(f);
  }));
}
function childOf(v, cell) { const p = getRun(v).path, i = p.findIndex((id, k) => k && id >> 2 === cell && p[k-1] >> 2 === cell); return i > 0 ? view(rooms[v.room][0][cell], v.level-1, p[i-1]&3, p[i]&3) : view(rooms[v.room][0][cell], v.level-1); }
async function down(cell) { const parent = {...cur, cell}, child = childOf(cur, cell); playing = false; if (await zoom(parent, child, cell, true)) { stack.push(parent); go(child, {keep: true, done: true}); return true; } return false; }
async function up(i) { const target = stack[i], child = cur; playing = false; if (await zoom(target, child, target.cell, false)) { stack = stack.slice(0, i); go(target, {keep: true, done: true}); } }

// ---- tour: every level for room T, then zoom back down one path ----
const wait = (ms, my) => new Promise(res => { let left = ms, t = performance.now(); (function f() { const n = performance.now(); left -= (n-t) * +$("speed").value; t = n; my !== token || left <= 0 ? res() : requestAnimationFrame(f); })(); });
async function tour() {
  const my = ++token; touring = true;
  for (let k = 0; k <= TOP; k++) { go(view("T", k)); while (my === token && pos < END) await wait(50, my); await wait(k === TOP ? 2500 : 500, my); if (my !== token) return; }
  while (cur.level) { const p = getRun(cur).path, m = p.length >> 1; if (!await down(p[m] >> 2)) return; await wait(700, my); if (my !== token) return; }
  touring = false; panels();
}
function user(fn) { token++; touring = false; zooming = false; fn(); panels(); draw(); }

let rate = () => (touring ? 1/2200 : 1/6000) * +$("speed").value;
requestAnimationFrame(function tick(now) { const dt = Math.min(100, now-last); last = now; if (playing && !zooming) { pos = Math.min(END, pos + dt*rate()*(pos >= 1 ? .6 : 1)); if (pos >= END) playing = false; draw(); } requestAnimationFrame(tick); });

$("tour").onclick = () => touring ? user(() => { playing = false; }) : tour();
$("play").onclick = () => user(() => { if (playing) playing = false; else { if (pos >= END) pos = 0; playing = true; } });
$("scrub").oninput = e => { const v = +e.target.value; user(() => { playing = false; const n = getRun(cur).order.length; pos = v >= n ? END : (v+.001)/n; }); };
$("room").append(...Object.keys(rooms).sort().map(n => new Option(n, n)));
$("room").onchange = e => user(() => go(view(e.target.value, cur.level)));
const hit = e => { const b = cv.getBoundingClientRect(), c = Math.floor((e.clientX-b.left)/b.width*N), r = Math.floor((e.clientY-b.top)/b.height*N); return inside(r, c) ? r*N + c : null; };
cv.onclick = e => { const cell = hit(e); if (cell !== null && cur.level && !zooming) user(() => { down(cell); }); };
cv.onpointerleave = () => $("tip").hidden = true;
cv.onpointermove = e => {
  const i = hit(e), tip = $("tip"); if (i === null || zooming) { tip.hidden = true; return; }
  const run = getRun(cur), done = new Set(run.order.slice(0, parts().settled)), say = id => done.has(id) ? fmt(run.dist.get(id)) : "not reached";
  const lines = [`Row ${Math.floor(i/N)}, col ${i%N}`];
  if (cur.level) { lines[0] += `: room ${rooms[cur.room][0][i]}`; for (const s of [U, D, L, R]) lines.push(`${SIDE[s]}: ${say(i*4+s)}`); }
  else lines.push(rooms[cur.room][1][i] === "#" ? "wall" : `${say(i)}${done.has(i) ? " steps" : ""}`);
  tip.replaceChildren(...lines.map(t => { const d = document.createElement("div"); d.textContent = t; return d; })); tip.hidden = false;
  tip.style.left = Math.min(innerWidth - tip.offsetWidth - 8, e.clientX + 14) + "px"; tip.style.top = Math.min(innerHeight - tip.offsetHeight - 8, e.clientY + 14) + "px";
};
new ResizeObserver(() => { const s = Math.round($("stage").clientWidth * (devicePixelRatio || 1)); if (cv.width !== s) { cv.width = cv.height = s; draw(); } }).observe($("stage"));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { theme(); draw(); });

theme(); $("answer").textContent = fmt(cost(TOP, "T", L, R)); $("mapside").textContent = fmt(N**(TOP+1));
cur = view("T", TOP);
if (still.matches) go(cur, {done: true}); else tour();
</script></body></html>
"""

if __name__ == "__main__":
    html = TEMPLATE.replace("__DATA__", json.dumps(build_data(), separators=(",", ":")))
    with open("visualization.html", "w") as f:
        f.write(html)
    print(f"Wrote visualization.html ({len(html) // 1024} KB)")
