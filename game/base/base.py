from game.attributes.armor import Armor
from game.attributes.health import Health
from game.events.observer import Observer
from game.events.unit_event import EventType, UnitEvent
from game.factories.unit_factory import UnitFactory
from game.field.game_field import GameField
from game.units.unit import Unit
from game.units.unit_kind import UnitKind


class Base(Observer):
    def __init__(
        self, field: GameField, max_units: int, health: int = 300,
        defense_level: int = 10, resources: int = 0, *, position: tuple[int, int] | None = None,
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
        field._register_base(self, position)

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
        if self._field is None:
            raise ValueError("База снята с поля")
        if self.size() >= self._max_units:
            raise OverflowError("Достигнут лимит юнитов базы")
        unit, = self._field.populate(factory, kind, [(x, y)])
        self._units[unit.unit_id] = unit
        unit.set_owner(self)
        unit.subscribe(self)
        unit.notify(UnitEvent(EventType.CREATED, unit.unit_id))
        return unit

    def remove_unit(self, unit_id: str) -> Unit:
        unit = self._units.pop(unit_id)
        unit.set_owner(None)
        unit.unsubscribe(self)
        return unit

    def receive_resources(self, unit: Unit, amount: int) -> None:
        if self._units.get(unit.unit_id) is not unit or not unit.is_alive():
            raise ValueError("Юнит не принадлежит базе или погиб")
        if type(amount) is not int or amount < 0:
            raise ValueError("Количество ресурсов должно быть неотрицательным целым числом")
        self._resources += amount

    def _detach(self) -> None:
        for unit_id in tuple(self._units):
            self.remove_unit(unit_id)
        self._field = None

    def on_unit_event(self, event: UnitEvent) -> None:
        if event.type is EventType.DESTROYED and event.unit_id in self._units:
            self.remove_unit(event.unit_id)
