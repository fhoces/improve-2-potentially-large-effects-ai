"""Numbers printed in the report (pages 6, 7, 9, 11, 15). The bars of its charts are measured by read_figures.py, not kept here."""
GROUPS = {'43': 46, '23': 44, '17': 37, '19': 36, '13': 35, '21': 33, '11': 32, '41': 31, '15': 29, '45': 28, '33': 28, '29': 28,
          '25': 27, '31': 26, '27': 26, '39': 19, '35': 12, '53': 11, '51': 9, '47': 6, '49': 4, '37': 1}      # Exhibit 5
SCEN7 = {'L2': 14, 'L3': 20, 'L4': 25, 'L5': 26, 'L6': 27, 'robotics': 35}                                    # Exhibit 7
SPLIT = {'displaced': 7, 'complemented': 63, 'unaffected': 30}                                                # page 9
STUDIES = {'median': 2.6, 'average': 3.1}                                                                     # Exhibit 9
# Exhibit 13: the printed label of the net boost for each scenario, in points a year. The three bars of each scenario are
# not printed. They are measured from the report's PDF by read_figures.py, which writes out/exhibit13_bars.csv.
PRINTED13 = {'Much less powerful AI': .3, 'Slower adoption, 30 years': .5, 'Slower adoption, 20 years': .7, 'Slightly less powerful AI': .8,
             'No labor displacement': 1.3, 'Baseline': 1.5, 'Slightly more powerful AI': 2.4, 'More labor displacement': 2.4,
             'Much more powerful AI': 2.9}

def load_ex13(out):
    """scenario -> (displacement, non-displaced, reemployment, printed label); the bars come from <out>/exhibit13_bars.csv"""
    import csv
    try:
        b = {r['scenario']: r for r in csv.DictReader(open(f'{out}/exhibit13_bars.csv'))}
    except FileNotFoundError:
        raise SystemExit(f'{out}/exhibit13_bars.csv is missing: run read_figures.py first. It needs the report PDF (see inputs/SOURCES.tsv).')
    return {k: (*[float(b[k.removesuffix(' AI')][c]) for c in ('displacement', 'non_displaced', 'reemployment')], v) for k, v in PRINTED13.items()}
EXPOSED = ['Getting Information', 'Monitoring Processes, Materials, or Surroundings', 'Identifying Objects, Actions, and Events',
           'Estimating the Quantifiable Characteristics of Products, Events, or Information', 'Processing Information',
           'Evaluating Information to Determine Compliance with Standards', 'Analyzing Data or Information',
           'Updating and Using Relevant Knowledge', 'Scheduling Work and Activities', 'Organizing, Planning, and Prioritizing Work',
           'Documenting/Recording Information', 'Interpreting the Meaning of Information for Others',
           'Performing Administrative Activities']                                                            # page 17
