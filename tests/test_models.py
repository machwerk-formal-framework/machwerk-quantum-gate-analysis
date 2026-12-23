import math
import unittest
from machwerk_quantum.models import observables
from machwerk_quantum.contrast import affine_contrast, published_reference


class ModelTests(unittest.TestCase):
    def test_matched_first_gate(self):
        obs=observables(math.pi/3,1)
        self.assertAlmostEqual(obs["coherent"]["x_error_probability"],.25)
        self.assertAlmostEqual(obs["stochastic"]["x_error_probability"],.25)
        self.assertAlmostEqual(obs["run_constant_sign"]["x_error_probability"],.25)
        self.assertAlmostEqual(obs["coherent"]["y"],math.sqrt(3)/2)
        self.assertEqual(obs["run_constant_sign"]["y"],0)

    def test_two_gates_distinguish(self):
        obs=observables(math.pi/3,2)
        self.assertAlmostEqual(obs["coherent"]["x_error_probability"],.75)
        self.assertAlmostEqual(obs["stochastic"]["x_error_probability"],.375)
        self.assertAlmostEqual(obs["run_constant_sign"]["x_error_probability"],.75)

    def test_correlated_x_equivalence(self):
        for n in range(12):
            obs=observables(.7,n)
            self.assertAlmostEqual(obs["coherent"]["x"],obs["run_constant_sign"]["x"])

    def test_zero_round(self):
        for obs in observables(.3,0).values():
            self.assertEqual(obs["x_error_probability"],0)

    def test_bad_args(self):
        for theta,n,p in [(math.inf,1,None),(0,-1,None),(0,1,1.1),(0,1,float("nan"))]:
            with self.assertRaises(ValueError):
                observables(theta,n,p)

    def test_reference(self):
        out=published_reference()
        self.assertEqual(out["contrast_exact"],"57/100000")
        self.assertEqual(out["sensitivity_interval_exact"],["1/5000","47/50000"])
        self.assertTrue(out["interval_excludes_zero"])

    def test_affine(self):
        self.assertTrue(affine_contrast([".1",".2",".3"])["affine_central_values"])
        self.assertFalse(affine_contrast([".1",".2",".4"])["affine_central_values"])

    def test_invalid_probability(self):
        with self.assertRaises(ValueError):
            affine_contrast([-.1,.2,.3])

if __name__=="__main__":
    unittest.main()
