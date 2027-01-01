# Builds the quadrant pages from civilisationtheory.map: a diagram of four
# entries around a centre, and a panel beneath it showing the one hovered (the
# centre's definition to begin with).
#   theory/    Civilisation Theory: systems, evolutionary, game, critical theory
#   paradigm/  the Civilisation Research Paradigm: civilisational mechanics,
#              design, transition, alignment
# Usage, from the repository (builds both):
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
    # (an entry's html may be written as concatenated strings)
    h = re.sub(r"'\s*\+\s*'", '', h)
    # links within the map go to the map, in a new tab
    h = re.sub(r'href="#([^"]+)"', lambda m: 'href="%s#%s" target="_blank" rel="noopener"' % (MAP, m.group(1)), h)
    return t, h

# the article's own prose for a section: its paragraphs (not its see-also
# lines) from the heading with this id to the next heading, without the
# sidenotes, its links within the article going back to the article
ART = open(repo + '/index.html').read()
def art(hid, nth=None):
    i = ART.index('id="%s"' % hid)
    i = ART.index('\n', i)
    # (a section's prose starts after its own heading)
    if ART[:i].rstrip().endswith('>') and re.match(r'\s*(<button.*?</button>\s*)?<h2', ART[i:], re.S):
        i = ART.index('</h2>', i) + 5
    j = re.search(r'<h[1-6][ >]|</section>', ART[i:]).start() + i
    ps = re.findall(r'<p>.*?</p>', ART[i:j], re.S)
    if nth is not None: ps = [ps[nth]]
    out = []
    for q in ps:
        q = re.sub(r'<a class="sidenote-ref"[^>]*></a>', '', q)
        while '<span class="sidenote"' in q:
            a = q.index('<span class="sidenote"'); k = a; depth = 0
            while True:
                o = q.find('<span', k + 1); c = q.find('</span>', k + 1)
                if o != -1 and o < c: depth += 1; k = o
                else:
                    if depth == 0: q = q[:a] + q[c + 7:]; break
                    depth -= 1; k = c
        q = re.sub(r'href="#([^"]+)"', r'href="../#\1"', q)
        out.append(q)
    return ''.join(out)

PAGES = {
  'theory': dict(
    title='Civilisation Theory', h1='Unified Civilisation Theory', tab='Theory', core='Civilisation<br>Theory', core_id='civilisation-theory',
    desc='Civilisation Theory: a unification of theory applied at a civilisation-scale.',
    aria='Civilisation theory as the unification of systems, evolutionary, game and critical theory',
    lead=lambda: entry('civilisation-theory')[1],
    quads=[
      ('systems-theory', 'Systems Theory', 'Wholes', 'How interacting parts give rise to behaviour that none of them has alone'),
      ('evolutionary-theory', 'Evolutionary Theory', 'Change', 'How complex forms arise through variation, selection and inheritance'),
      ('game-theory', 'Game Theory', 'Strategy', 'How the outcome for each actor depends on the choices of all the others'),
      ('critical-theory', 'Critical Theory', 'Power &amp; Critique', 'How power and ideology can be subject to analysis and challenge'),
    ]),
  'paradigm': dict(
    title='Civilisation Research Paradigm', tab='Paradigm', core='Civilisation<br>Research<br>Paradigm', core_id='civilisation-research-paradigm',
    desc='The Civilisation Research Paradigm: civilisational mechanics, design, transition and alignment.',
    aria='The civilisation research paradigm as civilisational mechanics, design, transition and alignment',
    # (all from the article: the overview's account of civilisation
    # research at the centre; each frame's own section; for alignment, the
    # third attractor's, autopoietic alignment)
    lead=lambda: art('overview', 1),
    entries=lambda: {
      'civilisational-mechanics': ('Civilisational Mechanics', art('civilisational-mechanics')),
      'civilisation-design': ('Civilisation Design', art('civilisation-design')),
      'civilisational-transition': ('Civilisational Transition', art('civilisational-transition')),
      'autopoietic-alignment': ('Civilisation Alignment', art('autopoietic-alignment')),
    },
    quads=[
      ('civilisational-mechanics', 'Civilisational Mechanics', 'Dynamics', 'How civilisation works &ndash; how it is constructed, changes and collapses'),
      ('civilisation-design', 'Civilisation Design', 'Structures', 'The criteria and constraints of a viable world-system'),
      ('civilisational-transition', 'Civilisational Transition', 'Path', 'Getting from here to there &ndash; the critical path'),
      ('autopoietic-alignment', 'Civilisation Alignment', 'Values', 'A civilisation that continually produces aligned agents'),
    ]),
}

def build(slug, P):
  lead = P['lead']()
  QUADS = P['quads']
  DIAGRAM = ('        <figure class="th-quad" aria-label="%s">\n' % P['aria']
    + ''.join('          <a class="th-q th-q%d" href="#%s"><span class="th-q-tag">%s</span><span class="th-q-name">%s</span><span class="th-q-gloss">%s</span></a>\n' % (i + 1, k, tag, t, g) for i, (k, t, tag, g) in enumerate(QUADS))
    + '          <a class="th-q-core" href="#%s"><span>%s</span></a>\n        </figure>\n' % (P['core_id'], P['core']))

  rd = open(repo + '/readings/index.html').read()
  head = rd[:rd.index('  <title>')].replace('<html lang="en" class="hide-scrollbar">', '<html lang="en">')
  head = head.replace('content="Civilisational: a reading list, and an entry into the civilisation research paradigm."',
                      'content="%s"' % P['desc'])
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
      margin: 96px 0 0 calc(50% - var(--quad-w) / 2);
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
    /* (the one clicked stays chosen, in a darker shade, until the next click;
       hovering still shows the others meanwhile) */
    .th-q.is-locked, .th-q.is-locked:hover { background: color-mix(in srgb, var(--link-blue) 18%, var(--canvas-bg)); }
    .th-q-core.is-locked { --canvas-bg-core: color-mix(in srgb, var(--link-blue) 18%, var(--canvas-bg)); }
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
      gap: 2px;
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
      border: 2px solid color-mix(in srgb, var(--link-blue) 55%, transparent);
      border-radius: 50%;
      /* a solid face, with the cross carried a little way in past the ring
         (so a lit quadrant's tint stays outside it) */
      --ring-in: 14px;
      --cross: color-mix(in srgb, var(--link-blue) 55%, var(--canvas-bg));
      background:
        linear-gradient(var(--cross), var(--cross)) left center / var(--ring-in) 2px no-repeat,
        linear-gradient(var(--cross), var(--cross)) right center / var(--ring-in) 2px no-repeat,
        linear-gradient(var(--cross), var(--cross)) center top / 2px var(--ring-in) no-repeat,
        linear-gradient(var(--cross), var(--cross)) center bottom / 2px var(--ring-in) no-repeat,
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

  og = '''  <title>''' + P['tab'] + ''' — Civilisational Paradigm</title>
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Civilisational Paradigm">
  <meta property="og:title" content="''' + P['title'] + '''">
  <meta property="og:description" content="''' + P['desc'] + '''">
  <meta property="og:url" content="https://maxramsahoye.github.io/civilisationresearch.paradigm/''' + slug + '''/">
  <meta property="og:image" content="https://maxramsahoye.github.io/civilisationresearch.paradigm/preview.png">
  <meta name="twitter:card" content="summary_large_image">
'''

  # the panel: the definition (the centre's), then the four theories in the diagram's reading order
  THEORIES = [q[0] for q in QUADS]
  body = ['      <section class="rl-section th-theories th-panel" id="unification" aria-live="polite">\n',
          '        <div class="th-entry is-active" id="%s">\n          <h3><a href="#%s">%s</a></h3>\n          %s\n        </div>\n' % (P['core_id'], P['core_id'], P['title'], lead)]
  for k in THEORIES:
      et, eh = P['entries']()[k] if 'entries' in P else entry(k)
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
        <h1 class="page-title"><a class="heading-link title-top" href="#">''' + P.get('h1', P['title']) + '''</a></h1>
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
    // the diagram chooses the entry in the panel beneath it: hovering or
    // focusing a quadrant shows its entry; clicking (or tapping) one locks
    // it in, darker, until the next click, and leaving the diagram returns
    // the panel to it
    (function () {
      var panel = document.querySelector('.th-panel');
      var fig = document.querySelector('.th-quad');
      var quads = document.querySelectorAll('.th-q, .th-q-core');
      if (!panel || !fig || !quads.length) return;
      panel.classList.add('js');
      var each = function (list, f) { Array.prototype.forEach.call(list, f); };
      var locked;
      function show(id) {
        each(panel.querySelectorAll('.th-entry'), function (e) { e.classList.toggle('is-active', e.id === id); });
        each(quads, function (q) { q.classList.toggle('is-active', q.getAttribute('href') === '#' + id); });
      }
      function lock(id) {
        locked = id;
        each(quads, function (q) { q.classList.toggle('is-locked', q.getAttribute('href') === '#' + id); });
        show(id);
      }
      each(quads, function (q) {
        var id = q.getAttribute('href').slice(1);
        q.addEventListener('mouseenter', function () { show(id); });
        q.addEventListener('focus', function () { show(id); });
        q.addEventListener('click', function (e) { e.preventDefault(); lock(id); });
      });
      fig.addEventListener('mouseleave', function () { show(locked); });
      fig.addEventListener('focusout', function (e) { if (!fig.contains(e.relatedTarget)) show(locked); });
      // (the definition, the centre's, to begin with)
      lock("''' + P['core_id'] + '''");
    })();
  </script>
''' + js + '</body>\n</html>\n'
  import os; os.makedirs(repo + '/' + slug, exist_ok=True)
  open(repo + '/' + slug + '/index.html', 'w').write(page)
  print('wrote', slug, len(page))

for slug, P in PAGES.items():
  build(slug, P)
