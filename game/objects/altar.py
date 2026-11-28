from game.objects.interaction_strategy import (
    ArmorBlessing, AttackBlessing, InteractionStrategy, SpeedBlessing,
)
from game.objects.neutral_object import NeutralObject
from game.units.archer import Archer
from game.units.cavalry import Cavalry
from game.units.infantry import Infantry
from game.units.unit import Unit


class Altar(NeutralObject):
    def __init__(self) -> None:
        self._strategies: dict[type[Unit], InteractionStrategy] = {
            Infantry: ArmorBlessing(),
            Archer: AttackBlessing(),
            Cavalry: SpeedBlessing(),
        }

    def _apply(self, unit: Unit) -> int:
        for category, strategy in self._strategies.items():
            if isinstance(unit, category):
                return strategy.apply(unit)
        raise ValueError("Для этой категории нет благословения")
