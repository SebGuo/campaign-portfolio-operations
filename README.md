[Sebastian Guo](https://github.com/SebGuo) &nbsp; / &nbsp; **M05** &nbsp; / &nbsp; Project delivery &nbsp; / &nbsp; [Case study](https://sebguo.github.io/cases/m05/) · [Portfolio](https://sebguo.github.io/)

# Campaign Portfolio Operations

**[Interactive Gantt chart ↗](https://sebguo.github.io/campaign-portfolio-operations/)** · [Launch playbook](PLAYBOOK.md) · [Briefs](campaigns.csv) · [SQL audit](sql/audit.sql) · [Schedule](results/schedule.csv)

[![Revised launch calendar and capacity by team](dashboard-preview.jpg)](https://sebguo.github.io/campaign-portfolio-operations/)

**At MEXC** I coordinated 30 colleagues across seven departments on 30+ token listings and tracked ten campaigns across four workstreams. The public planner uses example briefs and staffing levels.

**Ten campaigns share three teams. Which dates should move?** The requested plan exceeds daily capacity by 12 hours across five team-days. With standard cover, moving three launches removes every conflict while protecting all three fixed dates.

| Campaign | Request → revision | Decision |
|---|---|---|
| Mobile access | Day 3 → 5 | Protect the fixed welcome series. Day 4 already has two launches. |
| First trade clinic | Day 7 → 9 | Free design, testing and operations time for the referral campaign. |
| Token education | Day 7 → 8 | Share a launch day with the partner session within all three team limits. |

## From a calendar to a decision

I maintained a UK campaign calendar spanning four workstreams, coordinated creative requests and updated campaign rules and tracking links. I used that experience to design this planning exercise. The ten briefs, launch windows, hours, priorities, budgets and outcomes here are illustrative. No employer schedule, partner contact or delivery record is reproduced.

The calendar separates **when customers see an offer** from **when teams do the launch work**. A month of overlapping offers may be manageable until three teams need to prepare several releases on the same day.

| Scenario | Design / QA / Ops hours per day | Requested overload | Revised outcome |
|---|---|---:|---|
| Standard | 6 / 4 / 5 | 12 h | Move 3 launches, 8 weighted points |
| Extra cover | 8 / 6 / 6 | 5 h | Move 1 launch, 1 weighted point |
| Lean team | 5 / 3 / 4 | 20 h | No feasible schedule within the agreed windows |

**Recommendation.** Use standard cover unless the value of avoiding seven delay points justifies extra staff. The $9,500 campaign allocation stays constant and excludes staffing costs. Under lean cover, five campaigns need to launch by day 6. Each needs at least three design hours. With five hours per day, only four can fit on design days 1–4. Escalate deadlines before promising placements.

## Which launch can wait?

With lean staffing, keeping all ten deadlines is infeasible. The [independent extension](prioritise.py) compares [46 feasible subsets](results/lean_options.csv), one minimum-delay schedule per subset. It protects the three fixed dates and excludes any campaign whose prerequisite is deferred. Deferral moves work outside this horizon.

| Defer one campaign | Priority retained | Weighted delay | Allocation pending |
|---|---:|---:|---:|
| First trade clinic | 21 of 22 | 24 | $700 |
| Mobile access | 20 of 22 | 10 | $1,100 |
| Token education | 20 of 22 | 21 | $600 |

**Defer the clinic** if retaining priority is paramount. If the team can give up one more priority point, deferring mobile access instead removes 14 weighted delay points. Confirm the impact on customers before moving that launch. The pending allocation remains earmarked until a new date is agreed. Cancellation would require a separate assessment of expected benefits and contractual costs.

Run `python prioritise.py` from the repository root. The extension maximises retained priority, then launch count, then minimises weighted delay. These are planning preferences, not estimates of revenue.

## Model and controls

- Each campaign requires design two working days before launch, quality assurance (QA) one day before and operations support on launch day. The live bar includes launch day. Ongoing moderation, holidays and individual availability are outside the model.
- A predecessor must launch strictly earlier. Equal requested and latest dates lock a release. In the original dashboard every campaign must run once. This is a scheduling problem with a fixed portfolio.
- [Python](planner.py) explores integer dates in dependency order. It drops a branch on a capacity breach or when its non-negative delay can no longer beat the best plan. It minimises the sum of **priority × days late**, then the number of moves. Remaining ties favour earlier days in input order.
- [SQLite](sql/audit.sql) independently checks team-day demand, stage timing, windows and dependencies. [Tests](test_planner.py) compare the search with complete enumeration across the supplied scenarios. No feasible plan is shown as a decision requiring escalation.
- The [playbook](PLAYBOOK.md) covers handoffs and release criteria. The related [reactivation study](https://github.com/SebGuo/customer-reactivation-analytics) asks how to judge a campaign after delivery.

## Run locally

Use Python 3.10+ with SQLite. No third-party packages are required.

```sh
python planner.py
python -m unittest -v
```

Open [docs/index.html](docs/index.html) with the adjacent stylesheet. Change the capacity selector and switch between requested and revised dates. The [CSV](results/schedule.csv) has one row per scenario and campaign. A blank revised date means the portfolio could not be scheduled. The dashboard is designed for the supplied ten briefs and 15-workday horizon.
