# Betway Analytics

A dependency-free Python analytics engine for the Betway Premiership (South
Africa's top football division).

> **Note:** This repo ships with **illustrative sample data**, not real
> Betway Premiership statistics. See [Using real data](#using-real-data)
> below to plug in your own numbers.

## What it does

- **Player xG / xA model** — estimates Expected Goals and Expected Assists
  for every player from shot volume/quality and chance creation, with no
  external dependencies.
- **League table** — points, goal difference, and rolled-up team xG/xA.
- **Playstyle classification** — labels each team's style (possession vs.
  counter-attacking, press intensity, passing patience, dribble-heavy) from
  its underlying numbers.
- **Chemistry score** — a 0–100 heuristic combining squad continuity with
  how spread out goal contributions are across the squad.
- **Title-race simulation** — a Monte Carlo simulation (Poisson goal model)
  of the remaining fixtures, using each team's attack/defense strength
  relative to the league average. Re-runs automatically as results come in.
- **Signing recommendations** — flags each team's biggest statistical gap
  vs. the league average and suggests the type of player that would help.

## Requirements

Python 3.8+. No third-party packages — everything uses the standard
library (`dataclasses`, `csv`, `statistics`, `math`, `random`).

## Quick start

```bash
git clone https://github.com/<your-username>/betway_analytics.git
cd betway_analytics
python3 main.py
```

This runs the full demo on sample data: league table, player leaders,
playstyle & chemistry, a 5,000-run title-race simulation, signing
recommendations, and then shows everything updating live after simulating
one more gameweek of results.

## Project structure

```
betway_analytics/
├── main.py              # Demo entry point — run this
├── analytics_engine.py  # Core engine: Player, Team, League, simulation
├── sample_data.py       # Illustrative sample league (6 clubs)
├── data_io.py           # CSV loaders/writers for real data
└── README.md
```

## Using real data

Swap `sample_data.py` out for real numbers using the CSV helpers in
`data_io.py`:

```python
from analytics_engine import League
from data_io import load_players_csv, load_results_csv, write_players_template, write_results_template

# Generate starter templates
write_players_template("players.csv")
write_results_template("results.csv")

# ...fill in players.csv / results.csv with real stats, then:
league = League("Betway Premiership")
load_players_csv("players.csv", league)
load_results_csv("results.csv", league)
```

**`players.csv` columns:**
`name, position, team, minutes, last_season_goals, last_season_assists, shots, shots_on_target, key_passes, big_chances_created, dribbles_completed, tackles, interceptions, pass_accuracy, years_at_club, fixtures_remaining`

**`results.csv` columns:**
`team, goals_for, goals_against` — one row per match played so far.

Real stats can be sourced from the Betway Premiership site, FotMob,
WhoScored, or your own scouting spreadsheets.

## Updating as the season progresses

```python
league.teams["Kaizer Chiefs"].record_result(goals_for=3, goals_against=0)
```

Every call to `record_result` updates that team's table position, attack/
defense strength, and feeds directly into the next `simulate_title_race`
call — so the whole analysis stays current gameweek to gameweek.

## License

MIT — see [LICENSE](LICENSE).
