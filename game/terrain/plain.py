from game.terrain.terrain import Terrain
from game.units.unit import Unit


class Plain(Terrain):
    def speed_multiplier(self, unit: Unit) -> float:
        return 1.0
