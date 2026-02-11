from .elo import win_prob_from_elo, spread_from_prob
from .totals import total_baseline

DEFAULT_ELO = 1500.0

def pregame(league_id: str, elo_home: float = DEFAULT_ELO, elo_away: float = DEFAULT_ELO):
    p_home = win_prob_from_elo(elo_home, elo_away, league_id)
    p_away = 1.0 - p_home
    spread_home = spread_from_prob(p_home, league_id)
    total = total_baseline(league_id)
    explanation = {"factors": ["elo_team_strength", "home_advantage", "league_total_baseline"]}
    return p_home, p_away, spread_home, total, explanation
