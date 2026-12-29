import unittest
from unittest.mock import patch

import great_circle_calculator as gcc
from great_circle_calculator import _constants as units


class TestRegisterUnit(unittest.TestCase):
    def setUp(self):
        for registry in (units._UNITS_PER_METER, units._UNIT_ALIASES):
            context = patch.dict(registry)
            context.start()
            self.addCleanup(context.stop)

    def test_name_cannot_shadow_an_alias(self):
        with self.assertRaises(ValueError):
            gcc.register_unit(" NM ", 1e9)
        self.assertEqual(units.resolve_unit("nm"), "nautical_miles")

    def test_conflicting_alias_leaves_no_partial_registration(self):
        with self.assertRaises(ValueError):
            gcc.register_unit("nanometers", 1e9, aliases=("nanometre", "nm"))
        self.assertNotIn("nanometers", gcc.eligible_units())
        with self.assertRaises(ValueError):
            units.resolve_unit("nanometre")

    def test_alias_cannot_shadow_a_unit(self):
        for overwrite in (False, True):
            with self.subTest(overwrite=overwrite), self.assertRaises(ValueError):
                gcc.register_unit("survey_feet", 3937 / 1200, aliases="Feet", overwrite=overwrite)
            self.assertNotIn("survey_feet", gcc.eligible_units())

    def test_promoting_an_alias_removes_the_old_mapping(self):
        gcc.register_unit("nm", 1e9, overwrite=True)
        self.assertEqual(units.resolve_unit("nm"), "nm")
        self.assertNotIn("nm", units.unit_aliases("nautical_miles"))

    def test_explicit_alias_overwrite(self):
        gcc.register_unit("nanometers", 1e9, aliases=iter(["nm"]), overwrite=True)
        self.assertEqual(units.convert_from_meters(1, "nm"), 1e9)
        self.assertEqual(units.resolve_unit("nmi"), "nautical_miles")
