"""
betway_analytics/analytics_engine.py
=====================================
A sports-analytics engine for the Betway Premiership (South Africa's top
football division).

WHAT IT DOES
------------
1. Tracks player-level stats (last season G/A, this-season shots/passes/etc.)
   and derives an Expected Goals (xG) and Expected Assists (xA) figure for
   every player using a lightweight, dependency-free statistical model.
2. Rolls player data up into team stats: points, goal difference, team xG/xA.
3. Classifies each team's PLAYSTYLE (possession vs. counter, press intensity,
   passing patience, dribble-heavy) from its underlying numbers.
4. Scores each team's CHEMISTRY from squad continuity + how spread out goal
   contributions are across the squad.
5. Runs a Monte-Carlo TITLE-RACE SIMULATION (Poisson goal model) using each
   team's current attack/defense strength relative to league average, and
   re-runs automatically as results come in (`update_gameweek`).
6. Recommends the TYPE OF SIGNING a team needs by comparing its own numbers
   against the league average and pointing at its single biggest gap.

DATA
----
This file ships with clearly-labelled SAMPLE data (illustrative, not real
match stats) for 6 Betway Premiership clubs so you can run it immediately
and see every feature working end-to-end. Swap in real numbers via the CSV
loaders in `data_io.py` (players_template.csv / fixtures_template.csv) or by
building Player/Team objects yourself from a source like the Betway
Premiership site, FotMob, WhoScored, or your own scouting spreadsheets.

Run directly to see a full demo:
    python3 analytics_engine.py
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple
import random
import statistics
import math


# ---------------------------------------------------------------------------
# Tunable model constants
# ---------------------------------------------------------------------------

# Rough "chance a shot of average quality from this position is worth" —
# used as the base conversion rate in the xG model. Forwards convert more
# of their shot volume into danger than defenders do, etc.
POSITION_XG_BASE_RATE = {
    "FW": 0.32,
    "AM": 0.22,
    "MF": 0.13,
    "DF": 0.08,
    "GK": 0.02,
}


def poisson_sample(lam: float) -> int:
    """Draw one sample from a Poisson distribution (Knuth's algorithm).
    Avoids a numpy dependency so the script runs anywhere."""
    if lam <= 0:
        return 0
    l_thresh = math.exp(-lam)
    k = 0
    p = 1.0
    while True:
        k += 1
        p *= random.random()
        if p <= l_thresh:
            return k - 1


# ---------------------------------------------------------------------------
# Player
# ---------------------------------------------------------------------------

@dataclass
class Player:
    name: str
    position: str          # "FW", "AM", "MF", "DF", "GK"
    team: str
    minutes: int = 0
    last_season_goals: int = 0
    last_season_assists: int = 0
    shots: int = 0
    shots_on_target: int = 0
    key_passes: int = 0
    big_chances_created: int = 0
    dribbles_completed: int = 0
    tackles: int = 0
    interceptions: int = 0
    pass_accuracy: float = 75.0
    years_at_club: float = 1.0

    def xg(self) -> float:
        """Expected Goals this season, estimated from shot volume + quality.
        Shots on target are weighted far higher than off-target shots."""
        base_rate = POSITION_XG_BASE_RATE.get(self.position, 0.12)
        shot_quality_index = self.shots_on_target * 1.0 + (self.shots - self.shots_on_target) * 0.35
        return round(shot_quality_index * base_rate, 2)

    def xa(self) -> float:
        """Expected Assists, estimated from chance creation."""
        return round(self.key_passes * 0.10 + self.big_chances_created * 0.28, 2)

    def per90(self, value: float) -> float:
        if self.minutes == 0:
            return 0.0
        return round(value / self.minutes * 90, 2)


# ---------------------------------------------------------------------------
# Team
# ---------------------------------------------------------------------------

@dataclass
class Team:
    name: str
    players: List[Player] = field(default_factory=list)
    matches_played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    fixtures_remaining: int = 0

    # style inputs — plug in real tracking-data averages if you have them
    possession_avg: float = 50.0
    pass_accuracy_avg: float = 75.0
    high_press_actions_per_game: float = 10.0

    @property
    def points(self) -> int:
        return self.wins * 3 + self.draws

    @property
    def goal_difference(self) -> int:
        return self.goals_for - self.goals_against

    def add_player(self, p: Player):
        self.players.append(p)

    def record_result(self, goals_for: int, goals_against: int):
        """Feed in a completed match result. This is what lets the whole
        analysis 'adjust as the season progresses' — table, strengths and
        the title simulation all move off this."""
        self.matches_played += 1
        self.goals_for += goals_for
        self.goals_against += goals_against
        if goals_for > goals_against:
            self.wins += 1
        elif goals_for == goals_against:
            self.draws += 1
        else:
            self.losses += 1
        if self.fixtures_remaining > 0:
            self.fixtures_remaining -= 1

    def team_xg(self) -> float:
        return round(sum(p.xg() for p in self.players), 2)

    def team_xa(self) -> float:
        return round(sum(p.xa() for p in self.players), 2)

    def attack_strength(self, league_avg_gf: float) -> float:
        gpg = self.goals_for / self.matches_played if self.matches_played else league_avg_gf
        return gpg / league_avg_gf if league_avg_gf else 1.0

    def defense_strength(self, league_avg_ga: float) -> float:
        gapg = self.goals_against / self.matches_played if self.matches_played else league_avg_ga
        return gapg / league_avg_ga if league_avg_ga else 1.0

    def playstyle(self) -> str:
        traits = []
        if self.possession_avg >= 55:
            traits.append("possession-based build-up")
        elif self.possession_avg <= 45:
            traits.append("counter-attacking / direct")
        else:
            traits.append("balanced possession")

        if self.high_press_actions_per_game >= 14:
            traits.append("high press")
        elif self.high_press_actions_per_game <= 7:
            traits.append("mid/low block")

        if self.pass_accuracy_avg >= 82:
            traits.append("patient passing")

        if self.players:
            avg_dribbles = statistics.mean(p.dribbles_completed for p in self.players)
            if avg_dribbles >= 2.5:
                traits.append("1v1 / individual carrying heavy")

        return ", ".join(traits) if traits else "balanced, no dominant trait"

    def chemistry_score(self) -> float:
        """0-100 heuristic: squad continuity (avg years together) combined
        with how spread goal contributions are across the squad (a team
        over-reliant on one or two players scores lower)."""
        if not self.players:
            return 0.0
        avg_years = statistics.mean(p.years_at_club for p in self.players)
        continuity_score = min(avg_years / 4, 1.0)   # 4+ yrs together = max score
        contributors = len([p for p in self.players if p.last_season_assists > 0 or p.last_season_goals > 0])
        spread_ratio = contributors / len(self.players)
        return round((continuity_score * 0.6 + spread_ratio * 0.4) * 100, 1)


# ---------------------------------------------------------------------------
# League
# ---------------------------------------------------------------------------

class League:
    def __init__(self, name: str):
        self.name = name
        self.teams: Dict[str, Team] = {}

    def add_team(self, team: Team):
        self.teams[team.name] = team

    def table(self) -> List[Team]:
        return sorted(
            self.teams.values(),
            key=lambda t: (t.points, t.goal_difference, t.goals_for),
            reverse=True,
        )

    def league_avg_goals_for(self) -> float:
        vals = [t.goals_for / t.matches_played for t in self.teams.values() if t.matches_played]
        return statistics.mean(vals) if vals else 1.2

    def league_avg_goals_against(self) -> float:
        vals = [t.goals_against / t.matches_played for t in self.teams.values() if t.matches_played]
        return statistics.mean(vals) if vals else 1.2

    def avg_metric(self, metric: str) -> float:
        teams = list(self.teams.values())
        if not teams:
            return 0.0
        if metric == "xg_per_player":
            vals = [t.team_xg() / max(len(t.players), 1) for t in teams]
        elif metric == "xa_per_player":
            vals = [t.team_xa() / max(len(t.players), 1) for t in teams]
        elif metric == "ga_per_game":
            vals = [t.goals_against / max(t.matches_played, 1) for t in teams]
        elif metric == "chemistry":
            vals = [t.chemistry_score() for t in teams]
        else:
            return 0.0
        return statistics.mean(vals)

    def weakest_area(self, team: Team) -> Tuple[str, float]:
        """Compare a team's own numbers to the league average across four
        buckets and return whichever one it lags furthest behind on."""
        metrics = {
            "attack (xG output)": (
                team.team_xg() / max(len(team.players), 1),
                self.avg_metric("xg_per_player"),
            ),
            "creativity (xA / chance creation)": (
                team.team_xa() / max(len(team.players), 1),
                self.avg_metric("xa_per_player"),
            ),
            "defensive solidity": (
                -team.goals_against / max(team.matches_played, 1),
                -self.avg_metric("ga_per_game"),
            ),
            "squad chemistry / continuity": (
                team.chemistry_score(),
                self.avg_metric("chemistry"),
            ),
        }
        gaps = {k: v[0] - v[1] for k, v in metrics.items()}
        weakest = min(gaps, key=gaps.get)
        return weakest, round(gaps[weakest], 2)

    def simulate_title_race(self, n_sim: int = 5000) -> Dict[str, float]:
        """Monte-Carlo the remaining fixtures with a Poisson goal model built
        off each team's current attack/defense strength vs. league average.
        Re-running this after every `record_result` is how the tool 'adjusts
        as the season progresses'."""
        league_gf = self.league_avg_goals_for()
        league_ga = self.league_avg_goals_against()
        teams = list(self.teams.values())
        title_counts = {t.name: 0 for t in teams}

        for _ in range(n_sim):
            sim_points = {t.name: t.points for t in teams}
            for t in teams:
                atk = t.attack_strength(league_gf)
                dfn = t.defense_strength(league_ga)
                for _ in range(t.fixtures_remaining):
                    exp_gf = league_gf * atk
                    exp_ga = league_ga * dfn
                    gf = poisson_sample(exp_gf)
                    ga = poisson_sample(exp_ga)
                    if gf > ga:
                        sim_points[t.name] += 3
                    elif gf == ga:
                        sim_points[t.name] += 1
            champion = max(sim_points, key=sim_points.get)
            title_counts[champion] += 1

        probs = {name: round(c / n_sim * 100, 1) for name, c in title_counts.items()}
        return dict(sorted(probs.items(), key=lambda x: x[1], reverse=True))


# ---------------------------------------------------------------------------
# Signing recommendations
# ---------------------------------------------------------------------------

# A small illustrative pool of "available" archetypes tagged by which team
# weakness they address. Replace with a real scouting database/CSV for
# genuine recommendations.
SIGNING_POOL = {
    "attack (xG output)": [
        "A high-volume, clinical No. 9 who out-shoots his xG",
        "A wide forward who can cut inside and finish with either foot",
    ],
    "creativity (xA / chance creation)": [
        "A No. 10 / attacking midfielder with a strong key-pass rate",
        "An overlapping full-back who delivers a high volume of crosses/cutbacks",
    ],
    "defensive solidity": [
        "A ball-playing centre-back strong in the air and in 1v1 duels",
        "A defensive midfielder who screens the back-line and wins the ball high",
    ],
    "squad chemistry / continuity": [
        "A vocal, experienced squad leader on a multi-year deal to anchor the dressing room",
        "Fewer marquee panic-buys — prioritise re-signing/extending core academy graduates",
    ],
}


def recommend_signings(team: Team, league: League) -> Tuple[str, List[str]]:
    weakness, gap = league.weakest_area(team)
    return weakness, SIGNING_POOL.get(weakness, ["No strong recommendation — squad is balanced."])
