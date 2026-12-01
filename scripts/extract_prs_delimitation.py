#!/usr/bin/env python3
"""Write data/loksabha/delimitation-132nd.json from Annexure Table 1 of PRS India's page on the Constitution (132nd Amendment) Bill, 2026.

    python3 scripts/extract_prs_delimitation.py prs-132nd.html [--check]

Source: PRS Legislative Research, "The Constitution (132nd Amendment) Bill, 2026 [Delimitation Bills of November 2026]",
https://prsindia.org/billtrack/the-constitution-132nd-amendment-bill-2026, Annexure Table 1, "Effect of 132nd Amendment Bill on
state-wise seats in Lok Sabha". The page is a web page, not a pinned file, so the build records the day it was read. Columns per
state or UT: current seats (1971 Census), seats under the Bill (current seats plus 50 per cent, 1971 shares kept), seats without the
Bill on 2027 population (PRS uses the National Commission on Population's projection as a stand-in for the 2027 Census, and keeps
the four states under 60 lakh from losing seats), the same scaled to the Bill's 824 seats, and the difference between the Bill's
seats and that scaled figure. Checks: 36 rows; current seats add to 543, Bill seats to 824, 2027 seats to 553, scaled seats to
821 and the difference to +3, each equal to PRS's printed total; and in every row Bill seats minus scaled seats equals the printed
difference. These are PRS's scenarios, not a forecast and not the Election Commission's or the Delimitation Commission's figures.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indicator_io import GEO, ROOT  # noqa: E402

OUT = os.path.join(ROOT, 'data', 'loksabha', 'delimitation-132nd.json')
URL = 'https://prsindia.org/billtrack/the-constitution-132nd-amendment-bill-2026'
TOTALS = {'current': 543, 'bill': 824, 'proj_2027': 553, 'scaled_824': 821, 'gap': 3}
FIX = {'NCT of Delhi': 'Delhi', 'Dadra & Nagar Haveli and Daman & Diu': 'Dadra and Nagar Haveli and Daman and Diu',
       'Andaman & Nicobar Islands': 'Andaman and Nicobar', 'Jammu & Kashmir': 'Jammu and Kashmir'}


def main():
    t = open(sys.argv[1], errors='ignore').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    tx = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    j = tx.index('Annexure Table 1 : Effect')
    seg = tx[j:tx.index('Note: Under the current provisions', j)]
    seg = seg[seg.index('Over(+)/Under(-)'):]
    row = re.compile(r'([A-Z][A-Za-z&. ]+?)\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%\s+(\d+)\s+([+-]?\d+)')
    rows = {}
    for m in row.finditer(seg):
        name = m.group(1).strip()
        name = name.replace('Amendment ', '')
        if name.startswith('Total'):
            continue
        name = FIX.get(name, name)
        cur, bill, wo, sc, gap = (int(m.group(i)) for i in range(2, 7))
        assert bill - sc == gap, (name, bill, sc, gap)
        rows[name] = {'current': cur, 'bill': bill, 'proj_2027': wo, 'scaled_824': sc, 'gap': gap}
    assert len(rows) == 36, (len(rows), sorted(rows))
    for k, want in TOTALS.items():
        assert sum(r[k] for r in rows.values()) == want, (k, sum(r[k] for r in rows.values()), want)
    geo = {f['properties']['name'] for f in json.load(open(os.path.join(ROOT, 'data', 'india-states.geojson')))['features']}
    assert set(rows) == geo, (set(rows) ^ geo)
    out = {'source': 'PRS Legislative Research, The Constitution (132nd Amendment) Bill, 2026, Annexure Table 1', 'url': URL,
           'retrieved': '2026-12-01', 'totals': TOTALS, 'states': dict(sorted(rows.items()))}
    if '--check' in sys.argv:
        assert json.load(open(OUT)) == out, 'stale'
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False)
        open(OUT, 'a').write('\n')
    print(len(rows), 'states')


main()
