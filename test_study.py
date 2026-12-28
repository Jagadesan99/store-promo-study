import unittest
import numpy as np
from dataset import load
from study import collapse, compare, holm


class StudyTests(unittest.TestCase):
    def test_one_row_per_store(self):
        data = load()
        self.assertEqual(len(collapse(data)) * 4, len(data))
        with self.assertRaises(ValueError):
            collapse(data.iloc[1:])

    def test_changing_treatment(self):
        data = load()
        data.loc[0, "Promotion"] = 9
        with self.assertRaises(ValueError):
            collapse(data)

    def test_overlap_only(self):
        stores = collapse(load())
        self.assertNotIn(2, compare(stores, 1, 2, 100)["markets"])
        self.assertIn(2, compare(stores, 1, 3, 100)["markets"])

    def test_market_adjustment(self):
        stores = collapse(load())
        stores.sales = stores.market * 10.0
        result = compare(stores, 1, 2, 100)
        self.assertEqual(result["difference"], 0)
        self.assertEqual(result["permutation_p"], 1)

    def test_holm_preserves_order(self):
        np.testing.assert_allclose(holm([.07, .02, .05]), [.1, .06, .1])
