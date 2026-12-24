#!/usr/bin/env python3
"""Add bio-medical waste generated per person and the share treated and disposed (MoSPI BMW, 2024) to data/interactive-data.json.

    python3 scripts/build_bmw_indicators.py          # rewrite
    python3 scripts/build_bmw_indicators.py --check  # compare

Source: data/mospi/bmw-2024.json, kg a day by state and union territory (waste generated; waste treated and disposed).
Per person: kg a day x 1,000 / (population in lakh x 100,000) = grams a person a day, on the 2024 population projections NCRB prints
(data/ncrb/crime-in-india-2024-other.json). MoSPI publishes no All India row, so the national figures are the sums of the 36 rows.
Treated share: treated and disposed / generated x 100, one decimal.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indicator_io import GEO, load, write_indicators  # noqa: E402


def rows(raw):
    return {GEO.get(s, s): v for s, v in raw['states'].items()}


def build():
    raw = load('data/mospi/bmw-2024.json')
    r = rows(raw)
    pop = {s: v['population_lakh'] for s, v in load('data/ncrb/crime-in-india-2024-other.json')['states'].items()}
    assert set(r) == set(pop), set(r) ^ set(pop)
    pc = {s: round(v['generated'] * 1000 / (pop[s] * 1e5), 2) for s, v in r.items()}
    pc_nat = round(sum(v['generated'] for v in r.values()) * 1000 / (sum(pop.values()) * 1e5), 2)
    sh = {s: round(v['treated'] / v['generated'] * 100, 1) for s, v in r.items()}
    sh_nat = round(sum(v['treated'] for v in r.values()) / sum(v['generated'] for v in r.values()) * 100, 1)
    note = ' MoSPI publishes no All India row, so the national figure is the sum of the 36 state and union territory rows.'
    return [{
        'id': 'bmw_pc', 'theme': 'Environment', 'name': 'Bio-medical waste generated per person', 'unit': 'grams per person per day',
        'source': 'MoSPI (Bio Medical Waste, from the Central Pollution Control Board), with NCRB 2024 population projections', 'year': '2024',
        'desc': 'Bio-medical waste generated in kg a day, as reported for 2024, divided by the state\'s 2024 population projection as printed by NCRB. Hospitals draw patients from beyond state lines and some states report more completely than others, so a high figure does not show that residents fall ill more often.' + note,
        'higherIsBetter': None, 'national': pc_nat, 'values': pc, 'sourceUrl': raw['url'], 'retrieved': raw['retrieved'],
        'name_hi': 'प्रति व्यक्ति उत्पन्न जैव-चिकित्सा अपशिष्ट', 'unit_hi': 'ग्राम प्रति व्यक्ति प्रति दिन',
        'desc_hi': '2024 के लिए बताया गया प्रतिदिन उत्पन्न जैव-चिकित्सा अपशिष्ट (किलो), राज्य के 2024 के अनुमानित जनसंख्या आँकड़े (NCRB) से भाग देकर। अस्पताल दूसरे राज्यों के मरीज़ों को भी देखते हैं और राज्य अलग-अलग पूर्णता से रिपोर्ट करते हैं, इसलिए ऊँचा आँकड़ा यह नहीं दिखाता कि निवासी अधिक बीमार पड़ते हैं। MoSPI अखिल भारत की पंक्ति नहीं देता, इसलिए राष्ट्रीय आँकड़ा 36 राज्यों और केंद्रशासित प्रदेशों का योग है।',
    }, {
        'id': 'bmw_treated_pct', 'theme': 'Environment', 'name': 'Bio-medical waste treated and disposed', 'unit': '% of waste generated',
        'source': 'MoSPI (Bio Medical Waste, from the Central Pollution Control Board)', 'year': '2024',
        'desc': 'Bio-medical waste treated and disposed, as a share of bio-medical waste generated, both in kg a day for 2024. A figure below 100 is the reported gap between the two; the source does not say what happens to the rest.' + note,
        'higherIsBetter': True, 'national': sh_nat, 'values': sh, 'sourceUrl': raw['url'], 'retrieved': raw['retrieved'],
        'name_hi': 'उपचारित और निस्तारित जैव-चिकित्सा अपशिष्ट', 'unit_hi': 'उत्पन्न अपशिष्ट का %',
        'desc_hi': '2024 में उत्पन्न जैव-चिकित्सा अपशिष्ट के मुकाबले उपचारित और निस्तारित अपशिष्ट का हिस्सा, दोनों किलो प्रतिदिन में। 100 से कम आँकड़ा दोनों के बीच का बताया गया अंतर है; स्रोत नहीं बताता कि शेष का क्या होता है। MoSPI अखिल भारत की पंक्ति नहीं देता, इसलिए राष्ट्रीय आँकड़ा 36 राज्यों और केंद्रशासित प्रदेशों का योग है।',
    }]


if __name__ == '__main__':
    write_indicators(build())
