#!/usr/bin/env python3
"""
Générateur de la page "Verset" de la Mission Évangélique Sion (M.E.Si.)
+ QR code.

Dossier attendu :
    verset_qr/
        build.py
        MESI.png      <- le logo (même dossier que ce script)

Utilisation :
    pip install "qrcode[pil]"
    python build.py https://TON-PSEUDO.github.io/verset/

Résultat dans le dossier ./docs (prêt pour GitHub Pages) :
    index.html   la page (CSS + JS inclus)
    logo.png     le logo recadré et allégé
    qr.png       le QR code
    verses.json  la liste des versets

À chaque scan du QR code, la page affiche un verset au hasard.
Toucher l'arbre (le logo) fait tomber des feuilles et change de verset.
Pour ajouter des versets : complète la liste VERSES ci-dessous.
Textes : Louis Segond 1910 (domaine public).
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT_DIR = HERE / "docs"
LOGO_SRC = HERE / "MESI.png"

# Couleur du texte "M.E.Si." dans le logo
BROWN = "#371c17"

# --------------------------------------------------------------------
# 1) LES VERSETS  (ajoute les tiens ici)
# --------------------------------------------------------------------
VERSES = [
    ("Jean 3:16", "Car Dieu a tant aimé le monde qu’il a donné son Fils unique, afin que quiconque croit en lui ne périsse point, mais qu’il ait la vie éternelle."),
    ("Psaume 23:1", "L’Éternel est mon berger: je ne manquerai de rien."),
    ("Philippiens 4:13", "Je puis tout par celui qui me fortifie."),
    ("Josué 1:9", "Ne t’ai-je pas donné cet ordre: Fortifie-toi et prends courage? Ne t’effraie point et ne t’épouvante point, car l’Éternel, ton Dieu, est avec toi dans tous les lieux où tu iras."),
    ("Proverbes 3:5", "Confie-toi en l’Éternel de tout ton cœur, et ne t’appuie pas sur ta sagesse."),
    ("Ésaïe 41:10", "Ne crains rien, car je suis avec toi; ne promène pas des regards inquiets, car je suis ton Dieu; je te fortifie, je viens à ton secours, je te soutiens de ma droite triomphante."),
    ("Matthieu 11:28", "Venez à moi, vous tous qui êtes fatigués et chargés, et je vous donnerai du repos."),
    ("Romains 8:28", "Nous savons, du reste, que toutes choses concourent au bien de ceux qui aiment Dieu, de ceux qui sont appelés selon son dessein."),
    ("Jérémie 29:11", "Car je connais les projets que j’ai formés sur vous, dit l’Éternel, projets de paix et non de malheur, afin de vous donner un avenir et de l’espérance."),
    ("Psaume 46:2", "Dieu est pour nous un refuge et un appui, un secours qui ne manque jamais dans la détresse."),
    ("1 Corinthiens 13:13", "Maintenant donc ces trois choses demeurent: la foi, l’espérance, la charité; mais la plus grande de ces choses, c’est la charité."),
    ("Matthieu 6:33", "Cherchez premièrement le royaume et la justice de Dieu; et toutes ces choses vous seront données par-dessus."),
    ("Psaume 119:105", "Ta parole est une lampe à mes pieds, et une lumière sur mon sentier."),
    ("Romains 12:12", "Soyez joyeux en espérance, patients dans l’affliction, persévérants dans la prière."),
    ("Jean 14:27", "Je vous laisse la paix, je vous donne ma paix; je ne vous la donne pas comme le monde la donne. Que votre cœur ne se trouble point, et ne s’alarme point."),
    ("Psaume 121:1-2", "Je lève mes yeux vers les montagnes… D’où me viendra le secours? Mon secours vient de l’Éternel, qui a fait les cieux et la terre."),
    ("Matthieu 5:9", "Heureux ceux qui procurent la paix, car ils seront appelés fils de Dieu!"),
    ("Proverbes 16:3", "Recommande à l’Éternel tes œuvres, et tes projets réussiront."),
    ("1 Jean 4:8", "Celui qui n’aime pas n’a pas connu Dieu, car Dieu est amour."),
    ("Deutéronome 31:6", "Fortifiez-vous et ayez du courage! Ne craignez point et ne soyez point effrayés devant eux; car l’Éternel, ton Dieu, marche avec toi, il ne te délaissera point, il ne t’abandonnera point."),
    ("Psaume 37:4", "Fais de l’Éternel tes délices, et il te donnera ce que ton cœur désire."),
    ("Psaume 1:3", "Il est comme un arbre planté près d’un courant d’eau, qui donne son fruit en sa saison, et dont le feuillage ne se flétrit point."),
    ("Jean 15:5", "Je suis le cep, vous êtes les sarments. Celui qui demeure en moi et en qui je demeure porte beaucoup de fruit."),
    ("Matthieu 5:14", "Vous êtes la lumière du monde. Une ville située sur une montagne ne peut être cachée."),
]

# --------------------------------------------------------------------
# 2) LA PAGE HTML  (blanche, aux couleurs du logo, animée)
# --------------------------------------------------------------------
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#ffffff">
<title>Un verset pour toi – M.E.Si.</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Figtree:wght@500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --white: #ffffff;
    --brown: __BROWN__;
    --green: #1f8738;
    --leaf: #72b560;
    --muted: #6f625d;
    --serif: "Newsreader", Georgia, "Times New Roman", serif;
    --sans: "Figtree", system-ui, -apple-system, "Segoe UI", sans-serif;
    /* position de la torche dans le logo recadré */
    --tx: 75%;
    --ty: 73.5%;
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    min-height: 100vh;
    min-height: 100svh;
    background-color: var(--white);
    /* une colline très douce en bas de page, comme celle du logo */
    background-image: radial-gradient(130% 38% at 50% 118%, rgba(114, 181, 96, .24), rgba(114, 181, 96, 0) 70%);
    background-repeat: no-repeat;
    color: var(--brown);
    font-family: var(--sans);
    display: flex;
    flex-direction: column;
    overflow-x: hidden;
    padding: env(safe-area-inset-top, 0) env(safe-area-inset-right, 0) env(safe-area-inset-bottom, 0) env(safe-area-inset-left, 0);
  }
  .sr {
    position: absolute; width: 1px; height: 1px; overflow: hidden;
    clip: rect(0 0 0 0); white-space: nowrap;
  }

  /* ---------- Calques d'ambiance ---------- */
  #leaves {
    position: fixed; inset: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: 0;
  }
  .birds {
    position: fixed; inset: 0; overflow: hidden;
    pointer-events: none; z-index: 2;
  }
  .bird {
    position: absolute; left: 0; top: var(--y);
    width: calc(26px * var(--s)); height: auto;
    fill: var(--brown); opacity: 0;
    animation: fly var(--t) linear var(--d) both;
  }
  .bird path {
    transform-box: fill-box; transform-origin: 50% 100%;
    animation: flap .5s ease-in-out infinite alternate;
  }
  @keyframes fly {
    0%   { transform: translate3d(-12vw, 0, 0); opacity: 0; }
    8%   { opacity: .8; }
    88%  { opacity: .8; }
    100% { transform: translate3d(112vw, -30vh, 0); opacity: 0; }
  }
  @keyframes flap { from { transform: scaleY(1); } to { transform: scaleY(.4); } }

  /* ---------- Contenu ---------- */
  main {
    position: relative; z-index: 1;
    flex: 1;
    width: min(100%, 40rem);
    margin: 0 auto;
    padding: clamp(2rem, 7vh, 4.5rem) 1.5rem 1rem;
    display: flex; flex-direction: column;
    align-items: center; justify-content: flex-start;
    text-align: center;
  }

  /* Le logo s'éclaire à partir de sa propre torche */
  .stage {
    position: relative;
    width: min(62vw, 18rem);
    margin: 0 auto clamp(1.5rem, 5vw, 2.75rem);
    cursor: pointer;
    border-radius: 1rem;
    -webkit-tap-highlight-color: transparent;
  }
  .stage:focus-visible { outline: 2px solid var(--green); outline-offset: 6px; }
  .logo {
    display: block; width: 100%; height: auto;
    clip-path: circle(0% at var(--tx) var(--ty));
    user-select: none; -webkit-user-drag: none;
  }
  .go .logo { animation: lit 2.4s cubic-bezier(.4, 0, .2, 1) .7s both; }
  @keyframes lit {
    from { clip-path: circle(0% at var(--tx) var(--ty)); }
    to   { clip-path: circle(150% at var(--tx) var(--ty)); }
  }
  .ember {
    position: absolute; left: var(--tx); top: var(--ty);
    width: 46%; aspect-ratio: 1; translate: -50% -50%;
    border-radius: 50%; pointer-events: none; opacity: 0;
    background: radial-gradient(circle,
      rgba(255, 220, 100, .95) 0, rgba(243, 146, 0, .55) 18%,
      rgba(228, 58, 34, .18) 42%, rgba(228, 58, 34, 0) 68%);
  }
  .go .ember {
    animation: ignite 3s ease-out both, breathe 5s ease-in-out 3s infinite;
  }
  @keyframes ignite {
    0%   { opacity: 0; scale: .15; }
    30%  { opacity: 1; scale: .55; }
    65%  { opacity: 1; scale: 1; }
    100% { opacity: 0; scale: 1.25; }
  }
  @keyframes breathe {
    0%, 100% { opacity: 0;   scale: .8; }
    50%      { opacity: .38; scale: 1; }
  }

  .verse {
    margin: 0;
    max-width: 30em;
    font-family: var(--serif);
    font-weight: 400;
    font-size: clamp(1.45rem, 3.6vw + .75rem, 2.25rem);
    line-height: 1.4;
    text-wrap: balance;
    font-optical-sizing: auto;
  }
  .w { display: inline-block; opacity: 0; }
  .ref {
    display: inline-flex; align-items: center; gap: .55rem;
    margin: clamp(1.5rem, 4vw, 2.25rem) 0 0;
    font-weight: 600; font-size: 1.05rem;
    color: var(--green);
    opacity: 0;
  }
  .flame {
    width: .8rem; height: 1.1rem; flex: none;
    transform-origin: 50% 100%;
    animation: flicker 2.4s ease-in-out infinite;
  }
  @keyframes flicker {
    0%, 100% { transform: scale(1, 1) rotate(0); }
    25%      { transform: scale(.94, 1.08) rotate(-3deg); }
    50%      { transform: scale(1.04, .96) rotate(2deg); }
    75%      { transform: scale(.96, 1.06) rotate(-1.5deg); }
  }
  .hint {
    margin: 1.75rem 0 0;
    font-family: var(--serif); font-style: italic;
    font-size: .95rem; color: var(--muted);
    opacity: 0;
  }
  .go .hint { animation: fadein 1.4s ease 8s both; }
  @keyframes fadein { from { opacity: 0; } to { opacity: 1; } }

  footer {
    position: relative; z-index: 1;
    padding: 1.25rem 1.5rem 1.75rem;
    text-align: center; color: var(--muted);
    font-size: .9rem; line-height: 1.5;
  }
  footer .dots { display: inline-flex; gap: .45rem; margin-bottom: .7rem; }
  footer .dots i { width: .45rem; height: .45rem; border-radius: 50%; background: var(--green); }
  footer p { margin: 0; }
  footer .blessing { font-family: var(--serif); font-size: 1.05rem; color: var(--brown); }

  @media (min-width: 48rem) { .stage { width: 20rem; } }
  @media (min-width: 80rem) { .stage { width: 22rem; } }
  @media (max-height: 36rem) and (orientation: landscape) {
    main { flex-direction: row; gap: 2rem; text-align: left; align-items: center; }
    .stage { width: 30vh; margin: 0; flex: none; }
    .ref { margin-top: 1rem; }
  }

  /* Mouvement réduit : tout est affiché directement, sans animation */
  @media (prefers-reduced-motion: reduce) {
    .logo { clip-path: none; animation: none !important; }
    .ember, .birds, #leaves { display: none; }
    .w, .ref, .hint { opacity: 1; animation: none !important; }
    .flame { animation: none; }
  }
</style>
<noscript><style>.logo { clip-path: none; } .w, .ref { opacity: 1; }</style></noscript>
</head>
<body>
  <canvas id="leaves" aria-hidden="true"></canvas>
  <div class="birds" id="birds" aria-hidden="true"></div>

  <main>
    <div class="stage" id="stage" role="button" tabindex="0" aria-label="Afficher un autre verset">
      <img class="logo" id="logo" src="logo.png" alt="Mission Évangélique Sion – M.E.Si." width="__LOGO_W__" height="__LOGO_H__" draggable="false">
      <div class="ember" aria-hidden="true"></div>
    </div>

    <blockquote class="verse" id="verse" style="margin:0"></blockquote>
    <p class="ref" id="refwrap">
      <svg class="flame" viewBox="0 0 24 32" aria-hidden="true">
        <defs>
          <linearGradient id="fl" x1="0" y1="1" x2="0" y2="0">
            <stop offset="0" stop-color="#e43a22"/>
            <stop offset=".55" stop-color="#f39200"/>
            <stop offset="1" stop-color="#f2e52e"/>
          </linearGradient>
        </defs>
        <path d="M13 1c1 8 9 11 9 20a10 10 0 0 1-20 0c0-5 3-7 5-9 .5 3 2 4 3.5 4C11 12 11 7 13 1z" fill="url(#fl)"/>
      </svg>
      <span id="ref"></span>
    </p>
    <p class="hint">Touche l’arbre pour un autre verset</p>
  </main>

  <footer>
    <div class="dots" aria-hidden="true"><i></i><i></i><i></i></div>
    <p class="blessing">Que la paix de Dieu soit avec toi.</p>
    <p>Louis Segond 1910</p>
  </footer>

<script>
(function () {
  "use strict";

  // Les versets sont injectés par le script Python
  var VERSES = __VERSES_JSON__;
  var INK = "__BROWN__";

  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var root = document.documentElement;
  var elVerse = document.getElementById("verse");
  var elRef = document.getElementById("ref");
  var elRefWrap = document.getElementById("refwrap");
  var elStage = document.getElementById("stage");
  var elLogo = document.getElementById("logo");
  var current = -1;
  var STEP = 70;
  var wordsEls = [];

  /* ------------------------------------------------ Hasard */
  function rnd(max) {
    if (window.crypto && crypto.getRandomValues) {
      var a = new Uint32Array(1);
      crypto.getRandomValues(a);
      return a[0] % max;
    }
    return Math.floor(Math.random() * max);
  }
  function pickNew() {
    if (VERSES.length === 1) return 0;
    var i;
    do { i = rnd(VERSES.length); } while (i === current);
    return i;
  }

  /* ------------------------------------------------ Verset */
  // 1) on construit le texte (mots invisibles) 2) on le révèle mot à mot
  function build(i, updateHash) {
    current = i;
    var v = VERSES[i];
    var words = v.text.split(" ");
    elVerse.textContent = "";
    wordsEls = [];

    var sr = document.createElement("span");
    sr.className = "sr";
    sr.textContent = v.text;
    elVerse.appendChild(sr);

    words.forEach(function (w, k) {
      var s = document.createElement("span");
      s.className = "w";
      s.setAttribute("aria-hidden", "true");
      s.textContent = w;
      elVerse.appendChild(s);
      if (k < words.length - 1) elVerse.appendChild(document.createTextNode(" "));
      wordsEls.push(s);
    });

    elRef.textContent = v.ref;
    STEP = Math.min(95, Math.max(45, 2600 / words.length));
    document.title = v.ref + " – M.E.Si.";
    if (updateHash) {
      try { history.replaceState(null, "", "#" + (i + 1)); } catch (e) {}
    }
  }

  // Chaque mot s'allume comme une braise, puis refroidit en encre brune
  function reveal(base) {
    if (reduce || !elVerse.animate) {
      wordsEls.forEach(function (w) { w.style.opacity = 1; });
      elRefWrap.style.opacity = 1;
      return;
    }
    wordsEls.forEach(function (w, k) {
      w.animate([
        { opacity: 0, filter: "blur(7px)", color: "#f2b01e", transform: "translateY(.45em)" },
        { opacity: 1, filter: "blur(0)",   color: "#e8601c", transform: "none", offset: .4 },
        { opacity: 1, filter: "blur(0)",   color: INK,       transform: "none" }
      ], { duration: 1100, delay: base + k * STEP, easing: "cubic-bezier(.2,.7,.2,1)", fill: "both" });
    });
    elRefWrap.animate([
      { opacity: 0, transform: "translateY(.6rem)" },
      { opacity: 1, transform: "none" }
    ], { duration: 900, delay: base + wordsEls.length * STEP + 350, easing: "ease-out", fill: "both" });
  }

  /* ------------------------------------------------ Feuilles (canvas) */
  var cv = document.getElementById("leaves");
  var ctx = cv.getContext ? cv.getContext("2d") : null;
  var W = 0, H = 0;
  var LEAF = window.Path2D ? new Path2D("M0 -11 C10 -4 11 5 4 9 C2 10.5 -2 10.5 -4 9 C-11 5 -10 -4 0 -11Z") : null;
  var COLORS = ["#1f8738", "#72b560", "#72b560", "#1f8738", "#8fc77d"];
  var parts = [];
  var running = false, last = 0, rampT = -1.2, clock = 0;

  function resize() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function ambient(initial) {
    return {
      kind: "amb",
      x: Math.random() * W,
      y: initial ? Math.random() * H : -20 - Math.random() * 60,
      vy: 22 + Math.random() * 28,
      amp: 14 + Math.random() * 26,
      freq: .5 + Math.random() * .8,
      phase: Math.random() * 6.28,
      rot: Math.random() * 6.28,
      vr: (Math.random() - .5) * 1.2,
      size: 7 + Math.random() * 9,
      color: COLORS[rnd(COLORS.length)],
      alpha: .5
    };
  }

  function burst() {
    if (reduce || !ctx) return;
    var r = elStage.getBoundingClientRect();
    var ox = r.left + r.width * .5, oy = r.top + r.height * .28;
    for (var i = 0; i < 28; i++) {
      var a = Math.random() * 6.28, sp = 60 + Math.random() * 190;
      parts.push({
        kind: "burst", x: ox + (Math.random() - .5) * r.width * .5, y: oy + (Math.random() - .5) * r.height * .2,
        vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 60,
        amp: 20, freq: 1 + Math.random(), phase: Math.random() * 6.28,
        rot: Math.random() * 6.28, vr: (Math.random() - .5) * 6,
        size: 9 + Math.random() * 9, color: COLORS[rnd(COLORS.length)],
        alpha: .95, age: 0, life: 3.2 + Math.random() * 1.6
      });
    }
  }

  function frame(ts) {
    if (!running) return;
    var dt = Math.min((ts - last) / 1000, .05);
    last = ts; clock += dt; rampT += dt;
    var ramp = Math.max(0, Math.min(1, rampT / 2.5));

    ctx.clearRect(0, 0, W, H);
    for (var i = parts.length - 1; i >= 0; i--) {
      var p = parts[i];
      if (p.kind === "amb") {
        p.y += p.vy * dt;
        p.x += Math.sin(clock * p.freq + p.phase) * p.amp * dt;
        p.rot += p.vr * dt;
        if (p.y > H + 24) { parts[i] = ambient(false); continue; }
      } else {
        p.vy += 130 * dt;
        p.vx *= Math.pow(.45, dt);
        p.x += (p.vx + Math.sin(clock * p.freq * 2 + p.phase) * p.amp) * dt;
        p.y += p.vy * dt;
        p.rot += p.vr * dt;
        p.age += dt;
        if (p.age > p.life || p.y > H + 30) { parts.splice(i, 1); continue; }
      }
      var a = p.alpha * (p.kind === "amb" ? ramp : 1);
      if (p.kind === "burst" && p.life - p.age < 1) a *= (p.life - p.age);
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      var sc = p.size / 11;
      ctx.scale(sc, sc);
      ctx.globalAlpha = a;
      ctx.fillStyle = p.color;
      ctx.fill(LEAF);
      ctx.globalAlpha = a * .4;
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, -8); ctx.lineTo(0, 8); ctx.stroke();
      ctx.restore();
    }
    requestAnimationFrame(frame);
  }

  function startLeaves() {
    if (reduce || !ctx || !LEAF) return;
    resize();
    window.addEventListener("resize", resize);
    var n = Math.max(8, Math.min(20, Math.round(W / 60)));
    for (var i = 0; i < n; i++) parts.push(ambient(true));
    running = true; last = performance.now();
    requestAnimationFrame(frame);
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { running = false; }
      else if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); }
    });
  }

  /* ------------------------------------------------ Volée d'oiseaux */
  var BIRD = '<svg class="bird" viewBox="0 0 30 14"><path d="M0 9C5 1 11 1 15 8C19 1 25 1 30 9C25 5 19 6 15 11C11 6 5 5 0 9Z"/></svg>';
  function flock() {
    if (reduce) return;
    var wrap = document.getElementById("birds");
    for (var i = 0; i < 7; i++) {
      var d = document.createElement("div");
      d.innerHTML = BIRD;
      var b = d.firstChild;
      b.style.setProperty("--y", (14 + Math.random() * 24) + "vh");
      b.style.setProperty("--s", (.7 + Math.random() * .8).toFixed(2));
      b.style.setProperty("--t", (9 + Math.random() * 4).toFixed(1) + "s");
      b.style.setProperty("--d", (3.4 + i * .45 + Math.random() * .3).toFixed(2) + "s");
      b.addEventListener("animationend", function (e) {
        if (e.animationName === "fly" && this.parentNode) this.parentNode.removeChild(this);
      });
      wrap.appendChild(b);
    }
  }

  /* ------------------------------------------------ Interaction : toucher l'arbre */
  var locked = false;
  function change() {
    if (locked) return;
    locked = true;
    setTimeout(function () { locked = false; }, 700);
    burst();
    if (elStage.animate && !reduce) {
      elStage.animate([{ transform: "scale(1)" }, { transform: "scale(.96)" }, { transform: "scale(1)" }],
        { duration: 380, easing: "ease-out" });
    }
    build(pickNew(), true);
    reveal(250);
  }
  elStage.addEventListener("click", change);
  elStage.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); change(); }
  });

  /* ------------------------------------------------ Démarrage */
  // Un lien précis (ex. …/#12) ouvre le verset n°12.
  // Sinon : verset aléatoire, ce qui est le cas à chaque scan du QR code.
  var n = parseInt(location.hash.replace("#", ""), 10);
  build((n >= 1 && n <= VERSES.length) ? n - 1 : rnd(VERSES.length), false);

  var started = false;
  function start() {
    if (started) return;
    started = true;
    root.classList.add("go");
    reveal(reduce ? 0 : 2300);
    startLeaves();
    flock();
  }

  // On attend le logo et la police (1,6 s maximum) pour une ouverture fluide
  var imgReady = new Promise(function (res) {
    if (elLogo.complete) res(); else { elLogo.onload = res; elLogo.onerror = res; }
  });
  var fontReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
  var cap = new Promise(function (res) { setTimeout(res, 1600); });
  Promise.race([Promise.all([imgReady, fontReady]), cap]).then(start);
})();
</script>
</body>
</html>
"""


# --------------------------------------------------------------------
# 3) CONSTRUCTION
# --------------------------------------------------------------------
def prepare_logo(src: Path, dst: Path):
    """Recadre les marges vides du logo, l'allège, et renvoie (largeur, hauteur)."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        sys.exit('Module manquant. Installe-le avec :  pip install "qrcode[pil]"')

    if not src.exists():
        sys.exit(f"Logo introuvable : {src}\nMets MESI.png dans le même dossier que build.py.")

    img = Image.open(src).convert("RGBA")

    # 1) marges transparentes
    bbox = img.getchannel("A").getbbox()
    # 2) si l'image n'a pas de vraie transparence : on cherche le non-blanc
    if bbox is None or bbox == (0, 0, *img.size):
        rgb = img.convert("RGB")
        diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255)))
        bbox = diff.point(lambda p: 255 if p > 12 else 0).getbbox() or (0, 0, *img.size)

    pad = int(max(img.size) * 0.01)
    box = (
        max(bbox[0] - pad, 0),
        max(bbox[1] - pad, 0),
        min(bbox[2] + pad, img.size[0]),
        min(bbox[3] + pad, img.size[1]),
    )
    img = img.crop(box)

    max_w = 900
    if img.size[0] > max_w:
        ratio = max_w / img.size[0]
        img = img.resize((max_w, round(img.size[1] * ratio)), Image.LANCZOS)

    img.save(dst, optimize=True)
    return img.size


def build_page(out_dir: Path, logo_size) -> None:
    data = [{"ref": ref, "text": text} for ref, text in VERSES]
    # "</" échappé pour ne jamais fermer la balise <script> par accident
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (
        HTML_TEMPLATE
        .replace("__VERSES_JSON__", payload)
        .replace("__BROWN__", BROWN)
        .replace("__LOGO_W__", str(logo_size[0]))
        .replace("__LOGO_H__", str(logo_size[1]))
    )
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    (out_dir / "verses.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def build_qr(url: str, out_dir: Path) -> None:
    try:
        import qrcode
        from qrcode.constants import ERROR_CORRECT_Q
    except ImportError:
        sys.exit('Module manquant. Installe-le avec :  pip install "qrcode[pil]"')

    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_Q, box_size=14, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=BROWN, back_color="white")
    img.save(out_dir / "qr.png")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage : python build.py https://TON-PSEUDO.github.io/verset/")
    url = sys.argv[1]
    if "//github.com/" in url:
        print("Attention : cette adresse est celle du dépôt, pas du site.")
        print("Utilise plutôt https://TON-PSEUDO.github.io/NOM-DU-DEPOT/\n")

    OUT_DIR.mkdir(exist_ok=True)

    logo_size = prepare_logo(LOGO_SRC, OUT_DIR / "logo.png")
    build_page(OUT_DIR, logo_size)
    build_qr(url, OUT_DIR)

    print(f"OK  {len(VERSES)} versets")
    print(f"    Page : {OUT_DIR / 'index.html'}")
    print(f"    QR   : {OUT_DIR / 'qr.png'}  ->  {url}")
    print("Teste en local :  cd docs && python -m http.server 8000 --bind 127.0.0.1")


if __name__ == "__main__":
    main()