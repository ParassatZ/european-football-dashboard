# European football dashboard (Power BI)

Does playing at home still matter? A three-page Power BI report on 17,937 matches from the Premier League, La Liga, Bundesliga, Serie A and Ligue 1, seasons 2016/17 to 2025/26.

**Tools:** Power BI (DAX, Power Query, star schema), Python (pandas)

![Points per match at home and away](docs/home_advantage.png)

*The chart above is drawn in Python from the same data as the report.*

## Main findings

1. **Home advantage shrank by two thirds without fans.** Before 2019/20, teams took 0.51 more points per match at home than away. In 2020/21, when stadiums were mostly empty, the gap was 0.16.
2. **It has not fully come back.** Since 2021/22 the gap is 0.37 points.
3. **Referees may be part of the story.** 2020/21 is the only one of the ten seasons in which home teams were given more fouls than away teams (12.70 against 12.53 per match). The usual gap in yellow cards also almost disappeared (1.90 against 1.96).
4. **Leagues differ.** In 2020/21 the advantage vanished in the Premier League (-0.07) and Ligue 1 (-0.01), but stayed at 0.36 in La Liga.

These are averages, not proof of cause. The 2020/21 season also had a compressed calendar.

## Report pages

| Page | What it answers |
| --- | --- |
| Overview | How many goals and home wins, by season and league? |
| Home advantage | How did home advantage, results, fouls and cards change when fans left and returned? |
| Teams | League table, home and away form, shot conversion |

## Data model

A star schema with one fact table and two dimensions:

```
Teams (161)  1 ──── * Results (35,874) * ──── 1  Seasons (10)
```

`Results` has **two rows per match**, one for each team. Points, goals and cards then need one simple measure instead of separate home and away formulas. The price is that matches must be counted with `DISTINCTCOUNT`.

There are 26 DAX measures, for example:

```dax
Home Advantage = [Home Points per Match] - [Away Points per Match]

Home Advantage Change =
VAR CurrentSeason = SELECTEDVALUE(Seasons[Season Order])
VAR PreviousAdvantage =
    CALCULATE(
        [Home Advantage],
        REMOVEFILTERS(Seasons),
        Seasons[Season Order] = CurrentSeason - 1
    )
RETURN
    IF(NOT ISBLANK(PreviousAdvantage), [Home Advantage] - PreviousAdvantage)
```

## Open the report

1. Download the repository and open `powerbi/EuropeanFootball.pbip` in Power BI Desktop (Windows).
2. Select **Refresh**. If asked how to connect, choose **Anonymous**: the data is read from this repository.

With no filters, the Overview page should show 17,937 matches, 2.79 goals per match, 44.0% home wins and a home advantage of 0.39.

## Files

| Path | Contents |
| --- | --- |
| `powerbi/` | Power BI project: model, measures and report as text files |
| `src/prepare_data.py` | Checks the source files and builds the three tables |
| `src/make_chart.py` | Draws the chart in this README |
| `data/` | Prepared tables and the original season files |

## Limits

- Tables show points won on the pitch. Official point deductions are not included, and ties are broken by goal difference in every league, so some positions differ from official ones.
- Ligue 1 stopped early in 2019/20 (279 matches). It has had 18 teams since 2023/24.
- Two matches have no shot, foul or card data. They count for results only.
- "Mostly empty" describes the 2020/21 season as a whole. Attendance for single matches is not in the data.

## Source and license

Match data: [datasets/football-datasets](https://github.com/datasets/football-datasets), originally from [football-data.co.uk](https://www.football-data.co.uk/), under the Public Domain Dedication and License (PDDL).

**Author:** Parassat Zhumabayev · [GitHub](https://github.com/ParassatZ) · [LinkedIn](https://www.linkedin.com/in/parassat-zhumabayev-4209992b1/)
