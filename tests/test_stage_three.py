import unittest

from game.base.base import Base
from game.events.unit_event import EventType
from game.factories.cavalry_factory import CavalryFactory
from game.factories.infantry_factory import InfantryFactory
from game.field.game_field import GameField
from game.terrain.forest import Forest
from game.terrain.swamp import Swamp
from game.units.unit_kind import UnitKind


class RecordingBase(Base):
    def __init__(self, field, max_units):
        super().__init__(field, max_units)
        self.events = []

    def on_unit_event(self, event):
        self.events.append(event)
        super().on_unit_event(event)


class ObserverTests(unittest.TestCase):
    def setUp(self):
        self.field = GameField(4, 2, 4)
        self.base = RecordingBase(self.field, 1)
        self.unit = self.base.create_unit(InfantryFactory(), UnitKind.SWORDSMAN, 0, 0)

    def test_events_release_limit_once(self):
        self.unit.subscribe(self.base)
        self.unit.take_damage(20)
        self.assertEqual(self.base.size(), 1)
        self.unit.health.decrease(200)
        self.unit.take_damage(1)
        self.assertEqual(self.base.size(), 0)
        self.assertEqual([e.type for e in self.base.events], [
            EventType.CREATED, EventType.DAMAGED, EventType.DAMAGED, EventType.DESTROYED,
        ])
        event = self.base.events[-1]
        self.assertEqual((event.unit_id, event.damage), (self.unit.unit_id, 100))
        self.base.create_unit(InfantryFactory(), UnitKind.SPEARMAN, 1, 0)
        self.base.on_unit_event(event)
        self.assertEqual(self.base.size(), 1)

    def test_copy_and_unsubscribe(self):
        clone = self.field.copy().get_unit(0, 0)
        clone.take_damage(200)
        self.assertEqual(self.base.size(), 1)
        self.assertEqual(self.unit.health.value, 120)
        self.base.remove_unit(self.unit.unit_id)
        self.unit.take_damage(200)
        self.assertEqual(len(self.base.events), 1)


class ProxyTests(unittest.TestCase):
    def test_rejected_spawn_and_move(self):
        field = GameField(5, 1, 4)
        field.terrain_map.set_terrain(2, 0, Forest())
        factory = CavalryFactory()
        with self.assertRaises(ValueError):
            field.populate(factory, UnitKind.CATAPHRACT, [(0, 0), (2, 0)])
        self.assertTrue(field.empty())
        rider, = field.populate(factory, UnitKind.CATAPHRACT, [(0, 0)])
        field.terrain_map.set_terrain(3, 0, Swamp())
        for x in (2, 3):
            with self.assertRaises(ValueError):
                field.move_unit(0, 0, x, 0)
            self.assertEqual(rider.position, (0, 0))
            self.assertIs(field.get_unit(0, 0), rider)
            self.assertTrue(field.is_free(x, 0))
        field.move_unit(0, 0, 4, 0)
        self.assertEqual(rider.position, (4, 0))

    def test_forest_cover_and_base_notification(self):
        field = GameField(4, 1, 3)
        base = RecordingBase(field, 1)
        target = base.create_unit(InfantryFactory(), UnitKind.SWORDSMAN, 1, 0)
        field.terrain_map.set_terrain(2, 0, Forest())
        field.move_unit(1, 0, 2, 0)
        attacker, = field.populate(InfantryFactory(), UnitKind.SWORDSMAN, [(1, 0)])
        self.assertEqual(field.hit(attacker, target), 12)
        self.assertEqual(field.hit(attacker, target), 12)
        while target.is_alive():
            field.hit(attacker, target)
        self.assertEqual(base.size(), 0)
        self.assertFalse(field.copy().get_unit(2, 0).is_alive())
