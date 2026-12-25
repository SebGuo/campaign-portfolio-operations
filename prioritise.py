"""Compare feasible launch portfolios under lean cover using the example briefs."""
from itertools import combinations
import csv
from planner import ROOT, SCENARIOS, briefs, optimise, stages
from collections import Counter


def options(rows, limits):
    flexible = [r['code'] for r in rows if r['requested'] != r['latest']]
    for size in range(len(flexible)+1):
        for deferred in combinations(flexible, size):
            chosen = [r for r in rows if r['code'] not in deferred]
            if any(r['requires'] in deferred for r in chosen):
                continue
            plan = optimise(chosen, limits)
            if plan is None:
                continue
            load = Counter()
            for r in chosen:
                day = plan[r['code']]
                assert r['requested'] <= day <= r['latest']
                assert not r['requires'] or plan[r['requires']] < day
                for _, t, team, hours in stages(r, day):
                    load[team,t] += hours
            for team, limit in zip(('Design','QA','Ops'), limits, strict=True):
                assert max(h for (name,t),h in load.items() if name == team) <= limit
            yield dict(defer=' '.join(deferred), launches=len(chosen),
                       retained_points=sum(r['priority'] for r in chosen),
                       delay_points=sum((plan[r['code']]-r['requested'])*r['priority'] for r in chosen),
                       budget_pending_usd=sum(r['budget'] for r in rows if r['code'] in deferred),
                       days=' '.join(f'{k}={v}' for k,v in plan.items()))


if __name__ == '__main__':
    plans = sorted(options(briefs(), SCENARIOS['Lean team']),
                   key=lambda r: (-r['retained_points'], -r['launches'], r['delay_points'], r['defer']))
    if not plans:
        raise SystemExit('No feasible portfolio. Revisit fixed commitments.')
    with (ROOT/'results/lean_options.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=plans[0])
        writer.writeheader()
        writer.writerows(plans)
