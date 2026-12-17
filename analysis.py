def winrate(win: int, games:int) -> float:
    """Oblicza procnt zwycięstw"""
    if games == 0:
        return 0.0
    return round(win / games * 100, 1)