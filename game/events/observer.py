from abc import ABC, abstractmethod

from game.events.unit_event import UnitEvent


class Observer(ABC):
    @abstractmethod
    def on_unit_event(self, event: UnitEvent) -> None:
        ...
