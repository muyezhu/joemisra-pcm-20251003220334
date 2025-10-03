import unittest
from src.xv5080 import XV5080Patch

class TestXV5080Patch(unittest.TestCase):
    def setUp(self):
        self.patch = XV5080Patch("Test XV-5080 Patch", {'PARAM1': 10, 'PARAM2': 20})

    def test_add_mod(self):
        self.patch.add_mod('LFO1', 'PARAM1', 0.5)
        self.assertEqual(len(self.patch.mod_matrix), 1)
        self.assertEqual(self.patch.mod_matrix[0]['source'], 'LFO1')

    def test_remove_mod(self):
        self.patch.add_mod('LFO1', 'PARAM1', 0.5)
        self.patch.remove_mod(0)
        self.assertEqual(len(self.patch.mod_matrix), 0)

    def test_update_mod(self):
        self.patch.add_mod('LFO1', 'PARAM1', 0.5)
        self.patch.update_mod(0, amount=0.7)
        self.assertEqual(self.patch.mod_matrix[0]['amount'], 0.7)

    def test_get_parameter_with_mod(self):
        self.patch.data['LFO1'] = 10
        self.patch.add_mod('LFO1', 'PARAM1', 0.5)
        self.assertEqual(self.patch.get_parameter('PARAM1'), 10 + 10 * 0.5)

    def test_get_parameter_with_chained_mod(self):
        self.patch.data['LFO1'] = 10
        self.patch.data['LFO2'] = 5
        self.patch.add_mod('LFO1', 'PARAM1', 0.5)
        self.patch.add_mod('LFO2', 'LFO1', 2.0)
        # PARAM1 = 10 + (LFO1 * 0.5)
        # LFO1 = 10 + (LFO2 * 2.0) = 10 + (5 * 2.0) = 20
        # PARAM1 = 10 + (20 * 0.5) = 20
        self.assertEqual(self.patch.get_parameter('PARAM1'), 20)

    def test_get_parameter_with_circular_mod(self):
        self.patch.add_mod('PARAM2', 'PARAM1', 0.5)
        self.patch.add_mod('PARAM1', 'PARAM2', 2.0)
        # Should not crash, and should return a value.
        # The exact value depends on which parameter is fetched first.
        # When fetching PARAM1:
        # final_value = self.data['PARAM1'] = 10
        # source_value (PARAM2) = self.get_parameter('PARAM2', {'PARAM1'})
        #   final_value = self.data['PARAM2'] = 20
        #   source_value (PARAM1) = self.get_parameter('PARAM1', {'PARAM1', 'PARAM2'}) -> returns self.data['PARAM1'] = 10
        #   final_value = 20 + (10 * 2.0) = 40
        # final_value = 10 + (40 * 0.5) = 30
        self.assertEqual(self.patch.get_parameter('PARAM1'), 30)

    def test_set_macro(self):
        self.patch.set_parameter('MACRO 1', 100)
        self.assertEqual(self.patch.macros['MACRO 1'], 100)

    def test_get_macro(self):
        self.patch.macros['MACRO 1'] = 127
        self.assertEqual(self.patch.get_parameter('MACRO 1'), 127)

    def test_get_parameter_with_macro_mod(self):
        self.patch.set_parameter('MACRO 1', 50)
        self.patch.add_mod('MACRO 1', 'PARAM1', 1.0)
        self.assertEqual(self.patch.get_parameter('PARAM1'), 10 + 50 * 1.0)

if __name__ == '__main__':
    unittest.main()