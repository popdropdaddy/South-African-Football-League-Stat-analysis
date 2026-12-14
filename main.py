"""
betway_analytics/main.py
=========================
Run this to see the whole engine work end-to-end on the sample data:
    python3 main.py
It prints:
  - League table (points, GD, xG, xA)
  - Top scorers/creators (last season G/A vs. this season xG/xA)
  - Team playstyle + chemistry
  - Title-race probabilities (Monte Carlo, re-runs as results come in)
  - Recommended signing focus per team
"""
from analytics_engine import League
from sample_data import build_sample_league
def print_header(text: str):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)
def print_league_table(league: League):
    print_header("LEAGUE TABLE")
    print(f"{'Team':22}{'P':>3}{'W':>3}{'D':>3}{'L':>3}{'GF':>4}{'GA':>4}{'GD':>4}{'Pts':>5}{'xG':>7}{'xA':>7}")
    for t in league.table():
        print(f"{t.name:22}{t.matches_played:>3}{t.wins:>3}{t.draws:>3}{t.losses:>3}"
              f"{t.goals_for:>4}{t.goals_against:>4}{t.goal_difference:>4}{t.points:>5}"
              f"{t.team_xg():>7}{t.team_xa():>7}")
def print_player_leaders(league: League, top_n: int = 5):
    print_header("PLAYER STATS — LAST SEASON G/A vs THIS SEASON xG/xA")
    all_players = [p for t in league.teams.values() for p in t.players]
    print("\nTop scorers (last season) vs this season xG:")
    for p in sorted(all_players, key=lambda p: p.last_season_goals, reverse=True)[:top_n]:
        print(f"  {p.name:16}({p.team:20}) LS Goals: {p.last_season_goals:>2}   This-season xG: {p.xg():>5}")
    print("\nTop creators (last season) vs this season xA:")
    for p in sorted(all_players, key=lambda p: p.last_season_assists, reverse=True)[:top_n]:
        print(f"  {p.name:16}({p.team:20}) LS Assists: {p.last_season_assists:>2}  This-season xA: {p.xa():>5}")
def print_style_and_chemistry(league: League):
    print_header("TEAM PLAYSTYLE & CHEMISTRY")
    for t in league.table():
        print(f"\n{t.name}")
        print(f"  Style:     {t.playstyle()}")
        print(f"  Chemistry: {t.chemistry_score()} / 100")
def print_title_race(league: League, n_sim: int = 5000):
    print_header(f"TITLE RACE — Monte Carlo simulation ({n_sim:,} runs of the remaining fixtures)")
    probs = league.simulate_title_race(n_sim=n_sim)
    for name, pct in probs.items():
        bar = "#" * int(pct / 2)
        print(f"  {name:22}{pct:>5.1f}%  {bar}")
def print_signing_recommendations(league: League):
    print_header("RECOMMENDED SIGNING FOCUS (biggest gap vs. league average)")
    from analytics_engine import recommend_signings
    for t in league.table():
        weakness, ideas = recommend_signings(t, league)
        print(f"\n{t.name} — biggest gap: {weakness}")
        for idea in ideas:
            print(f"   • {idea}")
def run_demo():
    league = build_sample_league()
    print("NOTE: this run uses ILLUSTRATIVE SAMPLE DATA, not real Betway")
    print("Premiership statistics — see sample_data.py / data_io.py to plug")
    print("in real numbers.")
    print_league_table(league)
    print_player_leaders(league)
    print_style_and_chemistry(league)
    print_title_race(league)
    print_signing_recommendations(league)
    # --- demonstrate that everything adjusts as the season progresses ---
    print_header("SIMULATING ONE MORE GAMEWEEK OF RESULTS...")
    league.teams["Kaizer Chiefs"].record_result(3, 0)
    league.teams["SuperSport United"].record_result(0, 3)
    league.teams["Mamelodi Sundowns"].record_result(1, 1)
    league.teams["Stellenbosch FC"].record_result(1, 1)
    league.teams["Orlando Pirates"].record_result(2, 0)
    league.teams["Sekhukhune United"].record_result(0, 2)
    print("Kaizer Chiefs beat SuperSport United 3-0; Sundowns and Stellenbosch drew;")
    print("Pirates beat Sekhukhune 2-0. Table and title odds below now reflect that.")
    print_league_table(league)
    print_title_race(league)
if __name__ == "__main__":
    run_demo()
