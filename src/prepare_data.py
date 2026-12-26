"""Turn 50 season files into the three tables used by the Power BI model.

Run from the repository root:  python src/prepare_data.py

Input : one row per match        (data/raw/<league>/season-XXXX.csv)
Output: one row per team per match (data/results.csv) + two dimension tables
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

LEAGUES = {
    "premier-league": ("Premier League", "England"),
    "la-liga": ("La Liga", "Spain"),
    "bundesliga": ("Bundesliga", "Germany"),
    "serie-a": ("Serie A", "Italy"),
    "ligue-1": ("Ligue 1", "France"),
}
# Season groups for the "before / empty stadiums / after" comparison
def period(season: str) -> tuple[str, int]:
    if season < "2019/20":
        return "2016-2019: full stadiums", 1
    if season == "2019/20":
        return "2019/20: finished without fans", 2
    if season == "2020/21":
        return "2020/21: mostly empty stadiums", 3
    return "2021-2026: fans are back", 4


# source column pairs: (home, away) -> name in the output
STATS = {
    "Goals": ("FTHG", "FTAG"), "Shots": ("HS", "AS"), "Shots on Target": ("HST", "AST"),
    "Corners": ("HC", "AC"), "Fouls": ("HF", "AF"),
    "Yellow Cards": ("HY", "AY"), "Red Cards": ("HR", "AR"),
}


def load_matches() -> pd.DataFrame:
    frames = []
    for folder, (league, _) in LEAGUES.items():
        for path in sorted((DATA / "raw" / folder).glob("season-*.csv")):
            code = path.stem[-4:]                       # 'season-2021' -> '2021' = 2020/21
            season = f"20{code[:2]}/{code[2:]}"
            frames.append(pd.read_csv(path).assign(League=league, Season=season))
    matches = pd.concat(frames, ignore_index=True)
    matches = matches.sort_values(["Date", "League", "HomeTeam"]).reset_index(drop=True)
    matches["Match ID"] = matches.index + 1
    return matches


def check(matches: pd.DataFrame) -> None:
    """Stop if the source breaks an assumption the dashboard relies on."""
    assert not matches.duplicated(["Season", "League", "HomeTeam", "AwayTeam"]).any(), "duplicate match"
    assert matches[["FTHG", "FTAG"]].notna().all().all(), "match without a score"
    team_leagues = matches.groupby("HomeTeam")["League"].nunique()
    assert (team_leagues == 1).all(), "a team appears in two leagues"


def one_side(matches: pd.DataFrame, venue: str) -> pd.DataFrame:
    """The same match seen by the home team or by the away team."""
    own, other = (0, 1) if venue == "Home" else (1, 0)
    teams = ["HomeTeam", "AwayTeam"]
    out = pd.DataFrame({
        "Match ID": matches["Match ID"],
        "Date": matches["Date"],
        "Season": matches["Season"],
        "Team": matches[teams[own]],
        "Opponent": matches[teams[other]],
        "Venue": venue,
        "Goals For": matches[STATS["Goals"][own]],
        "Goals Against": matches[STATS["Goals"][other]],
    })
    for name, pair in STATS.items():
        if name != "Goals":
            out[name] = matches[pair[own]].astype("Int64")   # keeps blanks as blanks
    diff = out["Goals For"] - out["Goals Against"]
    out.insert(6, "Result", diff.map(lambda d: "W" if d > 0 else "L" if d < 0 else "D"))
    out.insert(7, "Points", out["Result"].map({"W": 3, "D": 1, "L": 0}))
    return out


def main() -> None:
    matches = load_matches()
    check(matches)

    results = pd.concat([one_side(matches, "Home"), one_side(matches, "Away")])
    results = results.sort_values(["Match ID", "Venue"], ascending=[True, False])

    country = dict(LEAGUES.values())
    teams = (matches[["HomeTeam", "League"]].drop_duplicates()
             .rename(columns={"HomeTeam": "Team"}).sort_values("Team"))
    teams["Country"] = teams["League"].map(country)

    seasons = pd.DataFrame({"Season": sorted(matches["Season"].unique())})
    seasons["Season Order"] = range(1, len(seasons) + 1)
    seasons["Period"] = [period(x)[0] for x in seasons["Season"]]
    seasons["Period Order"] = [period(x)[1] for x in seasons["Season"]]

    results.to_csv(DATA / "results.csv", index=False)
    teams.to_csv(DATA / "teams.csv", index=False)
    seasons.to_csv(DATA / "seasons.csv", index=False)

    print(f"{len(matches):,} matches -> {len(results):,} rows, {len(teams)} teams, {len(seasons)} seasons")
    print(f"Matches without full statistics: {matches['HS'].isna().sum()}")


if __name__ == "__main__":
    main()
