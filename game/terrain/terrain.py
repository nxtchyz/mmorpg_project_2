from abc import ABC, abstractmethod

from game.units.unit import Unit


class Terrain(ABC):
    def can_enter(self, unit: Unit) -> bool:
        return True

    @abstractmethod
    def speed_multiplier(self, unit: Unit) -> float:
        ...

    def defense_bonus(self, unit: Unit) -> int:
        return 0

    def movement_range(self, unit: Unit) -> int:
        return max(1, int(unit.speed * self.speed_multiplier(unit)))
