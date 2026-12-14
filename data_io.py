"""
betway_analytics/data_io.py
============================
CSV in/out helpers. Use these to replace sample_data.py with real numbers.
players_template.csv columns:
    name,position,team,minutes,last_season_goals,last_season_assists,
    shots,shots_on_target,key_passes,big_chances_created,
    dribbles_completed,tackles,interceptions,pass_accuracy,years_at_club
results_template.csv columns:
    team,goals_for,goals_against   (one row per match played so far)
"""
import csv
from analytics_engine import Player, Team, League
def load_players_csv(path: str, league: League):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            team_name = row["team"]
            if team_name not in league.teams:
                league.add_team(Team(name=team_name, fixtures_remaining=int(row.get("fixtures_remaining", 0) or 0)))
            player = Player(
                name=row["name"],
                position=row["position"],
                team=team_name,
                minutes=int(row.get("minutes", 0) or 0),
                last_season_goals=int(row.get("last_season_goals", 0) or 0),
                last_season_assists=int(row.get("last_season_assists", 0) or 0),
                shots=int(row.get("shots", 0) or 0),
                shots_on_target=int(row.get("shots_on_target", 0) or 0),
                key_passes=int(row.get("key_passes", 0) or 0),
                big_chances_created=int(row.get("big_chances_created", 0) or 0),
                dribbles_completed=float(row.get("dribbles_completed", 0) or 0),
                tackles=int(row.get("tackles", 0) or 0),
                interceptions=int(row.get("interceptions", 0) or 0),
                pass_accuracy=float(row.get("pass_accuracy", 75) or 75),
                years_at_club=float(row.get("years_at_club", 1) or 1),
            )
            league.teams[team_name].add_player(player)
def load_results_csv(path: str, league: League):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            team_name = row["team"]
            if team_name in league.teams:
                league.teams[team_name].record_result(int(row["goals_for"]), int(row["goals_against"]))
def write_players_template(path: str):
    header = [
        "name", "position", "team", "minutes", "last_season_goals", "last_season_assists",
        "shots", "shots_on_target", "key_passes", "big_chances_created",
        "dribbles_completed", "tackles", "interceptions", "pass_accuracy", "years_at_club",
        "fixtures_remaining",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerow([
            "Example Player", "FW", "Example FC", 1800, 10, 4,
            45, 20, 15, 6, 2.1, 8, 4, 78, 2.0, 14,
        ])
def write_results_template(path: str):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["team", "goals_for", "goals_against"])
        writer.writerow(["Example FC", 2, 1])
