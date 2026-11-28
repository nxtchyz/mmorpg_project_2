from game.attributes.armor import Armor
from game.attributes.health import Health
from game.factories.unit_factory import UnitFactory
from game.field.game_field import GameField
from game.units.unit import Unit
from game.units.unit_kind import UnitKind


class Base:
    def __init__(
        self, field: GameField, max_units: int, health: int = 300,
        defense_level: int = 10, resources: int = 0,
    ) -> None:
        if not isinstance(max_units, int) or not isinstance(resources, int):
            raise TypeError("Лимит и ресурсы должны быть целыми числами")
        if max_units <= 0 or resources < 0:
            raise ValueError("Лимит должен быть положительным, ресурсы — неотрицательными")
        self._field = field
        self._health = Health(health)
        self._defense = Armor(defense_level)
        self._max_units = max_units
        self._resources = resources
        self._units: dict[str, Unit] = {}

    @property
    def health(self) -> Health:
        return self._health

    @property
    def defense_level(self) -> int:
        return self._defense.value

    @property
    def resources(self) -> int:
        return self._resources

    @property
    def max_units(self) -> int:
        return self._max_units

    def size(self) -> int:
        return len(self._units)

    def create_unit(self, factory: UnitFactory, kind: UnitKind, x: int, y: int) -> Unit:
        if self.size() >= self._max_units:
            raise OverflowError("Достигнут лимит юнитов базы")
        unit, = self._field.populate(factory, kind, [(x, y)])
        self._units[unit.unit_id] = unit
        return unit

    def remove_unit(self, unit_id: str) -> Unit:
        return self._units.pop(unit_id)
