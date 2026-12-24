"""Calculation CSVs for the indicators built from PDFs (called by scripts/export_csv.py).

Each function returns {relative path: csv text} and recomputes the mapped value from the committed raw file,
stopping if it differs from the indicator. Add a function here for each new PDF-based indicator.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def calcs(by, load, rows_to_csv, fmt, check_equal):
    files = {}
    # NACO HIV
    raw = load('data/naco/hiv-2024.json')
    check_equal('naco_hiv', raw['values'], by['naco_hiv']['values'])
    files['calculations/naco_hiv.csv'] = rows_to_csv(['state', 'adult_hiv_prevalence_pct_2024 (as printed in Sankalak Figure 2.7)'], [[s, v] for s, v in sorted(raw['values'].items())] + [['India', raw['national']]])
    # NHA 2022-23
    nha = load('data/nha/states-2022-23.json')['states']
    check_equal('nha_ghe_pc', {s: round(v['ghe_pc']) for s, v in nha.items()}, by['nha_ghe_pc']['values'])
    check_equal('nha_oope_share', {s: v['oope_pct_the'] for s, v in nha.items()}, by['nha_oope_share']['values'])
    rows = [[s, v['the_cr'], v['ghe_cr'], v['ghe_pc'], v['oope_cr'], v['oope_pct_the'], v['population_crore']] for s, v in sorted(nha.items())]
    files['calculations/nha_state_health_spending.csv'] = rows_to_csv(
        ['state', 'total_health_expenditure_rs_crore', 'government_health_expenditure_rs_crore', 'government_per_capita_rs (mapped, as printed)',
         'out_of_pocket_rs_crore', 'out_of_pocket_pct_of_total (mapped, as printed)', 'population_crore (as printed)'], rows)
    # Lok Sabha beds, PM-JAY, Mudra
    pop = load('data/ncrb/crime-in-india-2024-other.json')['states']
    beds = load('data/health/public-beds-2023.json')
    rows = []
    for s, r in sorted(beds['states'].items()):
        tot = sum(v or 0 for v in r.values())
        lakh = pop[s]['population_lakh']
        rows.append([s] + ['' if v is None else v for v in r.values()] + [tot, lakh, '' if s in beds['unreliable'] else round(tot / lakh), beds['unreliable'].get(s, '')])
    files['calculations/ls_public_beds.csv'] = rows_to_csv(
        ['state'] + beds['columns'] + ['total_beds (blank = not applicable)', 'population_lakh_2024', 'beds_per_lakh (total / population_lakh, rounded)', 'note'], rows)
    pm = load('data/loksabha/pmjay-admissions.json')
    rows = []
    for s, r in sorted(pm['states'].items()):
        lakh = pop[s]['population_lakh']
        out = s in pm['not_in_scheme_until_april_2025']
        rows.append([s] + r + [lakh, '' if out else round(r[2] / lakh * 1e5), '' if out else round(r[0] / lakh * 1e5), 'joined April 2025, no figure for 2024-25' if out else ''])
    files['calculations/pmjay_admissions.csv'] = rows_to_csv(
        ['state', 'admissions_lakh_2022_23', 'admissions_lakh_2023_24', 'admissions_lakh_2024_25', 'admissions_lakh_2025_26_to_31_jan', 'population_lakh_2024',
         'admissions_per_lakh_people_2024_25 (admissions_lakh / population_lakh x 100,000)', 'admissions_per_lakh_people_2022_23', 'note'], rows)
    mu = load('data/loksabha/mudra-sc-st.json')
    rows = []
    for s, (loans, amt) in sorted(mu['states'].items()):
        sc, st = pop[s]['sc_population_lakh_2011'], pop[s]['st_population_lakh_2011']
        base = sc + st
        rows.append([s, loans, amt, sc, st, round(base, 1), '' if base < 1.0 else round(loans / base), 'excluded: under 1 lakh SC and ST people' if base < 1.0 else ''])
    files['calculations/mudra_sc_st.csv'] = rows_to_csv(
        ['state', 'loans_apr_2022_mar_2025', 'amount_rs_crore', 'sc_population_lakh_2011 (NCRB 7A.1)', 'st_population_lakh_2011 (NCRB 7C.1)', 'sc_plus_st_lakh',
         'loans_per_lakh_sc_and_st (loans / sc_plus_st_lakh, rounded)', 'note'], rows)
    check_equal('ls_public_beds', {s: round(sum(v or 0 for v in r.values()) / pop[s]['population_lakh']) for s, r in beds['states'].items() if s not in beds['unreliable']}, by['ls_public_beds']['values'])
    check_equal('pmjay_admissions', {s: round(r[2] / pop[s]['population_lakh'] * 1e5) for s, r in pm['states'].items() if s not in pm['not_in_scheme_until_april_2025']}, by['pmjay_admissions']['values'])
    check_equal('mudra_sc_st', {s: round(l / (pop[s]['sc_population_lakh_2011'] + pop[s]['st_population_lakh_2011'])) for s, (l, a) in mu['states'].items() if pop[s]['sc_population_lakh_2011'] + pop[s]['st_population_lakh_2011'] >= 1.0}, by['mudra_sc_st']['values'])
    # ADR women MLAs
    adr = load('data/adr/women-mlas-2026.json')['states']
    check_equal('adr_women_mlas', {s: round(r['women'] / r['seats_analysed'] * 100, 1) for s, r in adr.items()}, by['adr_women_mlas']['values'])
    files['calculations/adr_women_mlas.csv'] = rows_to_csv(
        ['state', 'last_election_year', 'seats_analysed', 'women_mlas', 'women_share_pct (women / seats x 100, 1 dp)'],
        [[s, r['election_year'], r['seats_analysed'], r['women'], round(r['women'] / r['seats_analysed'] * 100, 1)] for s, r in sorted(adr.items())])
    # CPCB rivers
    cp = load('data/cpcb/polluted-rivers-2025.json')['states']
    check_equal('cpcb_prs_critical', {s: r['priority_I'] for s, r in cp.items()}, by['cpcb_prs_critical']['values'])
    files['calculations/cpcb_polluted_rivers.csv'] = rows_to_csv(
        ['state', 'priority_I_bod_above_30 (mapped)', 'priority_II_20_to_30', 'priority_III_10_to_20', 'priority_IV_6_to_10', 'priority_V_3_to_6', 'total'],
        [[s, r['priority_I'], r['priority_II'], r['priority_III'], r['priority_IV'], r['priority_V'], r['total']] for s, r in sorted(cp.items())])
    ar = load('data/aser/reading-2024.json')['std5']
    check_equal('aser_std5_read', {s: x['2024'] for s, x in ar.items()}, by['aser_std5_read']['values'])
    files['calculations/aser_std5_reading.csv'] = rows_to_csv(
        ['state', 'can_read_std2_2018_pct', 'can_read_std2_2022_pct', 'can_read_std2_2024_pct (mapped)', 'cannot_read_2024_pct (100 minus mapped)', 'change_2022_to_2024_points'],
        [[s, x['2018'], x['2022'], x['2024'], fmt(100 - x['2024']), fmt(x['2024'] - x['2022'])] for s, x in sorted(ar.items())])
    ae = load('data/aser/not-enrolled-2024.json')['states']
    check_equal('aser_oos_6_14', {s: x['6-14']['not_in_school'] for s, x in ae.items()}, by['aser_oos_6_14']['values'])
    files['calculations/aser_not_in_school.csv'] = rows_to_csv(
        ['state', 'govt_pct_6_14', 'private_pct_6_14', 'other_pct_6_14', 'not_in_school_pct_6_14 (mapped)', 'not_in_school_pct_15_16'],
        [[s, x['6-14']['govt'], x['6-14']['private'], x['6-14']['other'], x['6-14']['not_in_school'], x.get('15-16', {}).get('not_in_school', '')] for s, x in sorted(ae.items())])
    ti = load('data/trai/internet-2026-03.json')['states']
    check_equal('trai_internet_per100', {s: d['total_per100'] for s, d in ti.items()}, by['trai_internet_per100']['values'])
    files['calculations/trai_internet.csv'] = rows_to_csv(
        ['state', 'rural_subscribers_mn', 'urban_subscribers_mn', 'total_subscribers_mn', 'rural_per100', 'urban_per100', 'total_per100 (mapped)'],
        [[s, d['rural_mn'], d['urban_mn'], d['total_mn'], '' if d['rural_per100'] is None else d['rural_per100'], '' if d['urban_per100'] is None else d['urban_per100'], d['total_per100']] for s, d in sorted(ti.items())])
    tb = load('data/ntep/tb-notification-2023.json')['states']
    check_equal('tb_notification_rate', {s: d['rate'] for s, d in tb.items()}, by['tb_notification_rate']['values'])
    files['calculations/tb_notification.csv'] = rows_to_csv(
        ['state', 'population_2023_lakh', 'notified_public', 'notified_private', 'notified_total', 'rate_per_lakh_printed (mapped)', 'rate_per_lakh_recomputed'],
        [[s, d['population_lakh'], d['notified_public'], '' if d['notified_private'] is None else d['notified_private'], d['notified'], d['rate'], fmt(d['notified'] / d['population_lakh'])] for s, d in sorted(tb.items())])
    rr = load('data/rbi/remittances-2023-24.json')['states']
    check_equal('rbi_remit_share', {s: d['2023-24'] for s, d in rr.items()}, by['rbi_remit_share']['values'])
    files['calculations/rbi_remittance_share.csv'] = rows_to_csv(
        ['state', 'share_2016_17_pct', 'share_2020_21_pct', 'share_2023_24_pct (mapped)', 'approx_usd_bn_2023_24 (share x 118.7)'],
        [[s, '' if d['2016-17'] is None else d['2016-17'], '' if d['2020-21'] is None else d['2020-21'], d['2023-24'], fmt(d['2023-24'] * 118.7 / 100)] for s, d in sorted(rr.items())])
    pr = load('data/mospi/udise-ptr.json')['rows']
    lv = {}
    for r in pr:
        lv.setdefault(r['state'], {})[(r['year'], r['level_of_education'])] = r['value']
    prim = {r['state']: float(r['value']) for r in pr if r['year'] == '2024-25' and r['level_of_education'] == 'Primary'}
    import build_udise_ptr_indicator as up
    check_equal('udise_ptr_primary', {up.GEO.get(k, k): v for k, v in prim.items()}, by['udise_ptr_primary']['values'])
    files['calculations/udise_pupil_teacher_ratio.csv'] = rows_to_csv(
        ['state', 'primary_2024_25 (mapped)', 'primary_2022_23', 'upper_primary_2024_25', 'secondary_2024_25', 'higher_secondary_2024_25'],
        [[s, d[('2024-25', 'Primary')], d[('2022-23', 'Primary')], d[('2024-25', 'Upper Primary')], d[('2024-25', 'Secondary')], d[('2024-25', 'Higher Secondary')]] for s, d in sorted(lv.items())])
    import build_hces_rice_indicators as hr
    ht = hr.tables(load('data/mospi/hces-cereals.json'))
    for k, sec, fn in (('hces_rice_r', 'Rural', 'hces_rice_rural'), ('hces_rice_u', 'Urban', 'hces_rice_urban')):
        cur = ht[('2023-24', sec)]
        got = {s: round(d['Rice'] / d['Total Cereals'] * 100, 1) for s, d in cur.items() if s != 'All India'}
        check_equal(k, got, by[k]['values'])
        files['calculations/%s.csv' % fn] = rows_to_csv(
            ['state_or_india', 'rice_kg_per_person_month', 'wheat_kg', 'coarse_grains_kg', 'other_cereals_kg', 'total_cereals_kg', 'rice_share_pct (rice / total x 100, 1 dp; mapped)', 'rice_share_pct_2022_23'],
            [[s, d['Rice'], d['Wheat'], d['Coarse Grains'], d['Other Cereals'], d['Total Cereals'], round(d['Rice'] / d['Total Cereals'] * 100, 1),
              round(ht[('2022-23', sec)][s]['Rice'] / ht[('2022-23', sec)][s]['Total Cereals'] * 100, 1)] for s, d in sorted(cur.items())])
    mm = load('data/srs/mmr-2022-24.json')['states']
    check_equal('srs_mmr', {s: d['mmr'] for s, d in mm.items()}, by['srs_mmr']['values'])
    files['calculations/srs_mmr.csv'] = rows_to_csv(
        ['state', 'mmr_per_100000_live_births (mapped)', 'ci95_low', 'ci95_high', 'maternal_mortality_rate', 'lifetime_risk'],
        [[s, d['mmr'], d['ci_low'], d['ci_high'], d['mortality_rate'], d['lifetime_risk']] for s, d in sorted(mm.items())])
    le = load('data/srs/life-expectancy-2019-23.json')['states']
    check_equal('srs_life_exp', {s: d['total'] for s, d in le.items()}, by['srs_life_exp']['values'])
    files['calculations/srs_life_expectancy.csv'] = rows_to_csv(
        ['state', 'total (mapped)', 'male', 'female', 'female_minus_male', 'rural_total', 'urban_total'],
        [[s, d['total'], d['male'], d['female'], fmt(round(d['female'] - d['male'], 1)), d['rural_total'], d['urban_total']] for s, d in sorted(le.items())])
    ir = load('data/rbi/irrigation-2024.json')
    import build_rbi_irrigation_indicator as bi
    check_equal('rbi_irrigated_share', bi.share(ir, '2023-24(p)'), by['rbi_irrigated_share']['values'])
    files['calculations/rbi_irrigation.csv'] = rows_to_csv(
        ['state', 'net_sown_2022_23_kha', 'net_irrigated_2022_23_kha', 'share_2022_23_pct', 'net_sown_2023_24p_kha', 'net_irrigated_2023_24p_kha', 'share_2023_24p_pct (mapped)'],
        [[s, d['net_sown']['2022-23'], d['net_irrigated']['2022-23'], bi.share(ir, '2022-23')[s], d['net_sown']['2023-24(p)'], d['net_irrigated']['2023-24(p)'], bi.share(ir, '2023-24(p)')[s]] for s, d in sorted(ir['states'].items())])
    bo = load('data/rbi/bank-offices-2025.json')
    pop = {s: v['population_lakh'] for s, v in load('data/ncrb/crime-in-india-2024-other.json')['states'].items()}
    check_equal('rbi_bank_offices', {s: round(d['2025'] / pop[s], 2) for s, d in bo['states'].items()}, by['rbi_bank_offices']['values'])
    files['calculations/rbi_bank_offices.csv'] = rows_to_csv(
        ['state', 'offices_end_march_2024', 'offices_end_march_2025', 'population_2024_lakh (NCRB projection)', 'offices_per_lakh_2025 (mapped)', 'offices_per_lakh_2024_offices_same_population'],
        [[s, d['2024'], d['2025'], pop[s], round(d['2025'] / pop[s], 2), round(d['2024'] / pop[s], 2)] for s, d in sorted(bo['states'].items())])
    gw = load('data/rbi/groundwater-2024.json')['states']
    check_equal('cgwb_stage', {s: d['2024']['stage'] for s, d in gw.items()}, by['cgwb_stage']['values'])
    files['calculations/cgwb_groundwater.csv'] = rows_to_csv(
        ['state', 'resource_2024_bcm', 'extraction_2024_bcm', 'stage_2024_pct_printed (mapped)', 'stage_2024_recomputed', 'stage_2023_pct'],
        [[s, d['2024']['resource'], d['2024']['extraction'], d['2024']['stage'], round(d['2024']['extraction'] / d['2024']['resource'] * 100, 1), '' if d['2023']['stage'] is None else d['2023']['stage']] for s, d in sorted(gw.items())])
    cr = load('data/rbi/crop-area-2024.json')
    import build_rbi_crop_indicator as bc
    check_equal('rbi_thirsty_share', bc.share(cr, 1), by['rbi_thirsty_share']['values'])
    sh0, sh1 = bc.share(cr, 0), bc.share(cr, 1)
    files['calculations/rbi_crop_area.csv'] = rows_to_csv(
        ['state', 'rice_2024_25_kha', 'sugarcane_2024_25_kha', 'coarse_cereals_2024_25_kha', 'share_rice_sugarcane_2024_25_pct (mapped)', 'rice_and_sugarcane_per_ha_coarse_2024_25', 'share_2023_24_pct'],
        [[s, cr['rice'][s][1], (cr['sugarcane'].get(s) or [0, 0])[1] or 0, cr['coarse_cereals'][s][1], sh1[s],
          round((cr['rice'][s][1] + ((cr['sugarcane'].get(s) or [0, 0])[1] or 0)) / cr['coarse_cereals'][s][1], 2), sh0[s]]
         for s in sorted(sh1)])
    sb = load('data/srs/sex-ratio-birth-2021-23.json')
    check_equal('srs_sex_ratio_birth', {s: d['total'][4] for s, d in sb['states'].items()}, by['srs_sex_ratio_birth']['values'])
    files['calculations/srs_sex_ratio_birth.csv'] = rows_to_csv(
        ['state'] + ['total_' + p for p in sb['periods']] + ['rural_2021_23', 'urban_2021_23', 'change_2017_19_to_2021_23 (total)'],
        [[s] + d['total'] + [d['rural'][4], d['urban'][4], d['total'][4] - d['total'][0]] for s, d in sorted(sb['states'].items())])
    su = load('data/dpiit/startups-2026-06.json')
    import build_dpiit_startups_indicator as bs
    r_su, _ = bs.rates(su)
    check_equal('dpiit_startups', r_su, by['dpiit_startups']['values'])
    pop_su = {s: v['population_lakh'] for s, v in load('data/ncrb/crime-in-india-2024-other.json')['states'].items()}
    files['calculations/dpiit_startups.csv'] = rows_to_csv(
        ['state', 'startups_30_june_2026', 'population_2024_lakh (NCRB projection)', 'startups_per_lakh (mapped)'],
        [[s, n, pop_su[s], r_su[s]] for s, n in sorted(su['states'].items())])
    mr = load('data/srs/marriage-age-2023.json')
    check_equal('srs_marriage_age', {s: d['total'][3] for s, d in mr['states'].items()}, by['srs_marriage_age']['values'])
    files['calculations/srs_marriage_age.csv'] = rows_to_csv(
        ['state', 'mean_age_all_2023 (mapped)', 'below_18', '18_20', '21_plus', 'rural_all_ages', 'urban_all_ages'],
        [[s, d['total'][3], d['total'][0], d['total'][1], d['total'][2], '' if d['rural'][3] is None else d['rural'][3], '' if d['urban'][3] is None else d['urban'][3]]
         for s, d in sorted(mr['states'].items())])
    cg = load('data/cgwb/assessment-units-2025.json')
    import build_cgwb_units_indicator as bcg
    check_equal('cgwb_oe_share', bcg.share(cg), by['cgwb_oe_share']['values'])
    files['calculations/cgwb_units.csv'] = rows_to_csv(
        ['state', 'assessed', 'safe', 'semi_critical', 'critical', 'over_exploited', 'saline', 'over_exploited_pct (mapped)'],
        [[s, d['assessed'], d['safe'], d['semi_critical'], d['critical'], d['over_exploited'], d['saline'], bcg.share(cg)[s]] for s, d in sorted(cg['states'].items())])
    rn = load('data/cgwb/rainfall-2024.json')
    check_equal('rain_2024', {s: d['rain_2024'] for s, d in rn['states'].items()}, by['rain_2024']['values'])
    files['calculations/rainfall_2024.csv'] = rows_to_csv(
        ['state', 'rain_2024_mm (mapped)', 'normal_mm', 'departure_pct'],
        [[s, d['rain_2024'], d['normal'], round((d['rain_2024'] - d['normal']) / d['normal'] * 100, 1)] for s, d in sorted(rn['states'].items())])
    ud = load('data/msme/udyam-registrations-2025-11.json')
    import build_udyam_indicator as bu
    r_ud, _ = bu.rates(ud)
    check_equal('udyam_per_lakh', r_ud, by['udyam_per_lakh']['values'])
    files['calculations/udyam_msme.csv'] = rows_to_csv(
        ['state'] + ['registered_' + y for y in ud['years']] + ['total', 'registrations_per_lakh (mapped)'],
        [[s] + v + [sum(v), r_ud[s]] for s, v in sorted(ud['states'].items())])
    mg = load('data/mord/mgnrega-2024-25.json')
    import build_mord_indicators as bm
    w_mg, h_mg = bm.mgnrega(mg)
    check_equal('mgnrega_women_pct', w_mg, by['mgnrega_women_pct']['values'])
    check_equal('mgnrega_100_days_pct', h_mg, by['mgnrega_100_days_pct']['values'])
    files['calculations/mgnrega_2024_25.csv'] = rows_to_csv(
        ['state', 'persondays', 'women_pct (mapped)', 'households_100_days_pct (mapped)', 'sc_pct', 'st_pct'],
        [[s, d['persondays'], d['women_pct'], d['hh_100_days_pct'], d['sc_pct'], d['st_pct']] for s, d in sorted(mg['states'].items()) if s in w_mg])
    sh = load('data/mord/nrlm-shgs-2026.json')
    r_sh, _ = bm.shg_rates(sh)
    check_equal('nrlm_shg_per_lakh', r_sh, by['nrlm_shg_per_lakh']['values'])
    files['calculations/nrlm_shgs.csv'] = rows_to_csv(
        ['state', 'women_shgs', 'shgs_per_lakh_people (mapped)'], [[s, n, r_sh[s]] for s, n in sorted(sh['states'].items())])
    pw = load('data/power/supply-hours-2022.json')
    import build_power_hours_indicator as bp
    check_equal('power_hours_rural', bp.hours(pw), by['power_hours_rural']['values'])
    files['calculations/power_hours.csv'] = rows_to_csv(
        ['state'] + ['rural_' + y for y in pw['states']['Bihar']] + ['urban_2021-22'],
        [[s] + [d[y]['rural'] for y in d] + [d['2021-22']['urban']] for s, d in sorted(pw['states'].items())])
    jj = load('data/jjm/tap-connections-2026-07.json')
    import build_water_waste_indicators as bw
    check_equal('jjm_tap_pct', bw.tap(jj), by['jjm_tap_pct']['values'])
    files['calculations/jjm_tap.csv'] = rows_to_csv(
        ['state', 'rural_households_lakh', 'households_with_tap_lakh', 'tap_pct (mapped, as printed)'],
        [[s, d['rural_hh_lakh'], d['tap_hh_lakh'], d['tap_pct']] for s, d in sorted(jj['states'].items())])
    ws = load('data/cpcb/solid-waste-2023-24.json')
    w_pc, _ = bw.waste(ws)
    check_equal('cpcb_waste_pc', w_pc, by['cpcb_waste_pc']['values'])
    files['calculations/cpcb_waste.csv'] = rows_to_csv(
        ['state', 'generated_tpd', 'collected_tpd', 'treated_tpd', 'grams_per_person_per_day (mapped)'],
        [[s, d['generated'], d['collected'], d['treated'], w_pc[s]] for s, d in sorted(ws['states'].items())])
    bm = load('data/mospi/bmw-2024.json')
    import build_bmw_indicators as bb
    bmr = bb.rows(bm)
    bpop = {s: v['population_lakh'] for s, v in load('data/ncrb/crime-in-india-2024-other.json')['states'].items()}
    check_equal('bmw_pc', {s: round(v['generated'] * 1000 / (bpop[s] * 1e5), 2) for s, v in bmr.items()}, by['bmw_pc']['values'])
    check_equal('bmw_treated_pct', {s: round(v['treated'] / v['generated'] * 100, 1) for s, v in bmr.items()}, by['bmw_treated_pct']['values'])
    files['calculations/bio_medical_waste.csv'] = rows_to_csv(
        ['state', 'generated_kg_per_day', 'treated_and_disposed_kg_per_day', 'population_lakh_2024_projection (NCRB Table 2A.1)', 'grams_per_person_per_day (mapped)', 'treated_pct (mapped)'],
        [[s, v['generated'], v['treated'], bpop[s], round(v['generated'] * 1000 / (bpop[s] * 1e5), 2), round(v['treated'] / v['generated'] * 100, 1)] for s, v in sorted(bmr.items())])
    dl = load('data/loksabha/delimitation-132nd.json')
    import build_delimitation_indicators as bd
    pps, _ = bd.people_per_seat(dl)
    check_equal('ls_seats_bill', {k: v['bill'] for k, v in dl['states'].items()}, by['ls_seats_bill']['values'])
    check_equal('ls_seats_gap', {k: v['gap'] for k, v in dl['states'].items()}, by['ls_seats_gap']['values'])
    check_equal('ls_people_per_seat', pps, by['ls_people_per_seat']['values'])
    files['calculations/lok_sabha_seats.csv'] = rows_to_csv(
        ['state', 'current_seats', 'seats_under_bill (mapped)', 'seats_2027_projection_unscaled', 'seats_2027_projection_scaled_to_824', 'bill_minus_scaled (mapped)', 'lakh_people_per_current_seat (mapped)'],
        [[s, d['current'], d['bill'], d['proj_2027'], d['scaled_824'], d['gap'], pps[s]] for s, d in sorted(dl['states'].items())])
    return files
