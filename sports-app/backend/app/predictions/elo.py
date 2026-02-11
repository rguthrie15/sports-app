import math

HOME_ADV_BY_LEAGUE = {
    "NFL": 55, "NBA": 65, "NHL": 55, "NCAAF": 60, "NCAAM": 55, "NCAAW": 55
}

def win_prob_from_elo(elo_home: float, elo_away: float, league_id: str) -> float:
    ha = HOME_ADV_BY_LEAGUE.get(league_id, 55)
    diff = (elo_home + ha) - elo_away
    return 1.0 / (1.0 + 10 ** (-diff / 400.0))

def spread_from_prob(p_home: float, league_id: str) -> float:
    scale = {"NFL": 11, "NBA": 16, "NHL": 3.0, "NCAAF": 13, "NCAAM": 12, "NCAAW": 12}.get(league_id, 12)
    p = min(max(p_home, 0.01), 0.99)
    logit = math.log(p / (1 - p))
    margin = logit * (scale / 2.2)
    return -margin
