"""Round clock times to a regular slot."""


def snap(clock: str, minutes: int = 15) -> str:
    """Return ``clock`` (HH:MM) rounded to the nearest slot. Halfway rounds up."""
    if minutes <= 0 or 60 % minutes:
        raise ValueError("minutes must divide an hour evenly")
    hours, mins = (int(part) for part in clock.split(":"))
    total = hours * 60 + mins
    rounded = (total + minutes / 2) // minutes * minutes
    return f"{int(rounded // 60) % 24:02d}:{int(rounded % 60):02d}"
