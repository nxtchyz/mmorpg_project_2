import unittest

from game.base.base import Base
from game.factories.infantry_factory import InfantryFactory
from game.field.game_field import GameField
from game.objects.trap import Trap
from game.units.unit_kind import UnitKind


class FieldIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.field = GameField(3, 2, 3)
        self.base = Base(self.field, 2, position=(0, 0))
        self.factory = InfantryFactory()
        self.unit = self.base.create_unit(self.factory, UnitKind.SWORDSMAN, 1, 0)

    def test_base_cell(self):
        with self.assertRaises(ValueError):
            self.base.create_unit(self.factory, UnitKind.SPEARMAN, 0, 0)
        with self.assertRaises(ValueError):
            self.field.move_unit(1, 0, 0, 0)
        with self.assertRaises(ValueError):
            self.field.terrain_map.place_neutral_object(0, 0, Trap())
        with self.assertRaises(ValueError):
            Base(self.field, 1, position=(1, 0))
        self.assertEqual((self.base.size(), self.unit.position), (1, (1, 0)))

    def test_transfer_then_copy(self):
        moved = GameField.from_moved(self.field)
        second = self.base.create_unit(self.factory, UnitKind.SPEARMAN, 2, 0)
        self.assertIs(moved.get_unit(2, 0), second)
        self.assertTrue(self.field.is_free(0, 0))
        snapshot = moved.copy()
        self.assertFalse(snapshot.is_free(0, 0))
        snapshot.get_unit(2, 0).take_damage(500)
        self.assertEqual(self.base.size(), 2)
        moved.remove_unit(2, 0)
        self.assertEqual(self.base.size(), 1)
        moved.clear()
        self.assertEqual(self.base.size(), 0)

    def test_assign_releases_previous_base(self):
        original = self.field.copy()
        self.field.assign(original)
        self.assertEqual(self.base.size(), 0)
        with self.assertRaises(ValueError):
            self.base.create_unit(self.factory, UnitKind.SPEARMAN, 2, 0)
        self.assertIsNot(self.field.get_unit(1, 0), self.unit)
