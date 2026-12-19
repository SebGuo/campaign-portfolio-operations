-- Independent audit of every scheduled stage. All limits are daily staff hours.
CREATE VIEW daily AS
SELECT day, team, hours AS capacity, coalesce(sum(work),0) AS demand,
       max(coalesce(sum(work),0)-hours,0) AS excess
FROM capacity LEFT JOIN stages USING(day,team)
GROUP BY day,team,hours;

CREATE VIEW breaches AS
SELECT 'capacity' AS issue, team || ' on day ' || day AS detail FROM daily WHERE excess > 0
UNION ALL
SELECT 'launch window', c.code FROM plan c WHERE launch NOT BETWEEN requested AND latest
UNION ALL
SELECT 'dependency', c.code FROM plan c LEFT JOIN plan parent ON c.requires = parent.code
 WHERE c.requires != '' AND (parent.code IS NULL OR parent.launch >= c.launch)
UNION ALL
SELECT 'stage timing', p.code FROM plan p LEFT JOIN stages s USING(code)
 GROUP BY p.code HAVING count(s.team) != 3 OR
 sum(CASE WHEN (s.team='Design' AND s.day=p.launch-2 AND s.work=p.creative)
            OR (s.team='QA' AND s.day=p.launch-1 AND s.work=p.qa)
            OR (s.team='Ops' AND s.day=p.launch AND s.work=p.ops) THEN 1 ELSE 0 END) != 3;
