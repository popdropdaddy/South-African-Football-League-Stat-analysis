"""
betway_analytics/sample_data.py
================================
SAMPLE / ILLUSTRATIVE DATA ONLY.

These numbers are made up so the engine has something to crunch out of the
box — they are NOT real Betway Premiership statistics. Before you rely on
any output for real analysis, replace this with genuine data (see
data_io.py for CSV loaders, or wire in your own source).
"""

from analytics_engine import Player, Team, League


def build_sample_league() -> League:
    league = League("Betway Premiership")

    club_names = [
        "Mamelodi Sundowns",
        "Orlando Pirates",
        "Kaizer Chiefs",
        "Stellenbosch FC",
        "SuperSport United",
        "Sekhukhune United",
    ]

    # (team_name, possession, pass_acc, press_actions)
    style_inputs = {
        "Mamelodi Sundowns": (58, 84, 15),
        "Orlando Pirates": (53, 80, 12),
        "Kaizer Chiefs": (48, 76, 9),
        "Stellenbosch FC": (55, 81, 16),
        "SuperSport United": (44, 74, 8),
        "Sekhukhune United": (46, 75, 11),
    }

    teams = {}
    for name in club_names:
        poss, pass_acc, press = style_inputs[name]
        teams[name] = Team(
            name=name,
            possession_avg=poss,
            pass_accuracy_avg=pass_acc,
            high_press_actions_per_game=press,
            fixtures_remaining=14,
        )
        league.add_team(teams[name])

    # A handful of illustrative players per club: (name, pos, LS goals, LS ast,
    # shots, shots on target, key passes, big chances, dribbles, tackles,
    # interceptions, pass acc, years at club)
    squads = {
        "Mamelodi Sundowns": [
            ("T. Zwane", "FW", 14, 6, 58, 29, 20, 9, 3.1, 8, 5, 83, 3.0),
            ("L. Maart", "AM", 6, 11, 30, 14, 44, 15, 2.4, 10, 9, 85, 2.0),
            ("T. Mokoena", "MF", 3, 5, 20, 8, 28, 6, 1.0, 40, 30, 88, 4.5),
            ("R. Mudau", "DF", 1, 4, 10, 3, 18, 4, 1.5, 35, 28, 82, 3.5),
        ],
        "Orlando Pirates": [
            ("M. Sithole", "FW", 10, 3, 50, 22, 12, 5, 2.0, 12, 6, 78, 1.5),
            ("R. Nkosi", "AM", 5, 8, 26, 11, 38, 11, 3.0, 9, 6, 82, 2.5),
            ("H. Yalcin", "MF", 2, 4, 16, 6, 22, 4, 0.8, 33, 24, 84, 1.0),
            ("O. Mabasa", "DF", 1, 1, 6, 2, 10, 1, 0.6, 44, 33, 80, 3.0),
        ],
        "Kaizer Chiefs": [
            ("Q. Ngezana", "DF", 2, 1, 8, 2, 9, 1, 0.5, 30, 26, 79, 4.0),
            ("R. Ranga", "MF", 3, 5, 18, 7, 24, 5, 1.2, 28, 20, 80, 1.0),
            ("F. Sirino", "FW", 8, 4, 44, 18, 16, 6, 2.6, 8, 4, 76, 1.0),
            ("M. Cardoso", "AM", 4, 6, 22, 9, 30, 8, 2.0, 10, 7, 79, 0.5),
        ],
        "Stellenbosch FC": [
            ("F. Barker", "FW", 9, 5, 40, 19, 14, 5, 2.2, 11, 5, 81, 2.0),
            ("O. Nzuzo", "AM", 4, 7, 24, 10, 34, 9, 2.1, 9, 8, 83, 2.5),
            ("A. Manqoba", "MF", 2, 3, 14, 5, 20, 3, 1.0, 36, 27, 85, 3.0),
            ("D. Cupido", "DF", 1, 2, 5, 1, 8, 1, 0.4, 32, 30, 84, 2.0),
        ],
        "SuperSport United": [
            ("I. Mbatha", "FW", 6, 2, 34, 14, 10, 3, 1.8, 10, 6, 74, 1.0),
            ("T. Malepe", "MF", 2, 3, 12, 4, 18, 2, 0.9, 30, 22, 76, 1.5),
            ("G. Nyoni", "AM", 3, 5, 20, 8, 26, 6, 2.3, 8, 5, 77, 0.5),
            ("K. Foster", "DF", 0, 1, 4, 1, 7, 0, 0.3, 38, 34, 78, 5.0),
        ],
        "Sekhukhune United": [
            ("W. Twala", "FW", 7, 3, 36, 15, 12, 4, 1.9, 9, 5, 75, 1.0),
            ("S. Mbuthu", "AM", 3, 6, 22, 9, 28, 7, 2.0, 9, 7, 78, 1.5),
            ("T. Nange", "MF", 2, 4, 15, 5, 19, 3, 1.1, 29, 23, 79, 1.0),
            ("R. Ntshumayelo", "DF", 1, 1, 6, 2, 9, 1, 0.5, 31, 27, 77, 2.0),
        ],
    }

    for team_name, roster in squads.items():
        for (name, pos, ls_g, ls_a, shots, sot, kp, bc, dribbles, tkl, intc, pass_acc, years) in roster:
            p = Player(
                name=name,
                position=pos,
                team=team_name,
                minutes=2000,
                last_season_goals=ls_g,
                last_season_assists=ls_a,
                shots=shots,
                shots_on_target=sot,
                key_passes=kp,
                big_chances_created=bc,
                dribbles_completed=dribbles,
                tackles=tkl,
                interceptions=intc,
                pass_accuracy=pass_acc,
                years_at_club=years,
            )
            teams[team_name].add_player(p)

    # Illustrative results so far this season (matches_played, W/D/L baked in
    # via record_result so the table + simulation have something to work with)
    sample_results = {
        "Mamelodi Sundowns": [(3, 0), (2, 1), (1, 1), (2, 0), (3, 1), (1, 0)],
        "Orlando Pirates": [(2, 1), (1, 1), (2, 0), (0, 1), (2, 2), (1, 0)],
        "Kaizer Chiefs": [(1, 1), (0, 0), (1, 2), (2, 1), (0, 1), (1, 1)],
        "Stellenbosch FC": [(2, 0), (1, 0), (2, 1), (1, 1), (0, 0), (2, 1)],
        "SuperSport United": [(0, 1), (1, 1), (0, 2), (1, 0), (1, 1), (0, 0)],
        "Sekhukhune United": [(1, 0), (0, 1), (1, 1), (2, 2), (0, 1), (1, 0)],
    }
    for team_name, results in sample_results.items():
        for gf, ga in results:
            teams[team_name].record_result(gf, ga)

    return league
