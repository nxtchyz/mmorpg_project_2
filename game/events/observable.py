from weakref import WeakSet

from game.events.observer import Observer
from game.events.unit_event import UnitEvent


class Subscribers(WeakSet):
    def __deepcopy__(self, memo):
        return Subscribers()


class Observable:
    def __init__(self) -> None:
        self._observers = Subscribers()

    def subscribe(self, observer: Observer) -> None:
        self._observers.add(observer)

    def unsubscribe(self, observer: Observer) -> None:
        self._observers.discard(observer)

    def notify(self, event: UnitEvent) -> None:
        for observer in tuple(self._observers):
            observer.on_unit_event(event)
