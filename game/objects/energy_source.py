from game.objects.neutral_object import NeutralObject
from game.units.unit import Unit


class EnergySource(NeutralObject):
    def _apply(self, unit: Unit) -> int:
        restored = unit.health.increase(20)
        unit.finish_action()
        return restored
