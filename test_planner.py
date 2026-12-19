from itertools import product
from unittest import TestCase
from planner import SCENARIOS, optimise, audit, briefs, calculate


class ScheduleTest(TestCase):
    def test_baseline_and_solution(self):
        data = calculate()["scenarios"]
        std = data["Standard"]
        self.assertEqual((std["baseline"]["excess"], std["revised"]["excess"]), (12, 0))
        self.assertEqual((std["revised"]["moves"], std["revised"]["delay"]), (3, 8))
        self.assertEqual(data["Extra cover"]["revised"]["moves"], 1)
        self.assertIsNone(data["Lean team"]["revised"])

    def test_independent_minimum(self):
        rows = briefs()
        windows = [range(r["requested"], r["latest"]+1) for r in rows]
        for caps in SCENARIOS.values():
            feasible = []
            for dates in product(*windows):
                mapping = dict(zip([r["code"] for r in rows], dates))
                if any(mapping.get(r["requires"], 0) >= day for r, day in zip(rows, dates)):
                    continue
                totals = {}
                for r, day in zip(rows, dates):
                    hours = (r["creative"], r["qa"], r["ops"])
                    totals[day] = tuple(x+y for x, y in zip(totals.get(day, (0,0,0)), hours))
                if all(all(x<=y for x,y in zip(t,caps)) for t in totals.values()):
                    shifts = [day-r["requested"] for day, r in zip(dates, rows)]
                    feasible.append((sum(x*r["priority"] for x,r in zip(shifts, rows)),
                                     sum(x>0 for x in shifts), dates))
            result = optimise(rows, caps)
            if feasible:
                self.assertEqual(tuple(result.values()), min(feasible)[2])
            else:
                self.assertIsNone(result)

    def test_sql_rejects_bad_dates(self):
        rows = briefs()
        plan = {r["code"]:r["requested"] for r in rows}
        plan["D"] = plan["A"]
        issues = audit(rows,plan,SCENARIOS["Standard"])["breaches"]
        self.assertTrue({"dependency", "launch window"} <= {x["issue"] for x in issues})

    def test_insufficient_cover(self):
        self.assertIsNone(optimise(briefs(), (0, 0, 0)))
