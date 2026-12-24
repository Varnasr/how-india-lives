#!/usr/bin/env python3
"""Add three Lok Sabha seat indicators to data/interactive-data.json: seats under the Constitution (132nd Amendment) Bill, 2026,
the gap between those seats and an allocation on projected 2027 population (both from PRS Annexure Table 1), and people per
current seat (NCRB 2024 population projection over current seats). --check compares."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indicator_io import load, write_indicators  # noqa: E402

URL = 'https://prsindia.org/billtrack/the-constitution-132nd-amendment-bill-2026'


def people_per_seat(raw):
    pop = {s: v['population_lakh'] for s, v in load('data/ncrb/crime-in-india-2024-other.json')['states'].items()}
    v = {s: round(pop[s] / d['current'], 1) for s, d in raw['states'].items()}
    return v, round(sum(pop.values()) / raw['totals']['current'], 1)


def build():
    raw = load('data/loksabha/delimitation-132nd.json')
    st = raw['states']
    pps, nat = people_per_seat(raw)
    c = {'retrieved': raw['retrieved']}
    return [{
        'id': 'ls_seats_bill', 'theme': 'Democracy', 'name': 'Lok Sabha Seats Under the 132nd Amendment Bill', 'unit': 'seats',
        'source': 'PRS Legislative Research, The Constitution (132nd Amendment) Bill, 2026, Annexure Table 1', 'year': 'Bill of 30 Nov 2026',
        'desc': 'Seats each state and union territory would have under the Constitution (132nd Amendment) Bill, 2026: current seats on the 1971 Census plus 50 per cent, rounded, 824 in all against 543 today. The Bill was introduced on 30 November 2026 and, per PRS, passed the Lok Sabha on 1 December and the Rajya Sabha on 3 December; the figures are from the Bill as introduced, read on 1 December 2026, and the Delimitation Commission would settle the final numbers. India: 824 seats, so no national marker is drawn.',
        'higherIsBetter': None, 'national': None, 'values': {s: d['bill'] for s, d in st.items()}, 'sourceUrl': URL, **c,
        'name_hi': 'संविधान (132वां संशोधन) विधेयक के अंतर्गत लोकसभा सीटें', 'unit_hi': 'सीटें',
        'desc_hi': 'यदि संविधान (132वां संशोधन) विधेयक, 2026 पारित होता है तो प्रत्येक राज्य और केंद्रशासित प्रदेश के पास सीटें: 1971 की जनगणना पर वर्तमान सीटें और उनका 50 प्रतिशत, कुल 824 (आज 543)। विधेयक 30 नवंबर 2026 को पेश हुआ और इसे लिखते समय इस पर मतदान नहीं हुआ था।',
    }, {
        'id': 'ls_seats_gap', 'theme': 'Democracy', 'name': 'Seats Above or Below a 2027-Population Allocation', 'unit': 'seats (Bill minus 2027 share)',
        'source': 'PRS Legislative Research, The Constitution (132nd Amendment) Bill, 2026, Annexure Table 1', 'year': 'Bill of 30 Nov 2026',
        'desc': 'Seats under the Bill minus the seats the same 824 would give if shared out by projected 2027 population, which PRS takes from the National Commission on Population as a stand-in for the 2027 Census. A positive figure means the Bill gives the state more seats than its projected population share; a negative figure means fewer. The 2027 population is a projection and the Census 2027 has not reported, so this is a scenario and not a result. The figures add to +3 because PRS rounds each state.',
        'higherIsBetter': None, 'national': None, 'values': {s: d['gap'] for s, d in st.items()}, 'sourceUrl': URL, **c,
        'name_hi': '2027 की जनसंख्या के आधार पर आवंटन से अधिक या कम सीटें', 'unit_hi': 'सीटें (विधेयक घटा 2027 हिस्सा)',
        'desc_hi': 'विधेयक के अंतर्गत सीटें घटा वे सीटें जो उन्हीं 824 को अनुमानित 2027 जनसंख्या के अनुसार बाँटने पर मिलतीं (PRS जनसंख्या आयोग का अनुमान लेता है)। धनात्मक का अर्थ है कि विधेयक राज्य को अधिक सीटें देता है। यह एक परिदृश्य है, परिणाम नहीं।',
    }, {
        'id': 'ls_people_per_seat', 'theme': 'Democracy', 'name': 'People per Lok Sabha Seat Today', 'unit': 'lakh people per seat',
        'source': 'PRS Legislative Research (current seats), with NCRB 2024 population projections', 'year': '2024 population, 2024 seats',
        'desc': 'The state\'s 2024 population projection as printed by NCRB, in lakh, divided by its 543-seat allocation of Lok Sabha seats, which still rests on the 1971 Census. Small states carry a minimum of one or two seats, so they read low. The Bill would keep every state\'s share of seats and raise each count by half, which cuts every figure here by about a third without changing the order. India: 25.9 lakh people per seat.',
        'higherIsBetter': None, 'national': nat, 'values': pps, 'sourceUrl': URL, **c,
        'name_hi': 'आज प्रति लोकसभा सीट जनसंख्या', 'unit_hi': 'लाख लोग प्रति सीट',
        'desc_hi': 'NCRB की 2024 जनसंख्या अनुमान (लाख) को 543 सीटों के वर्तमान आवंटन से भाग देकर, जो अब भी 1971 की जनगणना पर टिका है। छोटे राज्यों को न्यूनतम एक या दो सीटें मिलती हैं, इसलिए वे कम दिखते हैं।',
    }]


if __name__ == '__main__':
    write_indicators(build())
