BASE_TOTAL = {"NFL": 44.0, "NBA": 227.0, "NHL": 6.1, "NCAAF": 55.0, "NCAAM": 141.0, "NCAAW": 135.0}

def total_baseline(league_id: str) -> float:
    return BASE_TOTAL.get(league_id, 140.0)
