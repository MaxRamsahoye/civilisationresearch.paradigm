# Builds theory/index.html from civilisationtheory.map: the Civilisation Theory
# entry's definition beneath a quadrant diagram of the four theories it unifies,
# then their entries. Usage, from the repository:
#   python3 tools/make-theory.py <path to civilisationtheory.map/index.html> .
import re, sys, html as H
mp, repo = sys.argv[1], sys.argv[2]
MAP = 'https://maxramsahoye.github.io/civilisationtheory.map/'
src = open(mp).read()

def entry(k):
    i = src.find("id: '%s'," % k); assert i >= 0, k
    j = src.find("\n    },", i); e = src[i:j]
    t = re.search(r"title: '([^']+)'", e).group(1)
    h = re.search(r"html: '(.*)'\s*$", e, re.S).group(1)
    h = h.replace("\\'", "'")
    # links within the map go to the map, in a new tab
    h = re.sub(r'href="#([^"]+)"', lambda m: 'href="%s#%s" target="_blank" rel="noopener"' % (MAP, m.group(1)), h)
    return t, h

_, lead = entry('civilisation-theory')
# the quadrant diagram: the four theories around civilisation theory at the
# centre, each quadrant linking to its entry below
QUADS = [
  ('systems-theory', 'Systems Theory', 'Wholes', 'How interacting parts give rise to behaviour that none of them has alone'),
  ('evolutionary-theory', 'Evolutionary Theory', 'Change', 'How complex forms arise through variation, selection and inheritance'),
  ('game-theory', 'Game Theory', 'Strategy', 'How the outcome for each actor depends on the choices of all the others'),
  ('critical-theory', 'Critical Theory', 'Power &amp; Critique', 'How power and ideology can be subject to analysis and challenge'),
]
DIAGRAM = ('        <figure class="th-quad" aria-label="Civilisation theory as the unification of systems, evolutionary, game and critical theory">\n'
  + ''.join('          <a class="th-q th-q%d" href="#%s"><span class="th-q-tag">%s</span><span class="th-q-name">%s</span><span class="th-q-gloss">%s</span></a>\n' % (i + 1, k, tag, t, g) for i, (k, t, tag, g) in enumerate(QUADS))
  + '          <a class="th-q-core" href="#civilisation-theory"><span>Civilisation<br>Theory</span></a>\n        </figure>\n')

rd = open(repo + '/readings/index.html').read()
head = rd[:rd.index('  <title>')].replace('<html lang="en" class="hide-scrollbar">', '<html lang="en">')
head = head.replace('content="Civilisational: a reading list, and an entry into the civilisation research paradigm."',
                    'content="Civilisation Theory: a unification of theory applied at a civilisation-scale."')
style = rd[rd.index('  <style>'):rd.index('  </style>')]
fonts = re.search(r'  <link rel="preconnect" href="https://fonts.googleapis.com">.*?rel="stylesheet">\n', rd, re.S).group(0)
css = re.search(r'  <link href="../assets/site.css\?v=[^"]+" rel="stylesheet">\n', rd).group(0)
js = ''.join(re.findall(r'  <script src="../assets/(?:site|tools).js[^>]*></script>\n', rd))

extra = """
    /* the theory page: the entry's definition in the top band, then its
       terms by section, each with its own entry from the map */
    .th-lead p {
      margin: 0 0 18px;
      font-family: var(--serif);
      font-size: 22px;
      line-height: 1.4;
    }
    .th-lead a, .th-entry a { color: inherit; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }
    /* no band at the top here: the corner controls and the top menu keep
       the page's own colours, not the band's */
    html[class] body.th-page :is(.back-arrow, .theme-toggle, .top-nav) {
      --canvas-ink: inherit;
      --muted: inherit;
      --link-blue: inherit;
      --track-tint: inherit;
      --selection-bg: inherit;
    }
    .th-top { padding: 168px 24px 0; }
    .th-top .page-title { margin: 0; }
    /* (the title's left edge on the diagram's) */
    .th-top .rl-top-inner { max-width: min(1000px, 100vw - 48px); }
    .th-lead { margin: 40px 0 8px; }
    .th-lead p { color: var(--canvas-ink); }
    .th-entry { margin: 36px 0 0; }
    /* the panel beneath the diagram: the quadrant hovered (or tapped, or
       focused) shows its entry, the definition (the centre's) to begin
       with; the panel takes the length of the entry shown, and the
       quadrants' light green across the diagram's width, its text kept to
       the reading column */
    .th-panel {
      --quad-w: min(1000px, 100vw - 48px);
      width: var(--quad-w);
      box-sizing: border-box;
      margin: 56px 0 0 calc(50% - var(--quad-w) / 2);
      padding: 40px max(22px, (var(--quad-w) - 760px) / 2) 44px;
      background: color-mix(in srgb, var(--link-blue) 8%, var(--canvas-bg));
    }
    .th-panel .th-entry:first-child { margin-top: 0; }
    .th-panel.js .th-entry {
      display: none;
      margin: 0;
    }
    .th-panel.js .th-entry.is-active {
      display: block;
      animation: th-in 0.25s ease;
    }
    .th-panel .th-entry > :last-child { margin-bottom: 0; }
    @keyframes th-in { from { opacity: 0; } to { opacity: 1; } }
    .th-q.is-active { background: color-mix(in srgb, var(--link-blue) 8%, var(--canvas-bg)); }
    .th-q-core.is-active { --canvas-bg-core: color-mix(in srgb, var(--link-blue) 8%, var(--canvas-bg)); }
    .th-lead { border-top: 1px solid color-mix(in srgb, var(--link-blue) 35%, transparent); padding-top: 32px; }
    .th-entry h3 { margin: 0 0 10px; }
    .th-entry p {
      margin: 0 0 14px;
      font-family: var(--serif);
      font-size: 20px;
      line-height: 1.45;
      color: var(--canvas-ink);
    }
    .th-entry a { text-decoration-color: color-mix(in srgb, var(--link-blue) 60%, transparent); }
    .th-entry a:hover { color: var(--link-blue); text-decoration-color: currentColor; }
    .th-source {
      margin: 72px 0 0;
      font-family: 'IBM Plex Sans', sans-serif;
      font-size: 15px;
      color: var(--muted);
    }
    .th-source a { color: inherit; text-underline-offset: 3px; }
    /* the quadrant diagram: four cells, a hairline cross between them (no frame), and
       civilisation theory in a circle where they meet */
    .th-quad {
      position: relative;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1px;
      /* wider than the text column, centred on it */
      --quad-w: min(1000px, 100vw - 48px);
      width: var(--quad-w);
      box-sizing: border-box;
      margin: 48px 0 16px calc(50% - var(--quad-w) / 2);
      /* (only the cross between the cells: no outer lines) */
      background: color-mix(in srgb, var(--link-blue) 55%, transparent);
    }
    .th-q {
      display: flex;
      flex-direction: column;
      min-height: 270px;
      padding: 34px 38px;
      background: var(--canvas-bg);
      color: var(--canvas-ink);
      text-decoration: none;
      transition: background 0.2s ease;
    }
    .th-q:hover { background: color-mix(in srgb, var(--link-blue) 8%, var(--canvas-bg)); }
    /* (the right-hand cells read from the right, the lower ones from the foot,
       so each theory sits in its outer corner, clear of the centre) */
    .th-q2, .th-q4 { align-items: flex-end; text-align: right; }
    .th-q3, .th-q4 { justify-content: flex-end; }
    .th-q-tag {
      font-family: 'IBM Plex Sans', sans-serif;
      font-size: 13px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--link-blue);
    }
    .th-q-name {
      margin: 8px 0 12px;
      font-family: var(--serif);
      font-size: 34px;
      font-style: italic;
      line-height: 1.15;
    }
    .th-q-gloss {
      max-width: 300px;
      font-family: var(--serif);
      font-size: 20px;
      line-height: 1.35;
      color: var(--muted);
    }
    .th-q-core {
      position: absolute;
      top: 50%;
      left: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 184px;
      height: 184px;
      margin: -92px 0 0 -92px;
      box-sizing: border-box;
      border: 1px solid color-mix(in srgb, var(--link-blue) 55%, transparent);
      border-radius: 50%;
      /* a solid face, with the cross carried a little way in past the ring
         (so a lit quadrant's tint stays outside it) */
      --ring-in: 14px;
      --cross: color-mix(in srgb, var(--link-blue) 55%, var(--canvas-bg));
      background:
        linear-gradient(var(--cross), var(--cross)) left center / var(--ring-in) 1px no-repeat,
        linear-gradient(var(--cross), var(--cross)) right center / var(--ring-in) 1px no-repeat,
        linear-gradient(var(--cross), var(--cross)) center top / 1px var(--ring-in) no-repeat,
        linear-gradient(var(--cross), var(--cross)) center bottom / 1px var(--ring-in) no-repeat,
        var(--canvas-bg-core, var(--canvas-bg));
      color: var(--canvas-ink);
      font-family: 'IBM Plex Sans', sans-serif;
      font-size: 18px;
      font-weight: 500;
      line-height: 1.25;
      letter-spacing: 0.04em;
      text-align: center;
      text-decoration: none;
    }
    @media (max-width: 900px) {
      .th-q { min-height: 230px; padding: 26px 26px; }
      .th-q-name { font-size: 28px; }
      .th-q-gloss { font-size: 18px; max-width: 240px; }
      .th-q-core { width: 150px; height: 150px; margin: -75px 0 0 -75px; font-size: 16px; }
    }
    @media (max-width: 600px) {
      .th-q { min-height: 200px; padding: 18px 16px; }
      .th-q-name { font-size: 22px; }
      .th-q-gloss { display: none; }
      .th-q-core { width: 96px; height: 96px; margin: -48px 0 0 -48px; font-size: 12px; --ring-in: 9px; }
    }

    @media (max-width: 600px) {
      .th-lead p { font-size: 20px; }
      .th-top { padding-top: 120px; }
      .th-entry p { font-size: 18px; }
    }
"""

og = '''  <title>Theory — Civilisational Paradigm</title>
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Civilisational Paradigm">
  <meta property="og:title" content="Civilisation Theory">
  <meta property="og:description" content="Civilisation Theory: a unification of theory applied at a civilisation-scale.">
  <meta property="og:url" content="https://maxramsahoye.github.io/civilisationresearch.paradigm/theory/">
  <meta property="og:image" content="https://maxramsahoye.github.io/civilisationresearch.paradigm/preview.png">
  <meta name="twitter:card" content="summary_large_image">
'''

# the panel: the definition (the centre's), then the four theories in the diagram's reading order
THEORIES = ['systems-theory', 'evolutionary-theory', 'game-theory', 'critical-theory']
body = ['      <section class="rl-section th-theories th-panel" id="unification" aria-live="polite">\n',
        '        <div class="th-entry is-active" id="civilisation-theory">\n          <h3><a href="#civilisation-theory">Civilisation Theory</a></h3>\n          %s\n        </div>\n' % lead]
for k in THEORIES:
    et, eh = entry(k)
    body.append('        <div class="th-entry" id="%s">\n          <h3><a href="#%s">%s</a></h3>\n          %s\n        </div>\n' % (k, k, et, eh))
body.append('      </section>\n')

page = head + og + fonts + css + style + extra + '  </style>\n</head>\n<body class="th-page">\n' + '''  <a class="back-arrow" href="../" aria-label="Back to the article" data-direct>
    <svg viewBox="0 0 26 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="butt" stroke-linejoin="miter">
      <path d="M10,1.5 L5,6 L18,6 A4,4 0 0 1 18,14 L1,14"/>
      <path d="M10,10.5 L5,6"/>
    </svg>
  </a>

  <main>
    <div class="th-top">
      <div class="rl-top-inner">
        <h1 class="page-title"><a class="heading-link title-top" href="#">Civilisation Theory</a></h1>
      </div>
    </div>

    <div class="rl-main">
''' + DIAGRAM + ''.join(body) + '''    </div>
  </main>

  <button class="scroll-top-btn" type="button" aria-label="Scroll to top">
    <svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1" stroke-linejoin="round">
      <polygon points="14,9.078 20.328,18.922 14,15.969 7.672,18.922"/>
    </svg>
  </button>
  <script>
    // the up arrow, once the top band has scrolled away
    (function () {
      var up = document.querySelector('.scroll-top-btn');
      function show() { up.classList.toggle('visible', window.scrollY > 600); }
      window.addEventListener('scroll', show, { passive: true });
      show();
    })();
  </script>

  <a class="site-title" href="../">Civilisational<br>Paradigm</a>
  <script>
    // the diagram chooses the entry in the panel beneath it: hovering,
    // focusing or tapping a quadrant shows its theory
    (function () {
      var panel = document.querySelector('.th-panel');
      var quads = document.querySelectorAll('.th-q, .th-q-core');
      if (!panel || !quads.length) return;
      panel.classList.add('js');
      function show(id) {
        Array.prototype.forEach.call(panel.querySelectorAll('.th-entry'), function (e) { e.classList.toggle('is-active', e.id === id); });
        Array.prototype.forEach.call(quads, function (q) { q.classList.toggle('is-active', q.getAttribute('href') === '#' + id); });
      }
      Array.prototype.forEach.call(quads, function (q) {
        var id = q.getAttribute('href').slice(1);
        q.addEventListener('mouseenter', function () { show(id); });
        q.addEventListener('focus', function () { show(id); });
        q.addEventListener('click', function (e) { e.preventDefault(); show(id); });
      });
      // (the definition, the centre's, to begin with)
      show('civilisation-theory');
    })();
  </script>
''' + js + '</body>\n</html>\n'
import os; os.makedirs(repo + '/theory', exist_ok=True)
open(repo + '/theory/index.html', 'w').write(page)
print('wrote', len(page))
