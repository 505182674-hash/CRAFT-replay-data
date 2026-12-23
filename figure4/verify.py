"""Recompute source-contrast points from exact per-task counts in this figure's bundle."""
import csv
import json
from fractions import Fraction
from pathlib import Path
from statistics import mean


base = Path(__file__).resolve().parent
names = dict(smallnorb='smallNORB', openloris='OpenLORIS', core50='CORe50-NI', eth80='ETH-80')
schema = {'smallnorb': ([0,3,4,5,6],18,1), 'openloris': ([0,3,4,5,6],12,1),
          'core50': ([53117,53118,53119,53120,53121],8,2), 'eth80': ([17,18,19,20,21],4,5)}


def points():
    data = json.loads((base/'counts.json').read_text())
    assert len(data)==90
    for ds,(seeds,tasks,folds) in schema.items():
        for initialization, seed in enumerate(seeds,1):
            for j in range(tasks-1):
                delta = []
                for f in range(folds):
                    pair = [data[f'{ds}_s{seed}_f{f}/{arm}'] for arm in ('independent','correct')]
                    a,b=pair
                    assert a['eval_sizes']==b['eval_sizes'] and a['correct'][0]==b['correct'][0]
                    n = a['eval_sizes'][j]
                    margins = []
                    for r in pair:
                        final = r['correct'][-1][j]
                        peak = max(stage[j] for stage in r['correct'][j:])
                        margins.append((Fraction(100*final,n),Fraction(100*(peak-final),n)))
                    i,m=margins
                    delta.append((i[0]-m[0],m[1]-i[1]))
                x,y=map(mean,zip(*delta))
                yield dict(dataset=ds,initialization=initialization,seed=seed,earlier_task=j+1,
                           final_accuracy_gain_pp=float(x),forgetting_reduction_pp=float(y),
                           both_improve=int(x>0 and y>0),both_lose=int(x<0 and y<0))



if __name__ == '__main__':
    rows = list(points())
    with (base / 'points.csv').open(newline='', encoding='utf8') as f:
        observed = list(csv.DictReader(f))
    assert len(observed) == len(rows) == 190
    for actual, stored in zip(rows, observed):
        assert all(stored[key] == str(v) for key, v in actual.items())
    assert all(r['final_accuracy_gain_pp'] == r['forgetting_reduction_pp'] == 0
               for r in rows if r['dataset'] == 'eth80')
    print('Verified 190 task and seed comparisons, including all 15 ETH-80 ties.')
