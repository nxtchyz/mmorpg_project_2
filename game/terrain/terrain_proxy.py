from game.terrain.terrain import Terrain
from game.units.unit import Unit


class TerrainProxy(Terrain):
    def __init__(self, terrain: Terrain) -> None:
        self._terrain = terrain

    def can_enter(self, unit: Unit) -> bool:
        return unit.is_alive() and self._terrain.can_enter(unit)

    def speed_multiplier(self, unit: Unit) -> float:
        return self._terrain.speed_multiplier(unit)

    def defense_bonus(self, unit: Unit) -> int:
        return self._terrain.defense_bonus(unit)
