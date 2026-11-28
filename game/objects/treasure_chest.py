from game.objects.neutral_object import NeutralObject
from game.units.unit import Unit


class TreasureChest(NeutralObject):
    def __init__(self) -> None:
        self._resources = 25

    def _apply(self, unit: Unit) -> int:
        if not self._resources:
            return 0
        unit.collect(self._resources)
        amount = self._resources
        self._resources = 0
        unit.finish_action()
        return amount
