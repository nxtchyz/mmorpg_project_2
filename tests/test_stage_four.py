import unittest

from game.base.base import Base
from game.factories.archer_factory import ArcherFactory
from game.factories.cavalry_factory import CavalryFactory
from game.factories.infantry_factory import InfantryFactory
from game.field.game_field import GameField
from game.objects.altar import Altar
from game.objects.energy_source import EnergySource
from game.objects.trap import Trap
from game.objects.treasure_chest import TreasureChest
from game.units.unit_kind import UnitKind


class NeutralObjectTests(unittest.TestCase):
    def setUp(self):
        self.field = GameField(8, 2, 4)
        self.base = Base(self.field, 4)
        self.unit = self.base.create_unit(InfantryFactory(), UnitKind.SWORDSMAN, 0, 0)

    def test_chest_owner_and_snapshot(self):
        self.field.terrain_map.place_neutral_object(0, 0, TreasureChest())
        snapshot = self.field.copy()
        with self.assertRaises(ValueError):
            snapshot.interact(snapshot.get_unit(0, 0))
        self.assertEqual(self.base.resources, 0)
        self.assertEqual(self.field.interact(self.unit), 25)
        self.assertEqual(self.field.interact(self.unit), 0)
        self.assertEqual(self.base.resources, 25)

    def test_trap_source_and_death(self):
        self.field.terrain_map.place_neutral_object(0, 0, Trap())
        self.field.terrain_map.place_neutral_object(1, 0, EnergySource())
        self.assertEqual(self.field.interact(self.unit), 30)
        self.assertEqual(self.field.interact(self.unit), 0)
        self.field.move_unit(0, 0, 1, 0)
        self.assertEqual(self.field.interact(self.unit), 20)
        self.assertEqual(self.field.interact(self.unit), 10)
        self.assertEqual(self.field.interact(self.unit), 0)
        self.field.terrain_map.place_neutral_object(2, 0, Trap())
        self.unit.take_damage(119)
        self.field.move_unit(1, 0, 2, 0)
        self.assertEqual(self.field.interact(self.unit), 1)
        self.assertEqual(self.base.size(), 0)
        with self.assertRaises(ValueError):
            self.field.interact(self.unit)

    def test_same_altar_three_categories(self):
        altar = Altar()
        archer = self.base.create_unit(ArcherFactory(), UnitKind.LIGHT_ARCHER, 1, 0)
        rider = self.base.create_unit(CavalryFactory(), UnitKind.CATAPHRACT, 2, 0)
        self.field.terrain_map.place_neutral_object(0, 0, altar)
        self.field.interact(self.unit)
        self.field.interact(self.unit)
        altar.interact(archer)
        self.assertEqual(self.unit.armor.value, 9)
        self.assertEqual(archer.attack.value, 18)
        self.assertEqual(self.field.hit(archer, self.unit), 9)
        self.assertEqual(archer.attack.value, 14)
        self.field.move_unit(0, 0, 0, 1)
        self.assertEqual(self.unit.armor.value, 6)
        altar.interact(rider)
        with self.assertRaises(ValueError):
            self.field.move_unit(2, 0, 1, 0)
        self.assertEqual(rider.speed, 5)
        self.field.move_unit(2, 0, 7, 0)
        self.assertEqual(rider.speed, 4)

    def test_read_and_refusal_have_no_effect(self):
        chest = TreasureChest()
        self.field.terrain_map.place_neutral_object(0, 0, chest)
        self.assertIs(self.field.terrain_map.get_neutral_object_at(0, 0), chest)
        with self.assertRaises(ValueError):
            self.field.terrain_map.place_neutral_object(0, 0, Trap())
        self.base.remove_unit(self.unit.unit_id)
        with self.assertRaises(ValueError):
            self.field.interact(self.unit)
        self.field.move_unit(0, 0, 1, 0)
        other = self.base.create_unit(InfantryFactory(), UnitKind.SPEARMAN, 0, 0)
        self.assertEqual(self.field.interact(other), 25)
