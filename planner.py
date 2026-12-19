"""Find a minimum weighted delay schedule over small integer launch windows."""
from collections import Counter
import csv
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
TEAMS = ("Design", "QA", "Ops")
SCENARIOS = {"Standard": (6, 4, 5), "Extra cover": (8, 6, 6), "Lean team": (5, 3, 4)}


def briefs():
    with (ROOT / "campaigns.csv").open() as source:
        rows = list(csv.DictReader(source))
    seen = set()
    for r in rows:
        for field in ("requested", "latest", "live", "creative", "qa", "ops", "budget", "priority"):
            r[field] = int(r[field])
        if r["code"] in seen or (r["requires"] and r["requires"] not in seen):
            raise ValueError("Provide unique codes in dependency order")
        if not (3 <= r["requested"] <= r["latest"] and r["live"] > 0 and r["priority"] > 0):
            raise ValueError("Invalid launch window, duration or priority")
        seen.add(r["code"])
    return rows


def stages(row, day):
    return [(row["code"], day-2, "Design", row["creative"]),
            (row["code"], day-1, "QA", row["qa"]),
            (row["code"], day, "Ops", row["ops"])]


def optimise(rows, limits):
    cap = dict(zip(TEAMS, limits, strict=True))
    load = Counter()
    plan, best, optimum = {}, None, None
    def visit(i, delay, moves):
        nonlocal best, optimum
        if optimum is not None and (delay, moves) >= optimum:
            return
        if i == len(rows):
            optimum, best = (delay, moves), plan.copy()
            return
        r = rows[i]
        start = max(r["requested"], 1 + plan.get(r["requires"], 0))
        for d in range(start, r["latest"] + 1):
            tasks = stages(r, d)
            if any(load[t, day] + hours > cap[t] for _, day, t, hours in tasks):
                continue
            plan[r["code"]] = d
            for _, day, t, hours in tasks:
                load[t, day] += hours
            shift = d - r["requested"]
            visit(i+1, delay + shift*r["priority"], moves + int(shift > 0))
            for _, day, t, hours in tasks:
                load[t, day] -= hours
            del plan[r["code"]]
    visit(0, 0, 0)
    return best


def audit(rows, plan, limits):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
      CREATE TABLE plan(code TEXT PRIMARY KEY, launch INT, requested INT, latest INT,
                        requires TEXT, creative INT, qa INT, ops INT);
      CREATE TABLE stages(code TEXT, day INT, team TEXT, work INT, PRIMARY KEY(code,team));
      CREATE TABLE capacity(day INT, team TEXT, hours INT, PRIMARY KEY(day,team));
    """)
    for r in rows:
        day = plan[r["code"]]
        db.execute("INSERT INTO plan VALUES(?,?,?,?,?,?,?,?)",
                   (r["code"], day, r["requested"], r["latest"], r["requires"],
                    r["creative"], r["qa"], r["ops"]))
        db.executemany("INSERT INTO stages VALUES(?,?,?,?)", stages(r, day))
    horizon = max(r["latest"] + r["live"] - 1 for r in rows)
    db.executemany("INSERT INTO capacity VALUES(?,?,?)",
                   [(day, team, limit) for day in range(1, horizon+1)
                    for team, limit in zip(TEAMS, limits, strict=True)])
    db.executescript((ROOT / "sql/audit.sql").read_text())
    daily = [dict(x) for x in db.execute("SELECT * FROM daily ORDER BY team,day")]
    breaches = [dict(x) for x in db.execute("SELECT * FROM breaches")]
    db.close()
    return dict(plan=plan, daily=daily, breaches=breaches,
                excess=sum(x["excess"] for x in daily),
                moves=sum(plan[r["code"]] != r["requested"] for r in rows),
                delay=sum((plan[r["code"]] - r["requested"])*r["priority"] for r in rows))


def calculate():
    rows = briefs()
    baseline = {r["code"]: r["requested"] for r in rows}
    data = dict(rows=rows, scenarios={})
    for name, limits in SCENARIOS.items():
        new = optimise(rows, limits)
        revised = audit(rows, new, limits) if new else None
        if revised and revised["breaches"]:
            raise ValueError(revised["breaches"])
        data["scenarios"][name] = dict(limits=limits, baseline=audit(rows, baseline, limits), revised=revised)
    return data


def build():
    data = calculate()
    with (ROOT / "results/schedule.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["scenario", "campaign", "requested", "launch", "latest", "shift", "priority", "budget_usd"])
        for name, scenario in data["scenarios"].items():
            for r in data["rows"]:
                day = scenario["revised"]["plan"][r["code"]] if scenario["revised"] else None
                w.writerow([name, r["campaign"], r["requested"], day, r["latest"],
                            day-r["requested"] if day else None, r["priority"], r["budget"]])
    (ROOT / "docs/schedule.csv").write_bytes((ROOT / "results/schedule.csv").read_bytes())
    template = (ROOT / "dashboard.html").read_text()
    (ROOT / "docs/index.html").write_text(template.replace("/*DATA*/{}", json.dumps(data)))


if __name__ == "__main__":
    build()
