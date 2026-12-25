#!/usr/bin/env python3
"""
Writes year-in-review.html. Every count on the page is read from the data
files, and --check fails if the committed page differs from what the data now
gives. The page borrows methodology.html's head, header and footer, so a change
to those arrives here on the next run.

Dated facts (the launch size, what shipped in which month) are written below.
They come from the commit history, which a shallow CI checkout cannot read,
so they are not computed. LAUNCH and LAUNCH_KEPT were counted from the first
commit's data/maps.json on 24 December 2026.

    python3 scripts/build_year_in_review.py
    python3 scripts/build_year_in_review.py --check
"""
import csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAUNCH, LAUNCH_KEPT = 205, 159


def load():
    maps = json.load(open(os.path.join(ROOT, 'data/maps.json')))
    ind = json.load(open(os.path.join(ROOT, 'data/interactive-data.json')))['indicators']
    hi = list(csv.DictReader(open(os.path.join(ROOT, 'data/hindi-review.csv'), encoding='utf-8')))
    return maps, ind, hi


def figures():
    maps, ind, hi = load()
    n = len(maps)
    return {
        'maps': n,
        'indicators': len(ind),
        'withdrawn': LAUNCH - LAUNCH_KEPT,
        'added': n - LAUNCH_KEPT,
        'noted': sum(1 for m in maps if m.get('data_note')),
        'newer': sum(1 for m in maps if m.get('newer')),
        'csv': len(glob.glob(os.path.join(ROOT, 'data/csv/indicators/*.csv'))),
        'hi_fields': len(hi),
        'hi_read': sum(1 for r in hi if r.get('reviewed_by')),
        'sections': len({m['section'] for m in maps}),
    }


BODY = """<main class="content" id="main">

<h1>How India Lives, <span>2026</span></h1>
<p class="lead">What changed in the atlas between the launch on 29 March and the end of the year.</p>

<h2>The size of it</h2>
<p>The atlas opened with {LAUNCH} state-level maps. It now holds {maps}, in {sections} sections. {added} of them were made this year after launch, and {withdrawn} of the original {LAUNCH} have been withdrawn, so {kept} launch maps remain.</p>
<p>The interactive explorer began in July with 14 indicators. It has {indicators} now, and every one is available as a CSV file ({csv} files), with a note that sets out how each derived figure was calculated.</p>

<h2>March: the launch</h2>
<p>The first release was a gallery of {LAUNCH} static maps, each with a takeaway and a policy note. Within two days it gained a redesigned home page, sharing links for each map, a comparison of two states, story pages and offline use.</p>

<h2>July: the explorer, a page for every map and Hindi</h2>
<p>An interactive choropleth let a reader switch between indicators, rank states, compare two states and download the figures. Every map received its own page, and the takeaways and policy notes were translated into Hindi. The Hindi text was produced by a model. Of {hi_fields} translated fields, {hi_read} have been read by a Hindi reader, so it should be read as unreviewed.</p>

<h2>September: a check on the numbers</h2>
<p>Until 22 September nothing checked the interactive data, so an edit to it could not fail a build. A data guard now covers that layer as well as the catalogue.</p>

<h2>October: new surveys, fewer maps</h2>
<p>The sixth National Family Health Survey, for 2023-24, and the 2025 Periodic Labour Force Survey became available in the autumn. The explorer grew from 16 to 90 indicators by 19 October. Maps for the newest releases are drawn from the same numbers as the explorer, so a map and its data cannot disagree.</p>
<p>An audit of every older map against its source removed those whose source could not be traced or whose figures could not be reproduced. Thirty-three were withdrawn on 20 October, and more followed in the weeks after. A withdrawn map is taken out, not left with a warning. {noted} maps that stay carry a note explaining why they cannot be newer, usually because they rest on the 2011 Census or on an NFHS-5 measure that NFHS-6 does not repeat. {newer} point to a newer map of the same measure.</p>

<h2>October and November: phones and the look</h2>
<p>Squashed and broken map images on phones were fixed on 19 and 20 October. The page was redesigned to match ImpactMojo's type, the home page's lead map moved to a smaller WebP image on 8 November, and every page was restyled on 21 November with no change to content, data or addresses.</p>

<h2>December: delimitation</h2>
<p>Three maps set out the Constitution (132nd Amendment) Bill's seat allocation by state, from PRS Legislative Research's tables, together with a map of men with high blood sugar from NFHS-6. Seven further maps whose sources could not be traced were withdrawn on 1 December.</p>

<h2>What is still open</h2>
<ul>
    <li>The Hindi text needs a reader. Until then it is labelled as unreviewed.</li>
    <li>The 2011 Census maps cannot be replaced until a new census is published.</li>
    <li>District-level maps remain on the roadmap. They need new boundaries and a new rendering pipeline.</li>
</ul>

</main>
"""


def render():
    f = figures()
    f['kept'] = LAUNCH_KEPT
    f['LAUNCH'] = LAUNCH
    src = open(os.path.join(ROOT, 'methodology.html'), encoding='utf-8').read()
    head, rest = src.split('<main class="content" id="main">', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', '<title>The year in review | How India Lives | ImpactMojo</title>', head)
    desc = 'What changed in the How India Lives atlas in 2026: %d maps, %d indicators, and what was withdrawn.' % (f['maps'], f['indicators'])
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + desc, head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + desc, head)
    head = re.sub(r'(<meta name="twitter:description" content=")[^"]*', r'\g<1>' + desc, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>The year in review | How India Lives | ImpactMojo', head)
    head = re.sub(r'(<meta name="twitter:title" content=")[^"]*', r'\g<1>The year in review | How India Lives', head)
    head = head.replace('methodology.html', 'year-in-review.html')
    tail = re.sub(r'Back to \d+ maps', 'Back to %d maps' % f['maps'], tail)
    body = BODY
    for k, v in f.items():
        body = body.replace('{%s}' % k, str(v))
    return head + body + tail


if __name__ == '__main__':
    out = os.path.join(ROOT, 'year-in-review.html')
    html = render()
    if '--check' in sys.argv:
        if not os.path.exists(out) or open(out, encoding='utf-8').read() != html:
            sys.exit('year-in-review.html is stale: run scripts/build_year_in_review.py')
        print('OK: year-in-review.html is current')
    else:
        open(out, 'w', encoding='utf-8').write(html)
        print('Wrote year-in-review.html')
