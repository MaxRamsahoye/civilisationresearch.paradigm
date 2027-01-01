# Builds theory/index.html from the Civilisation Theory entry of civilisationtheory.map
# (and the entries its definition names). Usage, from the repository:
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
SECTIONS = [
  ('unification', 'A Unification of Theory', 'The four bodies of theory that civilisation theory unifies, each applied at a civilisation-scale.',
   ['systems-theory', 'evolutionary-theory', 'game-theory', 'critical-theory']),
  ('thesis', 'The Thesis', 'Where the generative dynamics of existential risk come from: civilisation&rsquo;s initial conditions, developmental process and dominant paradigm.',
   ['existential-risk', 'initial-conditions', 'developmental-process', 'dominant-paradigm']),
  ('solution', 'The Solution', 'The only sufficient response, from this macrohistorical frame: civilisation design and transition.',
   ['civilisation-design', 'civilisation-transition', 'cultural-psychology']),
]

# the quadrant diagram: the four theories around civilisation theory at the
# centre, each quadrant linking to its entry below
QUADS = [
  ('systems-theory', 'Systems Theory', 'Wholes', 'How interacting parts give rise to behaviour that none of them has alone'),
  ('evolutionary-theory', 'Evolutionary Theory', 'Change', 'How complex forms arise through variation, selection and inheritance'),
  ('game-theory', 'Game Theory', 'Strategy', 'How the outcome for each actor depends on the choices of all the others'),
  ('critical-theory', 'Critical Theory', 'Power', 'How society can be critiqued in order to change it &ndash; and free those within it'),
]
DIAGRAM = ('        <figure class="th-quad" aria-label="Civilisation theory as the unification of systems, evolutionary, game and critical theory">\n'
  + ''.join('          <a class="th-q th-q%d" href="#%s"><span class="th-q-tag">%s</span><span class="th-q-name">%s</span><span class="th-q-gloss">%s</span></a>\n' % (i + 1, k, tag, t, g) for i, (k, t, tag, g) in enumerate(QUADS))
  + '          <a class="th-q-core title-top" href="#"><span>Civilisation<br>Theory</span></a>\n        </figure>\n')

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
    .th-lead { margin: 0 0 40px; }
    .th-entry { margin: 36px 0 0; }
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
    /* the quadrant diagram: four cells, a hairline cross between them, and
       civilisation theory in a circle where they meet */
    .th-quad {
      position: relative;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1px;
      margin: 36px 0 16px;
      background: color-mix(in srgb, var(--link-blue) 55%, transparent);
      border: 1px solid color-mix(in srgb, var(--link-blue) 55%, transparent);
    }
    .th-q {
      display: flex;
      flex-direction: column;
      min-height: 190px;
      padding: 24px 26px;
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
      font-size: 12px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--link-blue);
    }
    .th-q-name {
      margin: 6px 0 8px;
      font-family: var(--serif);
      font-size: 26px;
      font-style: italic;
      line-height: 1.15;
    }
    .th-q-gloss {
      max-width: 230px;
      font-family: var(--serif);
      font-size: 17px;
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
      width: 136px;
      height: 136px;
      margin: -68px 0 0 -68px;
      border-radius: 50%;
      background: var(--band-bg);
      color: var(--inverse-ink);
      box-shadow: 0 0 0 7px var(--canvas-bg);
      font-family: 'IBM Plex Sans', sans-serif;
      font-size: 15px;
      font-weight: 500;
      line-height: 1.25;
      letter-spacing: 0.04em;
      text-align: center;
      text-decoration: none;
    }
    @media (max-width: 600px) {
      .th-q { min-height: 170px; padding: 16px 14px; }
      .th-q-name { font-size: 20px; }
      .th-q-gloss { display: none; }
      .th-q-core { width: 96px; height: 96px; margin: -48px 0 0 -48px; font-size: 12px; box-shadow: 0 0 0 5px var(--canvas-bg); }
    }

    @media (max-width: 600px) {
      .th-lead p { font-size: 20px; }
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

contents = ''.join('          <li><a href="#%s">%s</a></li>\n' % (sid, t) for sid, t, _, _ in SECTIONS)
body = []
for sid, t, note, keys in SECTIONS:
    body.append('      <section class="rl-section" id="%s">\n        <h2><a class="heading-link" href="#%s">%s</a></h2>\n        <p class="rl-note">%s</p>\n' % (sid, sid, t, note))
    if sid == 'unification': body.append(DIAGRAM)
    for k in keys:
        et, eh = entry(k)
        body.append('        <div class="th-entry" id="%s">\n          <h3><a href="#%s">%s</a></h3>\n          %s\n        </div>\n' % (k, k, et, eh))
    body.append('      </section>\n')

page = head + og + fonts + css + style + extra + '  </style>\n</head>\n<body>\n' + '''  <a class="back-arrow" href="../" aria-label="Back to the article" data-direct>
    <svg viewBox="0 0 26 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="butt" stroke-linejoin="miter">
      <path d="M10,1.5 L5,6 L18,6 A4,4 0 0 1 18,14 L1,14"/>
      <path d="M10,10.5 L5,6"/>
    </svg>
  </a>

  <main>
    <div class="rl-top on-band">
      <div class="rl-top-inner">
        <h1 class="page-title"><a class="heading-link title-top" href="#">Civilisation Theory</a></h1>
        <p class="page-intro">From <a href="''' + MAP + '''#civilisation-theory" target="_blank" rel="noopener"><em>The Civilisational Map</em></a></p>
        <div class="th-lead">
          ''' + lead + '''
        </div>
        <ul class="rl-contents th-contents" aria-label="Sections">
''' + contents + '''        </ul>
      </div>
    </div>

    <div class="rl-main">
''' + ''.join(body) + '''      <p class="th-source">Entries from <a href="''' + MAP + '''" target="_blank" rel="noopener"><em>The Civilisational Map</em></a>, the supplementary wiki.</p>
    </div>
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
''' + js + '</body>\n</html>\n'
import os; os.makedirs(repo + '/theory', exist_ok=True)
open(repo + '/theory/index.html', 'w').write(page)
print('wrote', len(page))
