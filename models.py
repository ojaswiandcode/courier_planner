"""Data design: what a parcel is and how its 'value' for packing is computed."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    pid: int          # unique parcel id
    destination: int  # graph node id of the delivery point
    weight: int       # in units of 100 g (integer, needed for the DP table)
    priority: int     # 1 (low) .. 5 (express)
    deadline: int     # hours from start of day by which it must be delivered

    @property
    def value(self) -> int:
        """Benefit of loading this parcel now: priority plus an urgency bonus
        (parcels with early deadlines are worth more)."""
        return self.priority * 10 + max(0, 24 - self.deadline)

    def __str__(self):
        return (f"P{self.pid:<4} dest={self.destination:<4} w={self.weight/10:>4.1f}kg "
                f"prio={self.priority} due={self.deadline:>2}h value={self.value}")
