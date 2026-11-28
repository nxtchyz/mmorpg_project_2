from game.objects.neutral_object import NeutralObject
from game.units.unit import Unit


class Trap(NeutralObject):
    def __init__(self) -> None:
        self._armed = True

    def _apply(self, unit: Unit) -> int:
        if not self._armed:
            return 0
        self._armed = False
        lost = unit.take_damage(30)
        unit.finish_action()
        return lost
