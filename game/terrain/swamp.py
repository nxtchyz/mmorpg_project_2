from game.terrain.terrain import Terrain
from game.units.unit import Unit


class Swamp(Terrain):
    def speed_multiplier(self, unit: Unit) -> float:
        return 0.5
