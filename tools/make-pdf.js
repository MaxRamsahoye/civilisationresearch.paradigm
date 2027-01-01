#!/usr/bin/env node
// Render the article as The Civilisation Research Paradigm.pdf (named after the
// article, so that it saves under its title however the browser fetches it),
// the file the PDF icon on the Article page downloads.
//
// Usage (from the repository root): node tools/make-pdf.js
// Needs Playwright (NODE_PATH=$(npm root -g) where it is installed globally)
// and a Chromium (PLAYWRIGHT_BROWSERS_PATH, or CHROMIUM=/path/to/chromium).
//
// The article's header and sections are lifted out of index.html into a
// plain document set for print: one column, the site's typefaces, no bands,
// buttons or menus, the site's name and page numbers in the margins. Run it again whenever the
// article changes (after each sync from the Live doc).
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'The Civilisation Research Paradigm.pdf');

const CSS = `
  @font-face { font-family: 'ET Bembo'; src: url('fonts/ETBembo-RomanOSF.woff2') format('woff2'); font-weight: 400; font-style: normal; }
  @font-face { font-family: 'ET Bembo'; src: url('fonts/ETBembo-SemiBoldOSF.woff2') format('woff2'); font-weight: 600; font-style: normal; }
  @font-face { font-family: 'ET Bembo'; src: url('fonts/et-book-bold-line-figures.woff') format('woff'); font-weight: 700; font-style: normal; }
  @font-face { font-family: 'ET Bembo'; src: url('fonts/ETBembo-DisplayItalic.woff2') format('woff2'); font-weight: 400; font-style: italic; }
  /* the site's name and page numbers in the page margins, in IBM Plex as
     on the site; on the first page its name in the top right corner too */
  /* (no side margins, so that the rules can run edge to edge: the text is
     set in by the body's own padding instead, and the margin type by its) */
  @page {
    size: A4;
    margin: 24mm 0 22mm;
    @bottom-left { content: 'civilisationalparadigm'; padding-left: 24mm; font-family: 'IBM Plex Sans', sans-serif; font-size: 8pt; color: #167e49; vertical-align: middle; }
    @bottom-right { content: counter(page); padding-right: 24mm; font-family: 'IBM Plex Sans', sans-serif; font-size: 8pt; color: #777; vertical-align: middle; }
  }
  html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  body { margin: 0; padding: 0 24mm; font-family: 'ET Bembo', Georgia, serif; font-size: 13.5pt; line-height: 1.42; color: #000; }
  a { color: #167e49; text-decoration: none; }
  .amp { font-style: normal; }
  /* the first page as the site's cover: edge to edge in the band's midnight
     green, the site's name in its top left corner; the author, the title
     and the subtitle a block centred on the page, their text left-aligned;
     along its foot, in the darker shade, the three parts the subtitle names */
  @page cover { margin: 0; background: #0a2d1b; @bottom-left { content: none; } @bottom-right { content: none; } }
  .title-page {
    page: cover; break-after: page; position: relative;
    box-sizing: border-box; height: 296.5mm; margin: 0 -24mm; padding: 0 24mm 44mm;
    display: flex; flex-direction: column; justify-content: center;
    background: #0a2d1b; color: #fbf6ec;
  }
  .cover-name { position: absolute; top: 12mm; left: 12mm; margin: 0; font-family: 'IBM Plex Sans', sans-serif; font-weight: 500; font-size: 10pt; line-height: 1.15; letter-spacing: 0.06em; text-transform: uppercase; }
  .cover-block { width: fit-content; max-width: 150mm; margin: 0 auto; }
  .author { margin: 0 0 26pt; font-family: 'IBM Plex Sans', sans-serif; font-size: 10pt; color: #b7bdae; }
  .author a { color: inherit; }
  /* (the hover note after the author's name is for the page alone) */
  .hover-note { display: none; }
  /* (the status on the author line is for the page alone) */
  .article-status, .article-status-sep { display: none; }
  h1 { margin: 0 0 22pt; font-family: 'Inter', sans-serif; font-weight: 700; letter-spacing: -0.025em; font-size: 36pt; line-height: 1; }
  h1 .title-line { display: block; white-space: nowrap; }
  .subtitle { margin: 0; max-width: 140mm; font-weight: 400; font-size: 16pt; line-height: 1.3; }
  .cover-strip { position: absolute; left: 0; right: 0; bottom: 0; height: 44mm; box-sizing: border-box; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); background: #092617; }
  .cover-part { display: flex; flex-direction: column; padding: 9mm 6mm 0; }
  .cover-part:first-child { padding-left: 12mm; }
  .cover-num { font-family: 'IBM Plex Sans', sans-serif; font-size: 7.5pt; letter-spacing: 0.1em; color: #8dd9aa; }
  .cover-label { margin-top: 5pt; font-style: italic; font-size: 19pt; line-height: 1.1; }
  .cover-note { margin-top: 3pt; font-size: 10.5pt; line-height: 1.3; color: #e0e3da; }
  section { margin: 0 0 8pt; }
  /* the rule above Meta and Macro: in the link green, edge to edge */
  section.divided { position: relative; margin-top: 22pt; padding-top: 22pt; }
  section.divided::before { content: ''; position: absolute; top: 0; left: -24mm; right: -24mm; height: 1.5pt; background: #167e49; }
  section.divided > h2:first-child { margin-top: 0; }
  h2 { margin: 28pt 0 9pt; font-size: 20pt; font-weight: 600; line-height: 1.2; break-after: avoid; }
  /* the top-level headings (Civilisational, Meta, Macro) in ET Bembo's true italic */
  body > section > h2 { font-style: italic; font-weight: 400; font-synthesis: none; -webkit-text-stroke: 0.45pt currentColor; }
  h3 { margin: 20pt 0 7pt; font-size: 15.5pt; font-weight: 600; font-style: normal; break-after: avoid; }
  h4, h5 { margin: 16pt 0 5pt; font-size: 13.5pt; font-weight: 600; break-after: avoid; }
  /* within a frame, as on the site: a small IBM Plex label, then italic */
  h4 { margin: 18pt 0 7pt; font-family: 'IBM Plex Sans', sans-serif; font-size: 8.5pt; font-weight: 500; letter-spacing: 0.08em; text-transform: uppercase; }
  h5 { margin: 14pt 0 4pt; font-size: 13.5pt; font-weight: 400; font-style: italic; }
  h4 + h5 { margin-top: 8pt; }
  strong, strong a { font-weight: 700; }
  p { margin: 0 0 9pt; orphans: 3; widows: 3; }
  /* the sections in the site's band (the Overview, Structure and Contents)
     together on a page of their own in its midnight green, edge to edge,
     their text centred on the page */
  @page band { margin: 0; background: #0a2d1b; @bottom-left { content: none; } @bottom-right { content: none; } }
  .band-page {
    page: band; break-before: page; break-inside: avoid;
    box-sizing: border-box; min-height: 296.5mm; margin: 0 -24mm; padding: 10mm 24mm;
    display: flex; flex-direction: column; justify-content: center;
    background: #0a2d1b; color: #fbf6ec;
  }
  .band-page a { color: inherit; text-decoration: underline; text-underline-offset: 2pt; }
  /* (the contents are links, but read as a plain list) */
  .band-page #contents a { text-decoration: none; }
  .band-page #contents .live-list.contents-after { columns: 1; margin-top: 7pt; }
  /* the article's own text size */
  .band-page { font-size: 13.5pt; line-height: 1.42; }
  .band-page h2 { font-size: 20pt; margin-bottom: 9pt; }
  .band-page p { margin-bottom: 9pt; }
  .band-page section + section { margin-top: 20pt; }
  .band-page #structure + #contents { margin-top: 16pt; }
  .band-page h2 { margin-top: 0; }
  .band-page p + h2 { margin-top: 18pt; }
  .band-page section > :last-child { margin-bottom: 0; }
  /* the darker band of the site (Structure): edge to edge across its page, in
     the darker shade of the midnight green */
  .band-page section.band-alt { margin: 0 -24mm; padding: 10mm 24mm; background: #092617; }
  /* first on its page, it runs up to the top edge: the top of the page, not
     a band across it, and what follows sits below it rather than centred */
  .band-page:has(> section.band-alt:first-child) { justify-content: flex-start; }
  /* (up by the page's own padding only, so as not to reach back onto the page before) */
  .band-page > section.band-alt:first-child { margin-top: -10mm; padding-top: 16mm; padding-bottom: 9mm; }
  .band-page section.band-alt + section { margin-top: 16pt; }
  /* the article proper starts on a page of its own */
  .article-start { break-before: page; }
  .article-start > h2:first-child { margin-top: 0; }
  .overview-keywords { margin-top: 26pt; font-family: 'IBM Plex Sans', sans-serif; font-size: 9pt; letter-spacing: 0.02em; }
  ul { margin: 6pt 0 10pt; padding: 0; list-style: none; }
  li { margin: 0 0 4pt; padding-left: 1.3em; text-indent: -1.3em; }
  .live-list > li::before { content: '\\2014\\00a0\\00a0'; }
  .live-sub { margin: 4pt 0 0; }
  .live-sub li::before { content: '\\25CB\\00a0\\00a0'; font-size: 0.75em; vertical-align: 0.1em; }
  #contents .live-list:not(.live-sub) { font-family: 'IBM Plex Sans', sans-serif; font-size: 10.5pt; }
  /* the Contents on a page of its own (with the Structure), down a single column */
  #contents .live-list:not(.live-sub) { columns: 1; font-size: 12.5pt; }
  #contents .live-list:not(.live-sub) > li { margin-bottom: 7pt; }
  #contents .live-sub { margin-top: 4pt; }
  #contents .live-sub li { margin-bottom: 2pt; }
  #contents .live-list:not(.live-sub) > li { break-inside: avoid; }
  #contents .live-sub { font-size: 10.5pt; }
  hr { border: 0; border-top: 0.75pt solid #999; margin: 16pt 0; }
  /* See also lines in IBM Plex Sans */
  p.see-also { font-family: 'IBM Plex Sans', sans-serif; font-size: 10pt; }
  /* numbered definitions (I, II): the numeral in the left margin */
  p.definition { position: relative; }
  p.definition::before { content: attr(data-num); position: absolute; top: 0.3em; right: calc(100% + 9pt); font-family: 'IBM Plex Sans', sans-serif; font-size: 8.5pt; font-weight: 500; letter-spacing: 0.08em; color: #167e49; }
  /* quotations set in, with a rule down the left */
  blockquote { margin: 10pt 0 12pt; padding-left: 14pt; border-left: 1pt solid #000; font-size: 12pt; }
  blockquote p:last-child { margin-bottom: 0; }
`;

(async () => {
  const exe = process.env.CHROMIUM || (process.env.PLAYWRIGHT_BROWSERS_PATH ? path.join(process.env.PLAYWRIGHT_BROWSERS_PATH, 'chromium') : undefined);
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  const page = await browser.newPage();
  // read the article out of the page as it is written, before any script runs
  await page.goto('file://' + path.join(ROOT, 'index.html'), { waitUntil: 'domcontentloaded' });
  const parts = await page.evaluate(() => {
    const q = (s) => document.querySelector(s);
    const body = q('.article-body').cloneNode(true);
    body.querySelectorAll('button, .sidenote, .sidenote-label').forEach((n) => n.remove());
    // headings lose their self-links, keeping their text
    body.querySelectorAll('.heading-link').forEach((a) => a.replaceWith(...a.childNodes));
    const sections = Array.from(body.children);
    // the sections in the Overview's band, kept together as the lead-in
    let n = 0;
    while (n < sections.length && (sections[n].id === 'overview' || sections[n].classList.contains('in-band'))) n++;
    const html = (els) => els.map((e) => e.outerHTML).join('\n');
    const title = q('.article-title').cloneNode(true);
    title.querySelectorAll('.heading-link').forEach((a) => a.replaceWith(...a.childNodes));
    return {
      author: q('.article-author').innerHTML,
      title: title.innerHTML,
      titleText: q('.article-title').textContent.replace(/\s+/g, ' ').trim(),
      subtitle: q('.article-subtitle').innerHTML.replace('macro-scale', '<span style="white-space: nowrap">macro-scale</span>'),
      strip: q('.cover-strip') ? q('.cover-strip').innerHTML.replace(/cover-name/g, 'cover-label') : '',
      // the Overview and the sections after it in the band, on one page
      // (the Overview on a band page of its own; New Context to the Article
      // Contents on a second)
      bandPages: n ? (function () {
        const band = sections.slice(0, n);
        let c = band.findIndex((e) => e.id === 'new-context');
        if (c < 0) c = band.findIndex((e) => e.id === 'structure');
        if (c < 0) c = band.findIndex((e) => e.id === 'contents');
        return c > 0 ? [html(band.slice(0, c)), html(band.slice(c))] : [html(band)];
      })() : [],
      rest: html(sections.slice(n)),
    };
  });
  const doc = '<!doctype html><html><head><meta charset="utf-8"><base href="file://' + ROOT + '/">' +
    '<title>' + parts.titleText + '</title>' +
    '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Inter:wght@700&display=swap" rel="stylesheet">' +
    '<style>' + CSS + '</style></head><body>' +
    '<div class="title-page"><p class="cover-name">Civilisational<br>Paradigm</p><div class="cover-block"><p class="author">' + parts.author + '</p><h1>' + parts.title + '</h1><p class="subtitle">' + parts.subtitle + '</p></div>' +
    (parts.strip ? '<div class="cover-strip">' + parts.strip + '</div>' : '') + '</div>' +
    parts.bandPages.map((h) => '<div class="band-page">' + h + '</div>').join('') +
    parts.rest.replace('<section', '<section class="article-start"') + '</body></html>';
  await page.setContent(doc, { waitUntil: 'load', timeout: 20000 }).catch(() => page.setContent(doc, { waitUntil: 'domcontentloaded' }));
  // the margins' type is not in the page itself, so load it by name
  await page.evaluate(() => Promise.all(['400 8pt "IBM Plex Sans"', '500 10pt "IBM Plex Sans"', '700 36pt "Inter"'].map((f) => document.fonts.load(f))).then(() => document.fonts.ready));
  await page.pdf({
    path: OUT,
    format: 'A4',
    preferCSSPageSize: true,
    printBackground: true,
  });
  await browser.close();
  console.log('Wrote ' + path.relative(ROOT, OUT));
})().catch((e) => { console.error(e); process.exit(1); });
