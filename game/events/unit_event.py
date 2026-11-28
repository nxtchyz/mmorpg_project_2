from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class EventType(Enum):
    CREATED = "Created"
    DAMAGED = "Damaged"
    DESTROYED = "Destroyed"


@dataclass(frozen=True)
class UnitEvent:
    type: EventType
    unit_id: str
    damage: int = 0
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
