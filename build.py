#!/usr/bin/env python3
"""
Générateur de page statique "Verset du jour" + QR code.

Utilisation :
    pip install "qrcode[pil]"
    python build.py https://ton-site.com/verset/

Résultat dans le dossier ./dist :
    index.html   -> la page (à héberger : GitHub Pages, Netlify, Vercel...)
    qr.png       -> le QR code qui pointe vers l'URL donnée
    verses.json  -> la liste des versets (pour archive / réutilisation)

Quand quelqu'un scanne le QR, la page s'ouvre et le JavaScript
affiche un verset au hasard. Chaque scan = un verset différent.

Pour ajouter des versets : complète la liste VERSES ci-dessous.
Textes : Louis Segond 1910 (domaine public).
"""

import json
import sys
from pathlib import Path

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
]

# --------------------------------------------------------------------
# 2) LA PAGE HTML  (CSS + JS inclus, aucun serveur nécessaire)
# --------------------------------------------------------------------
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#14313b">
<title>Un verset pour toi</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Figtree:wght@400;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #14313b;
    --bg-deep: #0e2229;
    --paper: #f1e9d6;
    --muted: #9db4b8;
    --gold: #e3b95a;
    --line: rgba(241, 233, 214, .18);
    --serif: "Newsreader", Georgia, "Times New Roman", serif;
    --sans: "Figtree", system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    background: radial-gradient(120% 90% at 50% 0%, var(--bg) 0%, var(--bg-deep) 100%);
    color: var(--paper);
    font-family: var(--sans);
    display: flex;
    flex-direction: column;
    padding: env(safe-area-inset-top, 0) 0 env(safe-area-inset-bottom, 0);
  }
  main {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    width: min(100%, 38rem);
    margin: 0 auto;
    padding: 2rem 1.5rem;
  }
  .ref {
    font-family: var(--sans);
    font-weight: 600;
    font-size: 1rem;
    color: var(--gold);
    margin: 0 0 1.5rem;
    padding-left: 1rem;
    border-left: 2px solid var(--gold);
  }
  .verse {
    font-family: var(--serif);
    font-weight: 400;
    font-size: clamp(1.6rem, 5.5vw + .5rem, 2.5rem);
    line-height: 1.35;
    margin: 0;
    text-wrap: pretty;
    font-optical-sizing: auto;
  }
  .verse.in { animation: reveal .9s ease both; }
  @keyframes reveal {
    from { opacity: 0; filter: blur(6px); }
    to   { opacity: 1; filter: blur(0); }
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: .75rem;
    margin-top: 2.5rem;
  }
  button {
    font: 600 1rem/1 var(--sans);
    border-radius: 999px;
    padding: .95rem 1.4rem;
    cursor: pointer;
    border: 1px solid var(--line);
    background: transparent;
    color: var(--paper);
    transition: background .2s, transform .1s;
  }
  button:hover { background: rgba(241, 233, 214, .08); }
  button:active { transform: scale(.97); }
  button:focus-visible { outline: 2px solid var(--gold); outline-offset: 3px; }
  button.primary { background: var(--gold); color: #1b1a14; border-color: var(--gold); }
  button.primary:hover { background: #ecc875; }
  footer {
    text-align: center;
    color: var(--muted);
    font-size: .85rem;
    padding: 1rem 1.5rem 1.5rem;
  }
  .toast {
    position: fixed;
    left: 50%;
    bottom: calc(1.5rem + env(safe-area-inset-bottom, 0));
    transform: translate(-50%, 1rem);
    background: var(--paper);
    color: #1b1a14;
    padding: .7rem 1.1rem;
    border-radius: 999px;
    font-weight: 600;
    font-size: .9rem;
    opacity: 0;
    pointer-events: none;
    transition: opacity .25s, transform .25s;
  }
  .toast.show { opacity: 1; transform: translate(-50%, 0); }
  @media (prefers-reduced-motion: reduce) {
    .verse.in { animation: none; }
    button, .toast { transition: none; }
  }
</style>
</head>
<body>
  <main>
    <p class="ref" id="ref" aria-live="polite"></p>
    <blockquote class="verse" id="verse" style="margin:0"></blockquote>
    <div class="actions">
      <button class="primary" id="next" type="button">Un autre verset</button>
      <button id="copy" type="button">Copier</button>
      <button id="share" type="button" hidden>Partager</button>
    </div>
  </main>
  <footer>Louis Segond 1910</footer>
  <div class="toast" id="toast" role="status"></div>

<script>
(function () {
  "use strict";

  // Les versets sont injectés par le script Python
  var VERSES = __VERSES_JSON__;

  var elRef = document.getElementById("ref");
  var elVerse = document.getElementById("verse");
  var btnNext = document.getElementById("next");
  var btnCopy = document.getElementById("copy");
  var btnShare = document.getElementById("share");
  var elToast = document.getElementById("toast");
  var current = -1;

  // Tirage aléatoire de qualité (crypto si dispo), sans répéter le dernier verset
  function randomIndex(max) {
    if (window.crypto && crypto.getRandomValues) {
      var a = new Uint32Array(1);
      crypto.getRandomValues(a);
      return a[0] % max;
    }
    return Math.floor(Math.random() * max);
  }

  function pick() {
    if (VERSES.length === 1) return 0;
    var i;
    do { i = randomIndex(VERSES.length); } while (i === current);
    return i;
  }

  function show(i, updateHash) {
    current = i;
    elRef.textContent = VERSES[i].ref;
    elVerse.textContent = VERSES[i].text;
    elVerse.classList.remove("in");
    void elVerse.offsetWidth;            // relance l'animation
    elVerse.classList.add("in");
    document.title = VERSES[i].ref + " – Un verset pour toi";
    if (updateHash) {
      try { history.replaceState(null, "", "#" + (i + 1)); } catch (e) {}
    }
  }

  function toast(msg) {
    elToast.textContent = msg;
    elToast.classList.add("show");
    clearTimeout(toast.t);
    toast.t = setTimeout(function () { elToast.classList.remove("show"); }, 1800);
  }

  function fullText() {
    return "« " + VERSES[current].text + " » — " + VERSES[current].ref;
  }

  btnNext.addEventListener("click", function () { show(pick(), true); });

  btnCopy.addEventListener("click", function () {
    var t = fullText();
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(t).then(
        function () { toast("Verset copié"); },
        function () { toast("Copie impossible"); }
      );
    } else {
      toast("Copie non disponible");
    }
  });

  if (navigator.share) {
    btnShare.hidden = false;
    btnShare.addEventListener("click", function () {
      navigator.share({ title: VERSES[current].ref, text: fullText(), url: location.href })
        .catch(function () {});
    });
  }

  // Au chargement : si un lien précis (#12) est ouvert, on l'affiche.
  // Sinon, verset aléatoire (c'est le cas à chaque scan du QR code).
  var n = parseInt(location.hash.replace("#", ""), 10);
  if (n >= 1 && n <= VERSES.length) {
    show(n - 1, false);
  } else {
    show(randomIndex(VERSES.length), false);
  }
})();
</script>
</body>
</html>
"""


# --------------------------------------------------------------------
# 3) CONSTRUCTION
# --------------------------------------------------------------------
def build_page(out_dir: Path) -> None:
    data = [{"ref": ref, "text": text} for ref, text in VERSES]
    # "</" échappé pour ne jamais fermer la balise <script> par accident
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__VERSES_JSON__", payload)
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
    img = qr.make_image(fill_color="#14313b", back_color="white")
    img.save(out_dir / "qr.png")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage : python build.py https://sosth-joo.github.io/VersertQRcode/")
    url = sys.argv[1]

    out_dir = Path(__file__).parent / "docs"
    out_dir.mkdir(exist_ok=True)

    build_page(out_dir)
    build_qr(url, out_dir)

    print(f"OK  {len(VERSES)} versets")
    print(f"    Page : {out_dir / 'index.html'}")
    print(f"    QR   : {out_dir / 'qr.png'}  ->  {url}")
    print("Teste en local :  cd dist && python -m http.server 8000")


if __name__ == "__main__":
    main()
