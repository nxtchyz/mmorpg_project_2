from abc import ABC, abstractmethod

from game.units.unit import Unit


class InteractionStrategy(ABC):
    @abstractmethod
    def apply(self, unit: Unit) -> int:
        ...


class ArmorBlessing(InteractionStrategy):
    def apply(self, unit: Unit) -> int:
        unit.empower(armor=3)
        return 3


class AttackBlessing(InteractionStrategy):
    def apply(self, unit: Unit) -> int:
        unit.empower(attack=4)
        return 4


class SpeedBlessing(InteractionStrategy):
    def apply(self, unit: Unit) -> int:
        unit.empower(speed=1)
        return 1
