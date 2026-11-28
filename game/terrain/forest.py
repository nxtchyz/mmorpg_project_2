from game.terrain.terrain import Terrain
from game.units.cataphract import Cataphract
from game.units.unit import Unit


class Forest(Terrain):
    def can_enter(self, unit: Unit) -> bool:
        return not isinstance(unit, Cataphract)

    def speed_multiplier(self, unit: Unit) -> float:
        return 0.75

    def defense_bonus(self, unit: Unit) -> int:
        return 2
