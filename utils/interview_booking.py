from datetime import datetime, timedelta

import pandas as pd


def interview_times(start: datetime, minutes=45, first_hour=10, last_hour=16):
    """Yield interview times one after another, on weekdays between the two hours."""
    time = start
    while True:
        day_end = time.replace(hour=last_hour, minute=0, second=0, microsecond=0)
        if time.hour < first_hour:
            time = time.replace(hour=first_hour, minute=0, second=0, microsecond=0)
        elif time.weekday() >= 5 or time + timedelta(minutes=minutes) > day_end:
            time = (time + timedelta(days=1)).replace(hour=first_hour, minute=0, second=0, microsecond=0)
        else:
            yield time
            time += timedelta(minutes=minutes)


def book_interviews(candidates, start: datetime, minutes=45) -> pd.DataFrame:
    """Give every candidate their own time. The most experienced go first."""
    ordered = candidates.sort_values("experience", ascending=False, kind="stable").reset_index(drop=True)
    times = interview_times(start, minutes)
    return ordered.assign(interview=[next(times) for _ in range(len(ordered))])
