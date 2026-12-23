import itertools
import unittest
from fractions import Fraction
from machwerk_quantum.core import (
    partition, factor_quantity, greatest_validity_domain,
    one_sided_zero, signed_transition_zero,
)
from machwerk_quantum.diagnostics import phase_fiber, trd_graph


class CoreTests(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(partition({0, 1, 2, 3}, {0: 0, 1: 0, 2: 1}),
                         ({2}, {0, 1}, {3}))

    def test_defined_none(self):
        self.assertEqual(partition({0, 1}, {0: None}), ({0}, set(), {1}))

    def test_bad_domain(self):
        with self.assertRaises(ValueError):
            partition({0}, {1: 2})

    def test_factor(self):
        self.assertEqual(factor_quantity({0: 1, 1: 1, 2: 2},
                                         {0: 5, 1: 5, 2: 7}), {1: 5, 2: 7})

    def test_nonconstant_fiber(self):
        with self.assertRaises(ValueError):
            factor_quantity({0: 1, 1: 1}, {0: 5, 1: 6})

    def test_greatest_fixpoint(self):
        self.assertEqual(greatest_validity_domain(
            range(4), {0: 0, 1: 1, 2: 2}, [{0: 1, 1: 0, 2: 3}]), {0, 1})

    def test_missing_operation(self):
        self.assertEqual(greatest_validity_domain({0, 1}, {0: 0, 1: 1},
                                                 [{0: 1}]), set())

    def test_no_operations(self):
        self.assertEqual(greatest_validity_domain({0, 1}, {0: 0}, []), {0})

    def test_exhaustive_finite_fixpoints(self):
        source = set(range(3))
        obs = {x: x for x in source}
        subsets = [set(s) for n in range(4) for s in itertools.combinations(source, n)]
        for values in itertools.product((None, 0, 1, 2), repeat=3):
            op = {u: v for u, v in enumerate(values) if v is not None}
            valid = [s for s in subsets if all(u in op and op[u] in s for u in s)]
            expected = set().union(*valid)
            self.assertEqual(greatest_validity_domain(source, obs, [op]), expected)

    def test_typed_zeroes(self):
        self.assertEqual(one_sided_zero({0: 0, 1: 1}), {0})
        self.assertEqual(signed_transition_zero({-1: -1, 0: 0, 1: 1},
                                                {-1: [0], 0: [1]}), {0})

    def test_missing_negative_side(self):
        self.assertEqual(signed_transition_zero({0: 0, 1: 1}, {0: [1]}), set())

    def test_phase_fibers(self):
        self.assertEqual(phase_fiber("1/2", "-1/2")["status"], "two candidates")
        self.assertEqual(phase_fiber("1/2", "1/4", 0)["status"], "unique")
        self.assertFalse(phase_fiber(0, 0)["phase_defined"])
        self.assertEqual(phase_fiber(1, 0)["candidates"], [])
        self.assertEqual(phase_fiber(0, "-1", 0)["candidates"], [])

    def test_triangle(self):
        good = trd_graph([("a","b",2),("b","c",3),("a","c",6)])
        self.assertTrue(good["exactly_consistent"])
        self.assertEqual(good["cycle_rank"], 1)
        self.assertFalse(trd_graph([("a","b",2),("b","c",3),("a","c",5)])["exactly_consistent"])

    def test_global_cycle(self):
        self.assertFalse(trd_graph([("a","b",2),("b","c",3),("c","d",2),
                                   ("a","d",11)])["exactly_consistent"])

    def test_disconnected_and_acyclic(self):
        graph=trd_graph([("a","b",2),("c","d",3)])
        self.assertEqual(graph["components"], 2)
        self.assertEqual(graph["cycle_rank"], 0)

    def test_duplicate_edge(self):
        with self.assertRaises(ValueError):
            trd_graph([("a","b",2),("b","a",Fraction(1,2))])

    def test_nonpositive(self):
        with self.assertRaises(ValueError):
            trd_graph([("a","b",0)])


if __name__ == "__main__":
    unittest.main()
