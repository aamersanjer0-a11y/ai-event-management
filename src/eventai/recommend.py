"""Better time / venue recommendations. evaluator: callable(venue, datetime) -> ScoreResult."""
from datetime import datetime, timedelta


def recommend_times(venue, when: datetime, evaluator, days: int = 3,
                    hours=range(9, 22), top: int = 5):
    cands = []
    for dd in range(-days, days + 1):
        day = (when + timedelta(days=dd)).replace(minute=0, second=0, microsecond=0)
        for h in hours:
            t = day.replace(hour=h)
            if t >= datetime.now():
                cands.append((t, evaluator(venue, t)))
    return sorted(cands, key=lambda x: x[1].total, reverse=True)[:top]


def recommend_venues(venues, when: datetime, evaluator, top: int = 3):
    scored = [(v, evaluator(v, when)) for v in venues]
    return sorted(scored, key=lambda x: x[1].total, reverse=True)[:top]
