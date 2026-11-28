import unittest

from game.base.base import Base
from game.factories.cavalry_factory import CavalryFactory
from game.factories.infantry_factory import InfantryFactory
from game.field.game_field import GameField
from game.terrain.forest import Forest
from game.terrain.terrain_proxy import TerrainProxy
from game.terrain.swamp import Swamp
from game.terrain.terrain_map import TerrainMap
from game.units.unit_kind import UnitKind


class BaseTests(unittest.TestCase):
    def setUp(self):
        self.field = GameField(4, 3, 2)
        self.base = Base(self.field, 1)
        self.factory = InfantryFactory()

    def test_creation_and_removal(self):
        unit = self.base.create_unit(self.factory, UnitKind.SWORDSMAN, 0, 0)
        self.assertIs(self.field.get_unit(0, 0), unit)
        with self.assertRaises(OverflowError):
            self.base.create_unit(self.factory, UnitKind.SPEARMAN, 1, 0)
        self.assertIs(self.base.remove_unit(unit.unit_id), unit)
        self.assertEqual(len(self.field), 1)
        other = self.base.create_unit(self.factory, UnitKind.SPEARMAN, 1, 0)
        self.assertNotEqual(other.unit_id, unit.unit_id)

    def test_failed_creation_keeps_registry_empty(self):
        self.field.populate(self.factory, UnitKind.SWORDSMAN, [(0, 0)])
        for kind, x in [(UnitKind.SPEARMAN, 0), (UnitKind.SWORDSMAN, 4), (UnitKind.CATAPHRACT, 1)]:
            with self.subTest(kind=kind, x=x), self.assertRaises(ValueError):
                self.base.create_unit(self.factory, kind, x, 0)
            self.assertEqual(self.base.size(), 0)
            self.assertEqual(len(self.field), 1)
        self.field.populate(self.factory, UnitKind.SWORDSMAN, [(1, 0)])
        with self.assertRaises(OverflowError):
            self.base.create_unit(self.factory, UnitKind.SPEARMAN, 2, 0)
        self.assertEqual(self.base.size(), 0)

    def test_snapshot_has_independent_units(self):
        unit = self.base.create_unit(self.factory, UnitKind.SWORDSMAN, 0, 0)
        clone = self.field.copy().get_unit(0, 0)
        self.assertEqual(unit.unit_id, clone.unit_id)
        clone.take_damage(5)
        self.assertEqual(unit.health.value - clone.health.value, 5)
        clone.move_to(1, 0)
        with self.assertRaises(ValueError):
            self.field.add_unit(clone)


class TerrainTests(unittest.TestCase):
    def test_map_coordinates(self):
        terrain_map = TerrainMap(4, 2)
        terrain_map.set_terrain(3, 1, Swamp())
        unit = InfantryFactory().create_unit(UnitKind.SWORDSMAN)
        self.assertIsInstance(terrain_map.get_terrain(3, 1), TerrainProxy)
        self.assertEqual(terrain_map.get_terrain(3, 1).speed_multiplier(unit), 0.5)
        self.assertEqual(terrain_map.get_terrain(3, 0).speed_multiplier(unit), 1)
        for x, y in [(-1, 0), (0, -1), (4, 0), (0, 2)]:
            with self.subTest(x=x, y=y), self.assertRaises(IndexError):
                terrain_map.get_terrain(x, y)

    def test_terrain_rules(self):
        unit = InfantryFactory().create_unit(UnitKind.SWORDSMAN)
        rider = CavalryFactory().create_unit(UnitKind.CATAPHRACT)
        self.assertEqual(TerrainMap(1, 1).get_terrain(0, 0).speed_multiplier(unit), 1)
        self.assertFalse(Forest().can_enter(rider))
        self.assertTrue(Forest().can_enter(unit))
        self.assertEqual(Swamp().movement_range(rider), 2)
        for _ in range(2):
            self.assertEqual(Forest().movement_range(unit), 1)
            self.assertEqual(Forest().defense_bonus(unit), 2)
        self.assertEqual(unit.speed, 2)
